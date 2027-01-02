import { BlockPermutation, GameMode, ItemStack, Player, system, world } from "@minecraft/server";
import { distance, extendVein, fits, floor, hazard, inReach, inspect, key, mineable, offset,
  ore, orePath, pathTo, standing, tunnel } from "./mine.js";

const WORKER = "pit_crew:copperback";
const PICK = "minecraft:iron_pickaxe";
const POSE = "pit_crew:pose";
const jobs = new Map();
const bag = e => e.getComponent("minecraft:inventory").container;
const bond = e => e.getComponent("minecraft:tameable");
const owns = (player, worker) => bond(worker).tamedToPlayerId === player.id;
const tell = (p, message) => p.onScreenDisplay.setActionBar("§6Copperback §f· " + message);
const canWork = p => [GameMode.Survival, GameMode.Creative].includes(p.getGameMode())
  && world.gameRules.mobGriefing && world.gameRules.doTileDrops;

function reader(dimension) {
  return p => {
    try { return dimension.getBlock(p); }
    catch { return undefined; } // unloaded chunk or world boundary
  };
}

function follow(worker) {
  jobs.delete(worker.id);
  worker.setProperty(POSE, "idle");
  worker.triggerEvent("pit_crew:follow");
}

function recruit(p, target) {
  const slot = bag(p).getSlot(p.selectedSlotIndex);
  if (slot.getItem()?.typeId !== PICK || ![GameMode.Survival, GameMode.Creative].includes(p.getGameMode())) return;
  const worker = p.dimension.spawnEntity(WORKER, target.location);
  if (!bond(worker).tame(p)) {
    worker.remove();
    return;
  }
  target.remove();
  if (p.getGameMode() === GameMode.Survival) slot.setItem(undefined);
  p.playSound("random.levelup");
  tell(p, "Joined! Use an empty hand on stone or ore.");
}

function unload(p, worker) {
  const chest = bag(worker);
  const inventory = bag(p);
  for (let i = 0; i < chest.size; i++) {
    const stack = chest.getItem(i);
    if (stack) chest.setItem(i, inventory.addItem(stack));
  }
  tell(p, chest.emptySlotsCount === chest.size ? "Backpack emptied" : "Make more room in your inventory");
}

world.beforeEvents.playerInteractWithEntity.subscribe(event => {
  const { player: p, target, itemStack } = event;
  const convert = target.typeId === "minecraft:creeper" && itemStack?.typeId === PICK;
  if (!convert && target.typeId !== WORKER) return;
  const crouch = p.isSneaking;
  // Leave the native chest interaction intact. A pickaxe also offers a
  // one-click transfer for touch controls, including during a dig.
  if (!convert && owns(p, target) && !crouch && !itemStack?.typeId.endsWith("_pickaxe")
      && (itemStack || !jobs.has(target.id))) return;
  event.cancel = true;
  system.run(() => {
    if (!p.isValid || !target.isValid || p.dimension.id !== target.dimension.id
        || distance(p.location, target.location) > 7 || p.getGameMode() === GameMode.Spectator) return;
    if (convert) return recruit(p, target);
    if (!bond(target).isTamed) {
      if (bond(target).tame(p)) tell(p, "Joined! Use an empty hand on stone or ore.");
      return;
    }
    if (!owns(p, target)) return tell(p, "I already have a partner");
    if (crouch && target.getProperty(POSE) !== "sit") {
      jobs.delete(target.id);
      target.setProperty(POSE, "sit");
      target.triggerEvent("pit_crew:stay");
      return tell(p, "Waiting here");
    }
    if (!crouch && itemStack) return unload(p, target);
    follow(target);
    tell(p, "Following you");
  });
});

function order(p, pos, face, id) {
  const workers = p.dimension.getEntities({ type: WORKER, location: p.location, maxDistance: 16 })
    .filter(w => owns(p, w) && w.getProperty(POSE) !== "sit");
  if (!workers.length) return;
  if (!canWork(p)) return tell(p, "Requires Survival or Creative, mob griefing and tile drops");
  const read = reader(p.dimension);
  if (read(pos)?.typeId !== id || distance(p.location, pos) > 8) return;
  const kind = ore(id);
  const plan = kind ? { kind, targets: [pos], seen: new Set([key(pos)]) }
    : tunnel(pos, face, Math.floor(p.location.y + 0.05));
  if (!plan) return tell(p, "Tap the side of a wall at your level");
  if (!kind && !standing(read, plan.stand)) return tell(p, "Clear a space at the wall first");
  const idle = workers.filter(w => !jobs.has(w.id))
    .sort((a, b) => distance(a.location, pos) - distance(b.location, pos));
  if (!idle.length) return tell(p, "All busy! Use an empty hand on a worker to stop it.");
  for (const w of idle) {
    const start = floor(w.location);
    const path = kind ? orePath(read, start, pos) : pathTo(read, start, n => key(n) === key(plan.stand));
    if (!path) continue;
    w.setProperty(POSE, "walk");
    w.triggerEvent("pit_crew:work");
    jobs.set(w.id, { ...plan, path, worker: w, player: p, dimension: p.dimension.id });
    tell(p, kind ? "Gathering ore for you" : "Digging 3×3 · Empty hand to stop");
    return;
  }
  tell(p, "Can't reach that spot");
}

world.beforeEvents.playerInteractWithBlock.subscribe(event => {
  const { player, block, blockFace, itemStack, isFirstEvent } = event;
  if (!isFirstEvent || player.isSneaking || (itemStack && itemStack.typeId !== "minecraft:stick")) return;
  const id = block.typeId;
  if (!mineable(id)) return;
  const pos = block.location;
  const dimension = block.dimension.id;
  system.run(() => {
    if (player.isValid && player.dimension.id === dimension) order(player, pos, blockFace, id);
  });
});

// A stick tap works on touch layouts without an empty-hand Use button.
world.afterEvents.entityHitBlock.subscribe(({ damagingEntity: p, hitBlock, blockFace }) => {
  if (!(p instanceof Player) || p.isSneaking || !mineable(hitBlock.typeId)) return;
  if (bag(p).getItem(p.selectedSlotIndex)?.typeId === "minecraft:stick") {
    order(p, hitBlock.location, blockFace, hitBlock.typeId);
  }
});

world.afterEvents.entityHitEntity.subscribe(({ damagingEntity, hitEntity }) => {
  if (damagingEntity.typeId !== "minecraft:player" || !hitEntity.isValid) return;
  if (hitEntity.typeId === "minecraft:creeper") {
    // Touch clients may offer only Attack for an untamed hostile mob.
    if (damagingEntity.isSneaking) recruit(damagingEntity, hitEntity);
    return;
  }
  if (!hitEntity.matches({ families: ["monster"] })) return;
  for (const { worker, player } of jobs.values()) {
    if (player.id === damagingEntity.id && worker.isValid && worker.dimension.id === hitEntity.dimension.id
        && distance(worker.location, hitEntity.location) <= 24) follow(worker);
  }
});

function move(worker, read, p, aim) {
  if (!standing(read, p) || distance(floor(worker.location), p) > 1.5) return false;
  const feet = offset(p, 0.5, 0, 0.5);
  worker.setProperty(POSE, "walk");
  return worker.tryTeleport(feet, { checkForBlocks: true, facingLocation: offset(aim, 0.5, 1, 0.5) });
}

function strike(job, read, pos) {
  const { worker, player } = job;
  const block = read(pos);
  if (!block || block.isWaterlogged || (job.kind ? ore(block.typeId) !== job.kind : !mineable(block.typeId))) {
    return "Block changed";
  }
  const danger = hazard(read, pos);
  if (danger) return danger;
  const point = offset(pos, 0.5, 0.5, 0.5);
  if (distance(worker.location, point) > 3.3) return "Out of reach";
  if (job.swing !== key(pos)) {
    job.swing = key(pos);
    worker.setProperty(POSE, "dig");
    const { x, z } = worker.location;
    worker.setRotation({ x: 0, y: Math.atan2(x - point.x, point.z - z) * 180 / Math.PI });
    return;
  }
  job.swing = undefined;
  const drops = world.getLootTableManager().generateLootFromBlock(block, new ItemStack(PICK));
  if (!drops?.length) return "My iron pick can't mine that";
  const destination = bag(job.kind ? player : worker);
  if (!fits(destination, drops)) return job.kind ? "Your inventory is full" : "Backpack full";
  block.setType("minecraft:air");
  for (const drop of drops) {
    const extra = destination.addItem(drop);
    if (extra) worker.dimension.spawnItem(extra, worker.location);
  }
  if (job.kind) {
    job.targets.shift();
    extendVein(read, job, pos);
    job.path = undefined;
  } else {
    job.dug = true;
  }
  worker.dimension.playSound("dig.stone", point, { volume: 0.55, pitch: 0.9 + Math.random() * 0.25 });
  worker.dimension.spawnParticle("minecraft:basic_smoke_particle", point);
}

function tick(job) {
  const { worker, player, dimension, kind } = job;
  if (!player.isValid || player.dimension.id !== dimension || worker.dimension.id !== dimension
      || !owns(player, worker) || !canWork(player) || distance(worker.location, player.location) > 56) {
    return "Shift ended";
  }
  const read = reader(worker.dimension);
  if (kind) {
    const target = job.targets[0];
    if (!target) return "Ore delivered";
    job.path ??= orePath(read, floor(worker.location), target);
    if (!job.path) return "Can't reach the rest of the vein";
  }
  if (job.path.length) {
    const step = job.path.shift();
    const aim = job.path[0] ?? (kind ? job.targets[0] : job.front);
    if (!move(worker, read, step, aim)) return "Path blocked";
    return;
  }
  if (kind) {
    if (!inReach(read, floor(worker.location), job.targets[0])) return "Lost sight of the ore";
    return strike(job, read, job.targets[0]);
  }
  if (key(floor(worker.location)) !== key(job.stand) || !standing(read, job.stand)) return "Lost footing";
  const { stop, next } = inspect(read, job);
  if (stop) return stop;
  if (next) return strike(job, read, next);
  if (!job.dug) return "Reached open ground";
  const beyond = offset(job.front, job.dx, 0, job.dz);
  if (!move(worker, read, job.front, beyond)) return "Path blocked";
  if (job.depth % 6 === 0) {
    const edge = offset(job.front, -job.dz, 0, job.dx);
    if (read(edge)?.isAir && standing(read, edge)) {
      read(edge).setPermutation(BlockPermutation.resolve("minecraft:torch", { torch_facing_direction: "top" }));
    }
  }
  job.stand = job.front;
  job.front = beyond;
  job.dug = false;
  job.depth++;
}

system.runInterval(() => {
  for (const [id, job] of jobs) {
    if (!job.worker.isValid) {
      jobs.delete(id);
      continue;
    }
    try {
      const stop = tick(job);
      if (stop) {
        follow(job.worker);
        if (job.player.isValid) tell(job.player, stop);
      }
    } catch (error) {
      jobs.delete(id);
      console.warn("Pit Crew paused mining", error);
      if (job.worker.isValid) follow(job.worker);
    }
  }
}, 4);

// Orders are intentionally session-local. Never restart an excavation on load.
function resetWorker(worker) {
  if (worker.typeId === WORKER && !jobs.has(worker.id) && ["dig", "walk"].includes(worker.getProperty(POSE))) {
    follow(worker);
  }
}
world.afterEvents.entityLoad.subscribe(({ entity }) => resetWorker(entity));
world.afterEvents.worldLoad.subscribe(() => {
  for (const name of ["overworld", "nether", "the_end"]) {
    for (const worker of world.getDimension(name).getEntities({ type: WORKER })) resetWorker(worker);
  }
});
