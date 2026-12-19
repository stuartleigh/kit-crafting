import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import {
    AUTOMATIC_FAMILY, LAST_WAVE_DAY, LIGHT_SAVER, SPAWNING, runMiddaySpawning,
} from "../horror_kids_bp/scripts/spawning.js";

function random(seed = 42) {
    return () => {
        seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
        return seed / 2 ** 32;
    };
}

function fixture() {
    const properties = new Map();
    const mobs = [];
    const dimension = {
        id: "minecraft:overworld",
        getBlock: () => ({isAir: true}),
        getEntities: ({type, families}) => mobs.filter(m =>
            !m.removed && m.typeId === type && families.every(f => m.families.includes(f))),
        spawnEntity(typeId, location) {
            const mob = {
                typeId, location, families: [], events: [], removed: false,
                triggerEvent(event) {
                    this.events.push(event);
                    if (event === "horror_kids:automatic_spawn") this.families.push(AUTOMATIC_FAMILY);
                },
                remove() { this.removed = true; },
            };
            mobs.push(mob);
            return mob;
        },
    };
    const player = (id, x = 0, mode = "Survival", y = 64) => ({
        id, location: {x, y, z: 0}, dimension,
        getGameMode: () => mode,
        getComponent: () => ({currentValue: 20}),
    });
    const world = {
        day: 0, time: 6000, difficulty: "Normal", players: [player("one")],
        gameRules: {doMobSpawning: true},
        getDay() { return this.day; },
        getTimeOfDay() { return this.time; },
        getDifficulty() { return this.difficulty; },
        getAllPlayers() { return this.players; },
        getDimension: () => dimension,
        getDynamicProperty: key => properties.get(key),
        setDynamicProperty: (key, value) => properties.set(key, value),
    };
    return {world, mobs, player, dimension, properties};
}

test("midday waves have 8–12 initialized mobs placed 12–24 blocks horizontally from players", () => {
    const sizes = new Set();
    for (let seed = 1; seed <= 500; seed++) {
        const {world, mobs} = fixture();
        const count = runMiddaySpawning(world, random(seed * 104729));
        assert.ok(count >= 8 && count <= 12);
        sizes.add(count);
        for (const mob of mobs) {
            assert.equal(mob.typeId, LIGHT_SAVER);
            assert.deepEqual(mob.events, ["horror_kids:automatic_spawn"]);
            const {x, y, z} = mob.location;
            assert.ok(Math.hypot(x, z) >= 12 && Math.hypot(x, z) <= 24);
            assert.ok(y >= 65 && y <= 67);
        }
    }
    assert.deepEqual([...sizes].sort((a, b) => a - b), [8, 9, 10, 11, 12]);
});

test("no waves outside the noon window; check also works just after the exact noon tick", () => {
    for (const time of [0, 5999, 6200, 12000, 23999]) {
        const {world} = fixture();
        world.time = time;
        assert.equal(runMiddaySpawning(world), 0);
        assert.equal(world.getDynamicProperty(LAST_WAVE_DAY), undefined);
    }
    const {world} = fixture();
    world.time = 6019;
    assert.ok(runMiddaySpawning(world, random()) >= 8);
});

test("one wave per day survives reload, frozen noon and backwards time changes", () => {
    const {world, properties} = fixture();
    world.day = 5;
    assert.ok(runMiddaySpawning(world, random()) >= 8);
    assert.equal(properties.get(LAST_WAVE_DAY), 5);
    // This module holds no in-memory scheduling state. A new world wrapper reads
    // the same saved property, as a reopened world would.
    assert.equal(runMiddaySpawning({...world}, random()), 0);
    world.day = 4;
    assert.equal(runMiddaySpawning(world, random()), 0);
    world.day = 6;
    // Model the native timer/distance cleanup between days.
    world.getDimension().getEntities({type: LIGHT_SAVER, families: [AUTOMATIC_FAMILY]}).forEach(m => m.remove());
    assert.ok(runMiddaySpawning(world, random()) >= 8);
});

test("nearby players share one wave; separated players receive separate waves", () => {
    for (const separation of [2, 30, 48, 160]) {
        const {world, player, mobs} = fixture();
        world.players.push(player("two", separation));
        const count = runMiddaySpawning(world, random());
        assert.ok(separation <= 48 ? count >= 8 && count <= 12 : count >= 16 && count <= 24);
        for (const mob of mobs) {
            for (const p of world.players) {
                assert.ok(Math.hypot(mob.location.x - p.location.x,
                                     mob.location.y - p.location.y, mob.location.z - p.location.z) >= 12);
            }
        }
    }
});

test("Peaceful and disabled mob spawning suppress waves", () => {
    const peaceful = fixture();
    peaceful.world.difficulty = "Peaceful";
    assert.equal(runMiddaySpawning(peaceful.world), 0);
    const disabled = fixture();
    disabled.world.gameRules.doMobSpawning = false;
    assert.equal(runMiddaySpawning(disabled.world), 0);
    assert.equal(disabled.mobs.length, 0);
});

test("only living Overworld Survival and Adventure players receive waves", () => {
    for (const scenario of ["Creative", "Spectator", "dead", "nether", "end", "empty"]) {
        const {world, player} = fixture();
        world.players = [player("one", 0, scenario)];
        if (scenario === "dead") {
            world.players = [player("one")];
            world.players[0].getComponent = () => ({currentValue: 0});
        }
        if (["nether", "end"].includes(scenario)) {
            world.players = [player("one")];
            world.players[0].dimension = {id: "minecraft:" + scenario};
        }
        if (scenario === "empty") world.players = [];
        assert.equal(runMiddaySpawning(world), 0, scenario);
    }
    const {world, player} = fixture();
    world.players = [player("adventure", 0, "Adventure")];
    assert.ok(runMiddaySpawning(world, random()) >= 8);
});

test("solid blocks, water, world limits and unloaded chunks never receive a wave", () => {
    for (const getBlock of [() => ({isAir: false}), () => undefined, () => { throw Error("Unloaded"); }]) {
        const {world, dimension, mobs} = fixture();
        let reads = 0;
        dimension.getBlock = (...args) => { reads++; return getBlock(...args); };
        assert.equal(runMiddaySpawning(world, random()), 0);
        assert.equal(mobs.length, 0);
        assert.ok(reads <= SPAWNING.maxWave * SPAWNING.attemptsPerMob * 2);
    }
    const {world, dimension} = fixture();
    dimension.getBlock = ({y}) => ({isAir: y === 65}); // One block of air isn't tall enough.
    assert.equal(runMiddaySpawning(world, random()), 0);
});

test("local and loaded automatic mob caps prevent accumulating waves", () => {
    const local = fixture();
    for (let i = 0; i < 12; i++) {
        local.dimension.spawnEntity(LIGHT_SAVER, {x: 15, y: 65, z: i}).triggerEvent("horror_kids:automatic_spawn");
    }
    assert.equal(runMiddaySpawning(local.world, random()), 0);
    assert.equal(local.mobs.length, 12);

    const loaded = fixture();
    loaded.world.players = Array.from({length: 10}, (_, i) => loaded.player(String(i), i * 160));
    const count = runMiddaySpawning(loaded.world, random());
    assert.ok(count >= 32 && count <= 48);
    assert.equal(loaded.mobs.length, count);
});

test("manual Light Savers are outside the automatic population budget", () => {
    const {world, dimension} = fixture();
    for (let i = 0; i < 50; i++) dimension.spawnEntity(LIGHT_SAVER, {x: 5, y: 65, z: 0});
    assert.ok(runMiddaySpawning(world, random()) >= 8);
});

test("a failed automatic initialization removes its persistent orphan and cannot repeat the day", () => {
    const {world, dimension, mobs} = fixture();
    const spawn = dimension.spawnEntity.bind(dimension);
    dimension.spawnEntity = (...args) => {
        const mob = spawn(...args);
        mob.triggerEvent = () => { throw Error("Event failed"); };
        return mob;
    };
    assert.throws(() => runMiddaySpawning(world, random()), /Event failed/);
    assert.equal(mobs.length, 1);
    assert.equal(mobs[0].removed, true);
    assert.equal(runMiddaySpawning(world, random()), 0);
});

function entity(name) {
    return JSON.parse(readFileSync(new URL(`../horror_kids_bp/entities/${name}.json`, import.meta.url)))["minecraft:entity"];
}

function applyEvent(definition, components, activeGroups, event) {
    const actions = definition.events[event];
    assert.ok(actions, event);
    for (const group of actions.remove?.component_groups ?? []) activeGroups.delete(group);
    for (const group of actions.add?.component_groups ?? []) activeGroups.add(group);
    return Object.assign({}, components, ...[...activeGroups].map(g => definition.component_groups[g]));
}

test("automatic spawn events enable cleanup without changing combat; manual spawns retain persistence", () => {
    for (const name of ["toorantula_teerantula", "kraken", "light_saver"]) {
        const definition = entity(name);
        const groups = new Set();
        const base = definition.components;
        const manual = applyEvent(definition, base, groups, "minecraft:entity_spawned");
        assert.ok("minecraft:persistent" in manual, name);
        assert.ok(!("minecraft:despawn" in manual), name);
        assert.ok(!("minecraft:timer" in manual), name);
        const automatic = applyEvent(definition, base, groups, "horror_kids:automatic_spawn");
        assert.ok(!("minecraft:persistent" in automatic), name);
        assert.ok("minecraft:despawn" in automatic, name);
        for (const key of ["minecraft:health", "minecraft:attack", "minecraft:loot"]) {
            assert.deepEqual(automatic[key], manual[key]);
        }
        // Spawn rules may select the automatic event instead of the default
        // entity_spawned event. Both initialization paths must be correct.
        const direct = applyEvent(definition, base, new Set(), "horror_kids:automatic_spawn");
        assert.deepEqual(direct, automatic);
    }
});

test("automatic Light Savers expire without death loot or XP; cave and ocean mobs use distance cleanup", () => {
    const definition = entity("light_saver");
    const groups = new Set();
    const automatic = applyEvent(definition, definition.components, groups, "horror_kids:automatic_spawn");
    const timer = automatic["minecraft:timer"];
    assert.equal(timer.time, 300);
    assert.equal(timer.looping, false);
    assert.equal(timer.time_down_event.target, "self");
    assert.ok(automatic["minecraft:type_family"].family.includes(AUTOMATIC_FAMILY));
    const expired = applyEvent(definition, definition.components, groups, timer.time_down_event.event);
    assert.ok("minecraft:instant_despawn" in expired);
    for (const name of ["toorantula_teerantula", "kraken", "light_saver"]) {
        const despawn = entity(name).component_groups["horror_kids:automatic"]["minecraft:despawn"];
        assert.ok(despawn.despawn_from_distance.min_distance >= 32);
        assert.ok(despawn.despawn_from_distance.max_distance <= 128);
    }
});

test("natural spawning is underground for spiders, rare and warm-ocean-only for Kraken", () => {
    const rules = name => JSON.parse(readFileSync(new URL(`../horror_kids_bp/spawn_rules/${name}.json`, import.meta.url)))["minecraft:spawn_rules"];
    const spider = rules("toorantula_teerantula");
    const kraken = rules("kraken");
    const cave = spider.conditions[0];
    const ocean = kraken.conditions[0];
    for (const [name, rule] of [["toorantula_teerantula", spider], ["kraken", kraken]]) {
        assert.equal(rule.description.identifier, `horror_kids:${name}`);
        assert.equal(rule.description.population_control, "monster");
        assert.deepEqual(rule.conditions[0]["minecraft:difficulty_filter"], {min: "easy", max: "hard"});
        assert.ok(entity(name).events[rule.conditions[0]["minecraft:spawn_event"].event]);
    }
    assert.ok("minecraft:spawns_underground" in cave);
    assert.ok(!("minecraft:spawns_on_surface" in cave));
    assert.equal(cave["minecraft:brightness_filter"].max, 7);
    assert.equal(cave["minecraft:density_limit"].underground, 4);
    assert.ok("minecraft:spawns_underwater" in ocean);
    assert.ok("minecraft:spawns_on_surface" in ocean);
    assert.ok(!("minecraft:spawns_underground" in ocean));
    assert.equal(ocean["minecraft:herd"].max_size, 1);
    assert.equal(ocean["minecraft:density_limit"].surface, 1);
    assert.equal(ocean["minecraft:density_limit"].underground, 0);
    assert.ok(ocean["minecraft:weight"].default < cave["minecraft:weight"].default / 10);
    const biomeMatches = tags => ocean["minecraft:biome_filter"].all_of.every(filter => tags.includes(filter.value));
    assert.ok(biomeMatches(["overworld", "ocean", "warm"]));
    for (const tags of [["overworld", "ocean", "lukewarm"], ["overworld", "ocean", "cold"], ["overworld", "warm", "desert"]]) {
        assert.ok(!biomeMatches(tags));
    }
});
