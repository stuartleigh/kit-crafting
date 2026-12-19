import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";
import * as givers from "../world_of_minecraft_bp/scripts/givers.js";
import * as rescue from "../world_of_minecraft_bp/scripts/rescue.js";

const base={x:0,y:64,z:0};
test("the quest HUD grows upward from the right and filters only its own messages",()=>{
    const hud=JSON.parse(readFileSync(new URL("../world_of_minecraft_rp/ui/hud_screen.json",import.meta.url),"utf8"));
    assert.equal(hud.wom_stack.anchor_from,"bottom_right");
    assert.equal(hud.wom_stack.anchor_to,"bottom_right");
    assert.equal(hud.wom_stack.controls[0].wom_rows.text_alignment,"right");
    assert.ok(hud.hud_actionbar_text.visible.includes(rescue.TRACKER_MARK));
    assert.equal(hud.wom_stack.visible,"(not "+hud.hud_actionbar_text.visible+")");
    assert.equal(hud.wom_stack_factory.factory.control_ids.hud_actionbar_text,"wom_stack@hud.wom_stack");
    const s={stage:5,hints:true,star:"active"};
    const label=rescue.questStack(s);
    assert.ok(label.startsWith(rescue.TRACKER_MARK));
    const plain=label.replace(/§./g,"");
    assert.deepEqual(plain.split("\n"),[
        "A Star for Bolt [Elite]","Defeat the Wither","✓ Homeward bound","✓ Jump-start!",
        "✓ Three loose cogs","✓ A tiny SOS"
    ]);
    assert.equal(rescue.questStack({...s,hints:false}),"");
});

test("signal follows the player's facing direction",()=>{
    const south={x:0,z:1};
    assert.match(rescue.direction(base,south,{...base,x:-10}),/^Right/);
    assert.match(rescue.direction(base,south,{...base,x:10}),/^Left/);
    assert.match(rescue.direction(base,south,{...base,z:-10}),/^Behind/);
    assert.match(rescue.direction(base,{x:1,z:0},{...base,x:7,y:70}),/^Ahead .*higher/);
});

// Run the actual Bedrock event handlers with fake storage and a flat world.
function game() {
    const players=[], entities=new Map(), warnings=[];
    let seq=0, use, monitor, dig, place, jump, spawn, load, die, talk;
    const hook=register=>({subscribe:register});
    const dim={
        id:rescue.HOME,heightRange:{min:-64,max:320},
        getBlock({y}) {return {typeId:y<64?"minecraft:grass_block":"minecraft:air",isAir:y>=64};},
        getBlockFromRay:()=>undefined,
        getEntities:({families,type,maxDistance,location})=>[...entities.values()].filter(npc=>
            (!families || givers.GIVERS.some(g=>g.type===npc.typeId)) &&
            (!type || npc.typeId===type) && rescue.distance(npc.location,location)<=maxDistance),
        spawnEntity(typeId,location) {
            const b={id:String(++seq),isValid:true,typeId,dimension:dim,location,
                getComponent:()=>({tame:p=>{b.tamed=p.id;return true;}}),
                setRotation:r=>{b.rotation=r;},setProperty:(k,v)=>{b[k]=v;},setDynamicProperty:(k,v)=>{b[k]=v;},getDynamicProperty:k=>b[k],
                triggerEvent:k=>{b.mode=k;},teleport:to=>{b.location=to;},
                remove:()=>{b.isValid=false;entities.delete(b.id);}};
            entities.set(b.id,b);
            return b;
        }
    };
    const world={
        getEntity:k=>entities.get(k),getAllPlayers:()=>players,
        afterEvents:{playerInteractWithEntity:hook(f=>talk=f),entityLoad:hook(f=>load=f),entityDie:hook(f=>die=f),playerButtonInput:hook(f=>jump=f),
            playerBreakBlock:hook(f=>dig=f),playerPlaceBlock:hook(f=>place=f),playerSpawn:hook(f=>spawn=f),playerLeave:hook(()=>{})}
    };
    const system={currentTick:10,runInterval:f=>{monitor=f;},runTimeout:f=>f(),run:f=>f(),
        beforeEvents:{startup:hook(f=>f({itemComponentRegistry:{registerCustomComponent:(id,c)=>{use=c.onUse;}}}))}};
    class ItemStack {
        constructor(id,n=1){this.typeId=id;this.amount=n;}
        setLore(lines){this.lore=lines;}
    }
    class ActionFormData {
        buttons=[];
        title(t){this.label=t;return this;}
        body(text){this.text=text;return this;}
        button(text){this.buttons.push(text);return this;}
        async show(p){
            p.menu=this;
            const selection=p.selections.shift();
            const i=this.buttons.findIndex(label=>label.includes(selection));
            if (i<0) throw Error("No "+selection+" in "+this.buttons.join(", "));
            return {selection:i};
        }
    }
    function reload() {
        const main=readFileSync(new URL("../world_of_minecraft_bp/scripts/main.js",import.meta.url),"utf8").replace(/^import .*$/gm,"");
        runInNewContext(main,{...rescue,...givers,system,world,ItemStack,ActionFormData,InputButton:{Jump:"jump"},
            ButtonState:{Pressed:"pressed"},console:{warn:e=>warnings.push(String(e))}});
    }
    reload();
    function join(id) {
        const bag=[], props={}, notes=[];
        const p={id,bag,props,notes,typeId:"minecraft:player",dimension:dim,isValid:true,location:base,xp:0,
            getHeadLocation:()=>({...p.location,y:p.location.y+1.6}),getViewDirection:()=>({x:0,y:0,z:1}),getDynamicProperty:k=>props[k],setDynamicProperty:(k,v)=>{props[k]=v;},
            getComponent:()=>({container:{size:36,getItem:i=>bag[i],addItem:item=>{bag.push(item);}}}),
            playSound(){},sendMessage:m=>notes.push(m),onScreenDisplay:{setTitle:t=>{p.title=t;},setActionBar:t=>{p.tracker=t;}},
            addExperience:n=>{p.xp+=n;},
            state:()=>JSON.parse(props[rescue.STATE]),bolt:()=>entities.get(p.state().id),
            async select(...selections){
                return p.interact(null,...selections);
            },
            async interact(target,...selections){
                p.selections=selections;
                if (target) talk({player:p,target});
                else use({source:p});
                await new Promise(resolve=>setImmediate(resolve));
                assert.deepEqual(warnings,[]);
                assert.equal(p.selections.length,0);
            },
            place:type=>place({player:p,block:{typeId:"minecraft:"+type}}),
            mine:(type="stone")=>dig({player:p,brokenBlockPermutation:{type:{id:"minecraft:"+type}}}),
            defeat:typeId=>die({deadEntity:{typeId},damageSource:{damagingEntity:p}}),
            press:(newButtonState="pressed")=>jump({player:p,button:"jump",newButtonState})};
        players.push(p);
        spawn({player:p});
        return p;
    }
    return {join,reload,spawn,
        npcs:()=>[...entities.values()].filter(b=>b.typeId!==rescue.BOLT),
        bolts:()=>[...entities.values()].filter(b=>b.typeId===rescue.BOLT),
        load:b=>load({entity:b}),entities,dim,
        tick(){system.currentTick+=10;monitor();assert.deepEqual(warnings,[]);}};
}

test("three quests progress together and grant separate one-time rewards",async()=>{
    const g=game(),p=g.join("Tinker"),other=g.join("Friend");
    await p.select("Accept the rescue");
    p.location=p.bolt().location;
    g.tick();
    const boltId=p.bolt().id;
    p.mine();
    await p.select("Side quests","Accept both");
    assert.deepEqual(p.tracker.replace(/§./g,"").split("\n"),[
        "Spare Parts","Mine stone • 0/8","A Coop for Bolt","Chop logs • 0/5",
        "Three loose cogs","Mine stone • 1/3 cogs","✓ A tiny SOS"
    ]);
    p.mine("cobblestone");
    other.mine();
    p.mine("oak_log");
    assert.equal(p.state().count,2);
    assert.deepEqual(p.state().side.map(q=>q.count),[1,1]);
    g.reload();
    g.spawn({player:p});
    p.mine("deepslate");
    assert.equal(p.state().count,3);
    assert.equal(p.state().side[1].count,2);
    await p.select("Fit the three cogs");
    assert.equal(p.bolt().id,boltId);
    assert.equal(p.state().stage,3);
    assert.ok(p.tracker.indexOf("Jump-start!")<p.tracker.indexOf("Spare Parts"));
    assert.equal(p.xp,20);
    for (let i=0;i<6;i++) p.mine("dark_oak_log");
    assert.equal(p.xp,35);
    assert.ok(p.tracker.includes("✓ §7A Coop for Bolt"));
    assert.ok(p.tracker.includes("Mine stone • 2/8"));
    for (let i=0;i<10;i++) p.mine();
    assert.deepEqual(p.state().side.map(q=>q.count),[5,8]);
    assert.equal(p.xp,55);
    assert.equal(other.xp,0);
    await p.select("Side quests","Close");
    assert.deepEqual(p.menu.buttons,["Close"]);
    assert.equal(p.state().count,0);
});

test("side quests can start before the rescue and survive the Elite quest",async()=>{
    const g=game(),p=g.join("Ranger");
    await p.select("Side quests","Accept Spare Parts");
    g.tick();
    assert.equal(g.bolts().length,0);
    p.mine();
    assert.ok(p.tracker.includes("1/8"));
    await p.select("Hide tracker");
    await p.select("Accept the rescue");
    assert.equal(p.tracker,"");
    await p.select("Show tracker");
    assert.ok(p.tracker.includes("1/8"));
    assert.ok(p.tracker.indexOf("A tiny SOS")<p.tracker.indexOf("Spare Parts"));
    p.props[rescue.STATE]=JSON.stringify({...p.state(),stage:5,prize:0});
    await p.select("Accept A Star for Bolt");
    await p.select("Side quests","Accept A Coop for Bolt");
    assert.ok(p.tracker.includes("[Elite]"));
    assert.ok(p.tracker.includes("Spare Parts"));
    assert.ok(p.tracker.includes("A Coop for Bolt"));
    p.defeat("minecraft:wither");
    p.mine("birch_log");
    assert.equal(p.state().star,"complete");
    assert.deepEqual(p.state().side.map(q=>q.count),[1,1]);
    assert.equal(p.xp,100);
});

test("tracking stacks completed quests, persists across reloads and respects each player's toggle",async()=>{
    const g=game(),a=g.join("A"),b=g.join("B");
    await a.select("Accept");
    await b.select("Accept");
    a.location=a.bolt().location;
    g.tick();
    a.mine();
    assert.deepEqual(a.tracker.replace(/§./g,"").split("\n"),
        ["Three loose cogs","Mine stone • 1/3 cogs","✓ A tiny SOS"]);
    assert.ok(!b.tracker.includes("Three loose cogs"));
    await a.select("Hide tracker");
    a.mine();
    g.tick();
    assert.equal(a.tracker,"");
    assert.ok(b.tracker.includes("A tiny SOS"));
    g.reload();
    await a.select("Show tracker");
    assert.ok(a.tracker.includes("2/3 cogs"));
    assert.ok(a.tracker.endsWith("A tiny SOS§r"));
});

test("only Elite quests have the gold tag in the book, tracker and completion title",async()=>{
    const g=game(),p=g.join("Hero");
    await p.select("Accept");
    g.tick();
    assert.doesNotMatch(p.tracker,/Elite/);
    assert.ok(rescue.chapters.every(q=>!rescue.questTitle(q).includes("[Elite]")));
    // An existing 1.0.0 save has finished the rescue without a bonus quest field.
    p.props[rescue.STATE]=JSON.stringify({...p.state(),stage:5,prize:1});
    p.defeat("minecraft:wither");
    assert.equal(p.xp,0);
    await p.select("Accept A Star for Bolt");
    const label="A Star for Bolt §6§l[Elite]§r";
    assert.ok(p.menu.text.includes(label));
    assert.ok(p.menu.buttons.includes("Accept "+label));
    g.reload();
    g.tick();
    assert.ok(p.tracker.includes(label));
    p.defeat("minecraft:wither_skeleton");
    assert.equal(p.xp,0);
    p.defeat("minecraft:wither");
    assert.equal(p.title,label);
    assert.ok(!p.tracker.includes("Defeat the Wither"));
    assert.ok(p.tracker.includes("✓ §7"+label));
    await p.select("Hide tracker");
    assert.equal(p.tracker,"");
    assert.equal(p.state().star,"complete");
    p.defeat("minecraft:wither");
    assert.equal(p.xp,100);
    await p.select("Stay here");
    assert.ok(p.menu.text.includes(label));
    assert.ok(!p.menu.buttons.some(t=>t.includes("Accept")));
});

test("a full rescue survives reload, awards exactly once and leaves a pet", async()=>{
    const g=game(), p=g.join("A");
    assert.equal(p.bag[0].typeId,rescue.BOOK);
    assert.ok(p.bag[0].keepOnDeath);
    await p.select("Accept");
    assert.equal(p.state().stage,1);
    assert.equal(p.bolt()["wom:power"],0);
    g.tick();
    assert.equal(p.state().stage,1);
    p.location=p.bolt().location;
    g.tick();
    assert.equal(p.bag.at(-1).typeId,"minecraft:stone_pickaxe");
    p.mine("dirt");
    assert.equal(p.state().count,0);
    p.mine();p.mine("cobblestone");
    g.reload();
    g.spawn({player:p});
    assert.equal(p.state().count,2);
    assert.equal(p.bag.length,2);
    p.mine("deepslate");p.mine();
    assert.equal(p.state().count,3);
    p.location=base;
    await p.select("Fit");
    assert.equal(p.state().stage,2);
    p.location=p.bolt().location;
    await p.select("Fit");
    assert.equal(p.bolt()["wom:power"],1);
    p.location=base;
    p.press();
    p.location=p.bolt().location;
    p.press("released");
    assert.equal(p.state().count,0);
    p.press();p.press();p.press();
    assert.equal(p.bolt()["wom:power"],2);
    assert.equal(p.bolt().mode,"wom:follow");
    assert.equal(p.state().stage,4);
    p.location=base;
    await p.select("Call Bolt");
    await p.select("Cogbreaker");
    g.tick();
    assert.equal(p.xp,70);
    assert.equal(p.state().stage,5);
    assert.equal(p.bag.at(-1).typeId,"minecraft:diamond_pickaxe");
    await p.select("Stay here");
    assert.equal(p.bolt().mode,"wom:wait");
    await p.select("Follow me");
    assert.equal(p.bolt().mode,"wom:follow");
    assert.equal(g.bolts().length,1);
    assert.equal(p.bag.length,4);
    assert.equal(rescue.advance(p.state(),"claim",true,true).stage,5);
});

test("the book and Pip can call the player's own Bolt from the first search",async()=>{
    const g=game(), p=g.join("A"), friend=g.join("B");
    await p.select("Accept the rescue");
    await friend.select("Accept the rescue");
    const bolt=p.bolt(), otherSite=friend.bolt().location;
    p.location={...base,x:4};
    await p.select("Bring Bolt to me");
    assert.equal(p.bolt(),bolt);
    assert.ok(rescue.distance(p.location,bolt.location)<=3);
    assert.match(p.notes.at(-1),/Bolt is here!/);
    assert.deepEqual(p.state().home,base);
    g.tick();
    assert.equal(p.state().stage,2);
    assert.equal(friend.state().stage,1);
    assert.equal(friend.bolt().location,otherSite);
    p.mine(); p.mine();
    await p.select("Bring Bolt to me");
    g.tick();
    assert.equal(p.state().count,2);
    assert.equal(p.xp,10);
    const pip=g.npcs().find(n=>n.typeId==="wom:tinker_pip");
    await friend.interact(pip,"Bring Bolt to me");
    g.tick();
    assert.equal(friend.state().stage,2);
    assert.equal(g.bolts().length,2);
});

test("a blocked recall leaves Bolt and the original search intact",async()=>{
    const g=game(), p=g.join("A");
    await p.select("Accept the rescue");
    const start=p.state(), original=p.bolt().location;
    g.dim.getBlockFromRay=()=>({block:{typeId:"minecraft:stone"}});
    await p.select("Bring Bolt to me");
    assert.match(p.notes.at(-1),/open ground/);
    assert.deepEqual(p.state(),start);
    assert.equal(p.bolt().location,original);
    assert.equal(g.bolts().length,1);
});

test("friends get separate chickens and stale actors retire on load",async()=>{
    const g=game(), a=g.join("A"), b=g.join("B");
    await a.select("Accept"); await b.select("Accept");
    assert.equal(a.bolt().tamed,"A");
    assert.equal(b.bolt().tamed,"B");
    a.location=a.bolt().location;
    g.tick();
    assert.equal(a.state().stage,2);
    assert.equal(b.state().stage,1);
    a.mine();b.mine();
    assert.equal(a.state().count,1);
    assert.equal(b.state().count,0);
    const old=a.bolt();
    g.entities.delete(old.id);
    await a.select("Bring Bolt");
    assert.notEqual(a.bolt().id,old.id);
    g.entities.set(old.id,old);
    g.load(old);
    assert.equal(g.bolts().length,2);
    assert.equal(old.isValid,false);
    assert.equal(a.state().count,1);
    await b.select("Try a new signal");
    assert.equal(g.bolts().length,2);
});

test("no lost progress when the only ground is lava",async()=>{
    const g=game(),p=g.join("C");
    g.dim.getBlock=()=>({typeId:"minecraft:lava",isLiquid:true});
    await p.select("Accept");
    assert.equal(g.bolts().length,0);
    assert.ok(p.notes.at(-1).includes("open ground"));
});

test("six adventures count only matching actions, survive reload and pay once",async()=>{
    const g=game(),p=g.join("Explorer");
    p.mine("copper_ore");
    await p.select("Adventures","Accept all 6");
    assert.equal(p.state().side.length,6);
    assert.ok(p.menu.text.includes("25 XP + 4 × iron ingot"));
    assert.ok(!p.menu.text.includes("[Elite]"));
    assert.equal(p.xp,0);
    p.place("stone");
    p.defeat("minecraft:skeleton");
    p.mine("stone");
    assert.ok(p.state().side.every(e=>e.count===0));
    for (let i=0;i<3;i++) p.mine("deepslate_copper_ore");
    g.reload();
    for (let i=0;i<4;i++) p.mine("copper_ore");
    assert.equal(p.xp,25);
    for (let i=0;i<5;i++) {p.place("torch");p.place("soul_torch");}
    assert.equal(p.xp,45);
    p.location={...base,y:149};
    g.tick();
    assert.equal(p.xp,45);
    p.location={...base,y:150};
    g.tick();g.tick();
    assert.equal(p.xp,80);
    for (let i=0;i<5;i++) p.defeat("minecraft:zombie");
    for (let i=0;i<4;i++) p.defeat("minecraft:cave_spider");
    p.dimension={...g.dim,id:"minecraft:nether"};
    for (let i=0;i<4;i++) p.defeat("minecraft:blaze");
    assert.equal(p.xp,185);
    assert.deepEqual(p.bag.slice(1).map(item=>[item.typeId,item.amount]),[
        ["minecraft:iron_ingot",4],["minecraft:lantern",3],["minecraft:spyglass",1],
        ["minecraft:golden_carrot",5],["minecraft:arrow",24],["minecraft:golden_apple",2]
    ]);
    g.reload();p.defeat("minecraft:blaze");p.place("torch");g.tick();
    assert.equal(p.bag.length,7);
    await p.select("Adventures","Close");
    assert.deepEqual(p.menu.buttons,["Close"]);
    assert.equal(p.menu.text.match(/✓ Complete/g).length,6);
});

test("four elite quests respect their targets, dimensions, player and saved rewards",async()=>{
    const g=game(),p=g.join("Hero"),q=g.join("Friend");
    await p.select("Elite quests","Accept all 4");
    assert.equal(p.menu.buttons.filter(b=>b.includes("[Elite]")).length,4);
    assert.equal(p.tracker.match(/\[Elite\]/g).length,4);
    await q.select("Elite quests","Accept Dragon Slayer");
    q.defeat("minecraft:warden");
    p.mine("ancient_debris");
    p.defeat("minecraft:guardian");
    p.defeat("minecraft:ender_dragon_part");
    assert.ok(p.state().side.every(e=>e.count===0));
    assert.equal(q.xp,0);
    p.dimension={...g.dim,id:"minecraft:nether"};
    for (let i=0;i<8;i++) p.mine("ancient_debris");
    assert.equal(p.xp,90);
    p.dimension=g.dim;
    for (let i=0;i<3;i++) p.defeat("minecraft:elder_guardian");
    p.defeat("minecraft:warden");
    assert.equal(p.xp,350);
    assert.ok(p.title.includes("Echo Hunter §6§l[Elite]"));
    g.reload();
    p.dimension={...g.dim,id:"minecraft:the_end"};
    p.defeat("minecraft:ender_dragon");
    p.defeat("minecraft:ender_dragon");
    p.defeat("minecraft:warden");
    assert.equal(p.xp,550);
    assert.equal(q.xp,0);
    assert.equal(q.state().side[0].count,0);
    assert.deepEqual(p.bag.slice(1).map(item=>[item.typeId,item.amount]),[
        ["minecraft:netherite_scrap",2],["minecraft:heart_of_the_sea",1],
        ["minecraft:totem_of_undying",1],["minecraft:diamond",8]
    ]);
    await p.select("Elite quests","Close");
    assert.deepEqual(p.menu.buttons,["Close"]);
});

test("all twelve side quests fit across compact tracker pages alongside Bolt",async()=>{
    const g=game(),p=g.join("Ranger");
    await p.select("Accept the rescue");
    await p.select("Side quests","Accept both");
    await p.select("Adventures","Accept all 6");
    await p.select("Elite quests","Accept all 4");
    assert.equal(p.state().side.length,12);
    const pages=[];
    for (let i=0;i<3;i++) {
        pages.push(p.tracker);
        assert.ok(p.tracker.includes("A tiny SOS"));
        assert.ok(p.tracker.includes("Ahead"));
        assert.ok(p.tracker.includes("Quests "+(i+1)+"/3"));
        assert.ok(p.tracker.split("\n").length<=9);
        for (let j=0;j<12;j++) g.tick();
    }
    for (const quest of rescue.sideQuests) {
        assert.equal(pages.filter(page=>page.includes(rescue.questTitle(quest))).length,1);
    }
    p.location=p.bolt().location;
    g.tick();
    assert.equal(p.state().stage,2);
    p.mine();
    assert.equal(p.state().count,1);
    assert.equal(p.state().side.find(q=>q.id==="parts").count,1);
});

test("quest givers spawn in open spaces and share the same journal as the book",async()=>{
    const g=game(),p=g.join("Hero");
    const [pip,fern,flint]=g.npcs();
    assert.deepEqual(g.npcs().map(n=>n.typeId),["wom:tinker_pip","wom:ranger_fern","wom:captain_flint"]);
    assert.ok(g.npcs().every(n=>rescue.distance(n.location,p.location)<=9));
    assert.equal(new Set(g.npcs().map(n=>JSON.stringify(n.location))).size,3);
    await p.interact(fern,"Accept Copper Feathers");
    assert.ok(p.menu.label.includes("Ranger Fern"));
    p.mine("copper_ore");
    await p.select("Adventures","Close");
    assert.ok(p.menu.text.includes("1/6"));
    await p.interact(flint,"Accept Dragon Slayer");
    assert.ok(p.menu.label.includes("Captain Flint"));
    await p.interact(pip,"Accept the rescue");
    assert.ok(p.menu.label.includes("Tinker Pip"));
    assert.equal(p.state().stage,1);
    assert.equal(p.bolt().typeId,rescue.BOLT);
    await p.interact(pip,"Side quests","Accept Spare Parts");
    assert.deepEqual(p.state().side.map(e=>e.id),["feathers","dragon","parts"]);
    await p.select("Find quest givers","Close");
    for (const npc of givers.GIVERS) assert.ok(p.menu.text.includes(npc.name));
});

test("one shared camp survives reload and only missing NPCs respawn",async()=>{
    const g=game(),p=g.join("A"),q=g.join("B");
    assert.equal(g.npcs().length,3);
    const [pip,fern,flint]=g.npcs();
    await p.interact(fern,"Accept Sky Scout");
    await q.interact(fern,"Accept Hot Wings");
    assert.equal(p.state().side[0].id,"sky");
    assert.equal(q.state().side[0].id,"wings");
    g.reload();
    g.spawn({player:q});
    assert.equal(g.npcs().length,3);
    fern.remove();
    for (let i=0;i<25;i++) g.tick();
    assert.equal(g.npcs().length,3);
    assert.ok(g.npcs().includes(pip) && g.npcs().includes(flint));
    assert.equal(g.npcs().filter(n=>n.typeId==="wom:ranger_fern").length,1);
    p.location={x:100,y:64,z:10};
    g.spawn({player:p});
    assert.equal(g.npcs().length,3);
});

test("quest givers wait for open ground instead of appearing on lava or through walls",()=>{
    const g=game(),floor=g.dim.getBlock;
    g.dim.getBlock=()=>({typeId:"minecraft:lava",isLiquid:true});
    g.join("Explorer");
    assert.equal(g.npcs().length,0);
    g.dim.getBlock=floor;
    g.dim.getBlockFromRay=()=>({block:"wall"});
    for (let i=0;i<20;i++) g.tick();
    assert.equal(g.npcs().length,0);
    g.dim.getBlockFromRay=()=>undefined;
    for (let i=0;i<20;i++) g.tick();
    assert.equal(g.npcs().length,3);
});
