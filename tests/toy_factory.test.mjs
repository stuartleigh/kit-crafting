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
    assert.equal(new Set(toys).size, 11);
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
