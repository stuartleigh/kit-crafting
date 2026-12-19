import { BlockTypes, BlockVolume } from "@minecraft/server";
import { distance } from "./story.js";

export const offset = (p, x, y, z) => ({ x: p.x+x, y: p.y+y, z: p.z+z });
const flat = p => ({ x: Math.floor(p.x), y: Math.floor(p.y), z: Math.floor(p.z) });
export const center = p => offset(flat(p), .5, 0, .5);
const directions = [[1,0],[-1,0],[0,1],[0,-1]];

export function block(dim, p) {
    try { return dim.getBlock(flat(p)); } catch { return undefined; } // ungenerated chunk or world edge
}
export function clear(b) {
    return b && (b.isAir || /^minecraft:(short_grass|tall_grass|snow_layer|fern|ladder)$/.test(b.typeId));
}
export function landing(dim, p, minHeight = 2) {
    const feet = center(p);
    for (const dy of [0,-1,1,-2,2,-3,3]) {
        const q = offset(feet, 0, dy, 0);
        const floor = block(dim, offset(q, 0, -1, 0));
        if (!floor || clear(floor) || floor.isLiquid || /door|fence|wall$|cactus|fire|magma|powder_snow|glass_pane/.test(floor.typeId)) continue;
        if (clear(block(dim, q)) && clear(block(dim, offset(q,0,1,0))) &&
            (minHeight === 2 || clear(block(dim, offset(q,0,2,0))))) return q;
    }
}
export function polar(p, r, angle) {
    return offset(p, r*Math.cos(angle), 0, r*Math.sin(angle));
}
export function behind(player, radius) {
    const v = player.getViewDirection();
    return polar(player.location, -radius, Math.atan2(v.z, v.x));
}
export function away(player, min, max, back = false, sight = false) {
    const v = player.getViewDirection();
    const base = Math.atan2(v.z, v.x);
    for (let i = 0; i < 28; i++) {
        const angle = back ? base + Math.PI + (Math.random()-.5)*1.3 :
            base + (i < 6 ? (Math.random()-.5)*1.55 : Math.random()*Math.PI*2);
        const p = landing(player.dimension, polar(player.location, min+Math.random()*(max-min), angle), i < 18 ? 3 : 2);
        if (p && (!sight || visible(player.dimension, player.getHeadLocation(), offset(p,0,2,0)))) return p;
    }
}

function kind(id) {
    if (!id.startsWith("minecraft:")) return;
    if (/glass(_pane)?$/.test(id) && !id.includes("hard_")) return "window";
    if (id.endsWith("_door") && !/iron|copper/.test(id)) return "door";
    if (id.endsWith("_stairs")) return "stairs";
    if (id === "minecraft:ladder") return "ladder";
}
let ids, glass;
function catalog() {
    if (!ids) {
        ids = BlockTypes.getAll().map(b => b.id).filter(id => kind(id));
        glass = ids.filter(id => kind(id) === "window");
    }
}
export function features(player) {
    catalog();
    const origin = flat(player.location), dim = player.dimension;
    const min = offset(origin,-10,-4,-10), max = offset(origin,10,6,10);
    min.y = Math.max(dim.heightRange.min, min.y);
    max.y = Math.min(dim.heightRange.max-1, max.y);
    const volume = dim.getBlocks(new BlockVolume(min,max), {includeTypes: ids}, true);
    const result = {};
    for (const point of volume.getBlockLocationIterator()) {
        const b = block(dim, point);
        if (!b) continue;
        const k = kind(b.typeId);
        if (!k || (k === "door" && b.permutation.getState("upper_block_bit"))) continue;
        if (!result[k] || distance(point,origin) < distance(result[k],origin)) result[k] = {...point};
    }
    return result;
}
export function beside(player, point, outside = true) {
    const options = directions.map(([x,z]) => landing(player.dimension, offset(point,x,0,z)))
        .filter(p => p && distance(p,player.location) > 1.3)
        .sort((a,b) => distance(b,player.location) - distance(a,player.location));
    return outside ? options[0] : options[options.length-1];
}
export function top(dim, point, k) {
    for (let i=0; i<16; i++) {
        const next = (k === "stairs" ? directions : [[0,0]]).map(([x,z]) => offset(point,x,1,z))
            .find(q => kind(block(dim,q)?.typeId ?? "") === k);
        if (!next) break;
        point = next;
    }
    return point;
}
export function openDoor(dim, p) {
    const door = block(dim,p);
    if (!door || kind(door.typeId) !== "door" || door.permutation.getState("open_bit") ||
        door.getRedstonePower() || door.above()?.getRedstonePower()) return;
    door.setPermutation(door.permutation.withState("open_bit", true));
    dim.playSound("open.wooden_door", p);
}
export function visible(dim, from, to, throughGlass = false) {
    const d = distance(from, to);
    if (d < .2) return true;
    if (throughGlass) catalog();
    const ray = { x:(to.x-from.x)/d, y:(to.y-from.y)/d, z:(to.z-from.z)/d };
    return !dim.getBlockFromRay(from, ray, {maxDistance:d-.1, includeLiquidBlocks:false,
        includePassableBlocks:false, ...(throughGlass ? {excludeTypes:glass} : {})});
}
export function looking(p, point, tolerance = .965) {
    const eye = p.getHeadLocation(), v = p.getViewDirection();
    return v.x*(point.x-eye.x)+v.y*(point.y-eye.y)+v.z*(point.z-eye.z) > distance(eye,point)*tolerance;
}
export function face(cat, point) {
    const p = cat.location;
    cat.setRotation({x:0, y:Math.atan2(p.x-point.x,point.z-p.z)*180/Math.PI});
}
export function walk(cat, goal, speed) {
    const p = cat.location, dx = goal.x-p.x, dz = goal.z-p.z;
    const d = Math.hypot(dx,dz);
    if (d < .55) return false;
    face(cat, goal);
    const v = cat.getVelocity();
    const step = block(cat.dimension, offset(p, dx/d*.6, .2, dz/d*.6));
    const jump = step && cat.isOnGround && !clear(step) && clear(block(cat.dimension,offset(step.location,0,1,0)));
    cat.applyImpulse({ x:dx/d*speed-v.x, y:jump ? .41 : 0, z:dz/d*speed-v.z });
    return true;
}
