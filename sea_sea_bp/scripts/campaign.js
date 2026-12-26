export const stages = [
    { id: "grabalita", pool: ["puffer", "jelly", "snapper"],
       name: "Grabalita Fabalita", place: "Coral Reef", goal: 5, core: "Chain", warning: "Chain! Dodge sideways!" },
    { id: "swaptopus", pool: ["eel", "crab", "angler"],
       name: "Swaptopus", place: "Glowcap Grotto", goal: 7, core: "Kelp", warning: "Tentacles! Leave the green ring!" },
    { id: "borbalimpa", pool: ["jelly", "crab", "eel", "snapper"],
       name: "Borbalimpa Bambalimpa", place: "Wreck Cove", goal: 9, core: "Pearl", warning: "Bubble trap! Swim clear!" },
    { id: "shampafymalimpa", pool: ["angler", "snapper", "puffer", "crab", "eel"],
       name: "Shampafymalimpa", place: "Starfall Deep", goal: 11, core: "Star", warning: "Eye pull! Swim away!" },
    { id: "follomanta", pool: ["snapper", "eel", "crab", "angler", "puffer"],
       name: "Follomanta", place: "Lava Trench", goal: 13, core: "Lava", warning: "Eruption! Leave the lava ring!" },
];

export const fish = new Set([
    "minecraft:cod", "minecraft:salmon", "minecraft:pufferfish", "minecraft:tropicalfish",
    ...stages.flatMap(stage => stage.pool.map(kind => "seasea:" + kind)),
]);
export const gun = "seasea:bubble_gun";
export const helmet = "seasea:diving_helmet";
export const damage = [4, 6, 8, 10, 12, 16];

export function read(player) {
    return JSON.parse(player.getDynamicProperty("seasea:run") ?? '{"stage":0,"kills":0,"tier":0}');
}

export function save(player, run) {
    player.setDynamicProperty("seasea:run", JSON.stringify(run));
}

export function progress(run) {
    const stage = stages[run.stage];
    if (!stage) return "§6Sea Sea complete! §fFollomanta defeated";
    const goal = run.kills < stage.goal ? run.kills + "/" + stage.goal + " defeated"
        : run.boss ? stage.name : "Dive to summon the boss";
    return "§b" + stage.place + "  §f" + goal;
}

export function countFish(player) {
    const run = read(player);
    const stage = stages[run.stage];
    if (!stage || run.kills >= stage.goal) return;
    run.kills++;
    save(player, run);
    player.onScreenDisplay.setActionBar(progress(run));
    if (run.kills === stage.goal) player.sendMessage("§b" + stage.name + " is ready! Stay in the water to face it.");
}

export function victory(player, dead, now) {
    const run = read(player);
    const stage = stages[run.stage];
    if (!stage || run.boss !== dead.id || dead.typeId !== "seasea:" + stage.id) return;
    delete run.boss;
    run.stage++;
    run.recoverAt = now + 600;
    run.kills = 0;
    save(player, run);
    const next = stages[run.stage];
    player.onScreenDisplay.setTitle(next ? "§b" + next.place : "§6Sea Sea complete!", {
        subtitle: stage.name + " defeated!", fadeInDuration: 5, stayDuration: 60, fadeOutDuration: 15,
    });
    player.playSound("random.levelup");
    player.sendMessage("§ePick up the " + stage.core + " Core to upgrade your Bubble Gun. §f" + progress(run));
}
