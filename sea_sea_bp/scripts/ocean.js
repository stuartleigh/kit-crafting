const distance = (a, b) => Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z);
const toward = (a, b, t) => ({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t, z: a.z + (b.z - a.z) * t });
const offset = (p, angle, r, h = 0) => ({ x: p.x + r * Math.cos(angle), y: p.y + h, z: p.z + r * Math.sin(angle) });

const wet = new Set(["minecraft:water", "minecraft:flowing_water", "minecraft:bubble_column",
    "minecraft:kelp", "minecraft:seagrass"]);
const coral = /^minecraft:(dead_)?(brain|bubble|fire|horn|tube)_coral(_(wall_)?fan)?$/;

// Waterlogged plants are not liquid blocks. Only accept passable aquatic
// decorations here, never solid coral blocks, waterlogged stairs or slabs.
function swimmable(block) {
    if (!block) return false;
    const id = block.typeId;
    return wet.has(id) || ((id === "minecraft:sea_pickle" || coral.test(id)) && block.isWaterlogged);
}

function water(dimension, p) {
    try {
        return swimmable(dimension.getBlock(p));
    } catch {
        return false; // Beyond a loaded chunk or the build limits.
    }
}

function diving(player) {
    return player.isInWater || water(player.dimension, player.getHeadLocation());
}

function visible(dimension, a, b) {
    try {
        return clearRay(dimension, a, b);
    } catch {
        // A line crossing unloaded terrain should only reject this candidate.
        return false;
    }
}

function clearRay(dimension, a, b) {
    const d = distance(a, b);
    if (d < 0.1) return true;
    const dir = { x: (b.x - a.x) / d, y: (b.y - a.y) / d, z: (b.z - a.z) / d };
    const hit = dimension.getBlockFromRay(a, dir, { maxDistance: d, includeLiquidBlocks: false, includePassableBlocks: false });
    if (!hit) return true;
    if (!swimmable(hit.block)) return false;
    // If the ray caught a fan or kelp, still check for rock behind it.
    for (let step = 0.25; step < d; step += 0.25) {
        const block = dimension.getBlock(toward(a, b, step / d));
        if (!block?.isAir && !swimmable(block)) return false;
    }
    return true;
}

// Number of blocks touched by each collision box at its best alignment.
// Even widths straddle a block boundary, odd widths sit on a block centre.
const sizes = {
    snapper: [1, 1], eel: [1, 1], jelly: [1, 2], puffer: [2, 2], crab: [2, 1], angler: [2, 2],
    grabalita: [2, 3], swaptopus: [3, 3], borbalimpa: [3, 3], shampafymalimpa: [3, 3], follomanta: [3, 3],
};

function spawnSite(player, kind, bearing = 0) {
    const [width, height] = sizes[kind];
    const dir = player.getViewDirection();
    const start = Math.atan2(dir.z, dir.x) + bearing;
    const origin = player.location;
    const head = player.getHeadLocation();
    const dim = player.dimension;
    // Share block reads between adjacent candidate boxes during this search.
    const tiles = new Map();
    function tile(x, y, z) {
        const key = x + "," + y + "," + z;
        if (!tiles.has(key)) {
            let value = "solid";
            try {
                const block = dim.getBlock({ x, y, z });
                if (swimmable(block)) value = "water";
                else if (block?.isAir) value = "air";
            } catch {
                // Unloaded blocks and out-of-bounds positions stay unavailable.
            }
            tiles.set(key, value);
        }
        return tiles.get(key);
    }
    function fits(x, y, z) {
        for (let h = 0; h < height; h++) {
            for (let i = 0; i < width; i++) {
                for (let j = 0; j < width; j++) {
                    const cell = tile(x + i, y + h, z + j);
                    // A tall creature may break the surface in a shallow reef.
                    if (cell === "solid" || (h === 0 && cell !== "water")) return false;
                }
            }
        }
        return true;
    }
    const depths = height === 3 ? [-1, -2, 0, 1, -3, 2, -4, 3] : [0, -1, 1, -2, 2, -3, 3, -4];
    for (const radius of [8, 6, 4, 3, 10]) {
        for (const turn of [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6]) {
            const p = offset(origin, start + turn * Math.PI / 6, radius);
            const x = Math.round(p.x - width / 2);
            const z = Math.round(p.z - width / 2);
            for (const depth of depths) {
                const y = Math.floor(origin.y) + depth;
                if (!fits(x, y, z)) continue;
                const base = { x: x + width / 2, y, z: z + width / 2 };
                if (visible(dim, head, { ...base, y: y + 0.5 })) return base;
            }
        }
    }
}

export { distance, toward, offset, water, diving, visible, spawnSite };
