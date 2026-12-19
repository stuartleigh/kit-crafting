// Each player remembers where they met the party. Players arriving together
// share NPCs but their journals, progress and rewards remain independent.
export const GIVERS = [
    {type:"wom:tinker_pip", name:"Tinker Pip", board:"side", role:"Bolt's rescue and side quests",
        greeting:"My workshop is a mess! Can you find some supplies for Bolt?"},
    {type:"wom:ranger_fern", name:"Ranger Fern", board:"adventures", role:"Adventures",
        greeting:"Bolt left tiny claw marks on the mountain trail. Will you scout ahead?"},
    {type:"wom:captain_flint", name:"Captain Flint", board:"elite", role:"Elite quests",
        greeting:"I need a hero. Pick your mission and pack your best gear!"}
];
const campKey="wom:camp";
const range=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);

export function campFor(p) {
    const saved=p.getDynamicProperty(campKey);
    return typeof saved==="string" ? JSON.parse(saved) : {};
}

function campSpot(p,occupied,slot) {
    const view=p.getViewDirection();
    const forward=Math.atan2(view.z,view.x);
    const dim=p.dimension;
    for (const r of [6,4,8]) {
        for (let i=0;i<12;i++) {
            const angle=forward+[0,-.55,.55][slot]+Math.ceil(i/2)*(i%2 ? 1 : -1)*Math.PI/6;
            const x=Math.floor(p.location.x+Math.cos(angle)*r), z=Math.floor(p.location.z+Math.sin(angle)*r);
            if (occupied.some(q=>Math.hypot(q.x-x-.5,q.z-z-.5)<2.5)) continue;
            for (const dy of [0,1,-1,2,-2]) {
                const y=Math.floor(p.location.y)+dy;
                if (y-1<dim.heightRange.min || y+2>=dim.heightRange.max) continue;
                try {
                    const floor=dim.getBlock({x,y:y-1,z});
                    if (!floor || floor.isAir || floor.isLiquid ||
                        /fire|magma|cactus|fence|leaves|wall$|rail|portal|door|glass_pane|snow_layer|powder_snow|torch|slab|stairs|carpet|flower|grass$|sapling|berry|fern|vine/.test(floor.typeId)) continue;
                    const feet=dim.getBlock({x,y,z});
                    if (!(feet?.isAir || feet?.typeId==="minecraft:short_grass") ||
                        !dim.getBlock({x,y:y+1,z})?.isAir || !dim.getBlock({x,y:y+2,z})?.isAir) continue;
                    const pos={x:x+.5,y,z:z+.5};
                    const eye=p.getHeadLocation();
                    const length=range(eye,{...pos,y:y+1.2});
                    const ray={x:(pos.x-eye.x)/length,y:(y+1.2-eye.y)/length,z:(pos.z-eye.z)/length};
                    if (!dim.getBlockFromRay(eye,ray,{maxDistance:length-.5,includePassableBlocks:false})) return pos;
                } catch { /* Try a different column at an unloaded chunk boundary. */ }
            }
        }
    }
}

export function ensureCamp(p) {
    if (p.dimension.id!=="minecraft:overworld") return;
    const camp=campFor(p);
    const toCheck=GIVERS.filter(g=>!camp[g.type] || range(camp[g.type],p.location)<14);
    if (!toCheck.length) return;
    const local=p.dimension.getEntities({location:p.location,maxDistance:32,families:["wom_quest_giver"]});
    const occupied=local.map(npc=>npc.location);
    let changed=false;
    for (const g of toCheck) {
        const existing=local.find(npc=>npc.typeId===g.type);
        if (existing && camp[g.type] && range(existing.location,camp[g.type])<1) continue;
        const pos=existing?.location ?? campSpot(p,occupied,GIVERS.indexOf(g));
        if (!pos) continue;
        if (!existing) {
            const npc=p.dimension.spawnEntity(g.type,pos);
            npc.nameTag="§e"+g.name;
            npc.setRotation({x:0,y:Math.atan2(pos.x-p.location.x,p.location.z-pos.z)*180/Math.PI});
            occupied.push(pos);
        }
        camp[g.type]=pos;
        changed=true;
    }
    if (changed) {
        p.setDynamicProperty(campKey,JSON.stringify(camp));
        p.sendMessage("§6[Quest] §rLook for the gold §e!§r above the quest givers. Use Talk to get a quest.");
    }
}
