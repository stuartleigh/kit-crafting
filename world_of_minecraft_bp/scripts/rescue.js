// Each player has a rescue chapter and independent side quest counters.
// Earlier saves have no side quests until the first one is accepted.
export const BOOK = "wom:quest_book";
export const BOLT = "wom:bolt";
export const STATE = "wom:operation_cluck";
export const HOME = "minecraft:overworld";
export const chapters = [
    {name:"Operation Cluck"}, {name:"A tiny SOS"}, {name:"Three loose cogs"},
    {name:"Jump-start!"}, {name:"Homeward bound"}, {name:"Bolt's best friend"}
];
export const starQuest = {name:"A Star for Bolt", difficulty:"elite", target:"minecraft:wither", xp:100};
export const boards = [
    {id:"side", name:"Side quests", intro:"Help Bolt in the Overworld while you work on the rescue."},
    {id:"adventures", name:"Adventures", intro:"Tinker Pip needs supplies and a safe path for Bolt. Hunts count in any dimension."},
    {id:"elite", name:"Elite quests", intro:"Bring your best gear! Find these enemies in the world. Accepting a quest won't summon one."}
];
export const sideQuests = [
    {id:"coop", board:"side", task:"Chop logs", name:"A Coop for Bolt", target:5, xp:15,
        event:"mine", dimension:HOME,
        matches:id=>/^minecraft:(stripped_)?[a-z_]+_log$/.test(id)},
    {id:"parts", board:"side", name:"Spare Parts", task:"Mine stone", target:8, xp:20,
        event:"mine", dimension:HOME, matches:id=>rocks.has(id)},
    {id:"feathers", board:"adventures", name:"Copper Feathers", task:"Mine copper ore", target:6, xp:25,
        event:"mine", matches:id=>id==="minecraft:copper_ore" || id==="minecraft:deepslate_copper_ore",
        item:"iron_ingot", amount:4},
    {id:"trail", board:"adventures", name:"Light the Trail", task:"Place torches", target:10, xp:20,
        event:"place", matches:id=>id==="minecraft:torch" || id==="minecraft:soul_torch",
        item:"lantern", amount:3},
    {id:"sky", board:"adventures", name:"Sky Scout", task:"Reach Y 150 in the Overworld", target:1, xp:35,
        event:"height", dimension:HOME, matches:y=>y>=150, item:"spyglass", amount:1},
    {id:"patrol", board:"adventures", name:"Coop Patrol", task:"Defeat zombies", target:5, xp:30,
        event:"kill", matches:id=>["minecraft:zombie","minecraft:husk","minecraft:drowned"].includes(id),
        item:"golden_carrot", amount:5},
    {id:"webs", board:"adventures", name:"Web Busters", task:"Defeat spiders", target:4, xp:30,
        event:"kill", matches:id=>id==="minecraft:spider" || id==="minecraft:cave_spider",
        item:"arrow", amount:24},
    {id:"wings", board:"adventures", name:"Hot Wings", task:"Defeat blazes", target:4, xp:45,
        event:"kill", matches:id=>id==="minecraft:blaze", item:"golden_apple", amount:2},
    {id:"armour", board:"elite", difficulty:"elite", name:"Ancient Armour", task:"Mine ancient debris", target:8, xp:90,
        event:"mine", dimension:"minecraft:nether", matches:id=>id==="minecraft:ancient_debris",
        item:"netherite_scrap", amount:2},
    {id:"tide", board:"elite", difficulty:"elite", name:"Temple Tide", task:"Defeat elder guardians", target:3, xp:110,
        event:"kill", matches:id=>id==="minecraft:elder_guardian", item:"heart_of_the_sea", amount:1},
    {id:"echo", board:"elite", difficulty:"elite", name:"Echo Hunter", task:"Defeat a Warden", target:1, xp:150,
        event:"kill", matches:id=>id==="minecraft:warden", item:"totem_of_undying", amount:1},
    {id:"dragon", board:"elite", difficulty:"elite", name:"Dragon Slayer", task:"Defeat the Ender Dragon", target:1, xp:200,
        event:"kill", matches:id=>id==="minecraft:ender_dragon", item:"diamond", amount:8}
];
const byId=new Map(sideQuests.map(q=>[q.id,q]));

export function rewardText(q) {
    return q.xp+" XP"+(q.item ? " + "+q.amount+" × "+q.item.replace(/_/g," ") : "");
}

export function acceptSideQuests(s,quests) {
    const side=[...(s.side ?? [])];
    for (const q of quests) {
        if (!side.some(entry=>entry.id===q.id)) {
            // Insert the quest above whichever chapter was current when accepted.
            side.push({id:q.id,count:0,after:s.star ? 5 : Math.min(s.stage,4)});
        }
    }
    return {...s,side};
}

export function sideProgress(s) {
    return (s.side ?? []).map(entry=>{
        const quest=byId.get(entry.id);
        const counter=entry.count+"/"+quest.target;
        return {quest,after:entry.after,done:entry.count>=quest.target,counter,
            detail:quest.task+(quest.target>1 ? " • "+counter : "")};
    });
}

export function recordEvent(s,event,value,dimension) {
    const completed=[];
    let changed=false;
    const side=(s.side ?? []).map(entry=>{
        const q=byId.get(entry.id);
        if (q.event!==event || entry.count>=q.target ||
            (q.dimension && q.dimension!==dimension) || !q.matches(value)) return entry;
        changed=true;
        const count=entry.count+1;
        if (count===q.target) completed.push(q);
        return {...entry,count};
    });
    return {next:changed ? {...s,side} : s,completed};
}
export function questTitle(quest) {
    return quest.name + (quest.difficulty==="elite" ? " §6§l[Elite]§r" : "");
}

// Invisible formatting codes route only our messages to the corner HUD.
// Keep this marker in sync with the resource pack's ui/hud_screen.json.
export const TRACKER_MARK = "§0§6§b§r";
export function questStack(s, objective, page=0) {
    if (!s.hints) return "";
    const sides=sideProgress(s);
    const rows=sides.filter(row=>row.after===0);
    for (let i=1; i<=Math.min(s.stage,4); i++) {
        rows.push({quest:chapters[i], done:i<s.stage, detail:objective});
        rows.push(...sides.filter(row=>row.after===i));
    }
    if (s.star==="active" || s.star==="complete") {
        rows.push({quest:starQuest, done:s.star==="complete", detail:"Defeat the Wither"});
        rows.push(...sides.filter(row=>row.after===5));
    }
    // Keep active quests together at the top, newest first. Leave room for
    // their objectives on smaller displays before adding completed history.
    rows.reverse();
    const active=rows.filter(row=>!row.done);
    // Always show rescue directions. Rotate extra side quests in compact
    // groups so the tracker stays clear of the upper edge on smaller screens.
    if (active.length>3) {
        const sides=active.filter(row=>row.counter);
        const pages=Math.ceil(sides.length/5);
        const current=page%pages;
        const visible=sides.slice(current*5,current*5+5);
        const lines=active.filter(row=>!row.counter || visible.includes(row)).map(row=>
            "§e"+questTitle(row.quest)+"§r §f"+(row.counter ?? "\n"+row.detail)+"§r");
        if (pages>1) lines.unshift("§7Quests "+(current+1)+"/"+pages+"§r");
        return TRACKER_MARK+lines.join("\n");
    }
    const history=rows.filter(row=>row.done).slice(0,Math.max(0,7-active.length*2));
    const lines=[...active,...history].map(({quest,done,detail})=>{
        if (done) return "§a✓ §7"+questTitle(quest)+"§r";
        return "§e"+questTitle(quest)+"§r\n§f"+detail+"§r";
    });
    return lines.length ? TRACKER_MARK+lines.join("\n") : "";
}
export const rocks = new Set(["stone","cobblestone","deepslate","cobbled_deepslate","andesite","diorite",
    "granite","tuff","calcite","blackstone","basalt","sandstone","red_sandstone"].map(n=>"minecraft:"+n));

export function begin(home, site) {
    return { stage:1, home:{...home}, site:{...site}, count:0, id:"", stay:false, hints:true };
}
export function distance(a,b) {
    return Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);
}
export function direction(p,view,target) {
    const dx=target.x-p.x, dz=target.z-p.z;
    const turn=Math.atan2(view.x*dz-view.z*dx,view.x*dx+view.z*dz);
    const words=["Ahead","Ahead right","Right","Back right","Behind you","Back left","Left","Ahead left"];
    const vertical=target.y-p.y;
    const bearing=words[(Math.round(turn*4/Math.PI)+8)%8];
    const hint=Math.abs(vertical)>3 ? (vertical>0 ? " • higher" : " • lower") : "";
    return bearing+" • "+Math.ceil(distance(p,target))+" blocks"+hint;
}
export function goal(s) {
    switch (s.stage) {
        case 1: return "Find the little robot with the red antenna.";
        case 2: return s.count<3 ? "Mine stone for cogs  "+s.count+"/3" : "Use your Quest Book beside Bolt to fit the cogs.";
        case 3: return "Tap jump beside Bolt  "+s.count+"/3";
        case 4: return "Lead Bolt back to where you started.";
        default: return "Rescue complete!";
    }
}
export function advance(s,action,byBolt=false,home=false) {
    if (s.stage===1 && action==="find" && byBolt) return {...s,stage:2};
    if (s.stage===2 && action==="mine" && s.count<3) return {...s,count:s.count+1};
    if (s.stage===2 && s.count===3 && action==="fix" && byBolt) return {...s,stage:3,count:0};
    if (s.stage===3 && action==="jump" && byBolt) {
        return s.count===2 ? {...s,stage:4,count:0} : {...s,count:s.count+1};
    }
    if (s.stage===4 && action==="claim" && home && byBolt) return {...s,stage:5};
    return s;
}
