import test from "node:test";
import assert from "node:assert/strict";
import { createPounceTracker } from "../rainbow_friends_bp/scripts/orange.js";
import { createVentTracker } from "../rainbow_friends_bp/scripts/purple.js";
import { createGrabTracker } from "../rainbow_friends_bp/scripts/green.js";

function scene() {
    const tickGrabs = createGrabTracker(), tickPounces = createPounceTracker();
    const tickVents = createVentTracker();
    let nextId = 0;
    const mobs = [], players = [];
    const dimension = {
        id: "overworld",
        getEntities({ type }) {
            return mobs.filter(m => m.typeId === type);
        },
        getBlockFromRay(from, direction, options) {
            assert.equal(options.includePassableBlocks, false);
            return this.wall;
        },
    };
    const world = {
        getAllPlayers: () => players,
        getDifficulty: () => world.difficulty ?? "Normal",
    };
    function actor(x) {
        return {
            id: String(++nextId), dimension, location: { x, y: 60, z: 0 }, isValid: true,
            health: 20, stops: 0,
            getComponent(key) {
                if (key === "minecraft:health") return { currentValue: this.health };
                if (key === "minecraft:riding") return this.riding;
            },
            clearVelocity() { this.stops++; },
            tryTeleport(pos, options) {
                assert.deepEqual(options, { checkForBlocks: true, keepVelocity: false });
                if (this.blocked) return false;
                this.location = { ...pos };
                return true;
            },
        };
    }
    function green(x = 0) {
        const mob = {
            ...actor(x), typeId: "rainbow_friends:green", reach: 0,
            setRotation(r) { this.yaw = r.y; },
            getProperty() { return this.reach; },
            setProperty(key, n) {
                assert.equal(key, "rainbow_friends:reach");
                this.reach = n;
            },
        };
        mobs.push(mob);
        return mob;
    }
    function orange(x = 0) {
        const mob = {
            ...actor(x), typeId: "rainbow_friends:orange", isOnGround: true, impulses: [],
            setRotation(r) { this.yaw = r.y; },
            getProperty() { return this.pouncing; },
            setProperty(key, n) {
                assert.equal(key, "rainbow_friends:pouncing");
                this.pouncing = n;
            },
            applyImpulse(v) { this.impulses.push(v); },
        };
        mobs.push(mob);
        return mob;
    }
    function purple(x = 0) {
        const mob = {
            ...actor(x), typeId: "rainbow_friends:purple", isOnGround: true, grabbing: false,
            getRotation() { return { x: 0, y: 45 }; },
            getProperty(key) {
                assert.equal(key, "rainbow_friends:grabbing");
                return this.grabbing;
            },
            setProperty(key, angle) {
                assert.equal(key, "rainbow_friends:turn");
                this.turn = angle;
            },
            triggerEvent(name) {
                assert.ok(["rainbow_friends:emerge", "rainbow_friends:hide"].includes(name));
                this.grabbing = name === "rainbow_friends:emerge";
            },
        };
        mobs.push(mob);
        return mob;
    }
    function player(x, mode = "Survival") {
        const p = {
            ...actor(x), mode, hits: [], impulses: [],
            applyImpulse(v) { this.impulses.push(v); },
            getGameMode() { return this.mode; },
            applyDamage(amount, { cause, damagingEntity }) {
                this.hits.push([amount, cause, damagingEntity.id]);
            },
        };
        players.push(p);
        return p;
    }
    let now = 0;
    function advance(n) {
        for (let i = 0; i < n; i++) {
            tickGrabs(world, ++now, "entityAttack");
            tickVents(world, now, "entityAttack");
            if (now % 2 === 0) tickPounces(world, now, "entityAttack");
        }
    }
    return { world, dimension, green, orange, purple, player, advance };
}

test("Green wanders blind until contact and can grab from behind", () => {
    const s = scene(), m = s.green(), p = s.player(2.01, "Adventure");
    s.player(0.5, "Creative");
    s.player(0.5, "Spectator");
    s.advance(60);
    assert.equal(m.yaw, undefined);
    assert.equal(m.stops, 0);
    p.location = { x: 0, y: 60, z: -2 };
    s.dimension.wall = true;
    s.advance(6);
    assert.equal(m.reach, 0);
    s.dimension.wall = false;
    s.advance(3);
    assert.equal(m.reach, 2);
    assert.equal(Math.abs(m.yaw), 180);
});

test("one Green holds the closest player, squeezes once and releases after 25 ticks", () => {
    const s = scene(), m = s.green(), far = s.player(2), p = s.player(1);
    s.advance(3);
    assert.equal(m.reach, 1);
    p.location = { ...p.location, x: 1.25 };
    s.advance(13);
    assert.equal(p.location.x, 1);
    assert.deepEqual(p.hits, []);
    s.advance(1);
    assert.deepEqual(p.hits, [[6, "entityAttack", m.id]]);
    s.advance(11);
    assert.equal(m.reach, 0);
    assert.equal(far.stops, 0);
    s.advance(59);
    assert.equal(m.reach, 0);
    assert.equal(p.hits.length, 1);
    s.advance(3);
    assert.equal(m.reach, 1);
});

test("two Greens cannot double-grab or immediately recapture a released player", () => {
    const s = scene(), a = s.green(), b = s.green(), p = s.player(-1);
    s.advance(17);
    assert.equal(a.reach, 1);
    assert.equal(b.reach, 0);
    a.health = 0;
    const stops = p.stops;
    s.advance(60);
    assert.equal(p.stops, stops);
    assert.equal(p.hits.length, 1);
});

test("death, walls, mode changes, teleporting away and unsafe anchors break the grip", () => {
    for (const release of [
        (s, m) => { m.health = 0; },
        s => { s.dimension.wall = true; },
        s => { s.world.difficulty = "Peaceful"; },
        (s, m, p) => { p.mode = "Creative"; },
        (s, m, p) => { p.location = { ...p.location, x: 20 }; },
        (s, m, p) => { p.blocked = true; p.location = { ...p.location, x: 1.3 }; },
    ]) {
        const s = scene(), m = s.green(), p = s.player(1);
        s.advance(4);
        assert.equal(p.stops, 1);
        release(s, m, p);
        const pos = p.location;
        s.advance(30);
        assert.equal(p.stops, 1);
        assert.deepEqual(p.location, pos);
        assert.deepEqual(p.hits, []);
    }
});

test("Peaceful clears a stale saved grab pose and prevents new grabs", () => {
    const s = scene(), m = s.green(), p = s.player(1);
    m.reach = 1.5;
    s.world.difficulty = "Peaceful";
    s.advance(30);
    assert.equal(m.reach, 0);
    assert.equal(p.stops, 0);
});

test("Orange stays calm outside four blocks, then pounces and bites once for five hearts", () => {
    const s = scene(), m = s.orange(), p = s.player(4.01, "Adventure");
    s.player(1, "Creative");
    s.player(1, "Spectator");
    s.advance(60);
    assert.equal(m.yaw, undefined);
    assert.equal(m.stops, 0);
    p.location.x = 4;
    s.advance(2);
    assert.equal(m.pouncing, true);
    assert.equal(m.yaw, -90);
    s.advance(4);
    assert.equal(m.impulses.length, 0);
    s.advance(2);
    assert.equal(m.impulses.length, 1);
    assert.ok(m.impulses[0].x > 0 && m.impulses[0].y > 0);
    // Simulate a landing just short of the target, inside the snout's reach.
    m.location.x = 2.8;
    s.advance(6);
    assert.deepEqual(p.hits, []);
    s.advance(2);
    assert.deepEqual(p.hits, [[10, "entityAttack", m.id]]);
    s.advance(6);
    assert.equal(m.pouncing, false);
    s.advance(38);
    assert.equal(m.pouncing, false);
    assert.equal(p.hits.length, 1);
    s.advance(2);
    assert.equal(m.pouncing, true);
});

test("Orange misses when a player dodges, leaves range or takes cover", () => {
    for (const dodge of [
        (s, p) => { p.location.z = 1.1; },
        (s, p) => { p.location.x = 4; },
        (s, p) => { p.location.x = -1; },
        s => { s.dimension.wall = true; },
        (s, p) => { p.mode = "Creative"; },
        s => { s.world.difficulty = "Peaceful"; },
    ]) {
        const s = scene(), m = s.orange(), p = s.player(1.5);
        s.advance(8);
        assert.equal(m.impulses.length, 1);
        dodge(s, p);
        const other = s.player(1);
        s.advance(20);
        assert.equal(m.yaw, -90);
        assert.equal(m.impulses.length, 1);
        assert.deepEqual(p.hits, []);
        assert.deepEqual(other.hits, []);
    }
});

test("Orange waits for an unobstructed target on non-Peaceful difficulty and jumps from land", () => {
    const s = scene(), m = s.orange(), p = s.player(-2);
    s.world.difficulty = "Peaceful";
    s.advance(30);
    s.world.difficulty = "Easy";
    m.isInWater = true;
    s.advance(30);
    m.isInWater = false;
    m.isOnGround = false;
    s.advance(30);
    m.isOnGround = true;
    s.dimension.wall = true;
    s.advance(30);
    assert.equal(m.yaw, undefined);
    s.dimension.wall = false;
    s.advance(2);
    assert.equal(m.pouncing, true);
    p.location.x = -5;
    s.advance(30);
    assert.equal(m.pouncing, false);
    assert.equal(m.impulses.length, 0);
    assert.deepEqual(p.hits, []);
});

test("Purple waits in the vent, reaches towards one player and withdraws after a single grab", () => {
    const s = scene(), m = s.purple(), p = s.player(2.26, "Adventure");
    s.player(0.8, "Creative");
    s.player(1, "Spectator");
    s.advance(20);
    assert.equal(m.grabbing, false);
    p.location.x = 2.25;
    s.advance(4);
    assert.equal(m.grabbing, true);
    assert.equal(m.turn, -135);
    const other = s.player(-1);
    s.advance(10);
    assert.deepEqual(p.hits, []);
    s.advance(1);
    assert.deepEqual(p.hits, [[10, "entityAttack", m.id]]);
    assert.equal(p.impulses.length, 1);
    assert.ok(p.impulses[0].x < 0);
    assert.deepEqual(other.hits, []);
    s.advance(21);
    assert.equal(m.grabbing, false);
    s.advance(59);
    assert.equal(m.grabbing, false);
    assert.equal(p.hits.length, 1);
    s.advance(1);
    assert.equal(m.grabbing, true);
    assert.equal(m.turn, 45);
});

test("Purple cannot grab through blocks or follow a player who dodged the hands", () => {
    for (const escape of [
        (s, p) => { p.location.x = 2.4; },
        (s, p) => { p.location.z = 1; },
        s => { s.dimension.wall = true; },
        s => { s.world.difficulty = "Peaceful"; },
        (s, p) => { p.mode = "Creative"; },
        (s, p) => { p.health = 0; },
        (s, p, m) => { m.health = 0; },
    ]) {
        const s = scene(), m = s.purple(), p = s.player(1.8);
        s.dimension.wall = true;
        s.advance(20);
        assert.equal(m.grabbing, false);
        s.dimension.wall = false;
        s.advance(4);
        assert.equal(m.grabbing, true);
        escape(s, p, m);
        const other = s.player(1.8);
        s.advance(40);
        assert.deepEqual(p.hits, []);
        assert.deepEqual(p.impulses, []);
        assert.deepEqual(other.hits, []);
    }
});

test("Purple returns to his vent after reloading in Peaceful", () => {
    const s = scene(), m = s.purple(), p = s.player(1);
    s.world.difficulty = "Peaceful";
    m.grabbing = true;
    s.advance(40);
    assert.equal(m.grabbing, false);
    assert.deepEqual(p.hits, []);
});
