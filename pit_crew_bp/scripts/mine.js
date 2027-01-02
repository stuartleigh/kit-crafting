// Position math uses integral block corners until an entity is moved.
export const floor = ({ x, y, z }) => ({ x: Math.floor(x), y: Math.floor(y), z: Math.floor(z) });
export const offset = (p, x, y, z) => ({ x: p.x + x, y: p.y + y, z: p.z + z });
export const key = p => [p.x, p.y, p.z].join(",");
export const distance = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);

const BODY_HEIGHT = 1.72; // minecraft:collision_box in copperback.json
const inward = { North: [0, 1], South: [0, -1], West: [1, 0], East: [-1, 0] };
const sides = Object.values(inward);
const rock = new Set([
  "stone", "granite", "diorite", "andesite", "deepslate", "tuff", "calcite",
  "dripstone_block", "dirt", "coarse_dirt", "grass_block", "gravel", "sand", "red_sand", "clay",
  "netherrack", "basalt", "blackstone", "end_stone",
].map(id => "minecraft:" + id));
const loose = new Set(["minecraft:gravel", "minecraft:sand", "minecraft:red_sand"]);
export const falls = block => loose.has(block?.typeId);
const fragile = new Set(["minecraft:suspicious_gravel", "minecraft:suspicious_sand",
  "minecraft:pointed_dripstone"]);
// Walking on a building material must never grant permission to mine it.
const floors = new Set([
  "bedrock", "cobblestone", "cobbled_deepslate", "grass", "obsidian", "smooth_stone",
  "snow", "ice", "blue_ice", "packed_ice", "moss_block", "podzol", "mycelium", "dirt_with_roots",
  "mossy_cobblestone", "sandstone", "red_sandstone", "terracotta", "hardened_clay", "bricks",
  "stone_bricks", "mossy_stone_bricks", "deepslate_bricks", "deepslate_tiles", "glass",
  "polished_andesite", "polished_granite", "polished_diorite", "polished_deepslate",
].map(id => "minecraft:" + id));
const plants = new Set([
  "short_grass", "tall_grass", "short_dry_grass", "tall_dry_grass", "fern", "large_fern",
  "deadbush", "dandelion", "poppy",
  "azure_bluet", "oxeye_daisy", "cornflower", "lily_of_the_valley", "allium", "blue_orchid",
].map(id => "minecraft:" + id));

export function ore(id) {
  // Both forms of the same ore can share a vein across the deepslate boundary.
  return /^minecraft:(?:deepslate_)?(?:lit_)?(coal|copper|iron|gold|diamond|emerald|lapis|redstone|nether_gold|quartz)_ore$/.exec(id)?.[1]
    ?? (id === "minecraft:lit_deepslate_redstone_ore" ? "redstone" : undefined);
}
export const mineable = id => rock.has(id) || !!ore(id);
const clear = b => b && !b.isWaterlogged && !b.isLiquid
  && (b.isAir || b.typeId === "minecraft:torch" || plants.has(b.typeId));
const slab = b => /^minecraft:\w+_slab$/.test(b.typeId) && !b.typeId.includes("double_slab")
  && b.permutation?.getState("minecraft:vertical_half");
const support = b => b && !b.isWaterlogged && !b.isLiquid && (mineable(b.typeId) || floors.has(b.typeId)
  || /^minecraft:\w+_(planks|log|wool|concrete|terracotta|stained_glass|double_slab)$/.test(b.typeId)
  || slab(b) === "top");

function partialFloor(b) {
  if (b?.typeId === "minecraft:grass_path") return 15 / 16;
  if (b && slab(b) === "bottom") return 0.5;
}

// Keep the grid cell integral, but land on the collision surface. A single
// snow layer has no collision; each additional layer adds an eighth of a block.
export function surface(read, p) {
  const feet = read(p);
  if (!feet || feet.isWaterlogged || feet.isLiquid) return;
  let height = partialFloor(feet);
  if (height === undefined) {
    if (feet.typeId === "minecraft:snow_layer") height = (feet.permutation?.getState("height") ?? 0) / 8;
    else if (clear(feet)) height = 0;
    else return;
    if (!support(read(offset(p, 0, -1, 0)))) return;
  }
  if (!clear(read(offset(p, 0, 1, 0)))) return;
  if (height + BODY_HEIGHT > 2 && !clear(read(offset(p, 0, 2, 0)))) return;
  return p.y + height;
}

export function standing(read, p) {
  return surface(read, p) !== undefined;
}

function adjacent(p) {
  return [...sides.map(([x, z]) => offset(p, x, 0, z)), offset(p, 0, 1, 0), offset(p, 0, -1, 0)];
}

export function hazard(read, p) {
  for (const pos of adjacent(p)) {
    const b = read(pos);
    if (!b) return "Edge of loaded ground";
    if (b.isLiquid || b.isWaterlogged) return "Liquid nearby";
    if (pos.y <= p.y) continue;
    // Removing the support releases the entire stack. Check its sides and
    // cap first, including hazards hidden above the 3x3 tunnel.
    let above = b;
    for (let y = 1; falls(above); y++) {
      if (y > 384) return "Edge of loaded ground";
      for (const [x, z] of sides) {
        const side = read(offset(p, x, y, z));
        if (!side) return "Edge of loaded ground";
        if (side.isLiquid || side.isWaterlogged) return "Liquid nearby";
      }
      above = read(offset(p, 0, y + 1, 0));
      if (!above) return "Edge of loaded ground";
      if (above.isLiquid || above.isWaterlogged) return "Liquid nearby";
    }
    if (fragile.has(above.typeId)) return "Loose ceiling";
  }
}

export function tunnel(read, target, face, feetY) {
  if (!inward[face]) return;
  const [dx, dz] = inward[face];
  // The player may be on a different step. Keep the clicked block in the
  // 3x3 face and align the entrance with the nearest actual foothold.
  const levels = [target.y, target.y - 1, target.y - 2]
    .sort((a, b) => Math.abs(a - feetY) - Math.abs(b - feetY));
  for (const y of levels) {
    const front = { ...target, y };
    const entrance = offset(front, -dx, 0, -dz);
    const below = offset(entrance, 0, -1, 0);
    const stand = partialFloor(read(below)) ? below : entrance;
    if (!partialFloor(read(entrance)) && standing(read, stand)) return { front, dx, dz, stand, depth: 0 };
  }
}

export function slice({ front, dx, dz }) {
  const blocks = [];
  for (const y of [2, 1, 0]) {
    for (const side of [0, 1, -1]) blocks.push(offset(front, -dz * side, y, dx * side));
  }
  return blocks;
}

// Inspect the entire face before starting a row. Do not dig past a newly
// opened cave, a protected block or a missing floor in the centre lane.
export function inspect(read, job) {
  if (job.depth >= 48) return { stop: "48 blocks complete" };
  if (!support(read(offset(job.front, 0, -1, 0)))) return { stop: "No safe floor" };
  let next;
  for (const pos of slice(job)) {
    const b = read(pos);
    if (clear(b) || (pos.y === job.front.y && b?.typeId === "minecraft:snow_layer" && !b.isWaterlogged)) continue;
    if (!b || !mineable(b.typeId) || b.isWaterlogged) return { stop: "Blocked tunnel" };
    const stop = hazard(read, pos);
    if (stop) return { stop };
    next ??= pos;
  }
  return { next };
}

// Plan and execute with the same collision checks. A hop needs room above
// both ends and a dry, unobstructed middle column when crossing a gap.
export function crossing(read, from, to) {
  const dx = to.x - from.x, dz = to.z - from.z;
  const length = Math.abs(dx) + Math.abs(dz);
  if ((dx && dz) || !length || length > 2 || Math.abs(to.y - from.y) > 1) return;
  const end = surface(read, to);
  if (end === undefined) return;
  const start = surface(read, from);
  if (start === undefined) return;
  const rise = Math.abs(end - start);
  if (rise > 1.125) return;
  const gap = length === 2;
  const hop = gap || rise > 0.5;
  const crest = Math.max(start, end) + (gap ? 0.85 : hop ? 0.17 : 0);
  if (gap) {
    if (to.y !== from.y || rise > 0.5) return;
    const mid = offset(from, dx / 2, 0, dz / 2);
    if (!read(offset(mid, 0, -1, 0))?.isAir) return;
    for (let y = 0; y < crest + BODY_HEIGHT - mid.y; y++) {
      if (!clear(read(offset(mid, 0, y, 0)))) return;
    }
  }
  for (const p of [from, to]) {
    for (let y = p.y + 2; y < crest + BODY_HEIGHT; y++) {
      if (!clear(read({ ...p, y }))) return;
    }
  }
  return { start, end, crest, hop, gap };
}

// Bounded A* keeps open ground cheap even near the 16-block order radius.
// Cache reads only within one search; the live world is checked again on each move.
export function pathTo(readBlock, start, target, goal, avoid = new Set()) {
  const cache = new Map();
  function read(p) {
    const id = key(p);
    if (!cache.has(id)) cache.set(id, readBlock(p));
    return cache.get(id);
  }
  const estimate = p => Math.abs(p.x - target.x) + Math.abs(p.z - target.z);
  const open = [{ p: start, cost: 0, score: estimate(start), parent: undefined }];
  const best = new Map([[key(start), 0]]);
  for (let count = 0; open.length && count < 320; count++) {
    let index = 0;
    for (let i = 1; i < open.length; i++) {
      if (open[i].score < open[index].score ||
          (open[i].score === open[index].score && open[i].cost > open[index].cost)) index = i;
    }
    const [node] = open.splice(index, 1);
    const { p, cost } = node;
    if (cost !== best.get(key(p))) continue;
    if (goal(p, read)) {
      const path = [];
      for (let step = node; step.parent; step = step.parent) path.push(step.p);
      return path.reverse();
    }
    if (cost >= 44) continue;
    for (const [x, z] of sides) {
      for (const [length, y] of [[1, 0], [1, 1], [1, -1], [2, 0]]) {
        const next = offset(p, x * length, y, z * length);
        const id = key(next);
        if (avoid.has(id) || best.get(id) <= cost + length) continue;
        const edge = crossing(read, p, next);
        if (!edge) continue;
        const total = cost + length + (edge.hop ? 0.5 : 0);
        if (best.get(id) <= total) continue;
        best.set(id, total);
        open.push({ p: next, cost: total, score: total + estimate(next), parent: node });
      }
    }
  }
}

// Reach into a vein through the space just mined, never through solid rock.
export function inReach(read, p, target) {
  const dx = target.x - p.x, dy = target.y - p.y, dz = target.z - p.z;
  const horizontal = Math.abs(dx) + Math.abs(dz);
  if (horizontal === 0) return dy === 2 && !falls(read(offset(target, 0, 1, 0)));
  if (dy < -1 || dy > 2 || horizontal > 2) return false;
  const height = Math.max(0, Math.min(1, dy));
  if (dy !== height && !clear(read({ ...target, y: p.y + height }))) return false;
  if (horizontal === 1) return true;
  return (dx !== 0 && clear(read(offset(p, Math.sign(dx), height, 0))))
    || (dz !== 0 && clear(read(offset(p, 0, height, Math.sign(dz)))));
}

export function orePath(read, start, target, avoid) {
  return pathTo(read, start, target, (p, lookup) => inReach(lookup, p, target), avoid);
}

export function extendVein(read, job, pos) {
  for (const n of adjacent(pos)) {
    if (job.seen.size >= 32) break;
    if (!job.seen.has(key(n)) && ore(read(n)?.typeId) === job.kind) {
      job.seen.add(key(n));
      job.targets.push(n);
    }
  }
}

// Reserve room for the complete drop before removing a block, including
// partial stacks and multiple drops of the same type.
export function fits(container, drops) {
  let free = container.emptySlotsCount;
  const stacks = [];
  for (const drop of drops) {
    let match = stacks.find(s => s.item.isStackableWith(drop));
    if (!match) {
      match = { item: drop, room: 0 };
      for (let i = 0; i < container.size; i++) {
        const item = container.getItem(i);
        if (item?.isStackableWith(drop)) match.room += item.maxAmount - item.amount;
      }
      stacks.push(match);
    }
    match.room -= drop.amount;
    while (match.room < 0) {
      if (--free < 0) return false;
      match.room += drop.maxAmount;
    }
  }
  return true;
}
