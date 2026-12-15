import { system, world } from "@minecraft/server";
import "./doey.js";
import { startGulp } from "./gulp.js";
import { checkDogDayEgg, hangDogDay } from "./dogday.js";
import { wakeToy } from "./factory.js";

system.beforeEvents.startup.subscribe(({ blockComponentRegistry }) => {
    blockComponentRegistry.registerCustomComponent("poppy_playtime_kit:wake_toy", {
        onTick: wakeToy,
    });
});

world.beforeEvents.playerInteractWithBlock.subscribe(event => {
    if (!checkDogDayEgg(event) || !event.isFirstEvent) return;
    const player = event.player;
    system.run(() => {
        if (player.isValid) player.onScreenDisplay.setActionBar("DogDay needs a ceiling! Try a room 5 to 12 blocks high.");
    });
});

world.afterEvents.entitySpawn.subscribe(({ entity }) => {
    if (entity.typeId === "poppy_playtime_kit:dogday") hangDogDay(entity);
});

world.afterEvents.entityHurt.subscribe(event => {
    const cat = event.damageSource.damagingEntity;
    if (cat?.typeId === "poppy_playtime_kit:catnap" && cat.isValid &&
        event.damageSource.cause === "entityAttack" && event.damage > 0) {
        cat.playAnimation("animation.poppy_playtime_kit.catnap.nibble");
        return;
    }
    startGulp(event, callback => system.runTimeout(callback, 1));
}, { entityTypes: ["minecraft:player"] });
