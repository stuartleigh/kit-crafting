const GREEN = "rainbow_friends:green";
const EXTENSION = "rainbow_friends:reach";
const REACH = 2;
const SQUEEZE = 14, RELEASE = 25, COOLDOWN = 60; // ticks

function alive(entity) {
    return entity.isValid && entity.getComponent("minecraft:health")?.currentValue > 0;
}

function distance(a, b) {
    return Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
}

// Check the path of the arms, regardless of which way Green is facing.
function unobstructed(mob, player) {
    const a = mob.location, b = player.location;
    const length = distance(a, b);
    if (length < 0.01) return true;
    const direction = { x: (b.x-a.x)/length, y: (b.y-a.y)/length, z: (b.z-a.z)/length };
    return !mob.dimension.getBlockFromRay({ ...a, y: a.y + 0.9 }, direction, {
        maxDistance: length, includeLiquidBlocks: false, includePassableBlocks: false,
    });
}

// Restrain movement only while held. Leave the camera, attacks and permissions alone.
function restrain(entity, anchor) {
    const drift = distance(entity.location, anchor);
    if (drift > 0.75) return false;
    if (drift > 0.06 && !entity.tryTeleport(anchor, { checkForBlocks: true, keepVelocity: false })) {
        return false;
    }
    entity.clearVelocity();
    return true;
}

function hold(mob, player, grab, tick, cause) {
    const elapsed = tick - grab.start;
    if (elapsed >= RELEASE || distance(mob.location, player.location) > REACH + 0.75) return false;
    if (!unobstructed(mob, player)) return false;
    if (!restrain(mob, grab.origin) || !restrain(player, grab.anchor)) return false;
    mob.setRotation({ x: 0, y: grab.yaw });
    if (elapsed >= SQUEEZE && !grab.squeezed) {
        grab.squeezed = true;
        player.applyDamage(6, { cause, damagingEntity: mob });
    }
    return true;
}

export function createGrabTracker() {
    const grabs = new Map();
    const cooldowns = new Map();

    return function tickGrabs(world, tick, cause) {
        // Only an active grip needs per-tick movement checks.
        if (!grabs.size && tick % 3 !== 0) return;
        for (const [id, until] of cooldowns) {
            if (tick >= until) cooldowns.delete(id);
        }
        const dimensions = new Map(), players = new Map();
        const peaceful = world.getDifficulty() === "Peaceful";
        for (const player of world.getAllPlayers()) {
            dimensions.set(player.dimension.id, player.dimension);
            if (!peaceful && alive(player) && ["Survival", "Adventure"].includes(player.getGameMode())
                && !player.getComponent("minecraft:riding")) players.set(player.id, player);
        }

        // Resolve existing holds first so two Greens can never pin the same player.
        const free = [];
        const loaded = new Set();
        for (const dimension of dimensions.values()) {
            for (const mob of dimension.getEntities({ type: GREEN })) {
                if (!alive(mob)) continue;
                loaded.add(mob.id);
                const grab = grabs.get(mob.id);
                if (grab) {
                    const player = players.get(grab.id);
                    if (player?.dimension.id === dimension.id && hold(mob, player, grab, tick, cause)) {
                        players.delete(grab.id);
                        continue;
                    }
                    grabs.delete(mob.id);
                    cooldowns.set(mob.id, tick + COOLDOWN);
                    cooldowns.set(grab.id, tick + COOLDOWN);
                }
                // A saved pose must never keep a player captive after reloading.
                if (mob.getProperty(EXTENSION)) mob.setProperty(EXTENSION, 0);
                if (!cooldowns.has(mob.id)) free.push(mob);
            }
        }
        for (const [id, grab] of grabs) {
            if (!loaded.has(id)) {
                cooldowns.set(grab.id, tick + COOLDOWN);
                grabs.delete(id);
            }
        }

        for (const mob of free) {
            let target, nearest = REACH;
            for (const player of players.values()) {
                if (player.dimension.id !== mob.dimension.id || cooldowns.has(player.id)) continue;
                const d = distance(mob.location, player.location);
                if (d <= nearest && unobstructed(mob, player)) {
                    target = player;
                    nearest = d;
                }
            }
            if (!target) continue;
            const origin = mob.location, anchor = target.location;
            const dx = anchor.x - origin.x, dz = anchor.z - origin.z;
            const yaw = Math.atan2(-dx, dz) * 180 / Math.PI;
            grabs.set(mob.id, { id: target.id, origin, anchor, yaw, start: tick });
            players.delete(target.id);
            mob.setRotation({ x: 0, y: yaw });
            mob.setProperty(EXTENSION, Math.max(0.6, Math.hypot(dx, dz)));
        }
    };
}
