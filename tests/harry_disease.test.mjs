import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { registerRelics } from "../harry_disease_bp/scripts/relics.js";

function fixture() {
    const components = new Map();
    const players = [];
    let tick;
    registerRelics({
        system: {
            beforeEvents: { startup: { subscribe: start => start({
                itemComponentRegistry: {
                    registerCustomComponent: (id, component) => components.set(id, component),
                },
            }) } },
            runInterval(callback, interval) {
                assert.equal(interval, 10);
                tick = callback;
            },
        },
        world: { getAllPlayers: () => players },
        EquipmentSlot: { Chest: "Chest", Mainhand: "Mainhand", Offhand: "Offhand" },
        GameMode: { Creative: "Creative" },
        ItemStack: class { constructor(typeId) { this.typeId = typeId; } },
    });
    function player() {
        const slots = {};
        const gear = {
            getEquipment: slot => slots[slot],
            setEquipment(slot, item) { slots[slot] = item; return true; },
        };
        const source = {
            slots, gear, effects: [], messages: [],
            getGameMode: () => "Survival",
            getComponent: id => id === "minecraft:equippable" ? gear : undefined,
            getEffect: () => undefined,
            addEffect(...args) { this.effects.push(args); },
            onScreenDisplay: { setActionBar: message => source.messages.push(message) },
            playSound() {},
        };
        players.push(source);
        return source;
    }
    function use(name, source, itemStack) {
        const file = new URL(`../harry_disease_bp/items/${name}.json`, import.meta.url);
        const item = JSON.parse(readFileSync(file, "utf8"))["minecraft:item"];
        const id = Object.keys(item.components).find(key => key.startsWith("harry_disease:"));
        components.get(id).onUse({ source, itemStack });
    }
    return { player, tick, use };
}

test("wand fires repeated player-owned wind charges in the aim direction without ammo", () => {
    const { player, use } = fixture();
    const caster = player();
    const shots = [];
    let cooldowns = 0;
    const wand = {
        getComponent(id) {
            assert.equal(id, "minecraft:cooldown");
            return { startCooldown(owner) { assert.equal(owner, caster); cooldowns++; } };
        },
    };
    caster.slots.Mainhand = wand;
    caster.getHeadLocation = () => ({ x: 4, y: 65.6, z: -2 });
    caster.dimension = {
        spawnEntity(type, location) {
            assert.equal(type, "minecraft:wind_charge_projectile");
            assert.deepEqual(location, caster.getHeadLocation());
            return {
                getComponent(id) {
                    assert.equal(id, "minecraft:projectile");
                    return {
                        shoot(velocity, options) {
                            assert.equal(this.owner, caster);
                            assert.equal(options.uncertainty, 0);
                            shots.push(velocity);
                        },
                    };
                },
            };
        },
    };
    caster.getViewDirection = () => ({ x: 0, y: -1, z: 0 });
    use("elder_wand", caster, wand);
    caster.getViewDirection = () => ({ x: -1, y: 0, z: 0 });
    use("elder_wand", caster, wand);
    caster.getViewDirection = () => ({ x: 0, y: 0, z: 1 });
    use("elder_wand", caster, wand);
    assert.deepEqual(shots, [
        { x: 0, y: -1.5, z: 0 },
        { x: -1.5, y: 0, z: 0 },
        { x: 0, y: 0, z: 1.5 },
    ]);
    assert.equal(cooldowns, shots.length);
    assert.equal(caster.slots.Mainhand, wand);
});

test("wand removes an inert charge if it lacks the projectile component", () => {
    const { player, use } = fixture();
    const caster = player();
    let removed = false;
    caster.getHeadLocation = () => ({ x: 0, y: 64, z: 0 });
    caster.dimension = {
        spawnEntity: () => ({ getComponent: () => undefined, remove() { removed = true; } }),
    };
    use("elder_wand", caster);
    assert.equal(removed, true);
});

test("cloak only refreshes the wearer's invisibility and lets longer potions run", () => {
    const { player, tick } = fixture();
    const wearer = player(), other = player();
    const cloak = { typeId: "harry_disease:cloak_of_invisibility" };
    wearer.slots.Chest = cloak;
    other.slots.Mainhand = cloak;
    tick();
    assert.deepEqual(wearer.effects, [["minecraft:invisibility", 20, { showParticles: false }]]);
    assert.deepEqual(other.effects, []);
    wearer.getEffect = () => ({ duration: 600 });
    tick();
    assert.equal(wearer.effects.length, 1);
    wearer.getEffect = () => ({ duration: 10 });
    tick();
    assert.equal(wearer.effects.length, 2);
    delete wearer.slots.Chest;
    tick();
    assert.equal(wearer.effects.length, 2);
});

test("stone equips one totem and is consumed only outside Creative", () => {
    const { player, use } = fixture();
    for (const mode of ["Survival", "Adventure", "Creative"]) {
        const source = player();
        source.getGameMode = () => mode;
        const stone = { typeId: "harry_disease:resurrection_stone" };
        source.slots.Mainhand = stone;
        use("resurrection_stone", source);
        assert.equal(source.slots.Offhand.typeId, "minecraft:totem_of_undying");
        assert.equal(source.slots.Mainhand, mode === "Creative" ? stone : undefined);
    }
});

test("stone protects occupied slots and rolls back failed exchanges", () => {
    const { player, use } = fixture();
    const source = player();
    const stone = { typeId: "harry_disease:resurrection_stone" };
    const shield = { typeId: "minecraft:shield" };
    source.slots.Mainhand = stone;
    source.slots.Offhand = shield;
    use("resurrection_stone", source);
    assert.deepEqual(source.slots, { Mainhand: stone, Offhand: shield });
    assert.match(source.messages[0], /offhand/);
    delete source.slots.Offhand;
    const set = source.gear.setEquipment;
    for (const blocked of ["Offhand", "Mainhand"]) {
        source.gear.setEquipment = (slot, item) => slot !== blocked && set(slot, item);
        use("resurrection_stone", source);
        assert.equal(source.slots.Mainhand, stone);
        assert.equal(source.slots.Offhand, undefined);
    }
});
