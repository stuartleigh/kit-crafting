import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { checkDogDayEgg, hangDogDay } from "../poppy_playtime_kit_bp/scripts/dogday.js";
import { wakeToy } from "../poppy_playtime_kit_bp/scripts/factory.js";

function readPack(path) {
    return JSON.parse(readFileSync(new URL("../poppy_playtime_kit_bp/" + path, import.meta.url)));
}

const tile = readPack("blocks/toy_tile.json")["minecraft:block"];
const toys = tile.description.states["poppy_playtime_kit:toy"];

function factoryTile(toy) {
    const players = [];
    const spawned = [];
    const block = {
        typeId: tile.description.identifier,
        permutation: { getState: key => key === "poppy_playtime_kit:toy" ? toy : undefined },
        location: { x: -5, y: 61, z: 12 },
        offset: ({ y }) => ({ isAir: toy !== "dogday" || (y > 0 && y <= 8) }),
        setType(typeId) { this.typeId = typeId; },
    };
    const dimension = {
        getBlock({ y }) { return block.offset({ x: 0, y: y - block.location.y, z: 0 }); },
        getPlayers({ location, maxDistance }) {
            return players.filter(({ location: p }) =>
                Math.hypot(p.x - location.x, p.y - location.y, p.z - location.z) <= maxDistance);
        },
        spawnEntity(id, location) { spawned.push({ id, location }); },
    };
    return { block, dimension, players, spawned };
}

test("every toy wakes once when players arrive together and stays gone on revisits", () => {
    assert.equal(new Set(toys).size, 15);
    assert.equal(tile.components["minecraft:tick"].looping, true);
    for (const toy of toys) {
        const event = factoryTile(toy);
        const { players, spawned, block } = event;
        const id = readPack("entities/" + toy + ".json")["minecraft:entity"].description.identifier;
        players.push({ location: { x: 8, y: 62, z: 12.5 } });
        wakeToy(event);
        assert.equal(spawned.length, 0);
        players.push({ location: { x: 7.5, y: 62, z: 12.5 } },
            { location: { x: -10, y: 62, z: 12.5 } });
        wakeToy(event);
        assert.equal(block.typeId, "minecraft:sea_lantern");
        players.length = 0;
        wakeToy(event);
        players.push({ location: { x: -10, y: 62, z: 12.5 } });
        wakeToy(event);
        assert.deepEqual(spawned, [{ id, location: { x: -4.5, y: toy === "dogday" ? 67 : 62, z: 12.5 } }]);
    }
});

test("Yarnaby faces out of the present in all four factory rotations", () => {
    for (const [dx, dz, yaw] of [[0, 1, 90], [1, 0, 0], [0, -1, -90], [-1, 0, 180]]) {
        const event = factoryTile("yarnaby");
        event.players.push({ location: { x: 0, y: 62, z: 12 } });
        let blocked = true;
        event.block.offset = ({ x, y, z }) => {
            if (x !== dx || z !== dz) return { isAir: true };
            if (y === 0) return { typeId: "minecraft:light_blue_concrete" };
            return { isAir: !blocked };
        };
        event.dimension.spawnEntity = (id, location) => ({
            setRotation: rotation => event.spawned.push({ id, location, rotation }),
        });
        wakeToy(event);
        assert.equal(event.block.typeId, tile.description.identifier);
        blocked = false;
        wakeToy(event);
        wakeToy(event);
        assert.deepEqual(event.spawned, [{
            id: "poppy_playtime_kit:yarnaby",
            location: { x: -4.5 + dx / 2, y: 62, z: 12.5 + dz / 2 },
            rotation: { x: 0, y: yaw },
        }]);
    }
});

test("The Doctor wakes inside his three-block-high lab, not from the floor below", () => {
    const event = factoryTile("doctor");
    event.block.offset = ({ y }) => ({ isAir: y < 4 });
    event.players.push({ location: { x: 0, y: 58, z: 12 } },
        { location: { x: 0, y: 68, z: 12 } });
    wakeToy(event);
    assert.equal(event.spawned.length, 0);
    event.players.push({ location: { x: 0, y: 62, z: 12 } });
    wakeToy(event);
    assert.equal(event.spawned.length, 1);
    assert.equal(event.spawned[0].id, "poppy_playtime_kit:doctor");
});

test("Miss Delight still fits under the new lab floor", () => {
    const event = factoryTile("miss_delight");
    event.block.offset = ({ y }) => ({ isAir: y < 4 });
    event.players.push({ location: { x: 0, y: 62, z: 12 } });
    wakeToy(event);
    assert.equal(event.spawned.length, 1);
});

test("DogDay waits for the whole drop beneath the factory ceiling to be clear", () => {
    const event = factoryTile("dogday");
    const components = readPack("entities/dogday.json")["minecraft:entity"].components;
    assert.ok(components["minecraft:collision_box"].height < 2);
    event.players.push({ location: { x: 0, y: 62, z: 12 } });
    event.block.offset = ({ y }) => ({ isAir: y !== 7 });
    wakeToy(event);
    assert.equal(event.spawned.length, 0);
    event.block.offset = ({ y }) => ({ isAir: y > 0 });
    wakeToy(event);
    assert.equal(event.spawned.length, 0);
    assert.equal(event.block.typeId, tile.description.identifier);
    event.block.offset = ({ y }) => ({ isAir: y > 0 && y <= 8 });
    wakeToy(event);
    wakeToy(event);
    assert.deepEqual(event.spawned, [{
        id: "poppy_playtime_kit:dogday",
        location: { x: -4.5, y: 67, z: 12.5 },
    }]);
});

function room(height) {
    return {
        getBlock({ x, y, z }) {
            return { isAir: x === -5 && z === 12 && y >= 62 && y < 62 + height };
        },
        getPlayers: () => [{ location: { x: 2, y: 62, z: 12 } }],
    };
}

test("DogDay's egg checks the space against the tapped face before it is used", () => {
    for (const [blockFace, x, y, z] of [
        ["Up", -5, 61, 12], ["Down", -5, 70, 12],
        ["North", -5, 63, 13], ["South", -5, 63, 11],
        ["West", -4, 63, 12], ["East", -6, 63, 12],
    ]) {
        const event = {
            blockFace, block: { location: { x, y, z }, dimension: room(8) },
            itemStack: { typeId: "poppy_playtime_kit:dogday_spawn_egg" }, cancel: false,
        };
        checkDogDayEgg(event);
        assert.equal(event.cancel, false, blockFace);
        event.block.dimension = room(Infinity);
        checkDogDayEgg(event);
        assert.equal(event.cancel, true, blockFace);
        event.cancel = false;
        event.itemStack.typeId = "poppy_playtime_kit:bobby_bearhug_spawn_egg";
        checkDogDayEgg(event);
        assert.equal(event.cancel, false);
    }
});

function spawnDogDay(height, start = 62, canHang = true) {
    const entity = {
        location: { x: -4.5, y: start, z: 12.5 },
        dimension: room(height),
        tryTeleport(anchor, options) {
            if (!canHang) return false;
            this.location = anchor;
            this.facing = options.facingLocation;
            return true;
        },
        clearVelocity() { this.still = true; },
        remove() { this.removed = true; },
    };
    hangDogDay(entity);
    return entity;
}

test("DogDay hangs three blocks below the roof from floor and ceiling egg spawns", () => {
    for (const height of [5, 8, 12]) {
        for (const start of [62, 61 + height]) {
            const entity = spawnDogDay(height, start);
            assert.ok(!entity.removed);
            assert.equal(entity.still, true);
            assert.equal(entity.location.y, 62 + height - 3);
            assert.equal(entity.facing.x, 2);
        }
    }
});

test("DogDay cannot spawn on the ground if the ceiling or teleport check fails", () => {
    for (const height of [2, 4, 13, Infinity]) {
        assert.ok(spawnDogDay(height).removed);
    }
    assert.ok(spawnDogDay(8, 62, false).removed);
});

test("DogDay waits for players, drops safely and only starts chasing after landing", () => {
    const dog = readPack("entities/dogday.json")["minecraft:entity"];
    const groups = new Set();
    const poseKey = "poppy_playtime_kit:pose";
    let pose = dog.description.properties[poseKey].default;
    function fire(name) {
        const event = dog.events[name];
        for (const key of event.remove?.component_groups ?? []) groups.delete(key);
        for (const key of event.add?.component_groups ?? []) groups.add(key);
        pose = event.set_property?.[poseKey] ?? pose;
        return Object.assign({}, ...[...groups].map(key => dog.component_groups[key]));
    }
    const hanging = fire("minecraft:entity_spawned");
    assert.equal(pose, "hang");
    assert.equal(hanging["minecraft:physics"].has_gravity, false);
    assert.ok(!hanging["minecraft:behavior.delayed_attack"]);
    const timer = hanging["minecraft:timer"];
    assert.ok(timer.time >= 1 && !timer.looping);
    const watching = fire(timer.time_down_event.event);
    const sensor = watching["minecraft:entity_sensor"];
    assert.ok(sensor.find_players_only);
    const [nearby] = sensor.subsensors;
    assert.deepEqual(nearby.range, [5, 12]);
    const falling = fire(nearby.event);
    assert.equal(pose, "fall");
    assert.ok(falling["minecraft:physics"].has_gravity);
    assert.equal(falling["minecraft:damage_sensor"].triggers[0].deals_damage, "no");
    assert.ok(!falling["minecraft:behavior.nearest_attackable_target"]);
    const landing = falling["minecraft:environment_sensor"].triggers[0];
    assert.ok(landing.filters.any_of.some(f => f.test === "on_ground"));
    const chasing = fire(landing.event);
    assert.equal(pose, "crawl");
    assert.ok(chasing["minecraft:behavior.nearest_attackable_target"]);
    assert.ok(chasing["minecraft:behavior.delayed_attack"]);
    assert.equal(groups.size, 1);
});

test("Bobby only targets attackers, keeps her hug and cannot be led", () => {
    const bobby = readPack("entities/bobby_bearhug.json")["minecraft:entity"];
    const components = bobby.components;
    for (const group of [components, ...Object.values(bobby.component_groups ?? {})]) {
        assert.ok(!("minecraft:leashable" in group));
        assert.ok(!("minecraft:behavior.nearest_attackable_target" in group));
    }
    const targets = components["minecraft:behavior.hurt_by_target"].entity_types;
    assert.deepEqual(targets.map(target => target.filters), [
        { test: "is_difficulty", operator: "!=", value: "peaceful" },
    ]);
    assert.ok(components["minecraft:behavior.delayed_attack"].track_target);
});

test("Bobby waits upstairs while Monster Doey can wake directly below", () => {
    const bedroom = factoryTile("bobby_bearhug");
    const downstairs = factoryTile("monster_doey");
    bedroom.block.location.y += 6;
    downstairs.block.offset = ({ y }) => ({ isAir: y < 6 });
    const player = { location: { x: -1, y: 62, z: 12 } };
    bedroom.players.push(player);
    downstairs.players.push(player);
    wakeToy(bedroom);
    wakeToy(downstairs);
    assert.equal(bedroom.spawned.length, 0);
    assert.equal(downstairs.spawned.length, 1);
    player.location.y += 6;
    wakeToy(bedroom);
    wakeToy(bedroom);
    assert.deepEqual(bedroom.spawned, [{
        id: "poppy_playtime_kit:bobby_bearhug",
        location: { x: -4.5, y: 68, z: 12.5 },
    }]);
});

test("Prototype waits for a clear nine-block-tall space and a player off its tile", () => {
    const event = factoryTile("prototype");
    const { block, spawned, players } = event;
    const player = { location: { x: -4, y: 62, z: 12 } };
    players.push(player);
    wakeToy(event);
    assert.equal(spawned.length, 0);
    player.location.x = 0;
    block.offset = ({ x, y, z }) => ({ isAir: !(x === -3 && y === 9 && z === 3) });
    wakeToy(event);
    assert.equal(spawned.length, 0);
    block.offset = () => ({ isAir: true });
    wakeToy(event);
    assert.equal(spawned.length, 1);
});

test("a failed spawn leaves the tile armed for the next tick", () => {
    const event = factoryTile("friendly_doey");
    event.players.push({ location: { x: 0, y: 62, z: 12 } });
    const spawn = event.dimension.spawnEntity;
    event.dimension.spawnEntity = () => { throw new Error("spawn failed"); };
    assert.throws(() => wakeToy(event), /spawn failed/);
    assert.equal(event.block.typeId, tile.description.identifier);
    event.dimension.spawnEntity = spawn;
    wakeToy(event);
    assert.equal(event.spawned.length, 1);
});
