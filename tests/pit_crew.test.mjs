import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";
import * as mine from "../pit_crew_bp/scripts/mine.js";

const source = readFileSync(new URL("../pit_crew_bp/scripts/main.js", import.meta.url), "utf8")
  .replace(/^import [^;]+;/gm, "");
const pos = (x, y, z) => ({ x, y, z });
class ItemStack {
  constructor(typeId, amount = 1) { Object.assign(this, { typeId, amount, maxAmount: 64 }); }
  isStackableWith(other) { return this.typeId === other.typeId; }
}
const item = (name, n) => new ItemStack("minecraft:" + name, n);

function inventory(size = 27) {
  const slots = Array(size).fill(undefined);
  return {
    size, slots,
    get emptySlotsCount() { return slots.filter(i => !i).length; },
    getItem: i => slots[i],
    setItem(i, value) { slots[i] = value; },
    getSlot: i => ({ getItem: () => slots[i], setItem: v => slots[i] = v }),
    addItem(drop) {
      let n = drop.amount;
      for (const slot of slots) {
        if (!slot?.isStackableWith(drop)) continue;
        const moved = Math.min(n, 64 - slot.amount);
        slot.amount += moved;
        n -= moved;
        if (!n) return;
      }
      const i = slots.indexOf(undefined);
      if (i < 0) return new ItemStack(drop.typeId, n);
      slots[i] = new ItemStack(drop.typeId, n);
    },
  };
}

function cave() {
  const events = {}, blocks = new Map(), workers = [], falling = [];
  const signal = name => ({ subscribe(fn) { events[name] = fn; } });
  const layers = new Map();
  function set(p, name, height = 0) {
    blocks.set(mine.key(p), "minecraft:" + name);
    layers.set(mine.key(p), height);
  }
  const dimension = {
    id: "overworld",
    getBlock(p) {
      const k = mine.key(p);
      const typeId = blocks.get(k) ?? (p.y < 0 || p.z >= 3 ? "minecraft:stone" : "minecraft:air");
      return { typeId, location: p, dimension, isAir: typeId === "minecraft:air",
        isLiquid: ["minecraft:lava", "minecraft:water"].includes(typeId),
        permutation: { getState: name => ["height", "minecraft:vertical_half"].includes(name) ? layers.get(k) : undefined },
        setType(id) { blocks.set(k, id); }, setPermutation(id) { blocks.set(k, id); } };
    },
    getEntities: query => query.type ? workers : [...workers, ...falling],
    spawnEntity(typeId, location) {
      const tame = { tame(p) { this.tamedToPlayerId = p.id; return this.isTamed = true; } };
      const container = inventory();
      const worker = {
        typeId, location, dimension, isValid: true, id: String(workers.length), container, pose: "idle",
        getComponent: id => id === "minecraft:tameable" ? tame : { container },
        setProperty(_, pose) { this.pose = pose; }, getProperty() { return this.pose; },
        triggerEvent(name) { this.state = name; }, setRotation() {},
        moves: [],
        tryTeleport(p, options) {
          assert.equal(options.checkForBlocks, true);
          this.moves.push({ ...p, pose: this.pose });
          this.location = p;
          return true;
        },
      };
      workers.push(worker);
      return worker;
    },
    playSound() {}, spawnParticle() {},
  };
  const world = {
    gameRules: { mobGriefing: true, doTileDrops: true },
    beforeEvents: { playerInteractWithEntity: signal("use"), playerInteractWithBlock: signal("order") },
    afterEvents: { entityHitBlock: signal("tap"), entityHitEntity: signal("attack"),
      entityLoad: signal("load"), worldLoad: signal("start") },
    getLootTableManager: () => ({ generateLootFromBlock(b, tool) {
      assert.equal(tool.typeId, "minecraft:iron_pickaxe");
      if (b.typeId === "minecraft:grass_block") return [item("dirt")];
      if (mine.falls(b)) return [new ItemStack(b.typeId)];
      return [item(mine.ore(b.typeId) ?? "cobblestone")];
    } }),
  };
  const system = { run: fn => fn(), runInterval(fn, period) { events.tick = fn; events.period = period; } };
  class Player {}
  const container = inventory(36);
  const player = Object.assign(new Player(), {
    location: pos(0, 0, 0), id: "owner", isValid: true, typeId: "minecraft:player", dimension,
    getGameMode: () => "survival", selectedSlotIndex: 0, getComponent: () => ({ container }),
    playSound() {}, onScreenDisplay: { setActionBar(message) { player.message = message; } },
  });
  runInNewContext(source, { ...mine, world, system, Player, ItemStack,
    GameMode: { Survival: "survival", Creative: "creative", Spectator: "spectator" },
    BlockPermutation: { resolve: id => id }, console: { warn: (_, e) => { throw e; } } });
  function use(target, itemStack, p = player) {
    const event = { target, itemStack, player: p };
    events.use(event);
    return !!event.cancel;
  }
  return { set, events, world, player, use, workers, falling, container, read: dimension.getBlock,
    hire(x = 0) {
      const worker = dimension.spawnEntity("pit_crew:copperback", pos(x, 0, 1));
      use(worker);
      return worker;
    },
    order(x = 0, y = 1, z = 3) {
      events.order({ player, block: dimension.getBlock(pos(x, y, z)), blockFace: "North", isFirstEvent: true });
    },
    tick(n) { for (let t = 0; t < n * 4; t += events.period) events.tick(); },
  };
}

test("Survival recruitment spends one iron pick only on a successful conversion", () => {
  const c = cave();
  const target = { typeId: "minecraft:creeper", isValid: true, dimension: c.player.dimension,
    location: pos(0, 0, 2), remove() { this.isValid = false; } };
  assert.equal(c.use(target, item("stone_pickaxe")), false);
  c.container.setItem(0, item("iron_pickaxe"));
  assert.equal(c.use(target, c.container.getItem(0)), true);
  assert.equal(target.isValid, false);
  assert.equal(c.container.getItem(0), undefined);
  assert.equal(c.workers[0].getComponent("minecraft:tameable").tamedToPlayerId, "owner");
});

test("a stick starts a tunnel through grass blocks and leaves the grassy floor intact", () => {
  const c = cave(), w = c.hire();
  for (const z of [3, 4]) {
    c.set(pos(0, 2, z), "grass_block");
    c.set(pos(0, -1, z), "grass_block");
  }
  c.container.setItem(0, item("stick"));
  c.events.tap({ damagingEntity: c.player, hitBlock: c.read(pos(0, 2, 3)), blockFace: "North" });
  c.tick(24);
  for (const z of [3, 4]) {
    assert.ok(c.read(pos(0, 2, z)).isAir);
    assert.equal(c.read(pos(0, -1, z)).typeId, "minecraft:grass_block");
  }
  assert.equal(w.container.slots.find(s => s?.typeId === "minecraft:dirt")?.amount, 2);
  assert.equal(mine.mineable("minecraft:short_grass"), false);
});

test("three workers dig separate 3×3 faces, light each one and keep separate cargo", () => {
  const c = cave();
  for (const x of [0, 3, -3]) c.hire(x);
  for (const x of [0, 3, -3]) c.order(x);
  c.tick(20);
  for (const w of c.workers) {
    assert.equal(w.container.getItem(0).amount, 9);
    assert.equal(w.location.z, 3.5);
  }
  for (let x = -4; x <= 4; x++) {
    assert.equal(c.read(pos(x, 1, 3)).isAir, true);
    assert.equal(c.read(pos(x, 2, 3)).isAir, true);
    assert.equal(c.read(pos(x, 0, 3)).typeId, (x + 4) % 3 ? "minecraft:air" : "minecraft:torch");
  }
  const [first, second] = c.workers;
  assert.equal(c.use(first), true);
  assert.equal(c.use(first), false); // native chest interaction
  c.tick(4);
  assert.equal(first.container.getItem(0).amount, 9);
  assert.equal(second.container.getItem(0).amount, 11);
  c.use(first, item("stone_pickaxe"));
  assert.equal(c.container.getItem(0).amount, 9);
  assert.equal(first.container.emptySlotsCount, 27);
});

test("a connected mixed-depth vein pays the player once even with competing orders", () => {
  const c = cave();
  c.hire(); c.hire();
  c.set(pos(0, 1, 3), "diamond_ore");
  c.set(pos(0, 1, 4), "deepslate_diamond_ore");
  c.set(pos(1, 1, 3), "lapis_ore");
  c.order(); c.order();
  c.tick(16);
  assert.equal(c.container.getItem(0).amount, 2);
  assert.equal(c.read(pos(1, 1, 3)).typeId, "minecraft:lapis_ore");
  assert.ok(c.workers.every(w => w.container.emptySlotsCount === 27 && w.pose === "idle"));
});

test("protected blocks, a gap, lava, a fragile ceiling or full chest prevent excavation", () => {
  for (const [p, block] of [[pos(1, 0, 3), "chest"], [pos(0, -1, 3), "air"],
    [pos(-1, 1, 4), "lava"], [pos(0, 3, 3), "pointed_dripstone"], [pos(1, 2, 3), "bedrock"], [null]]) {
    const c = cave();
    const w = c.hire();
    if (p) c.set(p, block);
    else w.container.slots.fill(item("cobblestone", 64));
    c.order(); c.tick(6);
    assert.equal(c.read(pos(0, 2, 3)).typeId, "minecraft:stone");
    assert.equal(w.pose, "idle");
  }
});

test("only the owner may stop, sit, resume or collect, and combat stops digging", () => {
  const c = cave(), w = c.hire();
  c.order(); c.tick(3);
  const other = { ...c.player, id: "other" };
  assert.equal(c.use(w, item("iron_pickaxe"), other), true);
  assert.equal(w.container.getItem(0).amount, 1);
  c.player.isSneaking = true;
  c.use(w); c.player.isSneaking = false;
  c.order(); c.tick(8);
  assert.equal(w.pose, "sit");
  c.player.isSneaking = true;
  c.use(w); c.player.isSneaking = false;
  c.order(); c.tick(2);
  c.events.attack({ damagingEntity: c.player, hitEntity: { isValid: true, dimension: c.player.dimension, location: pos(1, 0, 0), typeId: "minecraft:zombie", matches: () => true } });
  c.tick(4);
  assert.equal(w.pose, "idle");
  assert.equal(w.container.getItem(0).amount, 2);
});

test("rule changes and losing the owner interrupt a swing before it breaks a block", () => {
  for (const change of [c => c.world.gameRules.mobGriefing = false, c => c.player.isValid = false,
    c => c.player.location = pos(100, 0, 0)]) {
    const c = cave(), w = c.hire();
    c.order(); c.tick(2); change(c); c.tick(3);
    assert.equal(w.pose, "idle");
    assert.equal(w.container.emptySlotsCount, 27);
  }
});

test("partial stacks, multiple drops, and the tunnel length limit", () => {
  const bag = inventory(2);
  bag.setItem(0, item("coal", 61));
  assert.ok(mine.fits(bag, [item("coal", 3), item("diamond")]));
  assert.ok(!mine.fits(bag, [item("coal", 2), item("coal", 2), item("diamond")]));
  const c = cave(), w = c.hire();
  c.order(); c.tick(1000);
  assert.equal(w.container.slots.reduce((n, s) => n + (s?.amount ?? 0), 0), 48 * 9);
  assert.equal(w.pose, "idle");
  assert.equal(c.read(pos(0, 1, 51)).isAir, false);
});

test("touch fallback requires a crouching pick hit to recruit and a stick tap to order", () => {
  const c = cave();
  const target = { typeId: "minecraft:creeper", isValid: true, dimension: c.player.dimension,
    location: pos(0, 0, 1), remove() { this.isValid = false; } };
  c.container.setItem(0, item("iron_pickaxe"));
  const hit = () => c.events.attack({ damagingEntity: c.player, hitEntity: target });
  hit();
  assert.equal(c.workers.length, 0);
  c.player.isSneaking = true;
  hit();
  assert.equal(c.workers.length, 1);
  c.player.isSneaking = false;
  c.container.setItem(0, item("stick"));
  c.events.tap({ damagingEntity: c.player, hitBlock: c.read(pos(0, 1, 3)), blockFace: "North" });
  c.tick(3);
  assert.equal(c.workers[0].container.getItem(0).amount, 1);
});

test("a blocked route cannot mine through a door and a full player inventory preserves the ore", () => {
  const c = cave();
  const w = c.hire();
  c.set(pos(0, 1, 3), "gold_ore");
  c.container.slots.fill(item("sand", 64));
  c.order(); c.tick(4);
  assert.equal(c.read(pos(0, 1, 3)).typeId, "minecraft:gold_ore");
  c.container.slots.fill(undefined);
  for (let x = -12; x <= 12; x++) {
    for (let y = 0; y < 3; y++) c.set(pos(x, y, 2), "oak_door");
  }
  c.order(); c.tick(6);
  assert.equal(c.read(pos(0, 1, 3)).typeId, "minecraft:gold_ore");
  assert.equal(w.pose, "idle");
});

test("stick orders cross vegetation and land on each snow depth without removing the cover", () => {
  for (let height = 0; height < 8; height++) {
    const c = cave(), w = c.hire();
    w.location = pos(0.5, 0, -0.5);
    c.set(pos(0, 0, 0), "short_grass");
    c.set(pos(0, -1, 1), "snow");
    c.set(pos(0, 0, 1), "snow_layer", height);
    c.set(pos(0, -1, 2), "grass_block");
    c.set(pos(0, 0, 2), "snow_layer", height);
    c.container.setItem(0, item("stick"));
    c.events.tap({ damagingEntity: c.player, hitBlock: c.read(pos(0, 1, 3)), blockFace: "North" });
    c.tick(12);
    assert.ok(w.container.getItem(0)?.amount > 0, c.player.message);
    assert.equal(w.location.y, height / 8);
    assert.equal(c.read(pos(0, 0, 2)).typeId, "minecraft:snow_layer");
    assert.equal(c.read(pos(0, 0, 0)).typeId, "minecraft:short_grass");
  }
});

test("a worker 15 blocks away walks straight across open terrain for a tunnel or ore", () => {
  for (const vein of [false, true]) {
    const c = cave(), w = c.hire();
    w.location = pos(15.5, 0, 1.5);
    if (vein) c.set(pos(0, 1, 3), "iron_ore");
    c.order();
    c.tick(19);
    assert.ok((vein ? c.container : w.container).getItem(0)?.amount > 0);
    assert.ok(w.moves.length <= 16);
    assert.ok(w.moves.every(p => p.pose === "walk"));
  }
});

test("a raised entrance starts the tunnel at the ledge and the hop clears the step", () => {
  const c = cave(), w = c.hire();
  c.set(pos(0, 0, 2), "stone");
  c.order();
  c.tick(8);
  const hop = w.moves.filter(p => p.pose === "hop");
  assert.equal(hop.length, 8);
  assert.ok(hop.some(p => p.y > 1));
  assert.ok(hop.every(p => p.z + 0.4 <= 2 || p.y >= 1));
  assert.equal(w.location.y, 1);
  assert.equal(c.read(pos(0, 3, 3)).isAir, true);
  assert.equal(c.read(pos(0, 0, 3)).typeId, "minecraft:stone");
});

test("a worker climbs and descends a ridge, but leaves a low ceiling and a tall wall intact", () => {
  for (const obstacle of ["ridge", "ceiling", "wall"]) {
    const c = cave(), w = c.hire();
    w.location = pos(0.5, 0, 0.5);
    for (let x = -24; x <= 24; x++) {
      c.set(pos(x, 0, 1), "cobblestone");
      if (obstacle === "ceiling") c.set(pos(x, 2, 0), "stone");
      if (obstacle === "wall") c.set(pos(x, 1, 1), "stone");
    }
    c.order(); c.tick(12);
    if (obstacle === "ridge") {
      assert.ok(w.container.getItem(0)?.amount > 0);
      assert.equal(w.moves.filter(p => p.pose === "hop").length, 16);
      assert.equal(w.location.y, 0);
    } else {
      assert.equal(w.pose, "idle");
      assert.equal(w.moves.length, 0);
    }
    assert.equal(c.read(pos(0, 0, 1)).typeId, "minecraft:cobblestone");
  }
});

test("one-block gap jumps need a clear arc and solid landing, never lava or powder snow", () => {
  const c = cave(), w = c.hire();
  w.location = pos(0.5, 0, 0.5);
  c.set(pos(0, -1, 1), "air");
  c.order(); c.tick(6);
  assert.ok(w.moves.some(p => p.pose === "hop" && p.z === 1.5 && p.y > 0.8));
  assert.ok(w.container.getItem(0)?.amount > 0);
  const canJump = () => mine.crossing(c.read, pos(0, 0, 0), pos(0, 0, 2));
  for (const id of ["lava", "water", "powder_snow"]) {
    c.set(pos(0, -1, 1), id);
    assert.equal(canJump(), undefined);
  }
  c.set(pos(0, -1, 1), "air");
  c.set(pos(0, 2, 1), "stone");
  assert.equal(canJump(), undefined);
  c.set(pos(0, 2, 1), "air");
  c.set(pos(0, -1, 2), "air");
  assert.equal(canJump(), undefined);
});

test("a new obstruction triggers a detour and a cancelled jump returns to solid ground", () => {
  const c = cave(), w = c.hire();
  w.location = pos(0.5, 0, -1.5);
  c.order(); c.tick(1);
  c.set(pos(0, 0, 0), "chest");
  c.tick(10);
  assert.ok(w.moves.some(p => p.x !== 0.5));
  assert.ok(w.container.getItem(0)?.amount > 0);
  assert.equal(c.read(pos(0, 0, 0)).typeId, "minecraft:chest");
  const other = cave(), hopper = other.hire();
  hopper.location = pos(0.5, 0, 0.5);
  other.set(pos(0, -1, 1), "air");
  other.order(); other.tick(2);
  assert.equal(hopper.pose, "hop");
  other.use(hopper); other.tick(10);
  assert.equal(hopper.pose, "idle");
  assert.equal(hopper.location.z, 0.5);
  assert.equal(hopper.location.y, 0);
  assert.equal(hopper.container.emptySlotsCount, 27);
});

test("a path or slab at the entrance leaves the tunnel floor level with surrounding blocks", () => {
  for (const [id, state, height] of [["grass_path", 0, -1/16], ["oak_slab", "bottom", -0.5],
    ["oak_slab", "top", 0], ["oak_planks", 0, 0]]) {
    const c = cave(), w = c.hire();
    c.set(pos(0, -1, 2), id, state);
    c.order(); c.tick(3);
    assert.equal(w.location.y, height);
    c.tick(17);
    assert.equal(w.location.z, 3.5);
    assert.equal(w.location.y, 0);
    assert.equal(c.read(pos(0, -1, 2)).typeId, "minecraft:" + id);
    assert.equal(mine.mineable("minecraft:" + id), false);
  }
});

test("a rejected teleport reroutes without ignoring Bedrock collision checks", () => {
  const c = cave(), w = c.hire();
  w.location = pos(0.5, 0, -0.5);
  const move = w.tryTeleport.bind(w);
  let rejected = 0;
  w.tryTeleport = (p, options) => {
    if (p.x === 0.5 && p.z === 0.5) {
      rejected++;
      return false;
    }
    return move(p, options);
  };
  c.order(); c.tick(10);
  assert.equal(rejected, 1);
  assert.ok(w.container.getItem(0)?.amount > 0);
});

test("the same tunnel order rides out repeated gravel and sand falls, then continues", () => {
  const c = cave(), w = c.hire();
  const stack = ["gravel", "sand", "red_sand"];
  const cell = pos(0, 2, 3);
  stack.forEach((id, i) => c.set(pos(0, 3 + i, 3), id));
  c.order();
  c.tick(3);
  assert.equal(w.pose, "settle");
  assert.match(c.player.message, /settle/);
  // Delayed physics and in-flight entities must both hold up the dig.
  c.tick(6);
  assert.equal(w.pose, "settle");
  for (let i = 0; i < stack.length; i++) {
    assert.equal(c.read(cell).isAir, true);
    for (let y = 3; y <= 5; y++) c.set(pos(0, y, 3), "air");
    c.falling.push({ typeId: "minecraft:falling_block", location: pos(0.5, 3, 3.5) });
    c.tick(7);
    assert.equal(w.pose, "settle");
    assert.equal(w.location.z, 2.5);
    c.falling.pop();
    stack.slice(i).forEach((id, n) => c.set(pos(0, 2 + n, 3), id));
    c.tick(3);
    assert.equal(w.pose, "settle");
    assert.equal(c.read(cell).typeId, "minecraft:" + stack[i]);
    c.tick(3);
    assert.equal(c.read(cell).isAir, true);
    assert.equal(w.container.slots.find(s => s?.typeId === "minecraft:" + stack[i])?.amount, 1);
  }
  c.tick(24);
  assert.equal(w.location.z, 3.5);
  assert.ok(c.read(pos(0, 2, 4)).isAir);
  assert.equal(w.container.getItem(0).amount, 10);
});

test("a landing restarts the quiet period, and a stop command cancels a settling job", () => {
  const c = cave(), w = c.hire();
  c.set(pos(0, 2, 3), "gravel");
  c.order(); c.tick(6);
  assert.equal(w.pose, "settle");
  c.set(pos(0, 2, 3), "sand");
  c.tick(3);
  assert.equal(w.pose, "settle");
  c.use(w);
  c.tick(20);
  assert.equal(w.pose, "idle");
  assert.equal(c.read(pos(0, 2, 3)).typeId, "minecraft:sand");
  assert.equal(w.container.getItem(0).amount, 1);
});

test("ore orders collect a fallen refill in the backpack and deliver the remaining vein", () => {
  const c = cave(), w = c.hire();
  c.set(pos(0, 1, 3), "diamond_ore");
  c.set(pos(0, 2, 3), "sand");
  c.set(pos(0, 1, 4), "deepslate_diamond_ore");
  c.order(); c.tick(2);
  assert.equal(w.pose, "settle");
  c.set(pos(0, 2, 3), "air");
  c.set(pos(0, 1, 3), "sand");
  c.tick(20);
  assert.equal(w.pose, "idle");
  assert.equal(c.container.getItem(0).typeId, "minecraft:diamond");
  assert.equal(c.container.getItem(0).amount, 2);
  assert.equal(w.container.getItem(0).typeId, "minecraft:sand");
  assert.equal(w.container.getItem(0).amount, 1);
  assert.equal(c.read(pos(0, 0, 3)).typeId, "minecraft:stone");
});

test("the whole column is checked before releasing hidden liquids or fragile blocks", () => {
  for (const id of ["suspicious_gravel", "suspicious_sand", "pointed_dripstone", "water", "lava"]) {
    const c = cave(), w = c.hire();
    c.set(pos(0, 3, 3), "sand");
    c.set(pos(0, 4, 3), "gravel");
    c.set(id === "water" ? pos(1, 4, 3) : pos(0, 5, 3), id);
    c.order(); c.tick(6);
    assert.equal(w.pose, "idle");
    assert.equal(w.container.emptySlotsCount, 27);
    assert.equal(c.read(pos(0, 2, 3)).typeId, "minecraft:stone");
    assert.match(c.player.message, /Liquid nearby|Loose ceiling/);
  }
});

test("full storage or a fall that never settles leaves the worker outside the tunnel", () => {
  for (const blocked of [true, false]) {
    const c = cave(), w = c.hire();
    c.set(pos(0, 3, 3), "gravel");
    c.order(); c.tick(3);
    if (blocked) {
      c.set(pos(0, 3, 3), "air");
      c.set(pos(0, 2, 3), "gravel");
      w.container.slots.fill(item("stone", 64));
    }
    c.tick(80);
    assert.equal(w.pose, "idle");
    assert.equal(w.location.z, 2.5);
    assert.match(c.player.message, blocked ? /Backpack full/ : /Still falling/);
    assert.equal(c.read(pos(0, blocked ? 2 : 3, 3)).typeId, "minecraft:gravel");
  }
});
