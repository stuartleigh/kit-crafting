import { damage, gun, helmet, progress, read, save, stages } from "./campaign.js";

function findSlot(bag, id) {
    for (let i = 0; i < bag.size; i++) {
        if (bag.getItem(i)?.typeId === id) return i;
    }
    return -1;
}

function tune(stack, tier) {
    stack.nameTag = "§bBubble Gun §fMk " + (tier + 1);
    stack.setLore(["§7" + damage[tier] + " damage  •  Unlimited bubbles",
        tier ? "§e" + stages[tier - 1].core + " Core" : "§eCollect boss cores to upgrade"]);
    return stack;
}

/** @param {import("@minecraft/server").Player} player
 * @param {typeof import("@minecraft/server")} server */
export function giveKit(player, { ItemStack, EquipmentSlot }) {
    const bag = player.getComponent("minecraft:inventory").container;
    const gear = player.getComponent("minecraft:equippable");
    const head = gear.getEquipment(EquipmentSlot.Head);
    const run = read(player);
    function give(id) {
        const stack = new ItemStack(id);
        stack.keepOnDeath = true;
        if (id === helmet && !head && gear.setEquipment(EquipmentSlot.Head, stack)) return;
        const extra = bag.addItem(id === gun ? tune(stack, run.tier) : stack);
        if (extra) player.dimension.spawnItem(extra, player.location);
    }
    if (findSlot(bag, gun) < 0) give(gun);
    if (head?.typeId !== helmet && findSlot(bag, helmet) < 0) give(helmet);
    if (!player.getDynamicProperty("seasea:run")) {
        save(player, run);
        player.sendMessage("§bSea Sea §f• Wear the Diving Helmet. Use the Bubble Gun on Sea Sea monsters or fish. Shoot incoming pearls to pop them! Defeat five bosses!");
        if (head && head.typeId !== helmet) player.sendMessage("Your helmet slot was full. Equip the Diving Helmet before diving.");
    }
    player.onScreenDisplay.setActionBar(progress(run));
}

/** @param {import("@minecraft/server").Player} player
 * @param {typeof import("@minecraft/server")} server */
export function refresh(player, { EquipmentSlot, world }) {
    const gear = player.getComponent("minecraft:equippable");
    if (gear.getEquipment(EquipmentSlot.Head)?.typeId === helmet) {
        player.addEffect("water_breathing", 80, { showParticles: false });
    }
    const run = read(player);
    if (run.stage > run.tier) {
        const bag = player.getComponent("minecraft:inventory").container;
        const slot = findSlot(bag, gun);
        if (slot < 0) return;
        for (let i = run.stage - 1; i >= run.tier; i--) {
            const core = findSlot(bag, "seasea:" + stages[i].id + "_core");
            if (core < 0) continue;
            bag.setItem(core);
            upgrade(player, run, bag, slot, i + 1);
            break;
        }
    }
    if (!run.boss && gear.getEquipment(EquipmentSlot.Mainhand)?.typeId === gun) {
        const prompt = run.stage <= run.tier ? "" : world.getAbsoluteTime() >= run.recoverAt
            ? "  §eLost core? Sneak + use to recover" : "  §ePick up the core";
        player.onScreenDisplay.setActionBar(progress(run) + prompt);
    }
}

function upgrade(player, run, bag, slot, tier) {
    bag.setItem(slot, tune(bag.getItem(slot), tier));
    run.tier = tier;
    if (tier === run.stage) delete run.recoverAt;
    save(player, run);
    player.playSound("random.orb");
    player.sendMessage("§e" + stages[tier - 1].core + " Core fitted! §bBubble Gun Mk " + (tier + 1) + " §f• " + damage[tier] + " damage");
}

/** @param {import("@minecraft/server").ItemComponentUseEvent} event
 * @param {typeof import("@minecraft/server")} server */
export function fire({ source, itemStack }, { EntityDamageCause, world }, intercept) {
    const run = read(source);
    if (source.isSneaking && run.stage > run.tier && world.getAbsoluteTime() >= run.recoverAt) {
        const bag = source.getComponent("minecraft:inventory").container;
        upgrade(source, run, bag, source.selectedSlotIndex, run.stage);
        return;
    }
    itemStack?.getComponent("minecraft:cooldown")?.startCooldown(source);
    const options = { maxDistance: 28, includeLiquidBlocks: false, includePassableBlocks: false };
    const origin = source.getHeadLocation();
    const dir = source.getViewDirection();
    const block = source.getBlockFromViewDirection(options);
    const end = block ? Math.hypot(...["x", "y", "z"].map(axis =>
        block.block.location[axis] + block.faceLocation[axis] - origin[axis])) : options.maxDistance;
    const hit = source.getEntitiesFromViewDirection(options)
        .filter(({ entity, distance }) => distance <= end && entity.typeId !== "minecraft:player" && entity.hasComponent("minecraft:health"))
        .sort((a, b) => a.distance - b.distance)[0];
    const limit = hit?.distance ?? end;
    const pearl = intercept(source.dimension, origin, dir, limit);
    const length = pearl ?? limit;
    for (let t = 0.65; t < length; t += 0.75) {
        source.dimension.spawnParticle("seasea:bubble", { x: origin.x + dir.x * t, y: origin.y + dir.y * t, z: origin.z + dir.z * t });
    }
    source.playSound("seasea.pop", { pitch: 1 + run.tier * 0.08 });
    if (pearl === undefined) hit?.entity.applyDamage(damage[run.tier], { cause: EntityDamageCause.entityAttack, damagingEntity: source });
}
