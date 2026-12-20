import test from "node:test";
import assert from "node:assert/strict";
import { onBlanternImpact } from "../horror_kids_bp/scripts/blantern.js";

function player(mode, distance) {
    return {
        distance, effects: [],
        getGameMode: () => mode,
        addEffect(...args) { this.effects.push(args); },
    };
}

function impact(...players) {
    const location = {x: 30, y: 64, z: -70};
    return {
        source: {typeId: "horror_kids:blantern"},
        projectile: {typeId: "minecraft:dragon_fireball"},
        location,
        dimension: {
            getPlayers(query) {
                assert.deepEqual(query.location, location);
                return players.filter(p => p.distance <= query.maxDistance);
            },
        },
    };
}

test("Blantern impacts affect nearby Survival and Adventure players once for five seconds", () => {
    const direct = player("Survival", 0);
    const nearby = player("Adventure", 3);
    const excluded = [player("Survival", 3.1), player("Creative", 1), player("Spectator", 0)];
    onBlanternImpact(impact(direct, nearby, ...excluded));
    for (const p of [direct, nearby]) {
        assert.deepEqual(p.effects, [
            ["slowness", 100, {amplifier: 0}],
            ["darkness", 100, {amplifier: 0}],
        ]);
    }
    for (const p of excluded) assert.deepEqual(p.effects, []);
});

test("dragon, unattributed and unrelated projectiles never apply Blantern effects", () => {
    const target = player("Survival", 1);
    const event = impact(target);
    onBlanternImpact({...event, source: {typeId: "minecraft:ender_dragon"}});
    onBlanternImpact({...event, source: undefined});
    onBlanternImpact({...event, projectile: {typeId: "minecraft:arrow"}});
    assert.deepEqual(target.effects, []);
});
