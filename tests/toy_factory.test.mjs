import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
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
        offset: () => ({ isAir: true }),
        setType(typeId) { this.typeId = typeId; },
    };
    const dimension = {
        getPlayers({ location, maxDistance }) {
            return players.filter(({ location: p }) =>
                Math.hypot(p.x - location.x, p.y - location.y, p.z - location.z) <= maxDistance);
        },
        spawnEntity(id, location) { spawned.push({ id, location }); },
    };
    return { block, dimension, players, spawned };
}

test("every toy wakes once when players arrive together and stays gone on revisits", () => {
    assert.equal(new Set(toys).size, 14);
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
        assert.deepEqual(spawned, [{ id, location: { x: -4.5, y: 62, z: 12.5 } }]);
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
