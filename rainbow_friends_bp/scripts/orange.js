const ORANGE = "rainbow_friends:orange";
const POUNCING = "rainbow_friends:pouncing";
const RANGE = 4, REACH = 1.8;
const LAUNCH = 6, BITE = 14, LAND = 20, REST = 40; // ticks from the start, then recovery time

function alive(entity) {
    return entity.isValid && entity.getComponent("minecraft:health")?.currentValue > 0;
}

function canReach(mob, player, range) {
    const a = mob.location, b = player.location;
    const dx = b.x-a.x, dy = b.y-a.y, dz = b.z-a.z;
    const d = Math.hypot(dx, dy, dz);
    if (d > range || Math.abs(dy) > 1.5) return false;
    if (d < 0.01) return true;
    return !mob.dimension.getBlockFromRay({ ...a, y: a.y+0.95 },
        { x: dx/d, y: dy/d, z: dz/d },
        { maxDistance: d, includePassableBlocks: false, includeLiquidBlocks: false });
}

function prepare(mob, players, tick) {
    if (!mob.isOnGround || mob.isInWater) return;
    let jump, nearest = RANGE;
    for (const player of players.values()) {
        if (player.dimension.id !== mob.dimension.id || !canReach(mob, player, nearest)) continue;
        const a = mob.location, b = player.location;
        const dx = b.x-a.x, dz = b.z-a.z;
        const yaw = Math.atan2(-dx, dz);
        nearest = Math.hypot(dx, b.y-a.y, dz);
        // Commit to the original direction. A side step can evade the bite.
        jump = { start: tick, id: player.id, yaw: yaw*180/Math.PI,
            x: -Math.sin(yaw), z: Math.cos(yaw), distance: Math.hypot(dx, dz) };
    }
    return jump;
}

function advance(mob, target, jump, elapsed, cause) {
    if (!target || target.dimension.id !== mob.dimension.id || elapsed >= LAND) return false;
    mob.setRotation({ x: 0, y: jump.yaw });
    if (!jump.launched) {
        if (!mob.isOnGround || mob.isInWater || !canReach(mob, target, RANGE)) return false;
        mob.clearVelocity();
        if (elapsed >= LAUNCH) {
            jump.launched = true;
            // Leave room for the snout. Use one impulse so gravity and blocks control the landing.
            const speed = Math.max(0, jump.distance-1) / 5.2;
            mob.applyImpulse({ x: jump.x*speed, y: 0.36, z: jump.z*speed });
        }
    }
    if (elapsed >= BITE && !jump.bit) {
        jump.bit = true;
        if (!canReach(mob, target, REACH)) return true;
        const dx = target.location.x-mob.location.x, dz = target.location.z-mob.location.z;
        const forward = dx*jump.x + dz*jump.z;
        const sideways = Math.abs(dx*jump.z - dz*jump.x);
        if (forward >= -0.25 && sideways <= 0.8) {
            target.applyDamage(10, { cause, damagingEntity: mob });
        }
    }
    return true;
}

export function createPounceTracker() {
    const jumps = new Map(), resting = new Map();
    return function tickPounces(world, tick, cause) {
        const dimensions = new Map(), players = new Map();
        const peaceful = world.getDifficulty() === "Peaceful";
        for (const p of world.getAllPlayers()) {
            dimensions.set(p.dimension.id, p.dimension);
            if (!peaceful && alive(p) && ["Survival", "Adventure"].includes(p.getGameMode())) {
                players.set(p.id, p);
            }
        }
        for (const [id, until] of resting) {
            if (tick >= until) resting.delete(id);
        }
        const loaded = new Set();
        for (const dim of dimensions.values()) {
            for (const mob of dim.getEntities({ type: ORANGE })) {
                if (!alive(mob)) continue;
                loaded.add(mob.id);
                let jump = jumps.get(mob.id);
                if (!jump && !resting.has(mob.id)) {
                    jump = prepare(mob, players, tick);
                    if (jump) {
                        jumps.set(mob.id, jump);
                        mob.setProperty(POUNCING, true);
                    }
                }
                if (jump) {
                    if (advance(mob, players.get(jump.id), jump, tick-jump.start, cause)) continue;
                    jumps.delete(mob.id);
                    resting.set(mob.id, tick + REST);
                }
                if (mob.getProperty(POUNCING)) mob.setProperty(POUNCING, false);
            }
        }
        for (const id of jumps.keys()) {
            if (!loaded.has(id)) jumps.delete(id);
        }
    };
}
