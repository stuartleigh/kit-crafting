import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { startGulp } from "../poppy_playtime_kit_bp/scripts/gulp.js";

function attack() {
    const queued = [], clips = [], spits = [], effects = [];
    const entity = {
        isValid: true, dimension: { id: "overworld" },
        getComponent: name => name === "minecraft:health" ? { currentValue: 12 } : undefined,
    };
    const player = {
        ...entity, id: "player", typeId: "minecraft:player", location: { x: -2, y: 64, z: 0 },
        tryTeleport(position, options) {
            assert.equal(options.checkForBlocks, true);
            this.location = position;
            return true;
        },
        getEffect: () => undefined,
        addEffect: (...args) => effects.push(args),
        applyKnockback: (...args) => spits.push(args),
    };
    const cat = {
        ...entity, id: "cat", typeId: "poppy_playtime_kit:catnap_hallucination",
        location: { x: 0, y: 64, z: 0 }, getRotation: () => ({ x: 0, y: 90 }),
        playAnimation: name => clips.push(name),
    };
    const event = { damage: 6, hurtEntity: player, damageSource: { cause: "entityAttack", damagingEntity: cat } };
    const start = () => startGulp(event, fn => queued.push(fn));
    const tick = () => queued.shift()();
    return { player, cat, event, start, tick, queued, clips, spits, effects };
}

test("CatNap draws the player behind his jaw and spits once on the open-mouth keyframe", () => {
    const a = attack();
    a.start();
    a.start();
    const asset = new URL("../poppy_playtime_kit_rp/animations/catnap.animation.json", import.meta.url);
    assert.equal(a.clips.length, 1);
    const clip = JSON.parse(readFileSync(asset)).animations[a.clips[0]];
    for (let tick = 1; tick <= 15; tick++) a.tick();
    assert.deepEqual(a.effects, [["invisibility", 8, { showParticles: false }]]);
    assert.ok(a.player.location.x > -1.1);
    assert.equal(a.spits.length, 0);
    a.tick();
    assert.ok(clip.bones.jaw.scale[(16 / 20).toFixed(2)][0] > 2);
    assert.equal(a.spits.length, 1);
    assert.ok(a.spits[0][0].x < -1 && a.spits[0][1] > 0);
    assert.equal(a.queued.length, 0);
});

test("obstructions, removed attackers and dimension changes release the player", () => {
    for (const interrupt of [
        a => { a.player.tryTeleport = () => false; },
        a => { a.cat.isValid = false; },
        a => { a.player.dimension = { id: "nether" }; },
    ]) {
        const a = attack();
        a.start();
        a.tick();
        interrupt(a);
        a.tick();
        assert.equal(a.clips.length, 1);
        assert.equal(a.queued.length, 0);
        assert.equal(a.spits.length, 0);
    }
});

test("ordinary CatNap and indirect damage do not trigger a gulp", () => {
    const a = attack();
    a.event.damageSource.cause = "projectile";
    a.start();
    a.event.damageSource.cause = "entityAttack";
    a.cat.typeId = "poppy_playtime_kit:catnap";
    a.start();
    assert.equal(a.queued.length, 0);
    assert.equal(a.clips.length, 0);
});
