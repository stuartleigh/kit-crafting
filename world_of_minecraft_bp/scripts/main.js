import { ButtonState, InputButton, ItemStack, system, world } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { BOOK, BOLT, STATE, HOME, chapters, starQuest, questTitle, questStack, rocks, begin, distance, direction, goal, advance } from "./rescue.js";
import { boards, sideQuests, acceptSideQuests, sideProgress, recordEvent, rewardText } from "./rescue.js";
import { GIVERS, campFor, ensureCamp } from "./givers.js";

const icon="textures/ui/wom/bolt";
const bang="textures/ui/wom/quest";
const openMenus=new Set();
const ownerKey="wom:rescuer";
const waitUntil=new Map();
const lastTracker=new Map();
function state(p) {
    const value=p.getDynamicProperty(STATE);
    return typeof value==="string" ? JSON.parse(value) : undefined;
}
function save(p,s) { p.setDynamicProperty(STATE,JSON.stringify(s)); }
function updateTracker(p,s,b) {
    let objective="";
    if (s.stage>0 && s.stage<5) {
        if (p.dimension.id!==HOME) objective="Return to the Overworld";
        else if (s.stage===2 && s.count<3) objective="Mine stone • "+s.count+"/3 cogs";
        else if (s.stage===2 && nearby(p,b)) objective="Open book • Fit cogs";
        else if (s.stage===3 && nearby(p,b)) objective="Jump beside Bolt • "+s.count+"/3";
        else if (s.stage===4 && home(p,s)) objective=nearby(p,b) ? "Open book • Claim prize" : "Open book • Call Bolt";
        else objective=where(p,s,b,true);
    }
    const text=questStack(s,objective,Math.floor(system.currentTick/120));
    const previous=lastTracker.get(p.id);
    if (!text && !previous) return;
    if (previous?.text===text && system.currentTick-previous.tick<30) return;
    p.onScreenDisplay.setActionBar(text);
    if (text) lastTracker.set(p.id,{text,tick:system.currentTick});
    else lastTracker.delete(p.id);
}
function message(p,text) { p.sendMessage("§6[Quest] §r"+text); }
function chime(p,id="random.orb",pitch=1) { p.playSound(id,{volume:.7,pitch}); }
function reward(p,item) {
    const extra=p.getComponent("minecraft:inventory").container.addItem(item);
    if (extra) {
        p.dimension.spawnItem(extra,p.location);
        message(p,"Your pack is full. Your reward is at your feet.");
    }
}
function giveBook(p) {
    const pack=p.getComponent("minecraft:inventory").container;
    for (let i=0;i<pack.size;i++) {
        if (pack.getItem(i)?.typeId===BOOK) return;
    }
    const book=new ItemStack(BOOK);
    book.keepOnDeath=true;
    book.setLore(["§6Operation Cluck","§bTake side quests while you rescue Bolt."]);
    reward(p,book);
    message(p,"Bzzt… cluck? A tiny robot needs you! Use your §eQuest Book§r.");
}
world.afterEvents.playerSpawn.subscribe(({player})=>{
    system.runTimeout(()=>{
        if (!player.isValid) return;
        giveBook(player);
        ensureCamp(player);
    },20);
});
world.afterEvents.playerLeave.subscribe(({playerId})=>{
    waitUntil.delete(playerId);
    lastTracker.delete(playerId);
    openMenus.delete(playerId);
});

function safeSpot(p,far) {
    const dim=p.dimension, origin=p.location, look=p.getViewDirection();
    const angle=Math.atan2(look.z,look.x);
    const ring=far ? [16,12,9,6] : [2,1,3];
    for (const r of ring) {
        for (let i=0;i<12;i++) {
            const a=angle+Math.ceil(i/2)*(i%2 ? 1 : -1)*Math.PI/6;
            const x=Math.floor(origin.x+r*Math.cos(a)), z=Math.floor(origin.z+r*Math.sin(a));
            for (const dy of [0,1,-1,2,-2]) {
                const y=Math.floor(origin.y)+dy;
                if (y<=dim.heightRange.min || y+1>=dim.heightRange.max) continue;
                let ground,feet,head;
                try {
                    ground=dim.getBlock({x,y:y-1,z});
                    feet=dim.getBlock({x,y,z});
                    head=dim.getBlock({x,y:y+1,z});
                } catch { continue; }
                if (!ground || ground.isAir || ground.isLiquid || !feet || !head?.isAir) continue;
                if (/grass$|fern|flower|leaves|fence|wall$|fire|torch|door|magma|cactus|snow_layer|powder_snow|berry|rail|portal/.test(ground.typeId)
                    && ground.typeId!=="minecraft:grass_block") continue;
                if (!(feet.isAir || feet.typeId==="minecraft:short_grass")) continue;
                const pos={x:x+.5,y,z:z+.5};
                if (far && distance(pos,origin)<6) continue;
                if (!far) {
                    // Keep a recalled Bolt in sight and within the first quest's detection radius.
                    if (distance(pos,origin)>3) continue;
                    const eye=p.getHeadLocation(), target={...pos,y:y+.7};
                    const length=distance(eye,target);
                    if (length>.5) {
                        const ray={x:(target.x-eye.x)/length,y:(target.y-eye.y)/length,z:(target.z-eye.z)/length};
                        if (dim.getBlockFromRay(eye,ray,{maxDistance:length-.5,includePassableBlocks:false})) continue;
                    }
                }
                return pos;
            }
        }
    }
}
function robot(p,s) {
    const b=s.id && world.getEntity(s.id);
    return b?.isValid && b.typeId===BOLT && b.getDynamicProperty(ownerKey)===p.id ? b : undefined;
}
function setup(b,s) {
    const power=s.stage>=4 ? 2 : s.stage===3 ? 1 : 0;
    b.setProperty("wom:power",power);
    b.nameTag=power===0 ? "§e! §fBolt §c• SOS" : power===1 ? "§eBolt • Charging" : "§bBolt §f♫";
    b.triggerEvent(power===2 && !s.stay ? "wom:follow" : "wom:wait");
}
function deploy(p,s,pos) {
    const b=p.dimension.spawnEntity(BOLT,pos);
    try {
        b.setDynamicProperty(ownerKey,p.id);
        b.getComponent("minecraft:tameable")?.tame(p);
        setup(b,s);
        s.id=b.id;
        s.site=pos;
        save(p,s);
    } catch (err) {
        b.remove();
        throw err;
    }
    return b;
}
// If the player recalls Bolt from an unloaded chunk, retire the former copy
// when it loads, even if the replacement has since travelled elsewhere.
function retireDuplicate(b) {
    if (!b.isValid || b.typeId!==BOLT) return;
    const owner=b.getDynamicProperty(ownerKey);
    if (!owner) return;
    const p=world.getAllPlayers().find(player=>player.id===owner);
    if (!p) return;
    const s=state(p);
    if (s && s.id!==b.id) b.remove();
}
world.afterEvents.entityLoad.subscribe(({entity})=>{
    if (entity.typeId===BOLT) system.run(()=>retireDuplicate(entity));
});
function nearby(p,b,range=4) {
    return b?.dimension.id===p.dimension.id && distance(p.location,b.location)<=range;
}
function home(p,s) {
    return p.dimension.id===HOME && distance(p.location,s.home)<=5;
}
function where(p,s,b,compact=false) {
    if (p.dimension.id!==HOME) return "Return to the Overworld.";
    const target=s.stage===4 ? s.home : b?.location ?? s.site;
    const name=s.stage===4 ? "Home" : "Bolt";
    const bearing=direction(p.location,p.getViewDirection(),target);
    return compact ? name+" • "+bearing.replace(" • ","\n§f") : name+" • "+bearing;
}
function recall(p,s) {
    const spot=safeSpot(p,false);
    if (!spot) return message(p,"Move to open ground so Bolt can land.");
    let b=robot(p,s);
    s.stay=false;
    if (!b) b=deploy(p,s,spot);
    else {
        b.teleport(spot,{dimension:p.dimension});
        setup(b,s);
        s.site=spot;
        save(p,s);
    }
    chime(p,"mob.chicken.say",1.4);
    return b;
}
function progress(p,s,action,b,prize=0) {
    const next=advance(s,action,nearby(p,b),home(p,s));
    if (next===s) return;
    save(p,next);
    if (next.stage===s.stage) {
        updateTracker(p,next,b);
        chime(p,"note.pling",.7+next.count*.25);
        if (action==="mine" && next.count===3) message(p,"Three cogs found! Go back to Bolt and use the book.");
        return;
    }
    setup(b,next);
    updateTracker(p,next,b);
    if (next.stage===2) {
        reward(p,new ItemStack("minecraft:stone_pickaxe"));
        message(p,"You found Bolt! Take this pickaxe and mine 3 stone blocks for spare cogs.");
    } else if (next.stage===3) {
        message(p,"His eyes lit up! Tap jump 3 times beside him to wind the motor.");
    } else if (next.stage===4) {
        message(p,"Cluck, cluck! Bolt is following you. Lead him home, then open your book.");
        reward(p,new ItemStack("minecraft:bread",3));
    } else {
        const item=new ItemStack(prize===0 ? "minecraft:diamond_sword" : "minecraft:diamond_pickaxe");
        item.nameTag=prize===0 ? "§bSparkblade" : "§6Cogbreaker";
        item.setLore(["§7A gift from Bolt","§eOperation Cluck  •  Rescue complete"]);
        reward(p,item);
        message(p,"Bolt is safe! You can call him or ask him to stay from your Quest Book.");
    }
    p.addExperience(next.stage===5 ? 40 : 10);
    chime(p,"random.levelup",next.stage===5 ? 1 : 1.35);
    p.onScreenDisplay.setTitle(next.stage===5 ? "§eBolt is safe!" : "§aQuest complete!",
        {subtitle:questTitle(chapters[next.stage]),fadeInDuration:3,stayDuration:36,fadeOutDuration:8});
}
// Apply one action to every matching objective. Persist the new counters
// before handing out loot, including when the rescue earns a cog too.
function credit(p,s,event,value) {
    const {next,completed}=recordEvent(s,event,value,p.dimension.id);
    if (event==="mine" && p.dimension.id===HOME && next.stage===2 && next.count<3 && rocks.has(value)) {
        progress(p,next,"mine",robot(p,next));
    } else if (next!==s) {
        save(p,next);
        updateTracker(p,next,robot(p,next));
    }
    for (const q of completed) {
        p.addExperience(q.xp);
        if (q.item) reward(p,new ItemStack("minecraft:"+q.item,q.amount));
        chime(p,"random.levelup");
        message(p,"§a✓ "+questTitle(q)+" complete! §e+"+rewardText(q));
        if (q.difficulty==="elite") {
            p.onScreenDisplay.setTitle(questTitle(q),{
                subtitle:"§aQuest complete! +"+q.xp+" XP",fadeInDuration:3,stayDuration:45,fadeOutDuration:8
            });
        }
    }
    return next;
}
world.afterEvents.entityDie.subscribe(({deadEntity,damageSource})=>{
    const id=deadEntity.typeId;
    if (id!==starQuest.target && !sideQuests.some(q=>q.event==="kill" && q.matches(id))) return;
    const killer=damageSource.damagingEntity;
    if (killer?.typeId!=="minecraft:player") return;
    const p=world.getAllPlayers().find(player=>player.id===killer.id);
    if (!p) return;
    const s=state(p);
    if (!s) return;
    if (id!==starQuest.target) return credit(p,s,"kill",id);
    if (s.stage!==5 || s.star!=="active") return;
    s.star="complete";
    save(p,s);
    updateTracker(p,s);
    p.addExperience(starQuest.xp);
    chime(p,"random.levelup");
    p.onScreenDisplay.setTitle(questTitle(starQuest),{
        subtitle:"§aQuest complete! +"+starQuest.xp+" XP",fadeInDuration:3,stayDuration:45,fadeOutDuration:8
    });
});
world.afterEvents.playerBreakBlock.subscribe(({player:p,brokenBlockPermutation})=>{
    const block=brokenBlockPermutation.type.id;
    if (!sideQuests.some(q=>q.event==="mine" && q.matches(block))) return;
    const s=state(p);
    if (s) credit(p,s,"mine",block);
});
world.afterEvents.playerPlaceBlock.subscribe(({player:p,block})=>{
    const s=state(p);
    if (s?.side?.length) credit(p,s,"place",block.typeId);
});
world.afterEvents.playerButtonInput.subscribe(({player:p,button,newButtonState})=>{
    if (button!==InputButton.Jump || newButtonState!==ButtonState.Pressed || p.dimension.id!==HOME) return;
    const s=state(p);
    if (s?.stage===3) progress(p,s,"jump",robot(p,s));
});

function monitor(p,s) {
    if (p.location.y>=150 && s.side?.length) s=credit(p,s,"height",p.location.y);
    if (!s.stage || p.dimension.id!==HOME) return updateTracker(p,s);
    let b=robot(p,s);
    if (s.stage<4 && !b && distance(p.location,s.site)<8) {
        const spot=safeSpot(p,false);
        if (spot) b=deploy(p,s,spot);
    }
    if (s.stage===1 && nearby(p,b,3)) return progress(p,s,"find",b);
    if (s.stage>=4 && !s.stay && (!b || b.dimension.id!==HOME || distance(p.location,b.location)>16)) {
        if ((waitUntil.get(p.id) ?? 0)<=system.currentTick) {
            waitUntil.set(p.id,system.currentTick+100);
            recall(p,s);
        }
    }
    updateTracker(p,s,b);
    if (s.hints && s.stage===1 && b && system.currentTick%60<10) {
        p.playSound("note.pling",{location:b.location,volume:.8,pitch:1.3});
    }
}
system.runInterval(()=>{
    for (const p of world.getAllPlayers()) {
        try {
            const s=state(p);
            if (s) monitor(p,s);
            if (system.currentTick%200<10) ensureCamp(p);
            if (s && system.currentTick%200<10) {
                for (const other of p.dimension.getEntities({type:BOLT,location:p.location,maxDistance:48})) {
                    if (other.id!==s.id && other.getDynamicProperty(ownerKey)===p.id) other.remove();
                }
            }
        } catch (e) { console.warn("[Operation Cluck] "+e); }
    }
},10);

async function sideMenu(p,board,giver=undefined) {
    const records=sideProgress(state(p) ?? {});
    const quests=sideQuests.filter(q=>q.board===board.id);
    const available=quests.filter(q=>!records.some(row=>row.quest.id===q.id));
    const lines=quests.map(q=>{
        const row=records.find(entry=>entry.quest.id===q.id);
        const status=row?.done ? "§a✓ Complete" : row ? "§b"+row.detail :
            q.task+(q.target>1 ? " • 0/"+q.target : "");
        const location=q.dimension==="minecraft:nether" && !row?.done ? " in the Nether" : "";
        return "§e"+questTitle(q)+"§r\n"+status+location+"§r\n§7"+rewardText(q)+"§r";
    });
    const ui=new ActionFormData().title("§6"+(giver?.name ?? board.name))
        .body((giver ? "§e"+board.name+"§r\n“"+giver.greeting+"”\n" : "")+board.intro+"\n\n"+lines.join("\n\n"));
    for (const q of available) ui.button("Accept "+questTitle(q),bang);
    if (available.length>1) ui.button(available.length===2 ? "Accept both" : "Accept all "+available.length,bang);
    ui.button("Close","textures/items/wom_quest_book");
    const response=await ui.show(p);
    if (!p.isValid || response.canceled) return;
    const selected=available[response.selection];
    const all=available.length>1 && response.selection===available.length;
    if (!selected && !all) return;
    const now=state(p) ?? {stage:0,hints:true};
    const chosen=all ? available : [selected];
    const next=acceptSideQuests(now,chosen);
    save(p,next);
    updateTracker(p,next,robot(p,next));
    chime(p,"note.pling",1.25);
    message(p,"Accepted "+(chosen.length>1 ? chosen.length+" quests" : questTitle(chosen[0]))+".");
}

async function findCamp(p) {
    if (p.dimension.id!==HOME) return message(p,"The quest givers are in the Overworld.");
    ensureCamp(p);
    const camp=campFor(p);
    const form=new ActionFormData().title("§6Quest givers");
    const lines=GIVERS.map(g=>{
        const pos=camp[g.type];
        const location=pos ? direction(p.location,p.getViewDirection(),pos)+"\n"+
            [pos.x,pos.y,pos.z].map(Math.floor).join(", ") : "Move into open space and try again.";
        return "§e"+g.name+"§r • "+g.role+"\n"+location;
    });
    form.body(lines.join("\n\n")).button("Close");
    await form.show(p);
}

async function journal(p,giver=undefined) {
    if (giver && giver.board!=="side") {
        return sideMenu(p,boards.find(b=>b.id===giver.board),giver);
    }
    const s=state(p);
    const stage=s?.stage ?? 0;
    const b=s && robot(p,s);
    const ui=new ActionFormData().title("§e"+(giver ? giver.name : questTitle(chapters[stage])));
    const options=[];
    function button(action,label,image=icon) {
        options.push(action);
        ui.button(label,image);
    }
    const records=sideProgress(s ?? {});
    function questButtons() {
        for (const board of boards) {
            if (giver && board.id!==giver.board) continue;
            const active=records.filter(row=>row.quest.board===board.id && !row.done).length;
            const npc=GIVERS.find(g=>g.board===board.id);
            button(board.id,board.name+(active ? " • "+active+" active" : ""),
                "textures/ui/wom/"+npc.type.split(":")[1]);
        }
        if (!giver) button("camp","Find quest givers",bang);
    }
    if (!stage) {
        ui.body("§lA message from Tinker Pip§r\n\n“Bzzt… CLUCK! That's my robot chicken! Bolt fell out of my airship and his motor stopped. Can you bring him home?”\n\n§e4 quests • 70 XP • Choose a diamond tool§r\n\nStart outside. This spot will be your home base.");
        button("accept","Accept the rescue",bang);
        questButtons();
        if (s) button("hints",s.hints ? "Hide tracker" : "Show tracker","textures/items/wom_quest_book");
        button("exit","Maybe later","textures/items/wom_quest_book");
    } else if (stage===5) {
        const starStatus=s.star==="complete" ? "§aComplete!" : s.star==="active" ? "§eActive" : "Optional quest";
        ui.body("§aRescue complete!§r\n\n“Thank you, hero! He picked you as his new best friend.”\n\nBolt is "+(s.stay ? "waiting." : "following you.")+"\n\n§6Rescue reward§r • "+(s.prize===1 ? "Cogbreaker" : "Sparkblade")+
            "\n\n"+questTitle(starQuest)+" • "+starStatus+"§r\nDefeat the Wither to earn "+starQuest.xp+" XP. You keep the Nether Star.");
        if (!s.star) button("acceptStar","Accept "+questTitle(starQuest),bang);
        questButtons();
        button("hints",s.hints ? "Hide tracker" : "Show tracker","textures/items/wom_quest_book");
        button("recall","Call Bolt to me");
        button("stay",s.stay ? "Follow me" : "Stay here");
    } else {
        const text=[
            "", "Follow the beeps and stand close to Bolt. Stuck? Choose Bring Bolt to me to call him here.",
            "Break stone or cobblestone with your pickaxe. Each block gives a spare cog. Bring all three back to Bolt.",
            "His motor runs on bounces! Stand close and press jump three separate times.",
            "Bolt will follow. Take him back to the spot where you accepted the rescue. Use the book there together."
        ];
        const target=stage===4 ? s.home : b?.location ?? s.site;
        ui.body((giver ? "§e"+questTitle(chapters[stage])+"§r\n" : "")+"§6Quest "+stage+" of 4§r\n\n"+text[stage]+"\n\n§e"+goal(s)+"§r\n"+where(p,s,b)+
            "\n§7"+[target.x,target.y,target.z].map(Math.floor).join(", ")+"§r");
        if (stage===2 && s.count===3) button("fix","Fit the three cogs",bang);
        if (stage===4) {
            if (home(p,s) && nearby(p,b)) {
                button("sword","Sparkblade • Diamond sword",bang);
                button("pick","Cogbreaker • Diamond pickaxe",bang);
            }
            button("recall","Call Bolt to me");
        } else {
            button("recall","Bring Bolt to me");
            if (stage===1) button("signal","Try a new signal");
        }
        questButtons();
        button("hints",s.hints ? "Hide tracker" : "Show tracker","textures/items/wom_quest_book");
        button("exit","Back to the rescue");
    }
    const answer=await ui.show(p);
    if (!p.isValid || answer.canceled) return;
    const action=options[answer.selection];
    if (!action || action==="exit") return;
    const board=boards.find(entry=>entry.id===action);
    if (board) return sideMenu(p,board,giver);
    if (action==="camp") return findCamp(p);
    // Progress might have changed while the form was open.
    const now=state(p);
    if ((now?.stage ?? 0)!==stage) return;
    if (action==="acceptStar" && now.stage===5 && !now.star) {
        now.star="active";
        save(p,now);
        updateTracker(p,now);
        return message(p,questTitle(starQuest)+" • Defeat the Wither!");
    }
    if (action==="hints") {
        now.hints=!now.hints;
        save(p,now);
        return updateTracker(p,now,robot(p,now));
    }
    if (p.dimension.id!==HOME) return message(p,"Open the book in the Overworld.");
    if (action==="accept" || action==="signal") {
        const site=safeSpot(p,true);
        if (!site) return message(p,"Find some open ground and try again.");
        const old=now && robot(p,now);
        const quest=stage ? now : {...begin(p.location,site),side:now?.side ?? [],hints:now?.hints ?? true};
        const spawned=deploy(p,quest,site);
        updateTracker(p,quest,spawned);
        if (old?.isValid) old.remove();
        message(p,"Signal found! Follow the tracker to Bolt. Your starting spot is home.");
        chime(p,"note.pling",1.4);
        return;
    }
    const pet=robot(p,now);
    if (action==="recall") {
        const called=recall(p,now);
        if (called) {
            updateTracker(p,now,called);
            message(p,"Bolt is here! "+direction(p.location,p.getViewDirection(),called.location));
        }
        return;
    }
    if (action==="stay") {
        if (!pet || !nearby(p,pet,12)) return message(p,"Call Bolt to you first.");
        now.stay=!now.stay;
        setup(pet,now);
        save(p,now);
        return message(p,now.stay ? "Bolt will wait here." : "Bolt is following you.");
    }
    if (!nearby(p,pet)) return message(p,"Get closer to Bolt and open the book again.");
    if (action==="fix") return progress(p,now,"fix",pet);
    if ((action==="sword" || action==="pick") && home(p,now)) {
        now.prize=action==="pick" ? 1 : 0;
        progress(p,now,"claim",pet,now.prize);
    }
}
function openBook(p,giver=undefined) {
    const id=p.id;
    if (openMenus.has(id)) return;
    openMenus.add(id);
    journal(p,giver).catch(e=>{
        console.warn("[Operation Cluck] "+e);
        if (p.isValid) message(p,"The signal cut out. Try opening the book again.");
    }).finally(()=>openMenus.delete(id));
}
world.afterEvents.playerInteractWithEntity.subscribe(({player,target})=>{
    const giver=GIVERS.find(g=>g.type===target.typeId);
    if (giver) openBook(player,giver);
});
system.beforeEvents.startup.subscribe(({itemComponentRegistry})=>{
    itemComponentRegistry.registerCustomComponent("wom:read",{
        onUse:({source})=>openBook(source)
    });
});
