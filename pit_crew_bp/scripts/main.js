import { BlockPermutation, GameMode, ItemStack, Player, system, world } from "@minecraft/server";
import { crossing, distance, extendVein, falls, fits, floor, hazard, inReach, inspect, key, mineable, offset,
  ore, orePath, pathTo, standing, surface, tunnel } from "./mine.js";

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

function cancelJob(worker) {
  const job = jobs.get(worker.id);
  jobs.delete(worker.id);
  // A stop or combat command can arrive halfway across a gap.
  if (job?.jump && worker.dimension.id === job.dimension) landBack(job, reader(worker.dimension));
}

function follow(worker) {
  cancelJob(worker);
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
  tell(p, "Joined! Use a stick on stone or ore.");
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
      if (bond(target).tame(p)) tell(p, "Joined! Use a stick on stone or ore.");
      return;
    }
    if (!owns(p, target)) return tell(p, "I already have a partner");
    if (crouch && target.getProperty(POSE) !== "sit") {
      cancelJob(target);
      target.setProperty(POSE, "sit");
      target.triggerEvent("pit_crew:stay");
      return tell(p, "Waiting here");
    }
    if (!crouch && itemStack) return unload(p, target);
    follow(target);
    tell(p, "Following you");
  });
});

function route(read, start, plan, avoid = new Set()) {
  if (plan.kind) return orePath(read, start, plan.targets[0], avoid);
  const goal = key(plan.stand);
  return pathTo(read, start, plan.stand, n => key(n) === goal, avoid);
}

function order(p, pos, face, id) {
  const workers = p.dimension.getEntities({ type: WORKER, location: p.location, maxDistance: 16 })
    .filter(w => owns(p, w) && w.getProperty(POSE) !== "sit");
  if (!workers.length) return;
  if (!canWork(p)) return tell(p, "Requires Survival or Creative, mob griefing and tile drops");
  const read = reader(p.dimension);
  if (read(pos)?.typeId !== id || distance(p.location, pos) > 8) return;
  const kind = ore(id);
  if (!kind && (face === "Up" || face === "Down")) return tell(p, "Tap the side of the wall");
  const plan = kind ? { kind, targets: [pos], seen: new Set([key(pos)]) }
    : tunnel(read, pos, face, Math.floor(p.location.y + 0.05));
  if (!plan) return tell(p, "Need solid ground and two blocks of headroom beside the wall");
  const idle = workers.filter(w => !jobs.has(w.id))
    .sort((a, b) => distance(a.location, pos) - distance(b.location, pos));
  if (!idle.length) return tell(p, "All busy! Use an empty hand on a worker to stop it.");
  for (const w of idle) {
    const start = floor(w.location);
    const path = route(read, start, plan);
    if (!path) continue;
    w.setProperty(POSE, "walk");
    w.triggerEvent("pit_crew:work");
    jobs.set(w.id, { ...plan, path, worker: w, player: p, dimension: p.dimension.id });
    tell(p, kind ? "Gathering ore for you" : "Digging 3×3 · Empty hand to stop");
    return;
  }
  tell(p, "No safe route · Try bringing me closer");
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

function landBack(job, read) {
  const { from } = job.jump;
  job.jump = undefined;
  const y = surface(read, from);
  if (y !== undefined && distance(job.worker.location, from) < 4) {
    job.worker.tryTeleport({ x: from.x + 0.5, y, z: from.z + 0.5 }, { checkForBlocks: true });
  }
}

// Work orders temporarily suspend follow_owner. Move through a checked arc
// over eight game ticks, clearing the lip before moving across a raised step.
function move(job, read, to, aim) {
  const { worker } = job;
  const from = job.jump?.from ?? floor(worker.location);
  const edge = crossing(read, from, to);
  if (!edge || distance(worker.location, from) > 3.5) return "blocked";
  const feet = { x: to.x + 0.5, y: edge.end, z: to.z + 0.5 };
  if (edge.hop) {
    job.jump ??= { from, frame: 0 };
    const t = ++job.jump.frame / 8;
    const { start, end, crest, gap } = edge;
    const u = gap ? t : end > start ? Math.max(0, (t - 0.375) / 0.625) : Math.min(1, t / 0.625);
    feet.x = from.x + 0.5 + (to.x - from.x) * u;
    feet.z = from.z + 0.5 + (to.z - from.z) * u;
    feet.y = crest - (crest - (t < 0.5 ? start : end)) * (2 * t - 1) ** 2;
  }
  worker.setProperty(POSE, edge.hop ? "hop" : "walk");
  if (!worker.tryTeleport(feet, { checkForBlocks: true, facingLocation: offset(aim, 0.5, 1, 0.5) })) {
    return "blocked";
  }
  if (edge.hop && job.jump.frame < 8) return "moving";
  job.jump = undefined;
  return "arrived";
}

function approach(job, read) {
  const step = job.path[0];
  const aim = job.path[1] ?? (job.kind ? job.targets[0] : job.front);
  const result = move(job, read, step, aim);
  if (result === "arrived") job.path.shift();
  if (result !== "blocked") return;
  if (job.jump) landBack(job, read);
  // A placed block or a collision can invalidate a planned step. Try a detour
  // without repeatedly attempting the same rejected landing.
  job.avoid ??= new Set();
  job.retries = (job.retries ?? 0) + 1;
  if (job.retries > 3) return "Path blocked";
  // The entrance itself is required. Retry a transient collision there.
  if (job.kind || key(step) !== key(job.stand)) job.avoid.add(key(step));
  job.path = route(read, floor(job.worker.location), job, job.avoid);
  if (!job.path) return "Path blocked";
}

// Bedrock turns sand and gravel into entities while they fall. An air block
// between the support breaking and the landing is not a clear passage yet.
function waitForFall(job, read) {
  const wait = job.settling;
  const { pos } = wait;
  const column = [-2, -1, 0, 1, 2].map(y => read(offset(pos, 0, y, 0)));
  const here = column[2], above = column[3];
  if (!here || !above) return "Edge of loaded ground";
  if (here.isLiquid || here.isWaterlogged) return "Liquid nearby";
  const moving = job.worker.dimension.getEntities({
    location: offset(pos, 0.5, 0.5, 0.5), maxDistance: 8,
  }).some(e => e.typeId === "minecraft:falling_block" &&
    Math.floor(e.location.x) === pos.x && Math.floor(e.location.z) === pos.z);
  const state = column.map(b => b?.typeId).join(",");
  if (moving || (here.isAir && falls(above)) || state !== wait.last) wait.quiet = 0;
  else wait.quiet++;
  wait.last = state;
  // Three unchanged four-tick samples after the last sign of motion.
  if (wait.quiet < 3) {
    if (++wait.polls >= 75) return "Still falling · Try again when it's clear";
    return;
  }
  job.settling = undefined;
  // Tunnels rescan the entire face. For ore, only clear a refill of the
  // mined cell and keep the vein queue and its inventory destination intact.
  if (job.kind && falls(here)) job.refill = pos;
  tell(job.player, "Back to mining");
}

function strike(job, read, pos) {
  const { worker, player } = job;
  const block = read(pos);
  const vein = job.kind && !job.refill;
  if (!block || block.isWaterlogged || !mineable(block.typeId)) return "Block changed";
  if (job.refill && !falls(block)) return "Block changed";
  if (vein && ore(block.typeId) !== job.kind) return "Block changed";
  const danger = hazard(read, pos);
  if (danger) return danger;
  const point = offset(pos, 0.5, 0.5, 0.5);
  // Measure from the pick arm so a low slab does not put the top corners out of reach.
  if (distance(offset(worker.location, 0, 0.9, 0), point) > 3.3) return "Out of reach";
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
  const destination = bag(vein ? player : worker);
  if (!fits(destination, drops)) return vein ? "Your inventory is full" : "Backpack full";
  const settle = falls(block) || falls(read(offset(pos, 0, 1, 0)));
  block.setType("minecraft:air");
  for (const drop of drops) {
    const extra = destination.addItem(drop);
    if (extra) worker.dimension.spawnItem(extra, worker.location);
  }
  if (vein) {
    job.targets.shift();
    extendVein(read, job, pos);
    job.path = undefined;
    job.retries = 0;
    job.avoid = undefined;
  } else if (job.refill) {
    job.refill = undefined;
  } else {
    job.dug = true;
  }
  if (settle) {
    job.settling = { pos, quiet: 0, polls: 0 };
    worker.setProperty(POSE, "settle");
    tell(player, "Waiting for sand and gravel to settle");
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
  if (job.settling) return waitForFall(job, read);
  if (job.refill) {
    if (!inReach(read, floor(worker.location), job.refill)) return "Out of reach";
    return strike(job, read, job.refill);
  }
  if (kind) {
    const target = job.targets[0];
    if (!target) return "Ore delivered";
    job.path ??= orePath(read, floor(worker.location), target);
    if (!job.path) return "Can't reach the rest of the vein";
  }
  if (job.path.length) return approach(job, read);
  if (kind) {
    if (!inReach(read, floor(worker.location), job.targets[0])) return "Lost sight of the ore";
    return strike(job, read, job.targets[0]);
  }
  if (key(job.jump?.from ?? floor(worker.location)) !== key(job.stand) || !standing(read, job.stand)) return "Lost footing";
  const { stop, next } = inspect(read, job);
  if (stop) return stop;
  if (next) return strike(job, read, next);
  if (!job.dug) return "Reached open ground";
  const beyond = offset(job.front, job.dx, 0, job.dz);
  const result = move(job, read, job.front, beyond);
  if (result === "blocked") return "Path blocked";
  if (result === "moving") return;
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

// Keep the four-tick mining cadence while smoothing the airborne frames.
let frame = 0;
system.runInterval(() => {
  frame = (frame + 1) % 4;
  for (const [id, job] of jobs) {
    if (frame && !job.jump) continue;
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
      console.warn("Pit Crew paused mining", error);
      if (job.worker.isValid) follow(job.worker);
      else jobs.delete(id);
    }
  }
}, 1);

// Orders are intentionally session-local. Never restart an excavation on load.
function resetWorker(worker) {
  if (worker.typeId === WORKER && !jobs.has(worker.id) && ["dig", "walk", "hop", "settle"].includes(worker.getProperty(POSE))) {
    follow(worker);
  }
}
world.afterEvents.entityLoad.subscribe(({ entity }) => resetWorker(entity));
world.afterEvents.worldLoad.subscribe(() => {
  for (const name of ["overworld", "nether", "the_end"]) {
    for (const worker of world.getDimension(name).getEntities({ type: WORKER })) resetWorker(worker);
  }
});
