import test from "node:test";
import assert from "node:assert/strict";
import { registerKitPop } from "../kit_pop_bp/scripts/hunters.js";

function setup() {
    const hooks = {};
    registerKitPop({
        world: { afterEvents: { playerInteractWithBlock: { subscribe(fn) { hooks.interact = fn; } } } },
        system: {
            runInterval(fn, ticks) {
                assert.equal(ticks, 4);
                hooks.pulse = fn;
            },
            beforeEvents: { startup: { subscribe(fn) {
                fn({ itemComponentRegistry: { registerCustomComponent(id, component) {
                    assert.equal(id, "kitpop:throw");
                    hooks.throw = component.onUse;
                } } });
            } } },
        },
        EntityDamageCause: { entityAttack: "entityAttack" },
    });
    return hooks;
}

function stage(id = "overworld") {
    const center = { x: 1.5, y: 55.5, z: -2.5 };
    const box = {
        typeId: "minecraft:jukebox", location: { x: 1, y: 55, z: -3 },
        disc: "kitpop:encore", playing: true, loaded: true, reads: 0,
        center: () => center,
        getComponent(key) {
            assert.equal(key, "minecraft:record_player");
            if (this.typeId !== "minecraft:jukebox") return;
            return { isPlaying: () => this.playing, getRecord: () => this.disc && { typeId: this.disc } };
        },
        dimension: {
            id, mobs: [], particles: [],
            isChunkLoaded: () => box.loaded,
            getBlock(location) {
                assert.ok(box.loaded);
                assert.deepEqual(location, box.location);
                box.reads++;
                return box;
            },
            getEntities({ families, location, maxDistance }) {
                assert.deepEqual(location, center);
                assert.deepEqual(families, ["kitpop_demon"]);
                assert.equal(maxDistance, 12);
                return this.mobs.filter(m => m.distance <= maxDistance && families.includes(m.family));
            },
            spawnParticle(name, point) { this.particles.push(point); },
        },
    };
    return box;
}

function mob(distance, family = "kitpop_demon") {
    return { family, distance, isValid: true, getHeadLocation() { return this.distance; },
        kill() { this.isValid = false; return true; } };
}

test("Encore kills approaching demons only, once per jukebox, in its own dimension", () => {
    const { interact, pulse } = setup();
    const block = stage();
    const nether = stage("nether");
    const mobs = [mob(0), mob(12), mob(12.01), mob(1, "player"), mob(3, "monster")];
    block.dimension.mobs = mobs;
    nether.dimension.mobs = [mob(1)];
    interact({ block });
    interact({ block });
    pulse();
    assert.deepEqual(mobs.map(m => m.isValid), [false, false, true, true, true]);
    assert.equal(nether.dimension.mobs[0].isValid, true);
    assert.equal(block.reads, 1);
    interact({ block: nether });
    mobs[2].distance = 11;
    pulse();
    assert.deepEqual(block.dimension.particles, [0, 12, 11]);
    assert.equal(nether.dimension.mobs[0].isValid, false);
});

for (const [event, change] of Object.entries({
    ejection: { disc: undefined }, replacement: { disc: "minecraft:record_cat" },
    completion: { playing: false }, breakage: { typeId: "minecraft:air" }, unload: { loaded: false },
})) {
    test(`Encore stops on ${event} and forgets the position`, () => {
        const { interact, pulse } = setup();
        const block = stage();
        interact({ block });
        pulse();
        Object.assign(block, change);
        const target = mob(1);
        block.dimension.mobs.push(target);
        pulse();
        const reads = block.reads;
        pulse();
        assert.equal(block.reads, reads);
        assert.ok(target.isValid);
    });
}

test("Zoey's Throwing Knives hit the first visible monster and start cooldown even on misses", () => {
    const hooks = setup();
    let uses = 0;
    const damage = [];
    const hit = distance => ({ distance, entity: { applyDamage(n) { damage.push([distance,n]); } } });
    const itemStack = { getComponent: () => ({ startCooldown() { uses++; } }) };
    const source = {
        dimension: { spawnParticle() {} }, playSound() {},
        getHeadLocation: () => ({ x: 0, y: 1, z: 0 }), getViewDirection: () => ({ x: 1, y: 0, z: 0 }),
        getEntitiesFromViewDirection(query) {
            assert.deepEqual(query, { families: ["monster"], maxDistance: 18, ignoreBlockCollision: false });
            return uses === 1 ? [hit(15), hit(6)] : [];
        },
    };
    hooks.throw({ itemStack, source });
    hooks.throw({ itemStack, source });
    assert.deepEqual(damage, [[6, 7]]);
    assert.equal(uses, 2);
});
