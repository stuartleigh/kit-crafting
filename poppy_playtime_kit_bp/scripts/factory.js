const wideToys = new Set(["pj_pug_a_pillar", "mommy_long_legs", "angry_mommy_long_legs", "monster_doey"]);

// Each factory tile stores its own toy, even when the structure is rotated.
// Replacing the tile after a successful spawn stops future ticks permanently.
export function wakeToy({ block, dimension }) {
    if (block.typeId !== "poppy_playtime_kit:toy_tile") return;
    const toy = block.permutation.getState("poppy_playtime_kit:toy");
    const { x, y, z } = block.location;
    const location = { x: x + 0.5, y: y + 1, z: z + 0.5 };
    const players = dimension.getPlayers({ location, maxDistance: 12 });
    if (!players.length) return;

    const extent = toy === "prototype" ? 3 : wideToys.has(toy) ? 1 : 0;
    const radius = Math.max(1, extent);
    if (players.some(({ location: pos }) =>
        Math.abs(pos.x - location.x) < radius && Math.abs(pos.z - location.z) < radius
    )) return;

    // Wait if a player has built over the tile or a neighbouring chunk is unloaded.
    const height = toy === "prototype" ? 9 : 4;
    for (let dx = -extent; dx <= extent; dx++) {
        for (let dz = -extent; dz <= extent; dz++) {
            for (let dy = 1; dy <= height; dy++) {
                if (!block.offset({ x: dx, y: dy, z: dz })?.isAir) return;
            }
        }
    }
    dimension.spawnEntity("poppy_playtime_kit:" + toy, location);
    block.setType("minecraft:sea_lantern");
}
