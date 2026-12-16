// Potion item IDs and status effect IDs differ for instant effects, speed and jumping.
// Durations are in ticks. Instant effects must run for just one tick.
const EFFECTS = {
    "minecraft:slowness": ["minecraft:slowness", 90 * 20],
    "minecraft:healing": ["minecraft:instant_health", 1],
    "minecraft:poison": ["minecraft:poison", 45 * 20],
    "minecraft:fire_resistance": ["minecraft:fire_resistance", 180 * 20],
    "minecraft:harming": ["minecraft:instant_damage", 1],
    "minecraft:swiftness": ["minecraft:speed", 180 * 20],
    "minecraft:leaping": ["minecraft:jump_boost", 180 * 20],
    "minecraft:regeneration": ["minecraft:regeneration", 45 * 20],
    "minecraft:strength": ["minecraft:strength", 180 * 20],
    "minecraft:water_breathing": ["minecraft:water_breathing", 180 * 20],
};

// The fluid component can identify a potion, but cannot read its effect back.
// Store the actual roll with the world, even if the witch despawns.
function brewKey(dimension, { x, y, z }) {
    return `folklore_legends:brew_${dimension.id.replace("minecraft:", "")}_${x}_${y}_${z}`;
}

export function saveBrew(world, dimension, pos, potion) {
    world.setDynamicProperty(brewKey(dimension, pos), potion);
}

function hasPotion(block) {
    if (block?.typeId !== "minecraft:cauldron") return false;
    const fluid = block.getComponent("minecraft:fluid_container");
    return fluid?.fillLevel > 0 && fluid.getFluidType() === "Potion";
}

export function clearBrew(world, block) {
    world.setDynamicProperty(brewKey(block.dimension, block.location), undefined);
}

export function checkContents(world, block) {
    if (block.typeId === "minecraft:cauldron" && !hasPotion(block)) clearBrew(world, block);
}

export function checkLanding(world, player, occupants) {
    const { x, y, z } = player.location;
    // A landing can be flush with the top. Keep the latch until the player's
    // feet actually leave the block, even if isOnGround flickers.
    const pos = { x: Math.floor(x), y: Math.floor(y - 0.001), z: Math.floor(z) };
    const key = brewKey(player.dimension, pos);
    if (occupants.get(player.id) === key) return;
    occupants.delete(player.id);

    if (!player.isOnGround || Math.abs(x - pos.x - 0.5) > 0.35 || Math.abs(z - pos.z - 0.5) > 0.35) return;
    const potion = world.getDynamicProperty(key);
    if (!potion || player.getGameMode() === "Spectator") return;
    const block = player.dimension.getBlock(pos);
    if (!block) return;
    if (!hasPotion(block)) {
        clearBrew(world, block);
        return;
    }

    const [effect, ticks] = EFFECTS[potion];
    occupants.set(player.id, key);
    player.addEffect(effect, ticks);
}
