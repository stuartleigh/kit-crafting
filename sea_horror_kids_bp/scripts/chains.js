export const GRABANEETA = "sea_horror_kids:grabaneeta_fabaneeta";
const HOLD = "sea_horror_kids:hold";
const MOTION = "sea_horror_kids:motion";
const SPEED = 0.55; // Blocks per tick, before water drag.
const REACH = 2.1;
const RANGE = 32;

function alive(entity) {
    return entity.isValid && entity.getComponent("minecraft:health")?.currentValue > 0;
}

function distance(a, b) {
    return Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
}

function motion(mob, state) {
    if (mob.getProperty(MOTION) !== state) mob.setProperty(MOTION, state);
}

function chest(entity) {
    const p = entity.location;
    return { ...p, y: p.y + 0.6 };
}

function nearest(mob, swimmers) {
    const from = chest(mob);
    let target, best = RANGE;
    for (const player of swimmers.values()) {
        if (!player.isInWater || player.getComponent("minecraft:riding")) continue;
        const to = chest(player);
        const d = distance(from, to);
        if (d > best) continue;
        if (d > 0.1) {
            const ray = { x: (to.x-from.x)/d, y: (to.y-from.y)/d, z: (to.z-from.z)/d };
            if (mob.dimension.getBlockFromRay(from, ray, {
                maxDistance: d, includeLiquidBlocks: false, includePassableBlocks: false,
            })) continue;
        }
        target = player;
        best = d;
    }
    return target;
}

function drawChain(mob, player, tick) {
    const start = chest(mob), end = chest(player);
    const link = p => mob.dimension.spawnParticle("sea_horror_kids:red_link", p);
    const steps = Math.min(12, Math.ceil(distance(start, end) / 0.23));
    for (let i = 1; i < steps; i++) {
        const t = i / steps;
        link({ x: start.x + t*(end.x-start.x), y: start.y + t*(end.y-start.y),
               z: start.z + t*(end.z-start.z) });
    }
    // Two crossed loops around the captive. The short-lived links disappear
    // on their own when the captor dies, even if a chunk unloads.
    for (let i = 0; i < 12; i++) {
        const a = i * Math.PI / 6 + tick * 0.01;
        for (const side of [-1, 1]) {
            link({ x: end.x + 0.46*Math.cos(a), y: end.y + side*0.32*Math.cos(a),
                   z: end.z + 0.46*Math.sin(a) });
        }
    }
}

function hold(mob, player, anchor, tick, caught = false) {
    motion(mob, "hold");
    mob.clearVelocity();
    player.clearVelocity();
    // Leave camera and attack inputs alone. Never install a persistent player
    // restriction, and never pull someone into a newly placed solid block.
    if (distance(player.location, anchor) > 0.06) {
        const restored = player.tryTeleport(anchor, { checkForBlocks: true, keepVelocity: false });
        if (!restored && distance(player.location, mob.location) <= REACH + 0.5) {
            // Re-anchor beside the obstruction if the original space filled up.
            mob.setDynamicProperty(HOLD, JSON.stringify({ id: player.id, anchor: player.location }));
        }
    }
    if (caught || tick % 40 === 0) {
        player.onScreenDisplay.setActionBar("§cChained! §fKill Grabaneeta Fabaneeta to break free.");
    }
    if (caught || tick % 5 === 0) drawChain(mob, player, tick);
}

function hunt(mob, swimmers, tick) {
    const player = mob.isInWater && nearest(mob, swimmers);
    if (!player) {
        motion(mob, "idle");
        if (mob.isInWater) mob.clearVelocity();
        return;
    }
    const p = player.location, m = mob.location;
    const dx = p.x-m.x, dy = p.y-m.y, dz = p.z-m.z;
    const d = Math.hypot(dx, dy, dz);
    mob.setRotation({ x: 0, y: Math.atan2(-dx, dz) * 180 / Math.PI });
    if (d <= REACH) {
        swimmers.delete(player.id);
        mob.setDynamicProperty(HOLD, JSON.stringify({ id: player.id, anchor: p }));
        hold(mob, player, p, tick, true);
        return;
    }
    motion(mob, "rush");
    mob.clearVelocity();
    mob.applyImpulse({ x: SPEED*dx/d, y: SPEED*dy/d, z: SPEED*dz/d });
}

export function tickChains(world, tick) {
    const dimensions = new Map();
    const online = new Map();
    for (const p of world.getAllPlayers()) {
        online.set(p.id, p);
        dimensions.set(p.dimension.id, p.dimension);
    }
    for (const dimension of dimensions.values()) {
        const mobs = dimension.getEntities({ type: GRABANEETA }).filter(alive);
        if (!mobs.length) continue;
        const swimmers = new Map();
        if (world.getDifficulty() !== "Peaceful") {
            for (const p of online.values()) {
                if (p.dimension.id !== dimension.id) continue;
                if (alive(p) && ["Survival", "Adventure"].includes(p.getGameMode())) swimmers.set(p.id, p);
            }
        }
        // Resolve existing holds first, even if another monster is closer now.
        // Only a living captor can enforce a hold. No elapsed-time, water or
        // distance check can break it once a swimmer has been caught.
        const hunting = [];
        for (const mob of mobs) {
            const saved = mob.getDynamicProperty(HOLD);
            if (saved) {
                const { id, anchor } = JSON.parse(saved);
                // Keep the bond on the mob while a swimmer reconnects.
                if (!online.has(id)) continue;
                const player = swimmers.get(id);
                if (player) {
                    swimmers.delete(id);
                    hold(mob, player, anchor, tick);
                    continue;
                }
                mob.setDynamicProperty(HOLD, undefined);
            }
            hunting.push(mob);
        }
        for (const mob of hunting) hunt(mob, swimmers, tick);
    }
}
