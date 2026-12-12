import test from "node:test";
import assert from "node:assert/strict";
import { slideUnderDoor } from "../poppy_playtime_kit_bp/scripts/hat_trick.js";

function fixture(dx, dz, {open = false, upper = false, facing = dx ? "west" : "north",
    headroom = true, floor = true, clear = true, typeId = "minecraft:wooden_door"} = {}) {
    const door = {typeId, permutation: {getAllStates: () => ({
        "minecraft:cardinal_direction": facing, upper_block_bit: upper, open_bit: open,
    })}};
    const moves = [], animations = [];
    const entity = {
        location: {x: 0.5, y: 64, z: 0.5},
        dimension: {
            getBlock({x,z}) {
                if (x === dx && z === dz) return door;
                return {typeId: "minecraft:air", isAir: true, above: () => ({isAir: headroom})};
            },
            getBlockFromRay: () => floor ? {} : undefined,
        },
        tryTeleport(exit, options) {
            assert.equal(options.checkForBlocks, true);
            if (clear) moves.push(exit);
            return clear;
        },
        playAnimation: name => animations.push(name),
    };
    slideUnderDoor(entity);
    return {moves, animations};
}

test("Doey crosses a closed door on each axis and plays the slide once", () => {
    for (const [dx,dz] of [[0,1],[0,-1],[-1,0],[1,0]]) {
        const {moves,animations} = fixture(dx,dz);
        assert.deepEqual(moves, [{x: 0.5 + 2*dx, y: 64, z: 0.5 + 2*dz}]);
        assert.deepEqual(animations, ["animation.poppy_playtime_kit.friendly_doey.slide"]);
    }
});

test("a wall, open door, side approach, blocked exit or drop keeps the trick in place", () => {
    for (const options of [{typeId:"minecraft:stone"},{open:true},{upper:true},{facing:"west"},
        {headroom:false},{floor:false},{clear:false}]) {
        assert.deepEqual(fixture(0,1,options), {moves:[], animations:[]});
    }
});
