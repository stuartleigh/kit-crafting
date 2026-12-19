import { Difficulty, GameMode, ItemStack, system, world } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { candidates, distance, events, interval, judge, newStory, remember, startTrial, trials, victory } from "./story.js";
import { away, behind, beside, block, center, clear, face, features, landing, looking, offset, openDoor, polar, top, visible, walk } from "./space.js";

const guestId = "hattedguest:guest";
const key = "hattedguest:story";
const STEP = 2;
const poses = ["idle", "walk", "run", "peek", "climb", "attack", "crawl", "swim", "reach"];
const locations = {window:"window", window_reach:"window", door:"door", door_entry:"door",
    invitation:"door", ladder:"ladder", stairs:"stairs"};
const shortScenes = {watch:420, behind:420, window:420, door:420, ladder:420, stairs:420, music:430,
    gift:100, invitation:400, corner:380, window_reach:140, door_entry:300, breathing:480,
    curtain_call:220, footstep_echo:280};
let story, scene, dim, party = [], previousError;
const save = () => world.setDynamicProperty(key, JSON.stringify(story));
const sound = (id, pos, volume=.8, pitch=1) => dim.playSound("hattedguest."+id, pos, {volume,pitch});
const tr = (translate, ...args) => ({translate, with:args.map(String)});
function stop(id) {
    for (const p of party) if (p.isValid) {
        try { p.runCommand("stopsound @s hattedguest."+id); }
        catch { /* A disconnected listener must never prevent scene cleanup. */ }
    }
}
function cue(text, count, audience=party) {
    const msg = tr("story.hattedguest."+text, ...(count === undefined ? [] : [count]));
    for (const p of audience) if (p.isValid) p.onScreenDisplay.setActionBar(msg);
}
function give(player, stack) {
    const left = player.getComponent("minecraft:inventory").container.addItem(stack);
    if (left) player.dimension.spawnItem(left, player.location);
}
function parcel(pos, variant) {
    const stack = new ItemStack("hattedguest:circus_gift");
    stack.setDynamicProperty("hattedguest:story", story.id);
    stack.setDynamicProperty("hattedguest:trick", variant);
    dim.spawnItem(stack, pos);
}
function close(delay) {
    if (!scene) return;
    if (scene.cat?.isValid) scene.cat.remove();
    if (scene.trial || scene.name === "music") stop("crooked_waltz");
    if (scene.name === "hunt") {
        stop("chase");
        if (scene.rage) { stop("chainsaw_engine"); stop("chainsaw_start"); }
    }
    if (scene.name === "breathing") { stop("breath"); stop("close_exhale"); }
    scene = undefined;
    if (delay !== undefined) story.wait = delay;
    save();
}
function pose(s, name) {
    if (s.pose !== name) {
        s.cat.setProperty("hattedguest:pose", poses.indexOf(name));
        s.pose = name;
    }
}
function show(s, pos, animation="idle", existing=undefined) {
    if (!pos) return false;
    const cat = existing ?? dim.spawnEntity(guestId, pos);
    s.cat = cat;
    s.restPose = animation;
    cat.addTag("hattedguest.managed");
    face(cat, s.player.location);
    pose(s, animation);
    return true;
}
function hunt(s, rage=false) {
    if (s.trial) stop("crooked_waltz");
    if (s.name === "breathing") { stop("breath"); stop("close_exhale"); }
    if (s.name === "hunt" && s.t > 0) {
        stop("chase");
        s.cat.triggerEvent("hattedguest:halt");
    }
    Object.assign(s, { name:"hunt", t:0, trial:undefined, rage, lost:0, attackUntil:0,
        voice:54, nextStep:0, stuck:0, last:s.cat.location });
    s.cat.setProperty("hattedguest:saw", rage);
    if (rage) {
        sound("chainsaw_start", s.cat.location, 1.2);
        pose(s, "idle");
    }
    story.wait = story.finale ? 45 : 100;
    save();
}
function start(name, player, local = {}, existing=undefined) {
    const s = {name, player, origin:player.location, t:0, variant:Math.floor(Math.random()*3),
        seen:0, last:player.location, stage:0, next:2, stopped:0, until:shortScenes[name]};
    const trial = name === "finale" ? trials[story.round] : trials.includes(name) ? name : undefined;
    const k = locations[name];
    if (trial) {
        if (!party.every(p => p.getGameMode() === GameMode.Survival)) return false;
        const point = away(player,8,12,false,true);
        if (!point || !show(s,point)) return false;
        s.trial = startTrial(trial);
        if (trial === "stare") sound("sting",point,.55,.75);
    } else if (k || name === "footsteps") {
        const nearby = local.nearby ??= features(player);
        if (name === "footsteps") {
            s.route = ["window","door","stairs","ladder"].map(n => nearby[n]).filter(Boolean);
            if (s.route.length < 2) return false;
            s.until = s.route.length*80+20;
        } else {
            if (!nearby[k]) return false;
            s.feature = top(dim, nearby[k], k);
            const b = block(dim,s.feature);
            if (!b || (k==="door" && b.permutation.getState("open_bit"))) return false;
            s.initial = b.typeId;
            if (name !== "invitation") {
                const pos = beside(player,s.feature);
                if (!pos && (name === "door_entry" || name === "window_reach")) return false;
                if (pos) show(s,pos,k==="ladder" ? "climb" : "peek");
                sound(k==="window" ? "glass_scratch" : k==="door" ? "knock" : "ladder_steps",s.feature,1);
            }
        }
    } else if (name === "music" || name === "gift") {
        const pos = name === "music" ? away(player,6,10,true) : away(player,3,6);
        if (!pos) return false;
        if (name === "gift") parcel(pos,s.variant);
        else sound("crooked_waltz",pos);
    } else if (name !== "footstep_echo" && name !== "breathing") {
        let pos = existing?.location;
        if (!pos) {
            if (name === "watch") pos = away(player,14,25,false,true);
            else if (name === "behind") pos = away(player,5,8,true);
            else if (name === "hunt" || name === "rage") pos = away(player,12,18,true);
            else if (name === "corner") pos = corner(player);
            else pos = away(player,6,10,false,true);
        }
        if (!show(s,pos,["corner","curtain_call"].includes(name) ? "peek" : "idle",existing)) return false;
        if (name === "behind") sound("giggle",pos,.8,.9);
    }
    scene = s;
    remember(story,name);
    if (name === "hunt" || name === "rage") hunt(s,name === "rage");
    save();
    return true;
}

function corner(p) {
    for (let i=0; i<16; i++) {
        const q = landing(dim, polar(p.location, 3+Math.random()*5, Math.PI*i/8));
        if (!q) continue;
        const wall = (x,z) => !clear(block(dim,offset(q,x,1,z)));
        if ((wall(1,0)||wall(-1,0)) && (wall(0,1)||wall(0,-1))) return q;
    }
}
function stance(s) {
    const c = s.cat, pos = c.location, v = c.getVelocity();
    const heading = c.getViewDirection();
    const low = [pos, offset(pos,heading.x*.85,0,heading.z*.85)]
        .some(p => !clear(block(dim,offset(p,0,2.12,0))));
    const state = c.isInWater ? "water" : low ? "low" : "upright";
    if (s.height !== state) {
        c.triggerEvent("hattedguest:"+state);
        s.height = state;
    }
    if (state === "water") return "swim";
    if (low) return "crawl";
    if (v.y > .02 && block(dim,pos)?.typeId === "minecraft:ladder") return "climb";
}
function chase(s) {
    const c = s.cat, pos = c.location, warmup = s.rage ? 48 : 0, t = s.t-warmup;
    if (t <= 0) { face(c,s.player.location); return; }
    if (t === STEP) {
        c.triggerEvent(s.rage ? "hattedguest:rage" : "hattedguest:hunt");
        sound("chase",pos,1);
    }
    const prey = party.filter(p => distance(p.location,pos) <= 48 &&
        visible(dim,offset(pos,0,s.height==="low" ? 1.35 : 1.8,0),p.getHeadLocation()))
        .sort((a,b) => distance(a.location,pos)-distance(b.location,pos))[0];
    s.lost = prey ? 0 : s.lost+STEP;
    if (t >= 520 || s.lost >= 160) return close();
    if (t === 380) sound("chase",pos);
    if (s.rage && (t-STEP)%88 === 0) sound("chainsaw_engine",pos,1.2);
    const special = stance(s);
    const v = c.getVelocity(), moving = Math.hypot(v.x,v.z) > .02;
    pose(s, special || (s.t < s.attackUntil ? "attack" : moving ? "run" : "idle"));
    if (moving && !c.isInWater) {
        if (t >= s.voice) { sound("chase_voice",pos); s.voice=t+100+Math.floor(Math.random()*46); }
        if (t >= s.nextStep) {
            const wood = /planks|log|wood|bamboo|stem/.test(block(dim,offset(pos,0,-.2,0))?.typeId);
            sound(wood ? "footstep_wood" : "footstep",pos,.5,.94+Math.random()*.12);
            s.nextStep=t+7;
        }
    }
    if (!prey) return;
    if (c.isInWater && t%4===0) {
        walk(c,prey.location,.24);
        if (prey.location.y>pos.y) c.applyImpulse({x:0,y:.08,z:0});
    }
    // A visible player on a ledge can stall native pathfinding. Blink only
    // onto an open landing and never inside the player's own block.
    if (t%20===0) {
        const range = distance(prey.location,pos);
        s.stuck = range>3 && distance(s.last,pos)<.7 ? s.stuck+20 : 0;
        s.last = pos;
        if (s.stuck>=60) {
            const point = away(prey,3,5,false,true);
            if (point && c.tryTeleport(point,{checkForBlocks:true})) {
                sound("sting",point,.6);
                s.stuck=0;
            }
        }
    }
}
function trialFrame(s) {
    const pos = s.cat.location, special = stance(s);
    const eye = offset(pos,0,special === "crawl" ? 1.32 : 2.12,0);
    const players = party.map(p => {
        const sight = visible(dim,eye,p.getHeadLocation());
        return {id:p.id,location:p.location,range:distance(pos,p.location),visible:sight,watching:sight && looking(p,eye)};
    });
    const r = judge(s.trial,players,s.origin,STEP);
    if (r.loss) { cue(r.loss); return hunt(s); }
    if (r.win) {
        const result = victory(story,s.name === "finale");
        close();
        sound("applause",s.origin);
        cue(result);
        for (const p of party) {
            if (result === "trial_won") give(p,new ItemStack("minecraft:cookie",2));
            if (result === "finished") {
                give(p,new ItemStack("hattedguest:last_ticket"));
                p.onScreenDisplay.setTitle(tr("advancement.hattedguest.curtain_down.title"),
                    {subtitle:tr("story.hattedguest.finished"), fadeInDuration:12,stayDuration:70,fadeOutDuration:40});
            }
        }
        return;
    }
    if (s.trial.name==="hide_seek") {
        if (s.t===20) sound("crooked_waltz",s.origin,.6,.95);
        if (s.t===240) stop("crooked_waltz");
    }
    if (r.change) {
        if (r.frozen) { stop("crooked_waltz"); sound("knock",pos,.6,1.4); }
        else sound("crooked_waltz",s.origin,.6);
    }
    if (r.warning) { sound("sting",pos,.55,.9); s.hintUntil=s.t+30; }
    if (r.warning || (!(s.hintUntil>s.t) && (s.t%10===0 || r.change || s.t===STEP))) cue(r.cue,r.count);
    let walking = false;
    if (r.search) {
        const seen = players.find(p => p.visible && p.range<15);
        if (!s.goal || s.t%30===0) s.goal=polar(s.origin,Math.random()*4,Math.random()*Math.PI*2);
        walking=walk(s.cat,seen?.location ?? s.goal,.1);
    } else if (r.advance) walking=walk(s.cat,s.player.location,.085);
    else face(s.cat,s.player.location);
    if (walking && s.t%12===0) sound("footstep",pos,.42);
    pose(s,special || (walking ? "walk" : "idle"));
}
function breath(s) {
    if (s.stage===1 || s.stage===3) {
        const turned = party.some(p => distance(p.location,s.source)<10 && looking(p,s.source,.9));
        if (turned || s.t>=s.next) {
            stop(s.stage===1 ? "breath" : "close_exhale");
            s.next=s.t+(s.stage===1 ? 36 : 50);
            s.stage++;
        }
    } else if (s.t>=s.next) {
        if (s.stage===4) {
            show(s,away(s.player,5,8));
            s.until=s.t+80;
            s.next=Infinity;
        } else {
            s.source=offset(behind(s.player,1.6),0,1.5,0);
            sound(s.stage===0 ? "breath" : "close_exhale",s.source);
            s.next=s.t+(s.stage===0 ? 124 : 54);
            s.stage++;
        }
    }
}
function echo(s) {
    if (s.cat) return;
    const moving = distance(s.last,s.player.location)>.04;
    s.last=s.player.location;
    if (moving) {
        s.moved=true;
        s.stopped=0;
        if (s.t%14===0) sound("footstep",behind(s.player,2),.42,.8);
    } else if (s.moved) {
        s.stopped+=STEP;
        if (s.stopped===12 || s.stopped===26) sound("footstep",behind(s.player,2),.7,.8);
        if (s.stopped===40 && show(s,away(s.player,4,7,true))) {
            sound("close_exhale",s.cat.location,.65,.8);
            s.until=s.t+80;
        }
    }
}
function visit(s) {
    const {name, t, player:p, cat, feature:f} = s;
    if (t >= s.until) {
        if (name==="invitation") sound("ladder_steps",f,.65,.8);
        return close();
    }
    if (cat) {
        face(cat,p.location);
        const special = stance(s);
        if (name !== "door_entry" && name !== "window_reach") {
            pose(s,special || s.restPose);
        } else if (special) pose(s,special);
        const eye=offset(cat.location,0,special==="crawl" ? 1.35 : 2.1,0);
        if (["watch","behind","window","door","ladder","stairs"].includes(name)) {
            const watched=party.some(q => looking(q,eye) && visible(dim,q.getHeadLocation(),eye,name==="window"));
            s.seen = watched ? s.seen+STEP : Math.max(0,s.seen-2*STEP);
            if (s.seen > (name==="window" ? 38 : 24)) {
                if (name!=="door" || t>64) return close();
                // He can vanish before the latch opens on the delayed knock.
                cat.remove();
                s.cat=undefined;
                s.until=66;
            }
        }
    }
    if (name==="breathing") breath(s);
    if (name==="footstep_echo") echo(s);
    if (name==="curtain_call") {
        if (t===30) sound("giggle",cat.location,.55,.72);
        if (t>35 && party.some(q=>distance(q.location,cat.location)<3.5 &&
            visible(dim,q.getHeadLocation(),offset(cat.location,0,1.5,0)))) return hunt(s);
    }
    if (name==="corner" && (t===100 || t===220)) {
        const q = corner(p);
        if (q && cat.tryTeleport(q)) sound("giggle",q,.5,.85);
    }
    if (name==="footsteps" && t%80===20) {
        const i = (t-20)/80, q=s.route[i];
        sound("ladder_steps",q,.8,.8+i*.08);
        if (i===s.route.length-1 && s.variant) show(s,beside(p,q,false),"peek");
    }
    if (!f) return;
    const b=block(dim,f);
    if (!b || b.typeId!==s.initial) return close();
    if (name==="invitation") {
        if ([20,100,220].includes(t)) sound("knock",f,.9,1-t*.00045);
        if (b.permutation.getState("open_bit")) {
            if (s.variant===2) parcel(p.location,0);
            if (s.variant && show(s,beside(p,f),"peek")) {
                s.name="door";
                s.until=t+120;
            } else { sound("giggle",f); close(); }
        }
    }
    if (name==="door" && t===64 && distance(p.location,f)<16) openDoor(dim,f);
    if (name==="window_reach" && t===60) {
        pose(s,"reach");
        sound("close_exhale",f,.6,.8);
        if (story.glass && world.gameRules.mobGriefing && p.getGameMode()===GameMode.Survival) {
            b.setType("minecraft:air");
            dim.playSound("random.glass",f);
            s.feature=undefined;
        }
    }
    if (name==="door_entry") {
        if (t===30 || t===60) sound("knock",f,.8,t===30 ? .78 : .7);
        if (t===90) {
            openDoor(dim,f);
            sound("breath",f,.5,.85);
            const dx=Math.sign(Math.round(f.x+.5-cat.location.x));
            const dz=Math.sign(Math.round(f.z+.5-cat.location.z));
            s.goal=offset(center(f),dx,0,dz);
        }
        if (t>90 && b.permutation.getState("open_bit")) {
            if (walk(cat,s.goal,.075)) pose(s,s.height==="low" ? "crawl" : "walk");
            else { sound("giggle",cat.location,.7,.75); return hunt(s); }
        }
    }
}

function eligible(p) {
    return p.isValid && p.dimension.id === "minecraft:overworld" && !p.isSleeping &&
        [GameMode.Survival,GameMode.Adventure].includes(p.getGameMode()) &&
        p.getComponent("minecraft:health").currentValue>0;
}
function ready() {
    return party.length>0 && party.length===story.members.length && world.getDifficulty()!==Difficulty.Peaceful;
}
function together() { return party.every(p => distance(p.location,party[0].location)<=32); }
function refresh() {
    dim=world.getDimension("overworld");
    if (!story) {
        const state = world.getDynamicProperty(key);
        story=typeof state==="string" ? JSON.parse(state) : newStory();
    }
    const available=world.getAllPlayers().filter(eligible);
    for (const p of available) {
        if (story.finished || story.paused || world.getDifficulty()===Difficulty.Peaceful) continue;
        if (!story.members.includes(p.id)) {
            if (scene) close(12);
            story.members.push(p.id);
            save();
        }
        if (!p.getDynamicProperty("hattedguest:programme")) {
            give(p,new ItemStack("hattedguest:circus_programme"));
            p.setDynamicProperty("hattedguest:programme",true);
        }
    }
    party=story.members.map(id=>available.find(p=>p.id===id)).filter(Boolean);
    // Drop stale actors left by a reload or an unloaded chunk. Manual spawn
    // eggs remain independent until attacked.
    for (const c of dim.getEntities({type:guestId,tags:["hattedguest.managed"]})) {
        if (c.id!==scene?.cat?.id) c.remove();
    }
}
function tick() {
    const second = system.currentTick%20 < STEP;
    if (!story || second) refresh();
    if (!second && !scene) return;
    if (story.paused || story.finished) return;
    if (!ready() || (scene && party.some(p=>!eligible(p)))) {
        if (scene) close(12);
        if (second && party.length && party.length < story.members.length &&
            system.currentTick%100<STEP) cue("coop_wait");
        return;
    }
    if (second) {
        story.age++;
        if (!scene && --story.wait<=0) {
            if (!together()) { cue("coop_together"); story.wait=20; }
            else {
                const local = {}, p=party[Math.floor(Math.random()*party.length)];
                if (!candidates(story).some(n=>start(n,p,local))) story.wait=20;
            }
        }
        save();
    }
    const s=scene;
    if (!s) return;
    if (!eligible(s.player) || (s.cat && (!s.cat.isValid || s.cat.dimension.id!==dim.id ||
        distance(s.player.location,s.cat.location)>80))) return close(20);
    s.t+=STEP;
    if (s.name==="hunt") chase(s);
    else if (s.trial) trialFrame(s);
    else visit(s);
}
system.runInterval(() => {
    try { tick(); }
    catch (e) {
        if (previousError!==String(e)) console.warn("[Hatted Guest] "+e+" "+e.stack);
        previousError=String(e);
        if (scene) close(20);
    }
},STEP);

world.afterEvents.entityHurt.subscribe(({hurtEntity:cat, damageSource})=>{
    if (cat.typeId!==guestId || !cat.isValid || cat.getComponent("minecraft:health").currentValue<=0) return;
    const p=damageSource.damagingEntity;
    if (p?.typeId!=="minecraft:player" || !story || !ready() || story.paused || story.finished ||
        !party.some(q=>q.id===p.id) || scene?.rage) return;
    if (scene?.cat?.id===cat.id) hunt(scene,true);
    else if (!scene && cat.dimension.id===dim.id) start("rage",party.find(q=>q.id===p.id),{},cat);
});
world.afterEvents.entityHitEntity.subscribe(({damagingEntity:c})=>{
    if (scene?.name==="hunt" && c.id===scene.cat.id) scene.attackUntil=scene.t+16;
});

const readers = new Set();
async function readProgramme(p) {
    const id=p.id;
    if (readers.has(id)) return;
    readers.add(id);
    try {
        let page=0;
        while (p.isValid) {
            const prefix="programme.hattedguest."+page+".";
            const form=new ActionFormData().title(tr(prefix+"title"))
                .body({rawtext:[tr(prefix+"body",p.name),{text:"\n\n§4§l"},tr(prefix+"stamp")]})
                .button(page===3 ? tr("programme.hattedguest.close") : "▶  "+(page+2)+" / 4");
            if (page>0) form.button("◀  "+page+" / 4");
            const response=await form.show(p);
            if (response.canceled || !p.isValid) return;
            if (response.selection===1) { page--; continue; }
            if (++page<4) continue;
            if (!p.getDynamicProperty("hattedguest:reveal")) {
                p.setDynamicProperty("hattedguest:reveal",true);
                p.playSound("hattedguest.book_reveal");
                p.onScreenDisplay.setTitle(tr("programme.hattedguest.found"),
                    {subtitle:p.name,fadeInDuration:0,stayDuration:35,fadeOutDuration:20});
                if (story && !scene && ready() && eligible(p) && !story.paused && !story.finished && together()) {
                    start("behind",p);
                }
            }
            return;
        }
    } finally { readers.delete(id); }
}
function unwrap(p) {
    const inventory=p.getComponent("minecraft:inventory").container;
    const slot=p.selectedSlotIndex;
    const item=inventory.getItem(slot);
    if (item?.typeId!=="hattedguest:circus_gift") return;
    if (item.getDynamicProperty("hattedguest:story")!==story.id) return cue("gift_faded",undefined,[p]);
    if (scene || story.finished || story.paused || !eligible(p) || !ready() || !together()) {
        return cue("gift_wait",undefined,[p]);
    }
    const trick=item.getDynamicProperty("hattedguest:trick");
    inventory.setItem(slot,undefined);
    if (trick===0) {
        give(p,new ItemStack("minecraft:bread",3));
        sound("applause",p.location);
        cue("gift_kind");
    } else if (trick===1) {
        give(p,new ItemStack("minecraft:paper"));
        start("behind",p);
        cue("gift_joke");
    } else {
        cue("gift_game");
        if (story.age<1800 || !start("statues",p)) {
            sound("sting",p.location);
            give(p,new ItemStack("minecraft:cookie",2));
        }
    }
    story.wait=75;
    save();
}
system.beforeEvents.startup.subscribe(({itemComponentRegistry}) => {
    itemComponentRegistry.registerCustomComponent("hattedguest:use", {
        onUse({source:p,itemStack}) {
            if (itemStack?.typeId==="hattedguest:circus_programme") {
                readProgramme(p).catch(e=>console.warn("[Hatted Guest] Programme "+e));
            } else if (story) unwrap(p);
        }
    });
});

// Optional operator controls. No commands or experiments needed for the story.
system.afterEvents.scriptEventReceive.subscribe(({id, message, sourceEntity}) => {
    if (id!=="hattedguest:control" || sourceEntity?.typeId!=="minecraft:player") return;
    refresh();
    const p=party.find(q=>q.id===sourceEntity.id);
    const sender=world.getAllPlayers().find(q=>q.id===sourceEntity.id);
    const reply=text=>sender?.sendMessage("§4[Guest] §r"+text);
    const [name,arg]=message.trim().split(/\s+/);
    if (name==="help") return reply("status, stop, start, reset, regroup, pace <seconds>, time <minutes>, glass on|off, "+events.join(", "));
    if (name==="status") return reply((story.finished ? "Curtain down" : story.paused ? "Paused" : "Active")+
        " • "+story.age+"s • next "+story.wait+"s • "+(scene?.name || "quiet")+
        " • finale "+story.round+"/3 • party "+party.length+"/"+story.members.length+" • glass "+(story.glass?"on":"off"));
    if (name==="reset") {
        close();
        story=newStory();
        refresh();
    } else if (name==="regroup") {
        close(12);
        story.members=party.map(q=>q.id);
    } else if (name==="stop") {
        close();
        story.paused=true;
    } else if (name==="start") {
        story.paused=false;
        story.wait=10;
    } else if (name==="glass" && ["on","off"].includes(arg)) story.glass=arg==="on";
    else if (name==="pace" && /^\d{1,4}$/.test(arg)) {
        story.pace=Number(arg);
        story.wait=interval(story);
    }
    else if (name==="time" && /^\d{1,3}$/.test(arg)) {
        story.age=Number(arg)*60;
        story.wait=5;
    } else if (events.includes(name)) {
        if (!p || !ready() || !together() || story.finished || story.paused)
            return reply("Use Survival in the Overworld above Peaceful. Stay together. Check status for paused or finished stories.");
        close(20);
        if (!start(name,p)) return reply("No suitable location or feature. Trials require Survival and a clear view.");
    } else return reply("Try /function hattedguest/help");
    save();
    reply(name+" ✓");
});
