/** @param {import("@minecraft/server").ItemComponentUseEvent} event */
function castWindCharge({ source, itemStack }) {
    const charge = source.dimension.spawnEntity("minecraft:wind_charge_projectile", source.getHeadLocation());
    const projectile = charge.getComponent("minecraft:projectile");
    if (!projectile) {
        charge.remove();
        return;
    }

    const { x, y, z } = source.getViewDirection();
    projectile.owner = source;
    projectile.shoot({ x: x * 1.5, y: y * 1.5, z: z * 1.5 }, { uncertainty: 0 });
    itemStack?.getComponent("minecraft:cooldown")?.startCooldown(source);
    source.playSound("random.bow");
}

/** @param {typeof import("@minecraft/server")} server */
export function registerRelics({ system, world, EquipmentSlot, GameMode, ItemStack }) {
    system.beforeEvents.startup.subscribe(({ itemComponentRegistry }) => {
        itemComponentRegistry.registerCustomComponent("harry_disease:wind_charge", { onUse: castWindCharge });
        itemComponentRegistry.registerCustomComponent("harry_disease:invoke_stone", {
            onUse({ source }) {
                const gear = source.getComponent("minecraft:equippable");
                if (gear?.getEquipment(EquipmentSlot.Mainhand)?.typeId !== "harry_disease:resurrection_stone") return;
                if (gear.getEquipment(EquipmentSlot.Offhand)) {
                    source.onScreenDisplay.setActionBar("Empty your offhand to use the Resurrection Stone.");
                    return;
                }

                // Let Minecraft handle lethal damage, effects and totem consumption.
                const totem = new ItemStack("minecraft:totem_of_undying");
                if (!gear.setEquipment(EquipmentSlot.Offhand, totem)) return;
                if (source.getGameMode() !== GameMode.Creative && !gear.setEquipment(EquipmentSlot.Mainhand)) {
                    gear.setEquipment(EquipmentSlot.Offhand);
                    return;
                }
                source.onScreenDisplay.setActionBar("The stone becomes a Totem of Undying.");
                source.playSound("random.levelup");
            },
        });
    });

    // Let the short effect expire on removal so we never clear a player's potion.
    system.runInterval(() => {
        for (const player of world.getAllPlayers()) {
            const gear = player.getComponent("minecraft:equippable");
            if (gear?.getEquipment(EquipmentSlot.Chest)?.typeId !== "harry_disease:cloak_of_invisibility") continue;
            const current = player.getEffect("minecraft:invisibility");
            if (!current || current.duration <= 10) {
                player.addEffect("minecraft:invisibility", 20, { showParticles: false });
            }
        }
    }, 10);
}
