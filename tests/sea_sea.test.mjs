import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { registerSeaSea } from "../sea_sea_bp/scripts/game.js";
import { read, gun, helmet, stages, damage } from "../sea_sea_bp/scripts/campaign.js";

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
        getBlock() { return { typeId: "minecraft:water", isLiquid: this.open }; },
        getBlockFromRay: () => undefined,
        spawnParticle: (id, point) => particles.push({ id, point }),
        getEntities: () => [...mobs.values()],
        spawnEntity(typeId, location) {
            const props = json("bp/entities/" + typeId.split(":")[1] + ".json")["minecraft:entity"].components;
            const health = { currentValue: props["minecraft:health"].value, effectiveMax: props["minecraft:health"].max };
            const mob = {
                id: "boss" + serial++, typeId, location, dimension, isValid: true,
                hasComponent: key => key === "minecraft:health",
                getComponent: () => health,
                tryTeleport(point) { this.location = point; return true; },
                remove() { mobs.delete(this.id); this.isValid = false; },
                applyDamage(amount, damageSource) {
                    health.currentValue -= amount;
                    if (health.currentValue > 0) return;
                    onDeath({ deadEntity: mob, damageSource });
                    this.remove();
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
    registerSeaSea({ system, world, ItemStack, EquipmentSlot: { Head: "head", Mainhand: "hand" }, EntityDamageCause: { entityAttack: "attack" } });
    function join(head) {
        const inventory = [], props = new Map(), titles = [], effects = [];
        const gear = {
            getEquipment: key => key === "head" ? head : inventory[0],
            setEquipment: (_, stack) => { head = stack; return true; },
        };
        const container = { size: 36, getItem: i => inventory[i], setItem: (i,item) => inventory[i] = item,
            addItem(item) { inventory.push(item); } };
        const p = {
            typeId: "minecraft:player", location: { x:0, y:50, z:0 }, dimension, isInWater: true, isValid: true,
            selectedSlotIndex: 0, inventory, gear, titles, effects, hits: [], taken: [], impulses: [],
            getDynamicProperty: id => props.get(id), setDynamicProperty: (id,value) => props.set(id,value),
            getComponent: key => ({ "minecraft:inventory": { container }, "minecraft:equippable": gear, "minecraft:health": { currentValue: 20 } })[key],
            onScreenDisplay: { setTitle: name => titles.push(name), setActionBar: () => {} },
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
    p.isInWater = false;
    for(let i=0;i<5;i++) p.kill();
    tick();
    assert.equal(mobs.size, 0);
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
