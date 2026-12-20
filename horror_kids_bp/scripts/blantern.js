const SPLASH_RADIUS = 3;
const EFFECT_TICKS = 5 * 20;

// The projectile still creates its usual dragon breath cloud. Only the initial
// impact adds these effects, whether the shot hits a player or the ground.
export function onBlanternImpact(event) {
    if (event.source?.typeId !== "horror_kids:blantern" ||
        event.projectile.typeId !== "minecraft:dragon_fireball") return;

    const players = event.dimension.getPlayers({location: event.location, maxDistance: SPLASH_RADIUS});
    for (const player of players) {
        if (!["Survival", "Adventure"].includes(player.getGameMode())) continue;
        player.addEffect("slowness", EFFECT_TICKS, {amplifier: 0});
        player.addEffect("darkness", EFFECT_TICKS, {amplifier: 0});
    }
}
