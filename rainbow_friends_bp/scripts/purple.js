const PURPLE = "rainbow_friends:purple";
const GRABBING = "rainbow_friends:grabbing";
const RANGE = 2.25;
const CONTACT = 11, RETRACT = 32, REST = 60; // ticks

function alive(entity) {
    return entity.isValid && entity.getComponent("minecraft:health")?.currentValue > 0;
}

// Check the entire path again at contact so a player can dodge or take cover.
function reach(mob, player) {
    if (!player || player.dimension.id !== mob.dimension.id) return;
    const a = mob.location, b = player.location;
    const dx = b.x-a.x, dy = b.y-a.y, dz = b.z-a.z;
    const d = Math.hypot(dx, dy, dz);
    if (d > RANGE || Math.abs(dy) > 1) return;
    if (d > 0.01 && mob.dimension.getBlockFromRay({ ...a, y: a.y+0.85 },
        { x: dx/d, y: dy/d, z: dz/d },
        { maxDistance: d, includePassableBlocks: false, includeLiquidBlocks: false })) return;
    return { dx, dz, d };
}

function ambush(mob, players, tick) {
    let nearest;
    for (const player of players.values()) {
        const line = reach(mob, player);
        if (line && (!nearest || line.d < nearest.d)) nearest = { ...line, id: player.id };
    }
    if (!nearest) return;
    const angle = Math.atan2(-nearest.dx, nearest.dz) * 180 / Math.PI;
    // Turn just the creature. The grate stays aligned with its spawn position.
    const turn = angle - mob.getRotation().y;
    mob.setProperty("rainbow_friends:turn", ((turn % 360 + 540) % 360) - 180);
    mob.triggerEvent("rainbow_friends:emerge");
    return { ...nearest, start: tick };
}

function catchPlayer(mob, player, attack, cause) {
    const line = reach(mob, player);
    if (!line || Math.hypot(line.dx-attack.dx, line.dz-attack.dz) > 0.9) return;
    const distance = Math.hypot(line.dx, line.dz);
    if (distance > 0.8) {
        const pull = Math.min(0.42, (distance-0.8)*0.4) / distance;
        player.applyImpulse({ x: -line.dx*pull, y: 0.08, z: -line.dz*pull });
    }
    player.applyDamage(10, { cause, damagingEntity: mob });
}

export function createVentTracker() {
    const attacks = new Map();
    return function tickVents(world, tick, cause) {
        if (!attacks.size && tick % 4 !== 0) return;
        const dimensions = new Map(), players = new Map();
        const peaceful = world.getDifficulty() === "Peaceful";
        for (const player of world.getAllPlayers()) {
            dimensions.set(player.dimension.id, player.dimension);
            if (!peaceful && alive(player) && ["Survival", "Adventure"].includes(player.getGameMode())
                && !player.getComponent("minecraft:riding")) players.set(player.id, player);
        }
        const loaded = new Set();
        for (const dimension of dimensions.values()) {
            for (const mob of dimension.getEntities({ type: PURPLE })) {
                if (!alive(mob)) continue;
                loaded.add(mob.id);
                const attack = attacks.get(mob.id);
                if (attack) {
                    const elapsed = tick - attack.start;
                    if (elapsed < RETRACT) {
                        if (elapsed >= CONTACT && !attack.resolved) {
                            attack.resolved = true;
                            catchPlayer(mob, players.get(attack.id), attack, cause);
                        }
                        continue;
                    }
                    if (elapsed >= RETRACT + REST) attacks.delete(mob.id);
                }
                if (mob.getProperty(GRABBING)) mob.triggerEvent("rainbow_friends:hide");
                if (!attacks.has(mob.id) && mob.isOnGround) {
                    const next = ambush(mob, players, tick);
                    if (next) attacks.set(mob.id, next);
                }
            }
        }
        for (const id of attacks.keys()) {
            if (!loaded.has(id)) attacks.delete(id);
        }
    };
}
