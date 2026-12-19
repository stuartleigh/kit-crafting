// No Minecraft imports here so the actual scheduling and placement can be tested offline.
export const LIGHT_SAVER = "horror_kids:light_saver";
export const AUTOMATIC_FAMILY = "horror_kids_automatic";
export const LAST_WAVE_DAY = "horror_kids:last_wave_day";
export const SPAWNING = Object.freeze({
    noon: 6000,
    noonWindow: 200,
    minWave: 8,
    maxWave: 12,
    minDistance: 12,
    maxDistance: 24,
    sharedRadius: 48,
    localCap: 12,
    loadedCap: 48,
    attemptsPerMob: 16,
});

function distanceSquared(a, b) {
    return (a.x - b.x) ** 2 + (a.y - b.y) ** 2 + (a.z - b.z) ** 2;
}

function spawnPosition(dimension, origin, players, positions, random) {
    const angle = random() * Math.PI * 2;
    const radius = SPAWNING.minDistance + random() * (SPAWNING.maxDistance - SPAWNING.minDistance);
    const position = {
        x: origin.x + Math.cos(angle) * radius,
        y: Math.floor(origin.y) + 1 + Math.floor(random() * 3),
        z: origin.z + Math.sin(angle) * radius,
    };
    if (players.some(p => distanceSquared(position, p.location) < SPAWNING.minDistance ** 2)) return;
    if (positions.some(p => distanceSquared(position, p) < 1)) return;
    // Flight needs no floor. Require two air blocks so the initial appearance
    // is in open space, even though these Vex-like mobs can subsequently phase.
    try {
        const feet = {x: Math.floor(position.x), y: position.y, z: Math.floor(position.z)};
        if (!dimension.getBlock(feet)?.isAir) return;
        if (!dimension.getBlock({...feet, y: feet.y + 1})?.isAir) return;
    } catch {
        // A candidate outside loaded chunks or world height is simply unsuitable.
        return;
    }
    return position;
}

export function runMiddaySpawning(world, random = Math.random) {
    const time = world.getTimeOfDay();
    if (time < SPAWNING.noon || time >= SPAWNING.noon + SPAWNING.noonWindow) return 0;
    const day = world.getDay();
    const lastDay = world.getDynamicProperty(LAST_WAVE_DAY);
    if (typeof lastDay === "number" && day <= lastDay) return 0;

    // Save BEFORE spawning: reloads, frozen time and partial failures cannot
    // turn one midday into an unlimited source of waves.
    world.setDynamicProperty(LAST_WAVE_DAY, day);
    if (!world.gameRules.doMobSpawning || world.getDifficulty() === "Peaceful") return 0;
    const dimension = world.getDimension("overworld");
    const players = world.getAllPlayers().filter(player =>
        player.dimension.id === dimension.id &&
        ["Survival", "Adventure"].includes(player.getGameMode()) &&
        (player.getComponent("minecraft:health")?.currentValue ?? 0) > 0
    ).sort((a, b) => a.id.localeCompare(b.id));
    if (!players.length) return 0;

    const automatic = dimension.getEntities({type: LIGHT_SAVER, families: [AUTOMATIC_FAMILY]});
    let total = automatic.length;
    const waveCenters = [];
    const newPositions = [];
    let spawned = 0;
    for (const player of players) {
        const origin = player.location;
        if (waveCenters.some(p => distanceSquared(p, origin) <= SPAWNING.sharedRadius ** 2)) continue;
        waveCenters.push(origin);
        const local = automatic.filter(mob =>
            distanceSquared(mob.location, origin) <= SPAWNING.sharedRadius ** 2
        ).length + newPositions.filter(p =>
            distanceSquared(p, origin) <= SPAWNING.sharedRadius ** 2
        ).length;
        const size = SPAWNING.minWave + Math.floor(random() * (SPAWNING.maxWave - SPAWNING.minWave + 1));
        const budget = Math.min(size, SPAWNING.localCap - local, SPAWNING.loadedCap - total);
        if (budget < SPAWNING.minWave) continue;
        const positions = [];
        for (let attempt = 0; attempt < budget * SPAWNING.attemptsPerMob && positions.length < budget; attempt++) {
            const position = spawnPosition(dimension, origin, players, [...newPositions, ...positions], random);
            if (position) positions.push(position);
        }
        // Don't produce a tiny surprise wave in an enclosed or unloaded area.
        if (positions.length < SPAWNING.minWave) continue;
        for (const position of positions) {
            let mob;
            try {
                mob = dimension.spawnEntity(LIGHT_SAVER, position);
                mob.triggerEvent("horror_kids:automatic_spawn");
            } catch (error) {
                // If initialization failed, never leave a persistent orphan.
                mob?.remove();
                throw error;
            }
            newPositions.push(position);
            total++;
            spawned++;
        }
    }
    return spawned;
}
