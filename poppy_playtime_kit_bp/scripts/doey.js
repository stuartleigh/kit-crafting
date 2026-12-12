import { world } from "@minecraft/server";
import { slideUnderDoor } from "./hat_trick.js";

world.afterEvents.dataDrivenEntityTrigger.subscribe(({entity}) => slideUnderDoor(entity), {
    entityTypes: ["poppy_playtime_kit:friendly_doey"],
    eventTypes: ["poppy_playtime_kit:slide"],
});
