import assert from "node:assert/strict";
import test from "node:test";
import { startBrewing } from "../folklore_legends_bp/scripts/brewing.js";
import { checkContents, checkLanding, clearBrew } from "../folklore_legends_bp/scripts/cauldrons.js";

function testWorld() {
    const data = new Map();
    return {
        getDynamicProperty: key => data.get(key),
        setDynamicProperty: (key, value) => value === undefined ? data.delete(key) : data.set(key, value),
    };
}

const server = {
    world: testWorld(),
    Potions: { resolve: (effect, delivery) => ({ effect, delivery }) },
    MolangVariableMap: class {
        setColorRGBA(key, color) { this[key] = color; }
        setFloat(key, value) { this[key] = value; }
    },
};

function rolls(...values) {
    return () => values.shift();
}

function cauldron(x, fluid = "Water", fillLevel = 1) {
    const container = {
        fillLevel,
        getFluidType: () => fluid,
        setPotion(item) {
            this.potion = item;
            fluid = "Potion";
            this.fillLevel = 1;
        },
    };
    return {
        x, y: 64, z: -3, location: { x, y: 64, z: -3 }, typeId: "minecraft:cauldron", container,
        getComponent: id => id === "minecraft:fluid_container" ? container : undefined,
    };
}

function witch(...blocks) {
    const effects = [];
    const dimension = {
        id: "minecraft:overworld",
        getBlock({ x, y, z }) {
            return blocks.find(b => b.x === x && b.y === y && b.z === z);
        },
        getBlockFromRay() {},
        playSound: (id, pos) => effects.push([id, pos]),
        spawnParticle: (id, pos, variables) => effects.push([id, pos, variables]),
    };
    for (const block of blocks) block.dimension = dimension;
    return {
        isValid: true, dimension, effects,
        location: { x: -0.5, y: 64, z: -2.5 },
        getHeadLocation() { return { ...this.location, y: this.location.y + 1.8 }; },
        lookAt(pos) { this.facing = pos; },
        playAnimation(id) { this.animation = id; },
    };
}

test("Cuca tips her gourd over the nearest water, keeps the level and brews one splash potion", () => {
    const far = cauldron(-3);
    const near = cauldron(0, "Water", 0.5);
    const cuca = witch(far, near);
    const pour = startBrewing(cuca, server, rolls(0.2, 0));
    const rim = { x: 0.5, y: 65, z: -2.5 };
    assert.deepEqual(cuca.facing, rim);
    assert.equal(cuca.animation, "animation.folklore_legends.cuca.pour");
    assert.equal(near.container.potion, undefined);
    pour();
    assert.deepEqual(near.container.potion, { effect: "minecraft:slowness", delivery: "ThrownSplash" });
    assert.equal(near.container.fillLevel, 0.5);
    assert.deepEqual(cuca.effects[0], ["cauldron.fillpotion", rim]);
    assert.deepEqual(cuca.effects[1].slice(0, 2), ["minecraft:cauldron_spell_emitter", rim]);
    assert.equal(far.container.potion, undefined);
    startBrewing(cuca, server, () => 0.9)();
    assert.deepEqual(far.container.potion, { effect: "minecraft:harming", delivery: "ThrownSplash" });
    assert.equal(startBrewing(cuca, server), undefined);
});

test("no pouring into empty, non-water, distant or obstructed cauldrons", () => {
    for (const block of [cauldron(0, "Water", 0), cauldron(0, "Potion"), cauldron(0, "PowderSnow"),
                         cauldron(0, "Lava"), cauldron(2)]) {
        assert.equal(startBrewing(witch(block), server), undefined);
    }
    const cuca = witch(cauldron(1));
    cuca.dimension.getBlockFromRay = () => ({ block: { x: 0, y: 65, z: -3 } });
    assert.equal(startBrewing(cuca, server), undefined);
});

test("recheck the cauldron and Cuca after the wind-up", () => {
    for (const interrupt of [
        (cuca, block) => { block.container.fillLevel = 0; },
        (cuca, block) => { block.typeId = "minecraft:stone"; },
        cuca => { cuca.location.x += 6; },
        cuca => { cuca.isValid = false; },
        cuca => { cuca.dimension = { id: "minecraft:nether" }; },
    ]) {
        const block = cauldron(0);
        const cuca = witch(block);
        const pour = startBrewing(cuca, server);
        interrupt(cuca, block);
        pour();
        assert.equal(block.container.potion, undefined);
        assert.deepEqual(cuca.effects, []);
    }
});

test("two witches cannot replace each other’s brew", () => {
    const block = cauldron(0);
    const first = startBrewing(witch(block), server, rolls(0.2, 0));
    const second = startBrewing(witch(block), server, () => 0.9);
    first();
    second();
    assert.equal(block.container.potion.effect, "minecraft:slowness");
});

const colors = [
    ["slowness", 0.2, 0.6, 1],
    ["healing", 1, 0.1, 0.16],
    ["poison", 0.32, 1, 0.1],
    ["fire_resistance", 1, 0.62, 0.04],
    ["harming", 0.78, 0.15, 1],
];

test("each ordinary potion has a distinct colour at and above the 20% cutoff", () => {
    for (const [i, [effect, red, green, blue]] of colors.entries()) {
        const block = cauldron(0);
        const cuca = witch(block);
        startBrewing(cuca, server, rolls(0.2, i / 5))();
        assert.equal(block.container.potion.effect, "minecraft:" + effect);
        assert.equal(cuca.effects.length, 2);
        const variables = cuca.effects[1][2];
        assert.deepEqual(variables["variable.color"], { red, green, blue, alpha: 1 });
        assert.equal(variables["variable.particlecount"], 30);
    }
});

test("below 20% Cuca picks one surprise potion and shows all five colours", () => {
    const surprises = ["swiftness", "leaping", "regeneration", "strength", "water_breathing"];
    for (const [i, effect] of surprises.entries()) {
        const block = cauldron(0);
        const cuca = witch(block);
        startBrewing(cuca, server, rolls(i ? 0.199999 : 0, (i + 0.99) / 5))();
        assert.deepEqual(block.container.potion, { effect: "minecraft:" + effect, delivery: "ThrownSplash" });
        const bursts = cuca.effects.slice(1).map(([, , vars]) => vars);
        assert.deepEqual(bursts.map(vars => vars["variable.color"]),
            colors.map(([, red, green, blue]) => ({ red, green, blue, alpha: 1 })));
        assert.equal(bursts.reduce((sum, vars) => sum + vars["variable.particlecount"], 0), 30);
    }
});

function brewedCauldron(chance, choice) {
    const world = testWorld();
    const block = cauldron(-2);
    const cuca = witch(block);
    startBrewing(cuca, { ...server, world }, rolls(chance, choice))();
    const player = {
        id: "alex", dimension: cuca.dimension, location: { x: -1.5, y: 64.31, z: -2.5 },
        isOnGround: true, getGameMode: () => "Survival", effects: [],
        addEffect(id, ticks) { this.effects.push([id, ticks]); },
    };
    return { world, block, player };
}

test("all ten brews give the bottled effect on landing, including the original rainbow roll", () => {
    const ordinary = ["slowness", "instant_health", "poison", "fire_resistance", "instant_damage"];
    const rainbow = ["speed", "jump_boost", "regeneration", "strength", "water_breathing"];
    for (const [chance, effects] of [[0.75, ordinary], [0.1, rainbow]]) {
        for (const [i, effect] of effects.entries()) {
            const { world, block, player } = brewedCauldron(chance, i / 5);
            const occupants = new Map();
            player.isOnGround = false;
            checkLanding(world, player, occupants);
            assert.equal(player.effects.length, 0);
            player.isOnGround = true;
            for (let t = 0; t < 30; t++) checkLanding(world, player, occupants);
            assert.equal(player.effects.length, 1);
            assert.equal(player.effects[0][0], "minecraft:" + effect);
            assert.equal(player.effects[0][1] === 1, effect.startsWith("instant_"));
            assert.equal(block.container.fillLevel, 1);
            assert.equal(block.container.getFluidType(), "Potion");
        }
    }
});

test("players trigger independently, and jumping out and back in gives another dose", () => {
    const { world, player } = brewedCauldron(0.8, 0.99);
    const occupants = new Map();
    const friend = { ...player, id: "sam", effects: [] };
    player.location.y = 65;
    checkLanding(world, player, occupants);
    checkLanding(world, friend, occupants);
    assert.deepEqual(friend.effects, [["minecraft:instant_damage", 1]]);
    player.isOnGround = false;
    checkLanding(world, player, occupants);
    player.isOnGround = true;
    checkLanding(world, player, occupants);
    assert.equal(player.effects.length, 1);
    player.location.y = 65.5;
    player.isOnGround = false;
    checkLanding(world, player, occupants);
    player.location.y = 64.32;
    player.isOnGround = true;
    checkLanding(world, player, occupants);
    assert.equal(player.effects.length, 2);
});

test("rim, adjacent blocks, spectators, other dimensions and untracked potions have no effect", () => {
    const { world, player } = brewedCauldron(0.5, 0.4);
    const occupants = new Map();
    for (const x of [-1.95, -0.5]) {
        checkLanding(world, { ...player, location: { ...player.location, x } }, occupants);
    }
    checkLanding(world, { ...player, getGameMode: () => "Spectator" }, occupants);
    checkLanding(world, { ...player, dimension: { ...player.dimension, id: "minecraft:nether" } }, occupants);
    checkLanding(testWorld(), player, occupants);
    assert.deepEqual(player.effects, []);
});

test("taking one bottle preserves a brew, draining or breaking the cauldron forgets it", () => {
    const { world, block, player } = brewedCauldron(0.1, 0.9);
    block.container.fillLevel = 0.5;
    checkContents(world, block);
    checkLanding(world, player, new Map());
    assert.deepEqual(player.effects, [["minecraft:water_breathing", 3600]]);
    block.container.fillLevel = 0;
    checkContents(world, block);
    block.container.fillLevel = 1;
    checkLanding(world, player, new Map());
    assert.equal(player.effects.length, 1);

    const other = brewedCauldron(0.6, 0);
    clearBrew(other.world, other.block);
    checkLanding(other.world, other.player, new Map());
    assert.deepEqual(other.player.effects, []);
});

test("landing rechecks the live block even if the change did not fire an event", () => {
    for (const change of [
        block => { block.typeId = "minecraft:air"; },
        block => { block.container.getFluidType = () => "Water"; },
        block => { block.container.fillLevel = 0; },
    ]) {
        const { world, block, player } = brewedCauldron(0.6, 0);
        change(block);
        checkLanding(world, player, new Map());
        assert.deepEqual(player.effects, []);
    }
});
