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
  const events = {}, blocks = new Map(), workers = [];
  const signal = name => ({ subscribe(fn) { events[name] = fn; } });
  const set = (p, name) => blocks.set(mine.key(p), "minecraft:" + name);
  const dimension = {
    id: "overworld",
    getBlock(p) {
      const k = mine.key(p);
      const typeId = blocks.get(k) ?? (p.y < 0 || p.z >= 3 ? "minecraft:stone" : "minecraft:air");
      return { typeId, location: p, dimension, isAir: typeId === "minecraft:air",
        isLiquid: typeId === "minecraft:lava",
        setType(id) { blocks.set(k, id); }, setPermutation(id) { blocks.set(k, id); } };
    },
    getEntities: () => workers,
    spawnEntity(typeId, location) {
      const tame = { tame(p) { this.tamedToPlayerId = p.id; return this.isTamed = true; } };
      const container = inventory();
      const worker = {
        typeId, location, dimension, isValid: true, id: String(workers.length), container, pose: "idle",
        getComponent: id => id === "minecraft:tameable" ? tame : { container },
        setProperty(_, pose) { this.pose = pose; }, getProperty() { return this.pose; },
        triggerEvent(name) { this.state = name; }, setRotation() {},
        tryTeleport(p) { this.location = p; return true; },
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
      return [item(mine.ore(b.typeId) ?? "cobblestone")];
    } }),
  };
  const system = { run: fn => fn(), runInterval(fn) { events.tick = fn; } };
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
  return { set, events, world, player, use, workers, container, read: dimension.getBlock,
    hire(x = 0) {
      const worker = dimension.spawnEntity("pit_crew:copperback", pos(x, 0, 1));
      use(worker);
      return worker;
    },
    order(x = 0, y = 1, z = 3) {
      events.order({ player, block: dimension.getBlock(pos(x, y, z)), blockFace: "North", isFirstEvent: true });
    },
    tick(n) { while (n-- > 0) events.tick(); },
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

test("protected blocks, a gap, lava, an unstable ceiling or full chest prevent excavation", () => {
  for (const [p, block] of [[pos(1, 0, 3), "chest"], [pos(0, -1, 3), "air"],
    [pos(-1, 1, 4), "lava"], [pos(0, 3, 3), "gravel"], [pos(1, 2, 3), "bedrock"], [null]]) {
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
