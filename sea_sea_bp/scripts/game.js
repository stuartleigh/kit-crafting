import { countFish, fish, stages, victory } from "./campaign.js";
import { fire, giveKit, refresh } from "./equipment.js";
import { waves } from "./waves.js";
import { encounters } from "./encounters.js";

/** @param {typeof import("@minecraft/server")} server */
export function registerSeaSea(server) {
    const { system, world } = server;
    // Let spawn hints override the regular progress bar on the same tick.
    system.runInterval(() => {
        for (const player of world.getAllPlayers()) refresh(player, server);
    }, 20);
    const intercept = waves(server);
    system.beforeEvents.startup.subscribe(({ itemComponentRegistry }) => {
        itemComponentRegistry.registerCustomComponent("seasea:shoot", {
            onUse: event => fire(event, server, intercept),
        });
    });

    world.afterEvents.playerSpawn.subscribe(({ player }) => giveKit(player, server));

    world.afterEvents.entityDie.subscribe(({ deadEntity, damageSource }) => {
        const killer = damageSource.damagingEntity;
        if (fish.has(deadEntity.typeId) && killer?.typeId === "minecraft:player") countFish(killer);
        if (stages.some(stage => deadEntity.typeId === "seasea:" + stage.id)) {
            for (const player of world.getAllPlayers()) victory(player, deadEntity, world.getAbsoluteTime());
        }
    });
    encounters(server);
}
