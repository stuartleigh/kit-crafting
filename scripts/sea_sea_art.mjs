// Optional art rebuild. Pass the original Sea Sea checkout as the first argument.
// @napi-rs/canvas draws the game's pixel sprites directly from its source.
import { createRequire } from "node:module";
import { writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { stages } from "../sea_sea_bp/scripts/campaign.js";

const { createCanvas } = createRequire(import.meta.url)("@napi-rs/canvas");
const game = pathToFileURL(resolve(process.argv[2], "src") + "/");
globalThis.document = { createElement: () => createCanvas(1, 1) };
const { P, surface, box, bevel, oval, centered, random } = await import(new URL("pixel.js", game));
const { sprite, bubble, pearl } = await import(new URL("sprites.js", game));
const save = (g, path) => writeFileSync(path + ".png", g.canvas.toBuffer("image/png"));
const json = (path, obj) => writeFileSync("sea_sea_rp/" + path + ".json", JSON.stringify(obj, null, 2) + "\n");
const item = (g, name) => save(g, "sea_sea_rp/textures/items/seasea_" + name);
const rng = random(143);
const icon = surface(64, 64);
for (let i = 0; i < 8; i++) box(icon, [P.marine,P.ocean,P.gulf,P.gulf,P.trench,P.navy,P.deep,P.ink][i],0,8*i,64,8);
for (let i = 0; i < 15; i++) bubble(icon, rng()*64, rng()*64, 1 + Math.floor(rng()*3));
sprite(icon, "diver", 27, 31);
bubble(icon, 55, 38, 5, true);
centered(icon, "SEA SEA", 32, 51, P.lemon);
for (const pack of ["bp","rp","skins"]) enlarge(icon, 4, "sea_sea_" + pack + "/pack_icon");

const palette = { k:P.ink, d:P.deep, n:P.navy, b:P.denim, B:P.blue, s:P.sky, i:P.ice, f:P.foam, w:P.white,
    l:P.lemon, y:P.gold, o:P.orange, r:P.rust, c:P.cherry, R:P.red, p:P.rose, t:P.peach, a:P.cyan, g:P.azure, S:P.sand };
function pixels(g, x, y, rows) {
    rows.forEach((row,j) => [...row].forEach((ch,i) => {
        if (ch !== ".") box(g,palette[ch],x+i,y+j);
    }));
}

// Classic 64x64 UV nets. Wrap the pressure suit around each limb, then
// lay out the porthole, tank, raised scarf and brass hardware on top.
const skin = surface(64,64);
function suit(x,y,w,d,top,bottom,rows) {
    box(skin,palette[top],x+d,y,w,d);
    box(skin,palette[bottom],x+d+w,y,w,d);
    [...rows].forEach((c,i) => box(skin,palette[c],x,y+d+i,2*(w+d),1));
}
suit(0,0,8,8,"l","r","lllyyyor");
pixels(skin,8,8,["ylSSwlly","lgaaaagy","giBnnnBg","afkkkkkg","ikkwkwkg","gkkwkwkg","ognbbngo","royyyyor"]);
pixels(skin,40,8,["..SSww..",".Si.....","fw......","i.......","........","........","..BssB..",".oyyyyo."]);
for (const x of [0,16]) {
    pixels(skin,x,8,["ylSSllly","lllyyyyy","yyyooyyy","orrrrrro","yyoooyyo","oooooyoo","rrorrorr","rrrrrrrr"]);
    pixels(skin,x+32,10,["..lyyy..",".yooroy.",".orkkro.",".yorrro.","..orro.."]);
}
pixels(skin,24,8,["yyllllly","yyylllyy","oyyyyyyo","rrrrrrrr","oyooyooy","oorrrroo","rorrrror","rrccccrr"]);
suit(16,16,8,4,"R","k","cRnbbBbnnkkd");
pixels(skin,20,20,["pRRcRppt","cRpRRRcc","kncccknb","kybsnybk","kobBbokb","knBgbnkb","kbsibnkb","knbBbkkb","kknnnkkk","kkoyyokk","kkyllokk","nbnkkndn"]);
pixels(skin,20,36,["RpptppRR",".cRRRc..","..ccc...","......if","......ag"]);
pixels(skin,32,36,["RcpppRcc","ccRRccRc",".nBiiBnR",".baffBbR",".bsiiBb.",".bsaass.",".nknnkn.",".bBssBb.",".bBssBb.",".nBbbnn.",".konnok.",".kkkkkk."]);
for (const [x,y] of [[40,16],[32,48]]) {
    suit(x,y,4,4,"B","k","sBBbbnnlyokk");
    pixels(skin,x+4,y+4,["siiB","BssB","bbbB","knnb","nbBb","nBBb","kknn","Slll","lyyy","oyoo","bnnk","nnkk"]);
}
for (const [x,y] of [[0,16],[16,48]]) {
    suit(x,y,4,4,"n","r","nbbnnbnkyyor");
    pixels(skin,x+4,y+4,["bBBn","bBBn","nbbn","nbbk","ksBk","kbbk","nbnk","kkkk","ySly","oyyo","lrly","orro"]);
}
save(skin,"sea_sea_skins/diver");
const helmet = surface(64,32);
helmet.drawImage(skin.canvas,0,0,64,16,0,0,64,16);
save(helmet,"sea_sea_rp/textures/entity/seasea_helmet");

const mask = surface(16,16);
oval(mask,P.ink,7,8,7,7);
oval(mask,P.orange,7,8,6,6);
oval(mask,P.lemon,7,7,6,5);
box(mask,P.white,4,3,5);
bevel(mask,P.ink,4,5,11,9,3);
bevel(mask,P.azure,5,5,9,8,2);
bevel(mask,P.ink,6,6,8,6,2);
box(mask,P.white,6,6,2);
for (const x of [9,12]) box(mask,P.foam,x,8,1,2);
bevel(mask,P.rust,0,7,4,5);
box(mask,P.gold,1,8,2,2);
item(mask,"diving_helmet");
const blaster = surface(16,16);
pixels(blaster,0,1,[
    "............kkk.",".kkkkkkkkkkkSwlk","kbyykifffiskllyk","koooksaasBnklyyk","kBssksggsBnkoyok",
    ".kkkknBBbnkkoork","...knkkkkyk.kkk.","..kbBbk.kk......","..knnbkkk.......",".kbBnk..........",
    ".kyyok..........","..kkk..........."]);
item(blaster,"bubble_gun");
const coreColors = [[P.rose,P.cherry],[P.jade,P.green],[P.cyan,P.blue],[P.pink,P.violet],[P.lemon,P.red]];
for (const [index,id] of ["chain","kelp","bubble","star","lava"].entries()) {
    const [light,dark] = coreColors[index];
    const fx = surface(16,16);
    if (id === "bubble") bubble(fx,7,7,7,true);
    else if (id === "chain") {
        bevel(fx,dark,0,3,16,10,3);
        bevel(fx,light,1,4,14,7,2);
        fx.clearRect(4,6,8,3);
        box(fx,P.peach,3,4,7);
    } else if (id === "star") {
        for (let i=0;i<7;i++) box(fx,light,i,7-i,i===0?16:16-2*i,2+2*i);
        box(fx,P.white,6,5,4,6);
    } else {
        oval(fx,dark,7,7,7);
        oval(fx,light,7,7,5);
        oval(fx,id==="lava"?P.white:P.lemon,7,7,3);
    }
    save(fx,"sea_sea_rp/textures/particle/seasea_"+id);
    const core = surface(16,16);
    for (const [r,col] of [[7,P.ink],[6,P.gold],[5,dark],[4,light]]) bevel(core,col,8-r,8-r,r*2,r*2,Math.ceil(r/2));
    core.drawImage(fx.canvas,3,3,10,10);
    box(core,P.white,5,3,3);
    box(core,P.sand,3,5,1,2);
    item(core,stages[index].id+"_core");
}

// Box UVs share a tile for identical parts. Darken the lower rim and add
// small flecks of reflected light to the shell of each creature.
function shade(hex,k) {
    return "#"+hex.slice(1).match(/../g).map(c => Math.min(255,Math.round(parseInt(c,16)*k)).toString(16).padStart(2,"0")).join("");
}
const animations = {}, models = [];
function creature(id,build) {
    const atlas = surface(512,512);
    const tiles = new Map(), bones = [], motion = {};
    let u=0, v=0, row=0, bone;
    function part(name,pivot,rotation) {
        bone={name,pivot,cubes:[]};
        if (name!=="body") bone.parent="body";
        bones.push(bone);
        if (rotation) motion[name]={rotation};
        if (name.startsWith("vent")) motion[name]={position:[0,"1 + math.sin(query.anim_time * 310 + "+Number(name.at(-1))*120+")",0]};
    }
    function cube(color,x,y,z,w,h,d) {
        const key=[color,w,h,d].join("/");
        if (!tiles.has(key)) {
            const width=2*(w+d);
            if (u+width>512) {u=0; v+=row; row=0;}
            if (v+h+d>512) throw new Error("Texture overflow: "+id);
            tiles.set(key,[u,v]);
            for(let j=0;j<h+d;j++) for(let i=0;i<width;i++){
                const k=j<d?1.06:j===d?1.15:j===d+h-1?0.8:1-0.1*(j-d)/h;
                box(atlas,shade(color,k+(rng()<0.075?0.09:0)),u+i,v+j);
            }
            u+=width;
            row=Math.max(row,h+d);
        }
        bone.cubes.push({origin:[x-w/2,y,z-d/2],size:[w,h,d],uv:tiles.get(key)});
    }
    part("body",[0,18,0]);
    motion.body={position:[0,"math.sin(query.anim_time * 125) * 0.7",0], rotation:[0,"math.sin(query.anim_time * 75) * 4",0]};
    build(cube,part);
    const description={identifier:"geometry.seasea."+id,texture_width:512,texture_height:512,
        visible_bounds_width:6,visible_bounds_height:5,visible_bounds_offset:[0,1.4,0]};
    save(atlas,"sea_sea_rp/textures/entity/seasea_"+id);
    json("models/entity/"+id+".geo",{format_version:"1.12.0","minecraft:geometry":[{description,bones}]});
    animations["animation.seasea."+id+".swim"]={loop:true,bones:motion};
    models.push({bones,atlas});
}
const sides=[-1,1];
creature("grabalita",(c,part)=>{
    const bronze="#bf642a", wood="#8a4025";
    c(wood,0,11,0,12,21,12);
    c(bronze,0,13,-1,10,19,12);
    c(P.gold,3,14,-7,2,17,1);
    c(bronze,0,30,0,18,13,16);
    c(P.orange,0,32,-1,17,11,16);
    c(P.gold,0,43,0,14,2,13);
    c(P.sand,2,45,0,7,1,8);
    for (const s of sides) {
        c(P.ink,s*4.8,32,-9,10,10,3);
        c(P.lemon,s*4.8,33,-10,8,8,3);
        c(P.white,s*4.6,34,-11,7,7,2);
        c(P.ink,s*4.1,34,-12,4,6,2);
        c(P.white,s*4.1+1,38,-13.5,2,2,1);
        c(P.ink,s*2.5,40,-12,5,2,2);
    }
    for (const y of [12,26]) {
        c(P.cherry,0,y,0,15,4,15);
        for (let i=-1;i<=1;i++) {
            c(P.red,i*5,y+1,-8,4,3,2);
            c(P.peach,i*5,y+3,-9,3,1,1);
        }
        c(P.gold,0,y,-10,5,5,2);
        c(P.cherry,0,y+1,-11,3,3,1);
    }
    for (const s of sides) {
        part(s>0?"left":"right",[0,13,0],[0,s*15+"*math.sin(query.anim_time*170)",s*9+"*math.cos(query.anim_time*190)"]);
        for (let j=0;j<4;j++) {
            c(bronze,s*(4+3*j),9-2*j,0,7,6,9);
            c(P.red,s*(4+3*j),10-2*j,-5,4,3,2);
        }
        c(P.cherry,s*14,1,0,6,8,11);
        c(P.orange,s*14,2,-6,5,5,2);
        c(P.red,s*14,3,-7,3,3,2);
    }
});
creature("swaptopus",(c,part)=>{
    const green="#56b73d",kelp="#288249",lime="#bdea47";
    c(P.green,0,20,0,23,19,20);
    c(kelp,0,22,0,29,16,22);
    c(green,0,25,-1,30,15,22);
    c(lime,0,40,0,24,2,18);
    c(green,0,42,0,17,2,14);
    for (const s of sides) {
        for(let j=0;j<3;j++) {
            c(P.ink,s*(4+3*j),31+j,-12,5,6,2);
            c(P.red,s*(4+3*j),32+j,-13,3,4,2);
            c(P.peach,s*(4+3*j),35+j,-14,2,1,1);
        }
        c(P.ink,s*7,27,-12,4,3,2);
    }
    c(P.ink,0,24,-12,13,5,2);
    c(P.cherry,0,25,-13,9,2,1);
    for (let i=0;i<8;i++) {
        const a=i*Math.PI/4+Math.PI/8, x=Math.round(10*Math.sin(a)),z=Math.round(9*Math.cos(a));
        part("arm"+i,[x,22,z],[12+"*math.sin(query.anim_time*165+"+i*44+")",0,16+"*math.sin(query.anim_time*140+"+i*40+")"]);
        for(let j=0;j<4;j++){
            const dx=Math.round(x*(1+j*j*0.085));
            c(j%2?kelp:green,dx,15-5*j,z,6-j,7,6-j);
            c(j===3?P.rose:lime,dx,16-5*j,z-3+j*0.5,3,3,2);
        }
    }
});
creature("borbalimpa",(c,part)=>{
    c(P.denim,0,9,0,28,21,19);
    c(P.blue,0,11,0,33,18,18);
    c(P.ice,0,14,-2,30,16,17);
    c(P.teal,0,10,-11,14,6,5);
    c(P.mint,0,11,-14,12,4,3);
    c(P.ink,0,12,-16,9,2,1);
    for(const s of sides) {
        c(P.sky,s*10,30,0,10,4,13);
        c(P.jade,s*12,34,0,6,2,10);
        c(P.ink,s*6,17,-11,12,12,3);
        c(P.white,s*6,18,-12,10,10,3);
        c(P.cherry,s*5,19,-14,6,7,2);
        c(P.red,s*5,21,-15,6,5,2);
        c(P.white,s*5+1,24,-16,2,2,1);
        part(s>0?"port":"starboard",[s*13,18,0],[0,0,s*13+"*math.cos(query.anim_time*210)"]);
        for (let j=0;j<5;j++){
            c(P.blue,s*(13+j*2),12+4*j,-5,4,6,6);
            c(P.sky,s*(13+j*2),13+4*j,-8,2,5,1);
            c(P.denim,s*(9+j*2),j*3,0,4,5,5);
        }
        c(P.cyan,s*21,33,-5,4,3,5);
        c(P.jade,s*17,4,1,3,10,4);
    }
});
creature("shampafymalimpa",(c,part)=>{
    c(P.ink,0,6,0,6,29,8);
    c(P.blue,0,10,0,10,20,11);
    for (const [i,col] of [P.ink,P.orange,P.lemon,P.white].entries()) {
        const n=18-i*2;
        c(col,0,21-n/2,-3-i*2,n,n,5);
        c(col,0,19-n/2,-3-i*2,n-6,n+4,5);
        c(col,0,24-n/2,-3-i*2,n+4,n-6,5);
    }
    c(P.ink,0,14,-12,7,14,2);
    c(P.gold,0,18,-13,3,6,1);
    c(P.white,2,24,-13,3,3,1);
    for (const s of sides) {
        part(s>0?"port":"starboard",[s*5,21,2],[0,s*32+"*math.sin(query.anim_time*240)",0]);
        for (const sign of sides) {
            for(let j=0;j<6;j++){
                const x=s*(8+2*j),y=21+sign*(4+j*3),w=12-j;
                c(P.ink,x,y-4,1,w,8,5);
                c(j%2?P.blue:P.azure,x,y-3,-2,w-2,6,2);
                c(sign===1?P.ice:P.cyan,x,y-2,-3,w-4,4,2);
            }
            c(P.ink,s*16,18+sign*13,-4,7,7,2);
            c(P.cyan,s*16,19+sign*13,-5,5,5,2);
            c(P.foam,s*16,20+sign*13,-6,3,3,1);
        }
    }
});
creature("follomanta",(c,part)=>{
    c(P.cherry,0,1,0,40,5,16);
    c(P.red,0,4,0,46,9,19);
    c(P.orange,0,6,-1,48,7,19);
    for(let i=-1;i<=1;i++){
        const x=i*16,h=i===0?5:4;
        for(let j=0;j<h;j++){
            c(P.red,x,13+j*4,0,16-2*j,4,17-2*j);
            c(P.orange,x,13+j*4,-1,14-2*j,4,17-2*j);
            c(P.gold,x+2,13+j*4,-9+j,3,4,2);
            c(P.ink,x-1,13+j*4,-10+j,11-j,3,2);
            c(P.jade,x-1,15+j*4,-11+j,9-j,1,1);
        }
        c(P.ink,x,6,-11,13,4,2);
        c(P.teal,x,7,-12,11,2,1);
        part("vent"+(i+1),[x,13+4*h,0]);
        c(P.gold,x,13+4*h,0,8,2,8);
        c(P.lemon,x,15+4*h,0,6,2,6);
        c(P.sand,x,17+4*h,0,3,2,3);
    }
});


// Orthographic previews use the actual cube dimensions and UVs, including the
// second layer of the skin. Rasterize the three visible faces with a depth buffer.
const diver = {atlas:skin,bones:[{cubes:[]}]} ;
function limb(origin,size,uv,outer) {
    diver.bones[0].cubes.push({origin,size,uv},{origin,size,uv:outer,inflate:size[0]===8&&size[1]===8?0.5:0.25});
}
limb([-4,24,-4],[8,8,8],[0,0],[32,0]);
limb([-4,12,-2],[8,12,4],[16,16],[16,32]);
limb([-8,12,-2],[4,12,4],[40,16],[40,32]);
limb([4,12,-2],[4,12,4],[32,48],[48,48]);
limb([-4,0,-2],[4,12,4],[0,16],[0,32]);
limb([0,0,-2],[4,12,4],[16,48],[0,48]);
function render({bones,atlas},scale,angle) {
    const n=300,g=surface(n,n),out=g.getImageData(0,0,n,n);
    const tex=atlas.getImageData(0,0,atlas.canvas.width,atlas.canvas.height);
    const depth=new Float32Array(n*n).fill(-Infinity);
    const co=Math.cos(angle),si=Math.sin(angle),slope=-0.24;
    const project=([x,y,z])=>[n/2+scale*(x*co+z*si),n*0.86-scale*(y+(x*si-z*co)*slope),x*si-z*co];
    for(const {cubes} of bones) for(const {origin,size,uv,inflate=0} of cubes) {
        const [x,y,z]=origin.map(a=>a-inflate),[X,Y,Z]=origin.map((a,i)=>a+size[i]+inflate);
        const [u,v]=uv,[w,h,d]=size;
        function face(a,b,c,U,V,W,H,k) {
            const [ox,oy,oz]=project(a),[px,py,pz]=project(b),[qx,qy,qz]=project(c);
            const dx=px-ox,dy=py-oy,ex=qx-ox,ey=qy-oy,det=dx*ey-dy*ex;
            for(let j=Math.floor(Math.min(oy,py,qy,py+ey));j<Math.max(oy,py,qy,py+ey);j++)
            for(let i=Math.floor(Math.min(ox,px,qx,px+ex));i<Math.max(ox,px,qx,px+ex);i++){
                const s=((i+0.5-ox)*ey-(j+0.5-oy)*ex)/det,t=((j+0.5-oy)*dx-(i+0.5-ox)*dy)/det;
                if(s<0||t<0||s>=1||t>=1||i<0||i>=n||j<0||j>=n) continue;
                const index=j*n+i,dist=oz+(pz-oz)*s+(qz-oz)*t;
                const at=4*((V+Math.floor(t*H))*tex.width+U+Math.floor(s*W));
                if(!tex.data[at+3]||depth[index]>dist) continue;
                depth[index]=dist;
                for(let r=0;r<3;r++) out.data[index*4+r]=tex.data[at+r]*k;
                out.data[index*4+3]=255;
            }
        }
        if(co>0) face([x,Y,z],[X,Y,z],[x,y,z],u+d,v+d,w,h,1);
        else face([X,Y,Z],[x,Y,Z],[X,y,Z],u+2*d+w,v+d,w,h,1);
        if(si>0) face([X,Y,z],[X,Y,Z],[X,y,z],u+d+w,v+d,d,h,0.72);
        else face([x,Y,Z],[x,Y,z],[x,y,Z],u,v+d,d,h,0.72);
        face([x,Y,Z],[X,Y,Z],[x,Y,z],u+d,v,w,d,1.11);
    }
    g.putImageData(out,0,0);
    return g.canvas;
}
function ocean(w,h) {
    const g=surface(w,h);
    const stops=["#159fc4","#075f9b","#093572","#14235b","#151846","#0a1132"];
    for(let j=0;j<h;j+=3){
        const l=j/h*4.99,a=Math.floor(l),b=l-a;
        const color=stops[a].slice(1).match(/../g).map((c,i)=>Math.round(parseInt(c,16)*(1-b)+parseInt(stops[a+1].slice(1+2*i,3+2*i),16)*b));
        box(g,"rgb("+color.join(",")+")",0,j,w,3);
    }
    for(let i=0;i<32;i++){
        const x=rng()*w*1.3,r=3+rng()*55;
        for(let j=0;j<h*.82;j+=2){
            g.globalAlpha=0.09*(1-j/(h*.82));
            box(g,P.mist,x-j*.45,j,r,2);
        }
    }
    g.globalAlpha=1;
    for(let i=0;i<w/3;i++) box(g,P.ice,rng()*w,rng()*h*.92,1,1);
    for(let i=0;i<w/22;i++) bubble(g,Math.floor(rng()*w),Math.floor(rng()*h*.85),Math.floor(2+rng()*4));
    for(let i=0;i<w;i+=4) {
        const y=h-9+Math.sin(i/21)*4-rng()*4;
        box(g,P.ink,i,y,4,22);
        if(rng()<.25) for(let j=-1;j<=1;j++){
            const a=rng()*15;
            box(g,P.plum,i+j*3,y-a,3,a+4);
            box(g,P.iris,i+j*3,y-a,2,3);
        }
    }
    return g;
}
function enlarge(g,k,path) {
    const large=surface(g.canvas.width*k,g.canvas.height*k);
    large.drawImage(g.canvas,0,0,large.canvas.width,large.canvas.height);
    save(large,path);
}
const preview=ocean(840,308);
centered(preview,"SEA SEA",420,18,P.lemon,5);
for (let i=0;i<6;i++) {
    const x=70+140*i;
    preview.drawImage(i?render(models[i-1],i===5?2.55:2.65,0.34):render(diver,4.3,-0.36),x-150,-40);
    if(!i) preview.drawImage(blaster.canvas,x+20,145,41,41);
    if(i){
        const [light,dark]=coreColors[i-1];
        bevel(preview,dark,x-10,71,20,20,5);
        bevel(preview,light,x-8,73,16,16,4);
        centered(preview,String(i),x,78,P.ink,1,null);
    }
}
const lineup=surface(1680,616);
lineup.drawImage(preview.canvas,0,0,1680,616);
["Diver",...stages.map(stage=>stage.name)].forEach((name,i)=>{
    name.toUpperCase().split(" ").forEach((line,j)=>centered(lineup,line,140+i*280,476+j*28,P.foam,3));
});
save(lineup,"site/sea-sea");
const skinView=ocean(390,310);
skinView.drawImage(render(diver,7,-0.39),-47,4);
skinView.drawImage(render(diver,7,Math.PI-0.39),137,4);
enlarge(skinView,2,"artifacts/sea-sea-diver");


// Wave creatures are built in block-sixteenths, with faces looking down -Z.
const school = [];
function enemy(id, name, build) {
    creature(id, build);
    school.push({ id, name, model: models.at(-1) });
}
function eyes(c, x, y, z, color=P.white, angry=false) {
    for (const s of sides) {
        c(P.ink,s*x,y,z,5,6,2);
        c(color,s*x,y+1,z-1,4,4,1);
        c(P.ink,s*(x-0.5),y+1,z-2,2,3,1);
        c(P.white,s*x,y+3,z-2.6,1,1,1);
        if (angry) {
            c(P.ink,s*(x-1.5),y+4,z-2.3,3,1,1);
            c(P.ink,s*(x+1),y+5,z-1.8,3,1,1);
        }
    }
}
function fins(c,part,base,light,y,z) {
    for (const s of sides) {
        part(s>0?"fin_l":"fin_r",[s*6,y,0],[0,s*24+"*math.sin(query.anim_time*410)",0]);
        c(base,s*7,y,1,3,3,6);
        c(light,s*8,y+2,1,2,1,5);
    }
    part("tail",[0,y,z],[0,"26*math.sin(query.anim_time*360)",0]);
    for(let i=0;i<3;i++) c(i===2?light:base,0,y-i*2,z+i*2,3,4+4*i,3);
}
function teeth(c,z,y) {
    c(P.ink,0,y,z-0.2,12,6,3);
    for (const x of [-4,0,4]) {
        c(P.white,x,y+5,z-2,3,1,2);
        c(P.sand,x,y+3,z-2,1,2,1);
        c(P.white,x+1,y,z-2,1,2,1);
    }
}
enemy("puffer","Puffer",(c,part)=>{
    c(P.orange,0,3,0,14,12,14);
    c(P.gold,0,6,-1,15,9,13);
    c(P.lemon,0,14,0,11,2,11);
    c(P.sand,0,2,-2,11,5,12);
    c(P.white,0,3,-8,9,2,1);
    c(P.ink,0,6,-9,4,1,1);
    for (const s of sides) {
        c(P.rose,s*5,7,-8,3,1,1);
        for (const z of [-4,1,5]) {
            c(P.orange,s*5,15,z,2,3,2);
            c(P.lemon,s*5,18,z,1,1,1);
            c(P.orange,s*8,11,z,3,2,2);
            c(P.lemon,s*10,11,z,1,2,1);
            c(P.gold,s*5,1,z,2,3,2);
        }
    }
    eyes(c,3.5,8,-8);
    fins(c,part,P.rust,P.orange,6,7);
});
enemy("jelly","Jellyfish",(c,part)=>{
    c(P.plum,0,8,0,14,4,14);
    c(P.violet,0,10,0,16,6,16);
    c(P.iris,0,13,0,15,5,15);
    c(P.pink,0,16,0,13,4,13);
    c(P.blush,0,20,0,9,1,9);
    c(P.white,3,18,-6.7,4,1,1);
    for (let i=-1;i<=1;i++) c(P.iris,i*5,9,-7,4,3,2);
    for (const s of sides) {
        c(P.ink,s*3,13,-8,2,4,1);
        c(P.white,s*3,16,-8.6,1,1,1);
        c(P.rose,s*5,12,-8,3,1,1);
    }
    c(P.wine,0,12,-8,2,2,1);
    for (let i=0;i<5;i++) {
        const x=i*3-6, z=i%2?3:-2;
        part("stinger"+i,[x,10,z],[0,0,"19*math.sin(query.anim_time*220+"+i*60+")"]);
        c(P.violet,x,4,z,2,6,2);
        c(i%2?P.pink:P.iris,x+1,i%2?0:2,z,2,i%2?5:3,2);
    }
});
enemy("snapper","Snapper",(c,part)=>{
    c(P.cherry,0,2,0,11,11,16);
    c(P.red,0,5,-1,13,9,16);
    c(P.rose,0,11,0,10,4,13);
    c(P.peach,0,14,0,6,1,9);
    c(P.sand,0,1,-5,12,4,10);
    for (let j=0;j<3;j++) c(P.rose,0,15,j*3,2,2+j,3);
    teeth(c,-10,3);
    eyes(c,3,9,-9,P.white,true);
    fins(c,part,P.cherry,P.rose,6,8);
});
enemy("eel","Eel",(c,part)=>{
    c(P.green,0,2,0,12,10,13);
    c(P.jade,0,6,-1,13,7,13);
    c(P.mint,0,12,0,10,2,11);
    for (let i=0;i<3;i++) c(P.mint,0,13,-3+i*4,2,3,2);
    teeth(c,-8,2);
    c(P.mint,0,1,-7,10,2,6);
    eyes(c,3,8,-8,P.lemon,true);
    for (let i=0;i<6;i++) {
        const z=7+i*4;
        part("coil"+i,[0,7,5],[0,"12*math.sin(query.anim_time*310-"+i*27+")",0]);
        c(i%2?P.green:P.teal,0,3+i/2,z,9-i,9-i,6);
        c(P.jade,0,8,z,10-i,5-Math.floor(i/2),5);
        c(P.mint,0,13-Math.floor(i/2),z,3,1,5);
    }
});
enemy("crab","Crab",(c,part)=>{
    c(P.wine,0,3,0,16,6,11);
    c(P.red,0,5,0,17,6,12);
    c(P.orange,0,7,-1,16,5,11);
    c(P.peach,0,11,-1,13,1,10);
    c(P.sand,0,4,-6,10,2,2);
    c(P.ink,0,7,-7,6,1,1);
    eyes(c,4,10,-5);
    for (const s of sides) {
        part(s>0?"claw_l":"claw_r",[s*6,7,0],[0,0,s*14+"*math.sin(query.anim_time*250)"]);
        c(P.red,s*10,7,0,5,3,3);
        c(P.cherry,s*13,8,-1,6,6,6);
        c(P.orange,s*13,10,-2,6,4,6);
        c(P.orange,s*15,13,-2,2,4,5);
        c(P.lemon,s*15,16,-2,2,1,4);
        c(P.orange,s*11,13,-2,2,3,4);
        c(P.peach,s*15,11,-5,1,3,1);
        for(let j=0;j<3;j++){
            part("leg_"+(s>0?"l":"r")+j,[s*6,5,j*4-4],[0,0,s*12+"*math.sin(query.anim_time*320+"+j*150+")"]);
            c(P.cherry,s*8,3,j*4-4,5,2,2);
            c(P.orange,s*10,0,j*4-4,2,4,2);
        }
    }
});
enemy("angler","Angler",(c,part)=>{
    c(P.plum,0,1,0,14,13,16);
    c(P.violet,0,5,-1,16,10,15);
    c(P.iris,0,13,-1,12,3,12);
    teeth(c,-9,2);
    c(P.cherry,0,2,-11,5,1,1);
    eyes(c,3,8,-9,P.ice,true);
    fins(c,part,P.violet,P.pink,6,8);
    part("lure",[0,15,0],[0,0,"9*math.sin(query.anim_time*185)"]);
    c(P.iris,0,15,0,2,7,2);
    c(P.blush,0,21,-6,2,2,14);
    c(P.iris,0,18,-13,2,4,2);
    c(P.orange,0,15,-13,5,5,5);
    c(P.lemon,0,16,-14,5,4,5);
    c(P.white,1,18,-17,2,2,1);
});
const projectile = surface(16,16);
pearl(projectile,7,7,0);
save(projectile,"sea_sea_rp/textures/particle/seasea_pearl");
json("animations/seasea.animation",{format_version:"1.8.0",animations});

const reef=ocean(840,208);
for (const [i,{id,name,model}] of school.entries()) {
    const x=70+i*140;
    const scale=[5.1,4.8,5.2,3.95,3.65,4.2][i];
    reef.drawImage(render(model,scale,id==="eel"?0.87:0.52),x-150-(id==="eel"?29:4),-130);
    centered(reef,name.toUpperCase(),x,143,P.foam,2);
    sprite(reef,id,x,177);
}
enlarge(reef,2,"site/sea-sea-creatures");
