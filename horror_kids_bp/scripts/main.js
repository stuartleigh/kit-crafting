import { system, world } from "@minecraft/server";
import { runMiddaySpawning } from "./spawning.js";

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
