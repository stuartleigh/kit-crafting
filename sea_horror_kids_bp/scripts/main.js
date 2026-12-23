import { system, world } from "@minecraft/server";
import { tickChains } from "./chains.js";

system.runInterval(() => tickChains(world, system.currentTick), 1);
