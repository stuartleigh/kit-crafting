import { read, stages } from "./campaign.js";
import { distance, offset, toward, visible, water } from "./ocean.js";

const tag = "seasea_wave";
const alive = entity => entity.isValid && entity.getComponent("minecraft:health")?.currentValue > 0;
const chest = player => toward(player.location, player.getHeadLocation(), 0.6);

function entry(player, index) {
    const dir = player.getViewDirection();
    const angle = Math.atan2(dir.z, dir.x) + (index % 2 ? -0.65 : 0.65);
    for (const turn of [0, 1.5, -1.5, 3]) {
        const p = offset(player.location, angle + turn, 9 + index % 3);
        for (const h of [0, -1, 1, -2]) {
            const base = { ...p, y: Math.floor(p.y) + h };
            if (water(player.dimension, base) && water(player.dimension, { ...base, y: base.y + 1 }) &&
                visible(player.dimension, player.getHeadLocation(), { ...base, y: base.y + 0.5 })) return base;
        }
    }
}

// A dash keeps its initial heading even if the diver dodges.
function direction(from, to) {
    const d = Math.max(0.01, distance(from, to));
    return { x: (to.x-from.x)/d, y: (to.y-from.y)/d, z: (to.z-from.z)/d };
}
function advance(p, v, amount) {
    return { x: p.x + v.x*amount, y: p.y + v.y*amount, z: p.z + v.z*amount };
}

function swim(state, now, pearls, cause) {
    const { mob, player, born, stage } = state;
    const dim = mob.dimension;
    const pos = mob.location;
    const center = { ...pos, y: pos.y + 0.5 };
    const target = chest(player);
    const d = distance(center, target);
    if (d < 1.15 && visible(dim, center, target)) {
        player.applyDamage(2, { cause, damagingEntity: mob });
        dim.spawnParticle("seasea:bubble", center);
        mob.remove();
        return;
    }

    const age = now - born;
    const t = age / 20;
    let heading = direction(center, target);
    let step = 0.17, bob = 0;
    switch (mob.typeId) {
        case "seasea:puffer":
            bob = 0.09 * Math.cos(t * 2.7);
            break;
        case "seasea:jelly":
            step = 0.12 * (1 + 0.42 * Math.cos(t * 4));
            bob = 0.17 * Math.cos(t * 2);
            break;
        case "seasea:snapper":
            if (d < 5 && !state.dash && age >= state.ready) {
                state.dash = heading;
                state.ready = age + 42;
            }
            if (age >= state.ready - 24) state.dash = undefined;
            step = state.dash ? 0.62 : 0.23;
            break;
        case "seasea:eel": {
            const phase = age % 36;
            if (phase < 14) {
                step = 0.09;
                bob = 0.19 * Math.cos(t * 10);
            } else if (phase < 26) {
                state.dash ??= heading;
                step = 0.72;
            } else {
                state.dash = undefined;
                step = 0.16;
            }
            break;
        }
        case "seasea:crab": {
            const hp = mob.getComponent("minecraft:health");
            const pace = hp.currentValue < hp.effectiveMax ? 1.5 : 1;
            bob = Math.sin(t * 4) * 0.23 * pace;
            step = 0.16 * pace;
            break;
        }
        case "seasea:angler":
            if (age >= 30 && !state.fired) {
                step = 0;
                if (age < 46) {
                    if (age % 4 === 0) dim.spawnParticle("seasea:pearl", { ...center, y: center.y + 0.8 });
                } else {
                    pearls.add({ dim, player, stage, mob, pos: center, heading, expires: now + 120 });
                    state.fired = true;
                }
            } else bob = 0.05 * Math.cos(2 * t);
            break;
    }
    heading = state.dash ?? heading;
    const next = advance(pos, heading, step * (1 + stage * 0.055));
    next.y += bob;
    if (!water(dim, next) || !water(dim, { ...next, y: next.y + 0.85 })) {
        next.y = pos.y;
        if (!water(dim, next) || !water(dim, { ...next, y: next.y + 0.85 })) return;
    }
    mob.tryTeleport(next, { facingLocation: advance(center, heading, 3), checkForBlocks: true });
}

function validTarget(player, stage) {
    if (!alive(player) || !player.isInWater) return false;
    const run = read(player);
    // After victory only manually spawned creatures can still practice with the diver.
    return run.stage === stage && (stage === stages.length || run.kills < stages[stage].goal);
}

/** @param {typeof import("@minecraft/server")} server */
export function waves({ system, world, GameMode, EntityDamageCause }) {
    const schools = new Map();
    const swimmers = new Map();
    const pearls = new Set();

    // Rebuild only the current school after a reload. Tagged stragglers
    // from an unloaded chunk must never turn into a second wave.
    system.runInterval(() => {
        const now = system.currentTick;
        const divers = world.getAllPlayers().filter(p => alive(p) && p.isInWater && p.getGameMode() !== GameMode.Spectator);
        for (const [id, school] of schools) {
            if (!divers.some(p => p.id === id) || !validTarget(school.player, school.stage)) schools.delete(id);
        }
        for (const player of divers) {
            const run = read(player);
            const stage = stages[run.stage];
            if (!stage || run.kills >= stage.goal) continue;
            let school = schools.get(player.id);
            if (!school) {
                school = { stage: run.stage, player, next: now + 40, index: 0 };
                schools.set(player.id, school);
            }
            const count = [...swimmers.values()].filter(s => s.player.id === player.id).length;
            if (now < school.next || count >= 3) continue;
            const spot = entry(player, school.index);
            if (!spot) continue;
            const kind = stage.pool[school.index % stage.pool.length];
            const mob = player.dimension.spawnEntity("seasea:" + kind, spot);
            mob.addTag(tag);
            swimmers.set(mob.id, { mob, player, born: now, stage: run.stage, ready: 0 });
            school.index++;
            school.next = now + [80, 80, 60, 60, 40][run.stage];
        }
        for (const name of ["overworld", "nether", "the_end"]) {
            const dim = world.getDimension(name);
            for (const mob of dim.getEntities({ families: ["seasea_enemy"] })) {
                if (swimmers.has(mob.id) || !alive(mob)) continue;
                if (mob.hasTag(tag)) {
                    mob.remove();
                    continue;
                }
                if (!water(dim, mob.location)) continue;
                // Creative eggs and summons can also be used to practice.
                const player = divers.filter(p => p.dimension.id === dim.id && validTarget(p, read(p).stage) &&
                    distance(p.location, mob.location) < 24)
                    .sort((a,b) => distance(a.location,mob.location) - distance(b.location,mob.location))[0];
                if (player) swimmers.set(mob.id, { mob, player, born: now, stage: read(player).stage, ready: 0 });
            }
        }
    }, 20);

    system.runInterval(() => {
        const now = system.currentTick;
        for (const [id, state] of swimmers) {
            const { mob, player, stage, born } = state;
            if (!alive(mob)) {
                swimmers.delete(id);
                continue;
            }
            if (!validTarget(player, stage) || player.getGameMode() === GameMode.Spectator || mob.dimension.id !== player.dimension.id ||
                distance(mob.location, player.location) > 30 || now - born > 600) {
                if (mob.hasTag(tag)) mob.remove();
                swimmers.delete(id);
                continue;
            }
            swim(state, now, pearls, EntityDamageCause.entityAttack);
        }
        for (const pearl of pearls) {
            const { player, stage, dim, mob, pos, heading } = pearl;
            const next = advance(pos, heading, 0.38);
            if (now >= pearl.expires || !validTarget(player, stage) || player.getGameMode() === GameMode.Spectator || player.dimension.id !== dim.id ||
                !water(dim, next) || !visible(dim, pos, next)) {
                pearls.delete(pearl);
                continue;
            }
            pearl.pos = next;
            dim.spawnParticle("seasea:pearl", next);
            if (distance(next, chest(player)) < 0.85 && visible(dim, next, chest(player))) {
                player.applyDamage(3, { cause: EntityDamageCause.magic, damagingEntity: mob.isValid ? mob : undefined });
                pearls.delete(pearl);
            }
        }
    }, 2);

    // The first pearl along the unobstructed part of a shot absorbs it.
    return function intercept(dim, origin, dir, limit) {
        let nearest;
        for (const pearl of pearls) {
            if (pearl.dim.id !== dim.id) continue;
            const p = pearl.pos;
            const t = (p.x-origin.x)*dir.x + (p.y-origin.y)*dir.y + (p.z-origin.z)*dir.z;
            if (t > 0 && t < limit && distance(advance(origin, dir, t), p) < 0.7) {
                nearest = pearl;
                limit = t;
            }
        }
        if (!nearest) return;
        pearls.delete(nearest);
        dim.spawnParticle("seasea:bubble", nearest.pos);
        return limit;
    };
}
