import { saveBrew } from "./cauldrons.js";

const REACH = 2;

const BREWS = [
    { effect: "minecraft:slowness", color: { red: 0.2, green: 0.6, blue: 1 } },
    { effect: "minecraft:healing", color: { red: 1, green: 0.1, blue: 0.16 } },
    { effect: "minecraft:poison", color: { red: 0.32, green: 1, blue: 0.1 } },
    { effect: "minecraft:fire_resistance", color: { red: 1, green: 0.62, blue: 0.04 } },
    { effect: "minecraft:harming", color: { red: 0.78, green: 0.15, blue: 1 } },
];
const SURPRISES = [
    "minecraft:swiftness", "minecraft:leaping", "minecraft:regeneration",
    "minecraft:strength", "minecraft:water_breathing",
];

function pickBrew(random) {
    // Roll once per pour. Every bottle drawn from this batch gets the same effect.
    if (random() < 0.2) {
        const effect = SURPRISES[Math.floor(random() * SURPRISES.length)];
        return { effect, sparks: BREWS };
    }
    const brew = BREWS[Math.floor(random() * BREWS.length)];
    return { effect: brew.effect, sparks: [brew] };
}

function distanceTo({ x, y, z }, pos) {
    return Math.hypot(pos.x + 0.5 - x, pos.y - y, pos.z + 0.5 - z);
}

function rim(pos) {
    return { x: pos.x + 0.5, y: pos.y + 1, z: pos.z + 0.5 };
}

function reachableWater(cuca, pos) {
    const dimension = cuca.dimension;
    let block;
    try {
        block = dimension.getBlock(pos);
    } catch {
        // Skip positions beyond the world height limit or a loaded chunk.
        return;
    }
    if (block?.typeId !== "minecraft:cauldron") return;
    // The block's cauldron_liquid state alone cannot distinguish an existing potion.
    const fluid = block.getComponent("minecraft:fluid_container");
    if (!fluid || fluid.fillLevel <= 0 || fluid.getFluidType() !== "Water") return;

    const head = cuca.getHeadLocation();
    const target = rim(pos);
    const ray = { x: target.x - head.x, y: target.y - head.y, z: target.z - head.z };
    const length = Math.hypot(ray.x, ray.y, ray.z);
    if (length > 0) {
        const hit = dimension.getBlockFromRay(head, ray, { maxDistance: length })?.block;
        if (hit && (hit.x !== pos.x || hit.y !== pos.y || hit.z !== pos.z)) return;
    }
    return fluid;
}

// Dimension.getBlocks isn't available in the 2.4.0 API used by Education.
function* nearbyPositions(location) {
    const x = Math.floor(location.x);
    const y = Math.floor(location.y);
    const z = Math.floor(location.z);
    for (let dx = -REACH; dx <= REACH; dx++) {
        for (let dz = -REACH; dz <= REACH; dz++) {
            for (let dy = -1; dy <= 1; dy++) {
                yield { x: x + dx, y: y + dy, z: z + dz };
            }
        }
    }
}

// Return the action for the instant the gourd tips, halfway through the animation.
export function startBrewing(cuca, { Potions, MolangVariableMap, world }, random = Math.random) {
    const dimension = cuca.dimension;
    let nearest;
    let best = REACH;
    const origin = cuca.location;
    for (const pos of nearbyPositions(origin)) {
        const distance = distanceTo(origin, pos);
        if (distance <= best && reachableWater(cuca, pos)) {
            nearest = pos;
            best = distance;
        }
    }
    if (!nearest) return;

    const target = rim(nearest);
    cuca.lookAt(target);
    cuca.playAnimation("animation.folklore_legends.cuca.pour");
    return () => {
        // A player or another witch may have changed this cauldron during the wind-up.
        if (!cuca.isValid || cuca.dimension.id !== dimension.id || distanceTo(cuca.location, nearest) > REACH) return;
        const water = reachableWater(cuca, nearest);
        if (!water) return;

        const { effect, sparks } = pickBrew(random);
        const level = water.fillLevel;
        water.setPotion(Potions.resolve(effect, "ThrownSplash"));
        if (water.fillLevel !== level) water.fillLevel = level;
        saveBrew(world, dimension, nearest, effect);
        dimension.playSound("cauldron.fillpotion", target);
        // Keep the potion's native liquid colour. The sparks signal the roll.
        for (const { color } of sparks) {
            const variables = new MolangVariableMap();
            variables.setColorRGBA("variable.color", { ...color, alpha: 1 });
            variables.setFloat("variable.particlecount", 30 / sparks.length);
            dimension.spawnParticle("minecraft:cauldron_spell_emitter", target, variables);
        }
    };
}
