import { system, world } from "@minecraft/server";
import { onBlanternImpact } from "./blantern.js";
import { runMiddaySpawning } from "./spawning.js";

world.afterEvents.projectileHitBlock.subscribe(onBlanternImpact);
world.afterEvents.projectileHitEntity.subscribe(onBlanternImpact);

let reportedError;
system.runInterval(() => {
    try {
        runMiddaySpawning(world);
    } catch (error) {
        const message = String(error);
        if (message !== reportedError) {
            console.warn(`[Horror Kids] Midday spawning failed: ${message}`);
            reportedError = message;
        }
    }
}, 20);
