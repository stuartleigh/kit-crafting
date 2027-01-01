import { EntityDamageCause, system, world } from "@minecraft/server";
import { createGrabTracker } from "./green.js";
import { createPounceTracker } from "./orange.js";
import { createVentTracker } from "./purple.js";

const tickGrabs = createGrabTracker();
system.runInterval(() => tickGrabs(world, system.currentTick, EntityDamageCause.entityAttack), 1);

const tickPounces = createPounceTracker();
system.runInterval(() => tickPounces(world, system.currentTick, EntityDamageCause.entityAttack), 2);

const tickVents = createVentTracker();
system.runInterval(() => tickVents(world, system.currentTick, EntityDamageCause.entityAttack), 1);
