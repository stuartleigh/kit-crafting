// Position math uses integral block corners until an entity is moved.
export const floor = ({ x, y, z }) => ({ x: Math.floor(x), y: Math.floor(y), z: Math.floor(z) });
export const offset = (p, x, y, z) => ({ x: p.x + x, y: p.y + y, z: p.z + z });
export const key = p => [p.x, p.y, p.z].join(",");
export const distance = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);

const inward = { North: [0, 1], South: [0, -1], West: [1, 0], East: [-1, 0] };
const sides = Object.values(inward);
const rock = new Set([
  "stone", "granite", "diorite", "andesite", "deepslate", "tuff", "calcite",
  "dripstone_block", "dirt", "coarse_dirt", "gravel", "sand", "red_sand", "clay",
  "netherrack", "basalt", "blackstone", "end_stone",
].map(id => "minecraft:" + id));
const loose = new Set(["minecraft:gravel", "minecraft:sand", "minecraft:red_sand",
  "minecraft:suspicious_gravel", "minecraft:suspicious_sand", "minecraft:pointed_dripstone"]);
const floors = new Set(["minecraft:bedrock", "minecraft:cobblestone", "minecraft:cobbled_deepslate",
  "minecraft:grass_block", "minecraft:obsidian", "minecraft:smooth_stone"]);

export function ore(id) {
  // Both forms of the same ore can share a vein across the deepslate boundary.
  return /^minecraft:(?:deepslate_)?(?:lit_)?(coal|copper|iron|gold|diamond|emerald|lapis|redstone|nether_gold|quartz)_ore$/.exec(id)?.[1]
    ?? (id === "minecraft:lit_deepslate_redstone_ore" ? "redstone" : undefined);
}
export const mineable = id => rock.has(id) || !!ore(id);
const clear = b => b?.isAir || b?.typeId === "minecraft:torch";
const support = b => b && !b.isWaterlogged && (mineable(b.typeId) || floors.has(b.typeId));
export function standing(read, p) {
  return clear(read(p)) && clear(read(offset(p, 0, 1, 0))) && support(read(offset(p, 0, -1, 0)));
}

function adjacent(p) {
  return [...sides.map(([x, z]) => offset(p, x, 0, z)), offset(p, 0, 1, 0), offset(p, 0, -1, 0)];
}

export function hazard(read, p) {
  for (const pos of adjacent(p)) {
    const b = read(pos);
    if (!b) return "Edge of loaded ground";
    if (b.isLiquid || b.isWaterlogged) return "Liquid nearby";
    if (pos.y > p.y && loose.has(b.typeId)) return "Loose ceiling";
  }
}

export function tunnel(target, face, feetY) {
  if (!inward[face] || target.y < feetY || target.y > feetY + 2) return;
  const [dx, dz] = inward[face];
  const front = { ...target, y: feetY };
  return { front, dx, dz, stand: offset(front, -dx, 0, -dz), depth: 0 };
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
    if (clear(b)) continue;
    if (!b || !mineable(b.typeId) || b.isWaterlogged) return { stop: "Blocked tunnel" };
    const stop = hazard(read, pos);
    if (stop) return { stop };
    next ??= pos;
  }
  return { next };
}

// Search a short walkable route, allowing steps but never tunnelling to the order.
export function pathTo(read, start, goal) {
  const queue = [{ p: start, path: [] }];
  const seen = new Set([key(start)]);
  for (let i = 0; i < queue.length && i < 192; i++) {
    const { p, path } = queue[i];
    if (goal(p)) return path;
    if (path.length >= 20) continue;
    for (const [x, z] of sides) {
      for (const y of [0, 1, -1]) {
        const n = offset(p, x, y, z);
        if (seen.has(key(n)) || !standing(read, n)) continue;
        if (y && !clear(read(offset(y > 0 ? p : n, 0, 2, 0)))) continue;
        seen.add(key(n));
        queue.push({ p: n, path: [...path, n] });
      }
    }
  }
}

// Reach into a vein through the space just mined, never through solid rock.
export function inReach(read, p, target) {
  const dx = target.x - p.x, dy = target.y - p.y, dz = target.z - p.z;
  const horizontal = Math.abs(dx) + Math.abs(dz);
  if (horizontal === 0) return dy === 2;
  if (dy < -1 || dy > 2 || horizontal > 2) return false;
  const height = Math.max(0, Math.min(1, dy));
  if (dy !== height && !clear(read({ ...target, y: p.y + height }))) return false;
  if (horizontal === 1) return true;
  return (dx !== 0 && clear(read(offset(p, Math.sign(dx), height, 0))))
    || (dz !== 0 && clear(read(offset(p, 0, height, Math.sign(dz)))));
}

export function orePath(read, start, target) {
  return pathTo(read, start, p => inReach(read, p, target));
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
