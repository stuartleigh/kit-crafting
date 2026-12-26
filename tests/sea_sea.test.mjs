import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { registerSeaSea } from "../sea_sea_bp/scripts/game.js";
import { read, save, gun, helmet, stages, damage } from "../sea_sea_bp/scripts/campaign.js";

const json = path => JSON.parse(readFileSync(new URL("../sea_sea_" + path, import.meta.url)));
class ItemStack {
    constructor(typeId) { this.typeId = typeId; }
    setLore(lines) { this.lore = lines; }
    getComponent() { return { startCooldown: () => this.fired = true }; }
}

function game() {
    const callbacks = [], players = [], mobs = new Map(), particles = [];
    let onSpawn, onDeath, fire, serial = 0;
    const dimension = {
        id: "overworld", open: true,
        getBlock(point) {
            if (point.y >= 70) return { typeId: "minecraft:air", isAir: true };
            return this.open ? { typeId: "minecraft:water", isLiquid: true } : { typeId: "minecraft:stone" };
        },
        getBlockFromRay: () => undefined,
        spawnParticle: (id, point) => particles.push({ id, point }),
        getEntities: ({ families }) => [...mobs.values()].filter(m => families.includes(m.family)),
        spawnEntity(typeId, location) {
            const props = json("bp/entities/" + typeId.split(":")[1] + ".json")["minecraft:entity"].components;
            const health = { currentValue: props["minecraft:health"].value, effectiveMax: props["minecraft:health"].max };
            const mob = {
                id: "mob" + serial++, typeId, location, dimension, isValid: true,
                family: props["minecraft:type_family"].family[0],
                tags: new Set(),
                addTag(tag) { this.tags.add(tag); },
                hasTag(tag) { return this.tags.has(tag); },
                hasComponent: key => key === "minecraft:health",
                getComponent: () => health,
                tryTeleport(point) { this.location = point; return true; },
                remove() { mobs.delete(this.id); this.isValid = false; },
                applyDamage(amount, damageSource) {
                    health.currentValue -= amount;
                    if (health.currentValue > 0) return;
                    onDeath({ deadEntity: mob, damageSource });
                    this.remove();
                    if (!props["minecraft:loot"]) return;
                    const loot = json("bp/" + props["minecraft:loot"].table);
                    this.drop = new ItemStack(loot.pools[0].entries[0].name);
                },
            };
            mobs.set(mob.id, mob);
            return mob;
        },
    };
    const system = {
        currentTick: 0,
        beforeEvents: { startup: { subscribe: fn => fn({ itemComponentRegistry: {
            registerCustomComponent(id, spec) { assert.equal(id, "seasea:shoot"); fire = spec.onUse; },
        } }) } },
        runInterval: (fn, interval) => callbacks.push({ fn, interval }),
    };
    const world = {
        getAllPlayers: () => players,
        getAbsoluteTime: () => system.currentTick,
        getEntity: id => mobs.get(id),
        getDimension: id => id === "overworld" ? dimension : { getEntities: () => [] },
        afterEvents: {
            playerSpawn: { subscribe: fn => onSpawn = fn },
            entityDie: { subscribe: fn => onDeath = fn },
        },
    };
    registerSeaSea({ system, world, ItemStack, GameMode: { Spectator: "Spectator" }, EquipmentSlot: { Head: "head", Mainhand: "hand" }, EntityDamageCause: { entityAttack: "attack", magic: "magic" } });
    function join(head) {
        const inventory = [], props = new Map(), titles = [], effects = [];
        const gear = {
            getEquipment: key => key === "head" ? head : inventory[0],
            setEquipment: (_, stack) => { head = stack; return true; },
        };
        const container = { size: 36, getItem: i => inventory[i], setItem: (i,item) => inventory[i] = item,
            addItem(item) { inventory.push(item); } };
        const p = {
            id: "p" + players.length, getGameMode: () => "Survival", typeId: "minecraft:player", location: { x:0, y:50, z:0 }, dimension, isInWater: true, isValid: true,
            selectedSlotIndex: 0, inventory, gear, titles, effects, bars: [], hits: [], taken: [], impulses: [],
            getDynamicProperty: id => props.get(id), setDynamicProperty: (id,value) => props.set(id,value),
            getComponent: key => ({ "minecraft:inventory": { container }, "minecraft:equippable": gear, "minecraft:health": { currentValue: 20 } })[key],
            onScreenDisplay: { setTitle: name => titles.push(name), setActionBar: text => p.bars.push(text) },
            sendMessage() {}, playSound() {}, addEffect: name => effects.push(name),
            getHeadLocation: () => ({ ...p.location, y: p.location.y + 1.6 }),
            getViewDirection: () => ({ x:1, y:0, z:0 }),
            getBlockFromViewDirection: () => p.block, getEntitiesFromViewDirection: () => p.hits,
            applyDamage: n => p.taken.push(n), applyImpulse: v => p.impulses.push(v),
            shoot() { fire({ source: p, itemStack: inventory[0] }); },
            kill(typeId="minecraft:cod", killer=p) { onDeath({ deadEntity: { typeId }, damageSource: { damagingEntity: killer } }); },
            respawn() { onSpawn({ player:p }); },
        };
        players.push(p);
        p.respawn();
        return p;
    }
    function tick(n=20) {
        for (let i=0; i<n; i++) {
            system.currentTick++;
            for (const { fn, interval } of callbacks) if (system.currentTick % interval === 0) fn();
        }
    }
    return { join, tick, mobs, players, dimension, particles };
}

test("Sea Sea gives a persistent kit, respects existing armor and only renews air when worn", () => {
    const { join, tick } = game();
    const p = join(), q = join(new ItemStack("minecraft:iron_helmet"));
    p.respawn();
    assert.equal(p.gear.getEquipment("head").typeId, helmet);
    assert.equal(p.gear.getEquipment("head").keepOnDeath, true);
    assert.equal(p.inventory.length, 1);
    assert.equal(p.inventory[0].typeId, gun);
    assert.equal(p.inventory[0].keepOnDeath, true);
    assert.equal(q.gear.getEquipment("head").typeId, "minecraft:iron_helmet");
    assert.equal(q.inventory[1].typeId, helmet);
    tick();
    assert.deepEqual(p.effects, ["water_breathing"]);
    assert.deepEqual(q.effects, []);
    p.gear.setEquipment("head", undefined);
    tick();
    assert.equal(p.effects.length, 1);
});

test("Sea Sea plays through all five real loot tables, attack patterns, upgrades and the final win", () => {
    const { join, tick, mobs, particles } = game();
    const p = join(), friend = join();
    friend.location.y = 75;
    friend.isInWater = false;
    for (const [i,stage] of stages.entries()) {
        const before = p.taken.length;
        for (let k=0; k<stage.goal-1; k++) p.kill(["minecraft:salmon","minecraft:tropicalfish","minecraft:pufferfish"][k%3]);
        tick();
        assert.equal(mobs.size, 0);
        p.kill();
        tick();
        const boss = mobs.get(read(p).boss);
        assert.equal(boss.typeId, "seasea:"+stage.id);
        p.kill();
        tick(78);
        assert.equal(mobs.size, 1);
        assert.equal(read(p).kills, stage.goal);
        assert.equal(p.taken.at(-1), [3,4,4,5,6][i]);
        assert.equal(p.taken.length, before+1);
        p.hits = [{ entity:boss, distance:4 }];
        const hp = boss.getComponent().currentValue;
        p.shoot();
        assert.equal(boss.getComponent().currentValue, hp-damage[i]);
        assert.ok(p.inventory[0].fired);
        assert.ok(particles.some(fx => fx.id === "seasea:bubble"));
        while (boss.isValid) { tick(10); p.shoot(); }
        assert.equal(read(p).stage, i+1);
        assert.equal(read(p).tier, i);
        assert.equal(read(p).kills, 0);
        assert.equal(boss.drop.typeId, "seasea:"+stage.id+"_core");
        p.inventory.push(boss.drop);
        tick();
        assert.equal(read(p).tier, i+1);
        assert.equal(p.inventory.filter(Boolean).length, 1);
        assert.ok(p.inventory[0].lore[0].includes(damage[i+1]+" damage"));
        assert.equal(read(friend).stage, 0);
        assert.ok(damage[i+1] > damage[i]);
    }
    assert.match(p.titles.at(-1), /Sea Sea complete/);
    for (let i=0;i<30;i++) p.kill();
    tick(100);
    assert.equal(mobs.size, 0);
    assert.equal(read(p).kills, 0);
});

test("Sea Sea defers spawning, retries abandoned fights and tracks each diver independently", () => {
    const { join, tick, mobs, dimension } = game();
    const p = join(), q = join();
    p.kill("minecraft:squid");
    p.kill("minecraft:cod", { typeId:"minecraft:drowned" });
    assert.equal(read(p).kills, 0);
    q.location.y = 75;
    q.isInWater = false;
    p.location.y = 75;
    p.isInWater = false;
    for(let i=0;i<5;i++) p.kill();
    tick();
    assert.equal(mobs.size, 0);
    p.location.y = 50;
    p.isInWater = true;
    dimension.open = false;
    tick();
    assert.equal(mobs.size, 0);
    dimension.open = true;
    tick();
    const first = read(p).boss;
    p.location.x = 100;
    tick();
    assert.ok(!mobs.has(first));
    assert.equal(mobs.size, 1);
    assert.equal(read(p).kills, 5);
    q.location.y = 50;
    q.isInWater = true;
    for(let i=0;i<5;i++) q.kill();
    tick();
    assert.equal(mobs.size, 2);
    mobs.get(read(p).boss).applyDamage(1000,{ damagingEntity:q });
    assert.equal(read(p).stage, 1);
    assert.equal(read(q).stage, 0);
    p.isSneaking = true;
    p.shoot();
    assert.equal(read(p).tier, 0);
    tick(600);
    p.shoot();
    assert.equal(read(p).tier, 1);
    p.inventory.length=0;
    p.respawn();
    assert.match(p.inventory[0].nameTag,/Mk 2/);
});

test("Sea Sea shots stop at walls, skip players and attribute the nearest fish to the diver", () => {
    const { join, particles } = game();
    const p = join(), q = join();
    const fish = { typeId:"minecraft:cod", hasComponent:()=>true, applyDamage(n,source) {
        assert.equal(n,4);
        p.kill(this.typeId,source.damagingEntity);
    } };
    p.hits=[{ entity:q, distance:1 },{ entity:{ ...fish,applyDamage:assert.fail },distance:8 },{ entity:fish,distance:5 }];
    p.block = { block:{ location:{x:3,y:51,z:0} }, faceLocation:{x:0,y:0.6,z:0} };
    p.shoot();
    assert.equal(read(p).kills,0);
    assert.ok(particles.every(fx=>fx.point.x<=3));
    p.block=undefined;
    p.shoot();
    assert.equal(read(p).kills,1);
    assert.equal(q.taken.length,0);
});

test("Sea Sea requires a clear arena and lets divers dodge the telegraphed chain", () => {
    const { join, tick, mobs, dimension, particles } = game();
    const p = join();
    dimension.getBlockFromRay = () => ({});
    for (let i = 0; i < 5; i++) p.kill();
    tick();
    assert.equal(mobs.size, 0);
    dimension.getBlockFromRay = () => undefined;
    tick(68);
    assert.equal(mobs.size, 1);
    assert.ok(particles.some(fx => fx.id === "seasea:chain"));
    p.location.z += 3;
    tick(28);
    assert.deepEqual(p.taken, []);
    assert.deepEqual(p.impulses, []);
});

test("all five original schools arrive in order and vanquishing each species advances the diver", () => {
    const pools = [
        ["puffer","jelly","snapper"], ["eel","crab","angler"], ["jelly","crab","eel","snapper"],
        ["angler","snapper","puffer","crab","eel"], ["snapper","eel","crab","angler","puffer"],
    ];
    for (const [stage, pool] of pools.entries()) {
        const { join, tick, mobs } = game();
        const p = join();
        save(p, { stage, tier:stage, kills:0 });
        tick(60);
        for (const [i, kind] of pool.entries()) {
            assert.equal(mobs.size, 1);
            const mob = [...mobs.values()][0];
            assert.equal(mob.typeId,"seasea:"+kind);
            p.hits = [{ entity:mob, distance:9 }];
            p.shoot();
            if (stage < 2 && ["puffer","crab","angler"].includes(kind)) assert.equal(mob.isValid, true);
            if (mob.isValid) p.shoot();
            assert.equal(mob.isValid, false);
            assert.equal(read(p).kills, i+1);
            tick([80,80,60,60,40][stage]);
        }
    }
});

test("schools stop on land, clear on boss entry, and cannot count collisions as kills", () => {
    const { join, tick, mobs, dimension } = game();
    const p = join();
    p.location.y = 75;
    p.isInWater = false;
    tick(80);
    assert.equal(mobs.size,0);
    p.location.y = 50;
    p.isInWater = true;
    dimension.open = false;
    tick(80);
    assert.equal(mobs.size,0);
    dimension.open = true;
    tick();
    const first = [...mobs.values()][0];
    first.location = { ...p.location };
    tick(2);
    assert.deepEqual(p.taken,[2]);
    assert.equal(read(p).kills,0);
    tick(78);
    assert.equal(mobs.size,1);
    for (let i=0;i<5;i++) p.kill();
    tick(20);
    assert.deepEqual([...mobs.values()].map(m => m.typeId),["seasea:grabalita"]);
    tick(120);
    assert.equal(mobs.size,1);
});

test("anglers fire one traveling pearl that can hit, be shot down, or be blocked by cover", () => {
    for (const choice of ["hit","shoot","cover"]) {
        const { join, tick, dimension, particles } = game();
        const p = join();
        const angler = dimension.spawnEntity("seasea:angler",{x:10,y:50,z:0});
        tick(64);
        assert.ok(particles.some(fx => fx.id === "seasea:pearl"));
        assert.equal(p.taken.length,0);
        tick(6);
        if (choice === "shoot") {
            p.hits = [{entity:angler, distance:7}];
            const last = particles.at(-1).point;
            const dy = last.y-p.getHeadLocation().y;
            p.getViewDirection = () => ({x:last.x/Math.hypot(last.x,dy),y:dy/Math.hypot(last.x,dy),z:0});
            p.shoot();
            assert.equal(angler.getComponent().currentValue,12);
            assert.equal(particles.at(-1).id,"seasea:bubble");
        }
        if (choice === "cover") dimension.getBlockFromRay = () => ({});
        tick(42);
        assert.deepEqual(p.taken,choice==="hit"?[3]:[]);
    }
});

test("wounded crabs accelerate and a snapper cannot turn halfway through a charge", () => {
    const { join, tick, dimension } = game();
    const player = join();
    const crab = dimension.spawnEntity("seasea:crab",{x:9,y:50,z:0});
    const snapper = dimension.spawnEntity("seasea:snapper",{x:4,y:50,z:0});
    tick(20);
    const speed = 9-crab.location.x;
    const x = crab.location.x;
    crab.applyDamage(4,{});
    tick(2);
    assert.ok(x-crab.location.x > speed*1.4);
    player.location.z = 2;
    tick(4);
    assert.equal(snapper.location.z,0);
});

test("victory stops waves but a Creative egg can still start a practice fight", () => {
    const { join, tick, dimension, mobs } = game();
    const player = join();
    save(player, { stage:5, kills:0, tier:5 });
    tick(200);
    assert.equal(mobs.size,0);
    const eel = dimension.spawnEntity("seasea:eel",{x:7,y:50,z:0});
    tick(40);
    assert.ok(eel.location.x < 5);
    player.hits = [{ entity:eel, distance:4 }];
    player.shoot();
    assert.equal(mobs.size,0);
    assert.equal(read(player).stage,5);
    assert.equal(read(player).kills,0);
});

const reef = { typeId:"minecraft:brain_coral_block" };
const fan = { typeId:"minecraft:brain_coral_fan", isWaterlogged:true };
const air = { typeId:"minecraft:air", isAir:true };
const waterBlock = { typeId:"minecraft:water", isLiquid:true };

test("a diver surrounded by coral fans gets a wave and a boss in the same shallow reef", () => {
    const { join, tick, dimension, mobs } = game();
    const player = join();
    player.isInWater = false; // The player's head is inside waterlogged vegetation.
    dimension.getBlock = ({ x,y,z }) => {
        if (Math.max(Math.abs(x), Math.abs(z)) > 4 || y < 50) return reef;
        if (y >= 52) return air;
        return y >= 51 ? fan : { typeId:"minecraft:seagrass" };
    };
    dimension.getBlockFromRay = () => ({ block:fan });
    tick(60);
    const puffer = [...mobs.values()][0];
    assert.equal(puffer.typeId, "seasea:puffer");
    assert.ok(Math.hypot(puffer.location.x, puffer.location.z) < 6);
    for (let i=0; i<5; i++) player.kill();
    tick(20);
    assert.equal(mobs.size, 1);
    const boss = mobs.get(read(player).boss);
    assert.equal(boss.typeId, "seasea:grabalita");
    assert.equal(boss.location.y, 50);
});

test("waves work in rivers, bubble columns, kelp, sea grass, waterlogged coral and shallow pools", () => {
    for (const block of [waterBlock, {typeId:"minecraft:flowing_water"}, {typeId:"minecraft:bubble_column"},
        {typeId:"minecraft:kelp"}, {typeId:"minecraft:seagrass"}, fan,
        {typeId:"minecraft:fire_coral_wall_fan",isWaterlogged:true},
        {typeId:"minecraft:sea_pickle",isWaterlogged:true}]) {
        const { join, tick, dimension, mobs } = game();
        join();
        dimension.getBlock = p => p.y < 50 ? reef : p.y >= 51 ? air : block;
        tick(60);
        assert.equal(mobs.size,1,block.typeId);
        assert.equal(Math.floor([...mobs.values()][0].location.y),50);
    }
});

test("blocked waves try smaller species and all stages can spawn under a low cave roof", () => {
    for (let stage=0;stage<stages.length;stage++) {
        const { join, tick, dimension, mobs } = game();
        const p=join();
        save(p, {stage,tier:stage,kills:0});
        dimension.getBlock = ({y}) => y >= 50 && y < 51 ? waterBlock : reef;
        for (let tries=0; tries<6 && !mobs.size; tries++) tick();
        assert.equal(mobs.size,1);
        const mob = [...mobs.values()][0];
        assert.ok(["seasea:crab","seasea:eel","seasea:snapper"].includes(mob.typeId));
        assert.ok(stages[stage].pool.includes(mob.typeId.slice(7)));
    }
});

test("boss goals survive blocked water and retry near the player in every stage", () => {
    for (const [stage, spec] of stages.entries()) {
        const { join, tick, dimension, mobs } = game();
        const p=join();
        save(p, {stage,tier:stage,kills:spec.goal});
        dimension.getBlock = ({y}) => y >= 50 && y < 52 ? waterBlock : reef;
        tick();
        assert.equal(mobs.size,0);
        assert.match(p.bars.at(-1), /more room/);
        assert.equal(read(p).kills,spec.goal);
        dimension.getBlock = ({y}) => y >= 50 && y < 53 ? waterBlock : reef;
        tick();
        assert.equal(mobs.size,1);
        assert.equal(mobs.get(read(p).boss).typeId,"seasea:"+spec.id);
    }
});

test("solid or dry reef decorations, slabs, lava and unloaded blocks are never spawn sites", () => {
    for (const block of [reef, air, {...fan,isWaterlogged:false}, {typeId:"minecraft:stone_slab",isWaterlogged:true},
        {typeId:"minecraft:lava",isLiquid:true}, undefined]) {
        const { join, tick, dimension, mobs } = game();
        const p=join();
        dimension.getBlock = () => block;
        tick(60);
        assert.equal(mobs.size,0);
        assert.match(p.bars.at(-1), /No room/);
        dimension.getBlock = () => { throw new Error("chunk unloaded"); };
        tick();
        assert.equal(mobs.size,0);
    }
});

test("a fan does not mask a solid wall and a missing ray does not stop later retries", () => {
    const {join,tick,dimension,mobs} = game();
    const p = join();
    dimension.getBlock = point => Math.hypot(point.x,point.z) < 1 ? fan :
        Math.hypot(point.x,point.z) < 2 ? reef : waterBlock;
    dimension.getBlockFromRay = () => ({block:fan});
    tick(60);
    assert.equal(mobs.size,0);
    assert.match(p.bars.at(-1),/No room/);
    let rays = 0;
    dimension.getBlockFromRay = () => {
        if (!rays++) throw new Error("chunk unloaded");
    };
    dimension.getBlock = () => waterBlock;
    tick(20);
    assert.equal(mobs.size,1);
    assert.ok(rays > 1);
});
