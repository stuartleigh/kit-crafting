import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";
import * as story from "../hatted_guest_bp/scripts/story.js";

const origin = {x:0,y:64,z:0};
const sample = (id, options={}) => ({id, location:origin, range:9, ...options});

test("active time unlocks acts and avoids immediate repeats", () => {
    const s = story.newStory();
    assert.equal(s.wait,90);
    assert.equal(story.candidates(s).length,4);
    story.remember(s,"behind");
    assert.ok(!story.candidates(s).includes("behind"));
    assert.ok(s.wait>=95 && s.wait<=155);
    s.age=900;
    assert.ok(story.candidates(s).includes("invitation"));
    assert.ok(!story.candidates(s).includes("hunt"));
    s.age=1800;
    assert.ok(story.candidates(s).includes("hunt"));
    story.remember(s,"door_entry");
    assert.ok(!story.candidates(s).includes("window_reach"));
    s.age=3300;
    assert.deepEqual(story.candidates(s),["finale"]);
});

test("Hide gives 12 seconds of cover and requires a full second of detection", () => {
    const trial=story.startTrial("hide_seek");
    const frame=visible=>story.judge(trial,[sample("p"),sample("q",{visible})],origin,2);
    for (let i=0; i<119; i++) assert.equal(frame(true).cue,"hide_count");
    for (let i=0; i<9; i++) assert.equal(frame(true).loss,undefined);
    frame(false);
    for (let i=0; i<9; i++) assert.equal(frame(true).loss,undefined);
    assert.equal(frame(true).loss,"found");
});

test("Statues tracks each player, with grace and one shared mistake per freeze", () => {
    const trial=story.startTrial("statues");
    function until(t,x) {
        let result;
        do {
            result=story.judge(trial,[sample("p"),sample("q",{location:{...origin,x}})],origin,2);
        } while (trial.ticks<t);
        return result;
    }
    assert.equal(until(220,0).frozen,true);
    assert.equal(until(232,1).warning,undefined);
    assert.equal(until(234,2).warning,true);
    assert.equal(until(298,4).loss,undefined);
    assert.equal(until(392,4).frozen,true);
    assert.equal(until(394,5).loss,"statues_lost");
});

test("stare requires simultaneous uninterrupted gaze and distance", () => {
    const trial=story.startTrial("stare");
    function gaze(watching,range=10) {
        return story.judge(trial,[sample("p",{watching:true}),sample("q",{watching,range})],origin,2);
    }
    for (let i=0;i<118;i++) assert.ok(!gaze(true).win);
    assert.equal(gaze(false).advance,false);
    for (let i=0;i<59;i++) assert.ok(!gaze(true).win);
    assert.equal(gaze(true).win,true);
    assert.equal(gaze(true,2.9).loss,"too_close");
});

// Execute the shipped modules with only the native Bedrock bindings replaced.
// The mock world supplies a flat field, a controllable sight ray and a clock.
function worldFixture(house=false) {
    const sounds=[], items=[], actors=[], logs=[], replies=[], sent=[], warnings=[];
    let hidden=false, data, players, clock, callback, onHurt, useItem, held;
    const pages=[];
    class ActionFormData {
        title(msg){pages.push(msg.translate);return this;}
        body(){return this;}
        button(){return this;}
        async show(){return {selection:0};}
    }
    class ItemStack {
        constructor(typeId){this.typeId=typeId;}
        setDynamicProperty(k,v){this[k]=v;}
        getDynamicProperty(k){return this[k];}
    }
    const landmarks = [
        ["wooden_door",3,64,0],["glass",0,65,4],["ladder",-4,64,0],["oak_stairs",0,64,-4]
    ].map(([type,x,y,z])=>({typeId:"minecraft:"+type,location:{x,y,z},open:false}));
    const dimension={
        id:"minecraft:overworld", heightRange:{min:-64,max:320},
        getBlocks:()=>({getBlockLocationIterator:()=>house?landmarks.map(l=>l.location):[]}),
        getEntities:()=>actors.filter(a=>a.isValid),
        gameRules:{mobGriefing:true},
        getBlock(q) {
            const l=house && landmarks.find(v=>story.distance(v.location,q)===0);
            if (l) return {location:q,typeId:l.typeId,isAir:l.typeId==="minecraft:air",
                permutation:{getState:k=>k==="open_bit" && l.open,withState:(_,v)=>v},
                setPermutation(v){l.open=v;},setType(v){l.typeId=v;},getRedstonePower:()=>0,above:()=>undefined};
            const empty=q.y>=64 && !(house && q.x===-3 && q.z===-3);
            return {location:q,isAir:empty,typeId:empty?"minecraft:air":"minecraft:stone"};
        },
        getBlockFromRay:()=>hidden?{}:undefined,
        playSound:id=>sounds.push(id),
        spawnItem(stack) {held=stack; items.push(stack.typeId);},
        spawnEntity(typeId,location) {
            const actor={location,typeId,id:String(actors.length),isValid:true,dimension,
                addTag(){}, tryTeleport(q){this.location=q;return true;}, setRotation(){}, applyImpulse(){}, getVelocity:()=>({x:0,y:0,z:0}),
                getViewDirection:()=>({x:0,y:0,z:1}),getComponent:()=>({currentValue:80}),
                remove(){this.isValid=false;},triggerEvent:e=>logs.push(e),setProperty(k,v){this[k]=v;}};
            actors.push(actor);
            return actor;
        }
    };
    const player={id:"p",typeId:"minecraft:player",isValid:true,dimension,location:origin,
        getGameMode:()=>"Survival",getHeadLocation:()=>({...origin,y:65.6}),
        getComponent:id=>id==="minecraft:inventory"?{container:{getItem:()=>held,setItem:(_,s)=>{held=s;},addItem:s=>{items.push(s.typeId);}}}:{currentValue:20},
        getDynamicProperty(k){return this[k];},setDynamicProperty(k,v){this[k]=v;},
        name:"Test",playSound:id=>sounds.push(id),runCommand:cmd=>sent.push(cmd),sendMessage:m=>replies.push(m),
        onScreenDisplay:{setActionBar(){},setTitle(){}},
        getViewDirection() {
            const a=actors.at(-1)?.location ?? {x:1,y:64,z:0};
            const length=Math.hypot(a.x,a.z);
            return {x:a.x/length,y:0,z:a.z/length};
        }};
    players=[player];
    const world={gameRules:dimension.gameRules,
        getDifficulty:()=>"Normal",getAllPlayers:()=>players,getDimension:()=>dimension,
        getDynamicProperty:()=>data,setDynamicProperty:(_,v)=>{data=v;},
        afterEvents:{entityHurt:{subscribe(fn){onHurt=fn;}},entityHitEntity:{subscribe(){}}}
    };
    const system={currentTick:0,runInterval(fn,t){clock=fn;assert.equal(t,2);},
        beforeEvents:{startup:{subscribe(fn){fn({itemComponentRegistry:{registerCustomComponent(_,component){useItem=component.onUse;}}});}}},
        afterEvents:{scriptEventReceive:{subscribe(fn){callback=fn;}}}};
    const load=()=>{
        const scripts=["space","main"].map(file=>readFileSync(new URL("../hatted_guest_bp/scripts/"+file+".js",import.meta.url),"utf8")
            .replace(/^import .*$/gm,"").replace(/^export /gm,"")).join("\n");
        runInNewContext(scripts,{...story,system,world,GameMode:{Survival:"Survival"},Difficulty:{Peaceful:"Peaceful"},
            ItemStack,ActionFormData,BlockTypes:{getAll:()=>landmarks.map(l=>({id:l.typeId}))},BlockVolume:class {},
            console:{warn:m=>warnings.push(m)}});
    };
    load();
    return {pages,read:()=>useItem({source:player,itemStack:new ItemStack("hattedguest:circus_programme")}),
        unwrap:()=>useItem({source:player,itemStack:held}),held:()=>held,landmarks,actors,sounds,items,logs,replies,sent,player,load,
        state:()=>JSON.parse(data),hide:v=>{hidden=v;},players:v=>{players=v;},
        hit:()=>onHurt({hurtEntity:actors.at(-1),damageSource:{damagingEntity:player}}),
        command:message=>callback({message,id:"hattedguest:control",sourceEntity:player}),
        advance(ticks) {
            for (let i=0;i<ticks;i+=2) {system.currentTick+=2;clock();}
            assert.deepEqual(warnings,[]);
        }};
}

test("first encounter, rage windup, losing sight, co-op pause and regroup", () => {
    const w=worldFixture();
    w.advance(1780);
    assert.equal(w.state().wait,1);
    w.advance(20);
    assert.equal(Object.keys(w.state().plays).length,1);
    w.command("behind");
    w.hit();
    assert.equal(w.actors.at(-1)["hattedguest:saw"],true);
    w.advance(48);
    assert.ok(!w.logs.includes("hattedguest:rage"));
    w.advance(2);
    assert.ok(w.logs.includes("hattedguest:rage"));
    w.hide(true);
    w.advance(160);
    assert.equal(w.actors.at(-1).isValid,false);
    w.players([w.player,{...w.player,id:"q"}]);
    w.advance(20);
    const age=w.state().age;
    w.players([w.player]);
    w.advance(60);
    assert.equal(w.state().age,age);
    w.command("regroup");
    w.advance(20);
    assert.equal(w.state().age,age+1);
});

test("entire finale survives reloads, stops the music, rewards only once",()=>{
    const w=worldFixture();
    w.advance(20);
    w.command("finale");
    w.hide(true);
    w.advance(720);
    assert.equal(w.state().round,1);
    w.load();
    w.hide(false);
    w.advance(240+780);
    assert.equal(w.state().round,2);
    assert.ok(w.sent.includes("stopsound @s hattedguest.crooked_waltz"));
    w.advance(240+240);
    assert.equal(w.state().finished,true);
    w.load();
    w.advance(3000);
    assert.deepEqual(w.items,["hattedguest:circus_programme","hattedguest:last_ticket"]);
    assert.equal(w.actors.length,3);
    w.command("reset");
    assert.equal(w.state().round,0);
    assert.equal(w.state().finished,false);
});

test("house visits, three knocks, wooden doors and opt-in glass break",()=>{
    for (const [event,sound] of [["door","knock"],["window","glass_scratch"],["stairs","ladder_steps"],
        ["ladder","ladder_steps"],["window_reach","close_exhale"],["door_entry","knock"],
        ["invitation","knock"],["footsteps","ladder_steps"]]) {
        const w=worldFixture(true);
        w.advance(20);
        w.command(event);
        w.advance(240);
        assert.ok(w.sounds.includes("hattedguest."+sound),event);
        if (event==="door_entry" || event==="door") assert.ok(w.landmarks[0].open);
        if (event==="invitation") assert.equal(w.sounds.length,3);
        assert.equal(w.landmarks[1].typeId,"minecraft:glass");
    }
    const w=worldFixture(true);
    w.advance(20);
    w.command("glass on");
    w.command("window_reach");
    w.advance(60);
    assert.equal(w.landmarks[1].typeId,"minecraft:air");
});
test("parcels, music, breathing, echo, curtain call and a failed trial",()=>{
    const w=worldFixture();
    w.advance(20);
    w.command("gift");
    assert.ok(w.items.includes("hattedguest:circus_gift"));
    for (const event of ["music","breathing","footstep_echo","curtain_call","hide_seek"]) {
        w.command(event);
        w.advance(360);
        assert.ok(w.state().plays[event]>0);
    }
    for (const id of ["crooked_waltz","breath","close_exhale","giggle","chase"]) {
        assert.ok(w.sounds.includes("hattedguest."+id),id);
    }
    assert.equal(w.state().round,0);
    w.command("stop");
    const t=w.state().age;
    w.advance(120);
    assert.equal(w.state().age,t);
    assert.equal(w.actors.at(-1).isValid,false);
});

test("programme shows all four pages and reveals the reader once",async()=>{
    const w=worldFixture();
    w.advance(20);
    for (let i=0;i<2;i++) {
        w.read();
        await new Promise(resolve=>setImmediate(resolve));
    }
    assert.deepEqual(w.pages.slice(0,4),[0,1,2,3].map(n=>"programme.hattedguest."+n+".title"));
    assert.equal(w.pages.length,8);
    assert.equal(w.sounds.filter(id=>id==="hattedguest.book_reveal").length,1);
});
test("parcel is locked during a visit and cannot be redeemed after a reset",()=>{
    const w=worldFixture();
    w.advance(20);
    w.command("gift");
    const gift=w.held();
    gift.setDynamicProperty("hattedguest:trick",0);
    w.unwrap();
    assert.equal(w.held(),gift);
    w.advance(100);
    w.unwrap();
    assert.ok(w.items.includes("minecraft:bread"));
    assert.equal(w.held(),undefined);
    w.command("gift");
    w.command("reset");
    w.unwrap();
    assert.ok(w.held());
});
