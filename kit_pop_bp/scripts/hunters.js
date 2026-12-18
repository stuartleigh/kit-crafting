const DISC = "kitpop:encore";
const RADIUS = 12;

/** @param {typeof import("@minecraft/server")} server */
export function registerKitPop({ world, system, EntityDamageCause }) {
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

    system.beforeEvents.startup.subscribe(({ itemComponentRegistry }) => {
        itemComponentRegistry.registerCustomComponent("kitpop:throw", {
            onUse({ source, itemStack }) {
                itemStack?.getComponent("minecraft:cooldown")?.startCooldown(source);
                source.playSound("random.bow", { pitch: 1.5 });
                const [hit] = source.getEntitiesFromViewDirection({
                    families: ["monster"], maxDistance: 18, ignoreBlockCollision: false,
                }).sort((a, b) => a.distance - b.distance);
                if (!hit) return;
                const start = source.getHeadLocation();
                const aim = source.getViewDirection();
                for (let d = 0.75; d < hit.distance; d += 0.75) {
                    source.dimension.spawnParticle("minecraft:endrod", {
                        x: start.x + aim.x * d, y: start.y + aim.y * d, z: start.z + aim.z * d,
                    });
                }
                hit.entity.applyDamage(7, { cause: EntityDamageCause.entityAttack, damagingEntity: source });
            },
        });
    });
}
