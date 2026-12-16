import { MolangVariableMap, Potions, system, world } from "@minecraft/server";
import { startBrewing } from "./brewing.js";
import { checkContents, checkLanding, clearBrew } from "./cauldrons.js";

let lastError;
function report(error) {
    // Avoid repeating the same error every second for every witch.
    const message = String(error);
    if (message !== lastError) {
        console.warn(`[Folklore Legends] Cuca brewing failed: ${message}`);
        lastError = message;
    }
}

function brewNearby(cuca) {
    const pour = startBrewing(cuca, { Potions, MolangVariableMap, world });
    if (pour) {
        system.runTimeout(() => {
            try {
                pour();
            } catch (error) {
                report(error);
            }
        }, 10);
    }
}

system.runInterval(() => {
    for (const name of ["overworld", "nether", "the_end"]) {
        const dimension = world.getDimension(name);
        for (const cuca of dimension.getEntities({ type: "folklore_legends:cuca" })) {
            try {
                brewNearby(cuca);
            } catch (error) {
                report(error);
            }
        }
    }
}, 20);

const occupants = new Map();
system.runInterval(() => {
    for (const player of world.getAllPlayers()) {
        try {
            checkLanding(world, player, occupants);
        } catch (error) {
            report(error);
        }
    }
}, 2);

world.afterEvents.playerLeave.subscribe(({ playerId }) => occupants.delete(playerId));
world.afterEvents.playerInteractWithBlock.subscribe(({ block }) => checkContents(world, block));
world.afterEvents.playerBreakBlock.subscribe(({ block, brokenBlockPermutation }) => {
    if (brokenBlockPermutation.type.id === "minecraft:cauldron") clearBrew(world, block);
});
world.afterEvents.blockExplode.subscribe(({ block, explodedBlockPermutation }) => {
    if (explodedBlockPermutation.type.id === "minecraft:cauldron") clearBrew(world, block);
});
world.afterEvents.playerPlaceBlock.subscribe(({ block }) => {
    if (block.typeId === "minecraft:cauldron") clearBrew(world, block);
});
