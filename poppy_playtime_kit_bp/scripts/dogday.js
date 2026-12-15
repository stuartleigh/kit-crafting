const faceOffsets = {
    Up: [0, 1, 0], Down: [0, -1, 0],
    North: [0, 0, -1], South: [0, 0, 1],
    East: [1, 0, 0], West: [-1, 0, 0],
};

// The hanging pose is three blocks tall. Leave at least two more for the drop.
export function dogDayAnchor(dimension, location) {
    const x = Math.floor(location.x);
    const z = Math.floor(location.z);
    const start = Math.floor(location.y);
    const blockAt = y => dimension.getBlock({ x, y, z });
    try {
        if (!blockAt(start)?.isAir) return;
        let ceiling = start + 1;
        while (ceiling <= start + 12 && blockAt(ceiling)?.isAir) ceiling++;
        if (ceiling > start + 12) return;
        const roof = blockAt(ceiling);
        if (!roof || roof.isLiquid || roof.isSolid === false) return;
        let floor = start - 1;
        while (floor >= ceiling - 13 && blockAt(floor)?.isAir) floor--;
        const height = ceiling - floor - 1;
        if (height < 5 || height > 12) return;
        const landing = blockAt(floor);
        if (!landing || landing.isLiquid || landing.isSolid === false) return;
        return { x: x + 0.5, y: ceiling - 3, z: z + 0.5 };
    } catch {
        // Block lookups can fail at world boundaries or in unloaded chunks.
        return;
    }
}

// Cancel before Minecraft spends the egg. Let the game handle valid uses,
// including named eggs, Creative mode and inventory changes.
export function checkDogDayEgg(event) {
    if (event.itemStack?.typeId !== "poppy_playtime_kit:dogday_spawn_egg") return;
    const { block, blockFace } = event;
    const [dx, dy, dz] = faceOffsets[blockFace];
    const { x, y, z } = block.location;
    if (dogDayAnchor(block.dimension, { x: x + dx, y: y + dy, z: z + dz })) return;
    event.cancel = true;
    return true;
}

// Also enforce the ceiling for summons, dispensers and changes after the egg check.
export function hangDogDay(entity) {
    const { dimension, location } = entity;
    const anchor = dogDayAnchor(dimension, location);
    if (!anchor) return entity.remove();
    const [player] = dimension.getPlayers({ location: anchor, closest: 1, maxDistance: 18 });
    const options = player ? { facingLocation: { ...player.location, y: anchor.y } } : {};
    if (!entity.tryTeleport(anchor, { ...options, checkForBlocks: true })) return entity.remove();
    entity.clearVelocity();
}
