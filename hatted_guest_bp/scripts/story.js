// Story time advances in active seconds. Trial time is measured in game ticks.
export const trials = ["hide_seek", "statues", "stare"];
const early = ["watch", "window", "behind", "music"];
const middle = ["door", "ladder", "stairs", "invitation", "footsteps", "corner", "gift",
    "breathing", "footstep_echo", "window_reach"];
const late = ["door_entry", "hide_seek", "statues", "curtain_call", "hunt"];
export const events = [...early, ...middle, ...late, "finale", "stare", "rage"];

export function newStory() {
    return { id: Math.random().toString(36).slice(2), age: 0, wait: 90, pace: 0, round: 0,
        finale: false, finished: false, paused: false, glass: false, members: [],
        recent: [], plays: {}, homeAfter: 0, encoreAfter: 0 };
}

export function interval(s) {
    return s.pace || 65 + Math.floor(Math.random() * 61) + (s.age < 900 ? 30 : 0);
}

function home(n) { return n === "door_entry" || n === "window_reach"; }
function encore(n) { return n === "footstep_echo" || n === "curtain_call"; }

export function candidates(s) {
    if (s.finale || s.age >= 3300) return ["finale"];
    const pool = [...early];
    if (s.age >= 900) pool.push(...middle);
    if (s.age >= 1800) pool.push(...late);
    return pool.filter(n => n !== s.recent[0] && !(home(n) && s.age < s.homeAfter)
        && !(encore(n) && s.age < s.encoreAfter))
        .map(n => ({ n, score: (s.recent.includes(n) ? 10000 - s.recent.indexOf(n) :
            (s.plays[n] || 0)) + Math.random() }))
        .sort((a, b) => a.score - b.score).map(v => v.n);
}

export function remember(s, name) {
    if (name === "finale") s.finale = true;
    if (home(name)) s.homeAfter = s.age + 600;
    if (encore(name)) s.encoreAfter = s.age + 240;
    s.recent = [name, ...s.recent.filter(n => n !== name)].slice(0, 5);
    s.plays[name] = (s.plays[name] || 0) + 1;
    s.wait = interval(s);
}

export function victory(s, finalRound) {
    if (!finalRound) return "trial_won";
    s.round++;
    s.finished = s.round >= trials.length;
    s.wait = s.finished ? 0 : 12;
    return s.finished ? "finished" : "round_won";
}

export function distance(a, b) { return Math.hypot(a.x-b.x, a.y-b.y, a.z-b.z); }

export function startTrial(name) {
    return { name, ticks: 0, mistakes: 0, phase: -1, seen: new Map(), gaze: 0,
        anchors: [], breached: false };
}

// Each observation is {id, location, visible, watching, range}. Test all members
// before advancing. A single broken freeze counts once for the whole party.
export function judge(trial, players, origin, step) {
    trial.ticks += step;
    const t = trial.ticks;
    if (players.some(p => distance(origin, p.location) > 40)) return { loss: "left_ring" };
    if (trial.name === "hide_seek") {
        if (t < 240) return { cue: "hide_count", count: Math.ceil((240-t)/20) };
        for (const p of players) {
            const seen = p.visible && p.range < 15 ? (trial.seen.get(p.id) || 0) + step : 0;
            trial.seen.set(p.id, seen);
            if (seen >= 20) return { loss: "found" };
        }
        return { win: t >= 720, cue: t < 280 ? "search_started" : "hide_remaining", search: true };
    }
    if (trial.name === "statues") {
        if (t < 140) return { cue: "statues_ready", count: Math.ceil((140-t)/20) };
        if (t >= 780) return { win: true };
        const phase = Math.floor((t-140)/80);
        const frozen = phase % 2 === 1;
        const changed = phase !== trial.phase;
        if (changed) {
            trial.phase = phase;
            trial.breached = false;
        }
        if (changed || (t-140)%80 <= 12) trial.anchors = players.map(p => ({ ...p.location }));
        if (frozen && !trial.breached && players.some((p,i) => distance(trial.anchors[i], p.location) > .22)) {
            trial.breached = true;
            if (++trial.mistakes >= 2) return { loss: "statues_lost" };
            return { cue: "moved", warning: true };
        }
        return { cue: frozen ? "freeze" : "dance", change: changed, frozen };
    }
    if (t < 120) return { cue: "stare_ready", count: Math.ceil((120-t)/20) };
    if (players.some(p => p.range < 3)) return { loss: "too_close" };
    trial.gaze = players.every(p => p.watching) ? trial.gaze + step : 0;
    if (trial.gaze >= 120) return { win: true };
    if (t >= 920) return { loss: "trial_lost" };
    return { cue: players.length > 1 ? "coop_stare" : "stare", advance: !players.some(p => p.watching) };
}
