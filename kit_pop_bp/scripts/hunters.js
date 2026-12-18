const DISC = "kitpop:encore";
const RADIUS = 12;

/** @param {typeof import("@minecraft/server")} server */
export function registerKitPop({ world, system, GameMode }) {
    const jukeboxes = new Map();

    // Track positions, never hold a Block across chunk unloads. Read the actual
    // record next tick so a failed insertion cannot turn the ward on.
    world.afterEvents.playerInteractWithBlock.subscribe(({ block }) => {
        if (block.typeId !== "minecraft:jukebox") return;
        const { dimension, location } = block;
        const { x, y, z } = location;
        jukeboxes.set(`${dimension.id}:${x},${y},${z}`, { dimension, location });
    });

    system.runInterval(() => {
        for (const [key, { dimension, location }] of jukeboxes) {
            const block = dimension.isChunkLoaded(location) ? dimension.getBlock(location) : undefined;
            const turntable = block?.getComponent("minecraft:record_player");
            if (!turntable?.isPlaying() || turntable.getRecord()?.typeId !== DISC) {
                jukeboxes.delete(key);
                continue;
            }

            const demons = dimension.getEntities({
                families: ["kitpop_demon"], location: block.center(), maxDistance: RADIUS,
            });
            for (const demon of demons) {
                if (!demon.isValid) continue;
                const hit = demon.getHeadLocation();
                if (demon.kill()) dimension.spawnParticle("minecraft:critical_hit_emitter", hit);
            }
        }
    }, 4);

    // The native throwable handles launch, collision and damage even on a miss.
    // Return the single-use stack to its own slot, preserving enchantments.
    world.afterEvents.itemUse.subscribe(({ source, itemStack }) => {
        if (itemStack.typeId !== "kitpop:star_knives") return;
        source.playSound("random.bow", { pitch: 1.5 });
        if (source.getGameMode() === GameMode.Creative) return;
        const inventory = source.getComponent("minecraft:inventory")?.container;
        const slot = source.selectedSlotIndex;
        if (inventory && !inventory.getItem(slot)) inventory.setItem(slot, itemStack);
    });
}
