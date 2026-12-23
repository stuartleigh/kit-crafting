import test from "node:test";
import assert from "node:assert/strict";
import { GRABANEETA, tickChains } from "../sea_horror_kids_bp/scripts/chains.js";

function ocean() {
    const mobs = [], players = [], links = [];
    const dimension = {
        id: "overworld",
        getEntities({ type }) {
            assert.equal(type, GRABANEETA);
            return mobs;
        },
        getBlockFromRay(from, ray, options) {
            assert.equal(options.includeLiquidBlocks, false);
            return this.wall;
        },
        spawnParticle(id, point) {
            assert.equal(id, "sea_horror_kids:red_link");
            links.push(point);
        },
    };
    const world = {
        getAllPlayers: () => players.filter(p => p.online),
        getDifficulty: () => world.difficulty ?? "Normal",
    };
    function actor(id, x) {
        return {
            id, dimension, location: { x, y: 40, z: 0 }, health: 20, isValid: true, isInWater: true,
            getComponent(key) {
                if (key === "minecraft:health") return { currentValue: this.health };
                if (key === "minecraft:riding") return this.riding;
            },
            clearVelocity() { this.velocity = { x: 0, y: 0, z: 0 }; },
        };
    }
    function monster(x = 0) {
        const mob = {
            ...actor("mob"+mobs.length, x),
            getDynamicProperty(key) { return this[key]; },
            setDynamicProperty(key, value) { this[key] = value; },
            getProperty() { return this.state; },
            setProperty(key, value) { this.state = value; },
            setRotation(rotation) { this.rotation = rotation; },
            applyImpulse(v) { this.velocity = v; },
        };
        mobs.push(mob);
        return mob;
    }
    function swimmer(x = 2) {
        const p = {
            ...actor("player"+players.length, x), online: true, mode: "Survival", moves: 0,
            getGameMode() { return this.mode; },
            tryTeleport(position, options) {
                assert.deepEqual(options, { checkForBlocks: true, keepVelocity: false });
                if (this.blocked) return false;
                this.moves++;
                this.location = { ...position };
                return true;
            },
            onScreenDisplay: { setActionBar(message) { p.message = message; } },
        };
        players.push(p);
        return p;
    }
    let clock = 0;
    function tick() {
        tickChains(world, ++clock);
        for (const m of mobs) {
            if (m.velocity) for (const axis of ["x", "y", "z"]) m.location[axis] += m.velocity[axis];
        }
    }
    return { world, dimension, mobs, links, monster, swimmer, tick };
}

test("Grabaneeta hunts unprovoked from 32 blocks in Survival and Adventure", () => {
    for (const difficulty of ["Easy", "Normal", "Hard"]) {
        for (const mode of ["Survival", "Adventure"]) {
            const a = ocean(), m = a.monster();
            a.world.difficulty = difficulty;
            const nearby = a.swimmer(-1);
            nearby.mode = "Creative";
            const target = a.swimmer(32);
            target.mode = mode;
            a.tick();
            assert.equal(m.state, "rush");
            assert.ok(m.velocity.x > 0);
            for (let i = 0; i < 60; i++) a.tick();
            assert.equal(m.state, "hold");
            assert.match(target.message, /Chained/);
            assert.equal(nearby.message, undefined);
        }
    }
});

test("Grabaneeta rushes in three dimensions and wraps the swimmer within melee reach", () => {
    const a = ocean(), m = a.monster(), p = a.swimmer(12);
    p.location.y += 6;
    p.location.z += 4;
    a.tick();
    assert.equal(m.state, "rush");
    assert.ok(m.velocity.y > 0 && m.velocity.z > 0);
    assert.ok(Math.hypot(...Object.values(m.velocity)) >= 0.5);
    for (let i = 0; i < 25; i++) a.tick();
    assert.equal(m.state, "hold");
    assert.ok(Math.hypot(...["x","y","z"].map(k => m.location[k]-p.location[k])) <= 2.1);
    assert.match(p.message, /Kill Grabaneeta Fabaneeta/);
    assert.ok(a.links.some(l => l.x > p.location.x) && a.links.some(l => l.x < p.location.x));
});

test("surfacing, struggling, a closer player and elapsed time cannot break a hold", () => {
    const a = ocean(), m = a.monster(), p = a.swimmer();
    a.tick();
    const origin = { ...p.location };
    p.isInWater = false;
    const friend = a.swimmer(1);
    for (let i = 0; i < 2400; i++) {
        p.location.y += 0.3;
        p.location.x -= 0.2;
        a.tick();
    }
    assert.deepEqual(p.location, origin);
    assert.equal(p.moves, 2400);
    assert.equal(friend.message, undefined);
    m.health = 0;
    p.location.y += 1;
    a.tick();
    assert.equal(p.location.y, origin.y+1);
    assert.equal(p.moves, 2400);
});

test("two captors cannot claim one swimmer, even when iteration order changes", () => {
    const a = ocean(), first = a.monster(), second = a.monster(), p = a.swimmer();
    a.tick();
    assert.equal(first.state, "hold");
    assert.equal(second.state, "idle");
    a.mobs.reverse();
    const friend = a.swimmer(-2);
    friend.mode = "Adventure";
    a.tick();
    assert.equal(second.state, "hold");
    first.isValid = false;
    p.location.z = friend.location.z = 1;
    a.tick();
    assert.equal(p.location.z, 1);
    assert.equal(friend.location.z, 0);
});

test("no grabs through walls, on land, in boats, beyond range or outside combat modes", () => {
    for (const change of [
        (a,m,p) => { p.mode = "Creative"; },
        (a,m,p) => { p.mode = "Spectator"; },
        (a,m,p) => { p.riding = {}; },
        (a,m,p) => { p.location.x = 33; },
        (a,m,p) => { p.isInWater = false; },
        (a,m) => { m.isInWater = false; },
        a => { a.dimension.wall = {}; },
        a => { a.world.difficulty = "Peaceful"; },
    ]) {
        const a = ocean(), m = a.monster(), p = a.swimmer();
        change(a,m,p);
        a.tick();
        assert.equal(m.state, "idle");
        assert.equal(a.links.length, 0);
    }
});

test("the hold survives reconnect and a blocked anchor but ends on player death", () => {
    const a = ocean(), m = a.monster(), p = a.swimmer();
    a.tick();
    p.online = false;
    const friend = a.swimmer(1);
    a.tick();
    assert.equal(friend.message, undefined);
    p.online = true;
    p.location.x = 2.2;
    p.blocked = true;
    a.tick();
    assert.equal(p.moves, 0);
    p.blocked = false;
    p.location.y++;
    a.tick();
    assert.deepEqual(p.location, { x: 2.2, y: 40, z: 0 });
    p.health = 0;
    a.tick();
    assert.ok(friend.message);
    p.health = 20;
    p.location.x = 40;
    a.tick();
    assert.equal(p.location.x, 40);
    assert.equal(m.state, "hold");
});
