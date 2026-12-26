const distance = (a, b) => Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z);
const toward = (a, b, t) => ({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t, z: a.z + (b.z - a.z) * t });
const offset = (p, angle, r, h = 0) => ({ x: p.x + r * Math.cos(angle), y: p.y + h, z: p.z + r * Math.sin(angle) });

function water(dimension, p) {
    try {
        const block = dimension.getBlock(p);
        return block?.isLiquid && block.typeId.includes("water");
    } catch {
        return false; // Beyond a loaded chunk or the build limits.
    }
}

function visible(dimension, a, b) {
    const d = distance(a, b);
    if (d < 0.1) return true;
    const dir = { x: (b.x - a.x) / d, y: (b.y - a.y) / d, z: (b.z - a.z) / d };
    return !dimension.getBlockFromRay(a, dir, { maxDistance: d, includeLiquidBlocks: false, includePassableBlocks: false });
}

export { distance, toward, offset, water, visible };
