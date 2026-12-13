import { system, world } from "@minecraft/server";
import "./doey.js";
import { startGulp } from "./gulp.js";
import { wakeToy } from "./factory.js";

system.beforeEvents.startup.subscribe(({ blockComponentRegistry }) => {
    blockComponentRegistry.registerCustomComponent("poppy_playtime_kit:wake_toy", {
        onTick: wakeToy,
    });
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
