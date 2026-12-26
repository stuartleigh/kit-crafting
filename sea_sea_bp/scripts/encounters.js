import { read, save, stages } from "./campaign.js";

const distance = (a, b) => Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z);
const toward = (a, b, t) => ({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t, z: a.z + (b.z - a.z) * t });
const offset = (p, angle, r, h = 0) => ({ x: p.x + r * Math.cos(angle), y: p.y + h, z: p.z + r * Math.sin(angle) });

function water(dimension, p) {
    try {
        const block = dimension.getBlock(p);
        return block?.isLiquid && block.typeId.includes("water");
    } catch {
        return false; // Beyond a loaded chunk or the build limits.
    }
}

// Start in front when possible. Test a box wide enough for even the final boss.
export function arena(player) {
    const dir = player.getViewDirection();
    const start = Math.atan2(dir.z, dir.x);
    for (const radius of [8, 5]) {
        for (const turn of [0, 1, -1, 2, -2, 3, -3, 4]) {
            const p = offset(player.location, start + turn * Math.PI / 4, radius);
            for (const h of [-1, -3, 1]) {
                const base = { x: Math.floor(p.x) + 0.5, y: Math.floor(p.y) + h, z: Math.floor(p.z) + 0.5 };
                let clear = true;
                for (const y of [1, 0, 2]) {
                    for (let x = -1; x <= 1 && clear; x++) {
                        for (let z = -1; z <= 1 && clear; z++) {
                            clear = water(player.dimension, { x: base.x + x, y: base.y + y, z: base.z + z });
                        }
                    }
                    if (!clear) break;
                }
                if (clear && visible(player.dimension, player.getHeadLocation(), { ...base, y: base.y + 1.1 })) {
                    return base;
                }
            }
        }
    }
}

function visible(dimension, a, b) {
    const d = distance(a, b);
    if (d < 0.1) return true;
    const dir = { x: (b.x - a.x) / d, y: (b.y - a.y) / d, z: (b.z - a.z) / d };
    return !dimension.getBlockFromRay(a, dir, { maxDistance: d, includeLiquidBlocks: false, includePassableBlocks: false });
}

function line(dim, a, b, fx) {
    const n = Math.ceil(distance(a, b) * 1.6);
    for (let i = 0; i < n; i++) dim.spawnParticle(fx, toward(a, b, i / n));
}

function ring(dim, center, radius, fx) {
    for (let i = 0; i < 16; i++) dim.spawnParticle(fx, offset(center, i * Math.PI / 8, radius));
}

/** @param {import("@minecraft/server").Player} player
 * @param {import("@minecraft/server").Entity} boss */
function strike(player, boss, id, aim, center, target, cause) {
    const d = distance(target, aim);
    const dim = boss.dimension;
    const pull = (force) => {
        const v = toward(target, center, force / Math.max(1, distance(center, target)));
        player.applyImpulse({ x: v.x - target.x, y: v.y - target.y, z: v.z - target.z });
    };
    const hurt = amount => player.applyDamage(amount, { cause, damagingEntity: boss });
    switch (id) {
        case "grabalita":
            line(dim, center, aim, "seasea:chain");
            if (d < 1.8) {
                pull(1.1);
                hurt(3);
            }
            break;
        case "swaptopus":
            for (let i = 0; i < 6; i++) {
                const p = offset(aim, i * Math.PI / 3, 1.6);
                line(dim, { ...p, y: p.y - 2 }, { ...p, y: p.y + 1 }, "seasea:kelp");
            }
            if (d < 2.3) {
                player.applyImpulse({ x: 0, y: 0.7, z: 0 });
                hurt(4);
            }
            break;
        case "borbalimpa":
            line(dim, center, aim, "seasea:bubble");
            if (d < 2) {
                ring(dim, target, 0.7, "seasea:bubble");
                player.addEffect("slowness", 45, { amplifier: 2, showParticles: false });
                hurt(4);
            }
            break;
        case "shampafymalimpa":
            line(dim, target, center, "seasea:star");
            if (distance(center, target) < 7) hurt(5);
            if (distance(center, target) < 14) pull(1.4);
            break;
        case "follomanta":
            for (const side of [-1, 0, 1]) {
                const angle = Math.atan2(aim.z - center.z, aim.x - center.x);
                const rock = offset(aim, angle + Math.PI / 2, side * 2.4);
                line(dim, center, rock, "seasea:lava");
                line(dim, { ...rock, y: rock.y - 2 }, { ...rock, y: rock.y + 2 }, "seasea:lava");
                if (distance(rock, target) < 1.65) hurt(6);
            }
            break;
    }
}

/** @param {import("@minecraft/server").Player} player
 * @param {import("@minecraft/server").Entity} boss */
function fight(player, boss, state, now, cause) {
    const stage = stages[state.index];
    const dim = boss.dimension;
    const pos = boss.location;
    const center = { ...pos, y: pos.y + 1.1 };
    const target = player.getHeadLocation();
    const d = distance(center, target);
    const hp = boss.getComponent("minecraft:health");
    if (!hp || hp.currentValue <= 0) return;
    const rage = hp.currentValue <= hp.effectiveMax / 2;
    if (!state.aim) {
        const step = d > 5 ? (rage ? 0.21 : 0.15) : d < 3 ? -0.08 : 0;
        const next = toward(center, target, step / Math.max(1, d));
        const base = { ...next, y: next.y - 1.1 };
        const move = step && water(dim, base) && water(dim, next);
        boss.tryTeleport(move ? base : pos, { facingLocation: target, checkForBlocks: true });
        if (now < state.due || d > 19 || !player.isInWater || !visible(dim, center, target)) return;
        state.aim = target;
        state.due = now + (rage ? 20 : 28);
        player.onScreenDisplay.setActionBar("§e" + stage.warning);
        player.playSound("random.click");
    }
    const aim = state.aim;
    if (now >= state.due) {
        if (player.isInWater && visible(dim, center, target)) strike(player, boss, stage.id, aim, center, target, cause);
        state.aim = undefined;
        state.due = now + (rage ? 24 : 40);
    } else if ((state.due - now) % 6 === 0 || state.due - now === 28 || state.due - now === 20) {
        if (state.index === 0) line(dim, center, aim, "seasea:chain");
        else if (state.index === 3) line(dim, center, target, "seasea:star");
        else ring(dim, { ...aim, y: aim.y - 0.5 }, [0, 2.3, 2, 0, 4][state.index], ["", "seasea:kelp", "seasea:bubble", "", "seasea:lava"][state.index]);
    }
}

/** @param {typeof import("@minecraft/server")} server */
export function encounters({ world, system, EntityDamageCause }) {
    const fights = new Map();
    // Keep the live ID on the diver. Retire abandoned encounters without loot.
    // A full counter stays full if the player dies, leaves or unloads the arena.
    system.runInterval(() => {
        const now = system.currentTick;
        const active = new Set();
        for (const player of world.getAllPlayers()) {
            const run = read(player);
            const stage = stages[run.stage];
            if (!stage || run.kills < stage.goal) continue;
            let boss = run.boss && world.getEntity(run.boss);
            if (boss && (boss.dimension.id !== player.dimension.id || distance(player.location, boss.location) > 40)) {
                boss.remove();
                boss = undefined;
            }
            if (!boss && run.boss) {
                delete run.boss;
                save(player, run);
            }
            if (!boss && player.isInWater && player.getComponent("minecraft:health").currentValue > 0) {
                const spawn = arena(player);
                if (!spawn) continue;
                boss = player.dimension.spawnEntity("seasea:" + stage.id, spawn);
                run.boss = boss.id;
                save(player, run);
                player.onScreenDisplay.setTitle("§c" + stage.name, { subtitle: stage.place, fadeInDuration: 5, stayDuration: 30, fadeOutDuration: 10 });
            }
            if (!boss) continue;
            active.add(boss.id);
            const current = fights.get(boss.id);
            if (!current || !current.player.isValid || !current.boss.isValid) {
                fights.set(boss.id, { player, boss, index: run.stage, due: now + 48 });
            }
        }
        for (const id of fights.keys()) if (!active.has(id)) fights.delete(id);
        for (const name of ["overworld", "nether", "the_end"]) {
            for (const boss of world.getDimension(name).getEntities({ families: ["seasea_boss"] })) {
                // Leave death animations and native core drops to the engine.
                if (!active.has(boss.id) && boss.getComponent("minecraft:health")?.currentValue > 0) boss.remove();
            }
        }
    }, 20);

    system.runInterval(() => {
        for (const state of fights.values()) {
            const { player, boss } = state;
            if (!player.isValid || !boss.isValid || player.dimension.id !== boss.dimension.id ||
                distance(player.location, boss.location) > 40 || player.getComponent("minecraft:health").currentValue <= 0) continue;
            fight(player, boss, state, system.currentTick, EntityDamageCause.entityAttack);
        }
    }, 2);
}
