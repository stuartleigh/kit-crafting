const busy = new Set();
const spitTick = 16; // The mouth snaps back open at 0.8 seconds.

function alive(entity) {
    return entity.isValid && entity.getComponent("minecraft:health")?.currentValue > 0;
}

export function startGulp({ hurtEntity: player, damageSource, damage }, nextTick) {
    const cat = damageSource.damagingEntity;
    if (cat?.typeId !== "poppy_playtime_kit:catnap_hallucination" ||
        player.typeId !== "minecraft:player" || damageSource.cause !== "entityAttack" ||
        damage <= 0 || busy.has(cat.id) || busy.has(player.id) || !alive(cat) || !alive(player)) return;

    cat.playAnimation("animation.poppy_playtime_kit.catnap_hallucination.gulp");
    busy.add(cat.id);
    busy.add(player.id);
    let tick = 0;

    function advance() {
        let continuing = false;
        try {
            if (!alive(cat) || !alive(player) || cat.dimension.id !== player.dimension.id ||
                player.getComponent("minecraft:riding")) return;
            const origin = cat.location;
            const pos = player.location;
            if (Math.hypot(pos.x - origin.x, pos.y - origin.y, pos.z - origin.z) > 4) return;

            tick++;
            const yaw = cat.getRotation().y * Math.PI / 180;
            const forward = { x: -Math.sin(yaw), z: Math.cos(yaw) };
            // Pull behind the black mouth as it closes, then push back to the lips.
            const depth = tick <= 5 ? 0.95 : tick < 14 ? 0.55 : 1;
            const dx = origin.x + forward.x * depth - pos.x;
            const dy = origin.y + 0.2 - pos.y;
            const dz = origin.z + forward.z * depth - pos.z;
            const step = Math.min(1, 0.45 / (Math.hypot(dx, dy, dz) || 1));
            if (!player.tryTeleport({ x: pos.x + dx * step, y: pos.y + dy * step, z: pos.z + dz * step },
                { checkForBlocks: true, keepVelocity: false })) return;

            // Hide the swallowed player for the closed-mouth pose. Let the
            // effect expire on its own, including if CatNap disappears.
            if (tick === 8 && !player.getEffect("invisibility")) {
                player.addEffect("invisibility", spitTick - tick, { showParticles: false });
            }
            if (tick === spitTick) {
                player.applyKnockback({ x: forward.x * 1.5, z: forward.z * 1.5 }, 0.45);
                return;
            }
            nextTick(advance);
            continuing = true;
        } finally {
            if (!continuing) {
                busy.delete(cat.id);
                busy.delete(player.id);
            }
        }
    }
    nextTick(advance);
}
