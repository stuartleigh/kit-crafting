import { dogDayAnchor } from "./dogday.js";

const wideToys = new Set(["pj_pug_a_pillar", "mommy_long_legs", "angry_mommy_long_legs", "monster_doey"]);
const minimumHeight = { prototype: 9, doctor: 3, miss_delight: 3, dogday: 8 };

// The adjacent blue stripe turns with the present. Centre the mane in the
// two-block entrance and face out along the trail for all four rotations.
const giftDirections = [
    { x: 0, z: 1, yaw: 90 }, { x: 1, z: 0, yaw: 0 },
    { x: 0, z: -1, yaw: -90 }, { x: -1, z: 0, yaw: 180 },
];

// Each factory tile stores its own toy, even when the structure is rotated.
// Replacing the tile after a successful spawn stops future ticks permanently.
export function wakeToy({ block, dimension }) {
    if (block.typeId !== "poppy_playtime_kit:toy_tile") return;
    const toy = block.permutation.getState("poppy_playtime_kit:toy");
    const { x, y, z } = block.location;
    const location = { x: x + 0.5, y: y + 1, z: z + 0.5 };
    const stripe = toy === "yarnaby" && giftDirections.find(({ x, z }) =>
        block.offset({ x, y: 0, z })?.typeId === "minecraft:light_blue_concrete");
    if (stripe) {
        location.x += stripe.x * 0.5;
        location.z += stripe.z * 0.5;
    }
    const players = dimension.getPlayers({ location, maxDistance: 12 });
    if (!players.length) return;
    // Upstairs toys wait for a player on their floor.
    if ((toy === "doctor" || toy === "bobby_bearhug") && !players.some(({ location: pos }) =>
        pos.y >= location.y && pos.y < location.y + 3
    )) return;

    const extent = toy === "prototype" ? 3 : wideToys.has(toy) ? 1 : 0;
    const radius = Math.max(1, extent);
    if (players.some(({ location: pos }) =>
        Math.abs(pos.x - location.x) < radius && Math.abs(pos.z - location.z) < radius
    )) return;

    // Wait if a player has built over the tile or a neighbouring chunk is unloaded.
    const height = minimumHeight[toy] ?? 4;
    for (let dx = -extent; dx <= extent; dx++) {
        for (let dz = -extent; dz <= extent; dz++) {
            for (let dy = 1; dy <= height; dy++) {
                if (!block.offset({ x: dx, y: dy, z: dz })?.isAir) return;
            }
        }
    }
    if (stripe) {
        for (const y of [1, 2]) {
            if (!block.offset({ x: stripe.x, y, z: stripe.z })?.isAir) return;
        }
    }
    // Leave the tile armed if someone has broken the roof.
    const spawn = toy === "dogday" ? dogDayAnchor(dimension, location) : location;
    if (!spawn) return;
    const entity = dimension.spawnEntity("poppy_playtime_kit:" + toy, spawn);
    block.setType("minecraft:sea_lantern");
    if (stripe) entity.setRotation({ x: 0, y: stripe.yaw });
}
