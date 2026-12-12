// The behavior timer fires at the flat part of the hat trick. Only cross a
// closed door with standing room and a floor, without editing either block.
export function slideUnderDoor(entity) {
    const dimension = entity.dimension;
    const { x, y, z } = entity.location;
    const footY = Math.floor(y + 0.01);
    for (const [dx, dz] of [[0, 1], [1, 0], [0, -1], [-1, 0]]) {
        const doorX = Math.floor(x) + dx;
        const doorZ = Math.floor(z) + dz;
        const door = dimension.getBlock({ x: doorX, y: footY, z: doorZ });
        if (!door?.typeId.startsWith("minecraft:") || !door.typeId.endsWith("_door")) continue;
        const states = door.permutation.getAllStates();
        if (states.upper_block_bit !== false || states.open_bit !== false) continue;
        const facing = states["minecraft:cardinal_direction"];
        const acrossX = facing === "east" || facing === "west";
        if (acrossX !== (dx !== 0)) continue;

        const exit = { x: doorX + dx + 0.5, y: footY, z: doorZ + dz + 0.5 };
        const feet = dimension.getBlock(exit);
        if (!feet?.isAir || !feet.above()?.isAir) continue;
        const floor = dimension.getBlockFromRay({ ...exit, y: footY + 0.1 }, { x: 0, y: -1, z: 0 },
            { maxDistance: 0.2, includeLiquidBlocks: false, includePassableBlocks: false });
        if (!floor) continue;
        const yaw = Math.atan2(x - exit.x, exit.z - z) * 180 / Math.PI;
        if (entity.tryTeleport(exit, { checkForBlocks: true, rotation: { x: 0, y: yaw } })) {
            entity.playAnimation("animation.poppy_playtime_kit.friendly_doey.slide");
            return;
        }
    }
}
