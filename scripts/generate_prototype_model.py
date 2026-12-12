"""Rebuild the Prototype's Bedrock geometry, skin and animations (Pillow)."""
import json
import math
from pathlib import Path
from random import Random

from PIL import Image, ImageColor

RP = Path(__file__).resolve().parents[1] / "poppy_playtime_kit_rp"
MODEL = "poppy_playtime_kit.prototype"
PALETTE = {
    "iron": "#41474d", "steel": "#98a0a3", "brass": "#b48b48", "cable": "#733934",
    "mask": "#e3dbcb", "teeth": "#f5e8c7", "socket": "#231f27", "lamp": "#ffda65",
    "coat": "#3b708c", "red": "#99483e", "ochre": "#b39a5b", "bone": "#beb7a1",
    "pink": "#c77b9d", "plush": "#325c76", "rust": "#87563c", "shadow": "#292d36",
    "kissy_fur": "#ef83bc", "yellow_mitten": "#f5cd49",
}
ATLAS_SIZE = (256, 512)


def box(center, size, color):
    slot = list(PALETTE).index(color)
    return {"origin": [round(c - s/2, 4) for c, s in zip(center, size)], "size": list(size),
            "uv": [64 * (slot % 4), 64 * (slot // 4)]}


def beam(a, b, width, depth, color):
    dx, dy, dz = (v-u for u, v in zip(a,b))
    length = math.hypot(dx,dy,dz)
    # Rotate a Y-aligned cuboid about its midpoint, keeping both ends at their joints.
    mid = [round((u+v)/2, 4) for u,v in zip(a,b)]
    part = box(mid, [width, round(length,4), depth], color)
    part.update(pivot=mid, rotation=[round(-math.degrees(math.asin(dz/length)),4), 0,
                                     round(math.degrees(math.atan2(dx,dy)),4)])
    return part


def bone(name, parent, pivot, cubes):
    item = {"name": name, "pivot": pivot, "cubes": cubes}
    if parent:
        item["parent"] = parent
    return item


def body():
    chassis = [box((0,16,1),(15,9,13),"iron"), box((0,13,1),(13,4,15),"shadow"),
               box((0,20,0),(13,6,11),"red"), box((0,20,-6),(11,11,2),"shadow"),
               box((0,25,-5.9),(5,5,3),"iron"), box((0,25,-7.5),(3,3,1),"brass"),
               box((0,25,-8.1),(2,2,0.6),"lamp")]
    for sign in [-1,1]:
        for y in (16,18.8,21.6):
            chassis.extend([beam((0,y+1,-7.5),(sign*4,y+0.4,-7.7),1.3,1.2,"bone"),
                            beam((sign*4,y+0.4,-7.7),(sign*6,y-1,-6.8),1.25,1.2,"bone")])
        for z in (-4,1,6):
            chassis.append(box((sign*7.7,16,z),(1.5,3,3),"rust"))
    # Two mismatched salvaged toy hands interrupt the metal outline.
    chassis.extend([beam((-5,19,-4),(-8,21,-8),1,1,"pink"),
                    beam((-8,21,-8),(-13,25,-9),1,1,"pink"),
                    box((-13.5,25.3,-9),(3,2,1.2),"pink"),
                    beam((6,18,-3),(10,20,-5),2.6,2.6,"plush"),
                    beam((10,20,-5),(13,24,-5),3.5,3.5,"plush"),
                    box((13.7,24.8,-5),(3.3,2.2,2.6),"ochre")])
    for i in range(3):
        chassis.append(beam((-14+i,26,-9),(-15+i*1.2,27.5+i*0.3,-9.4),0.6,0.6,"pink"))
    torso = [beam((0,22,0),(-2,37,0),3.2,3,"iron"),
             beam((1.7,23,-1),(0.1,36,-1.8),0.9,1,"cable"),
             box((-2,38,0),(10,8,5),"coat"), box((-2,42,0),(13,3,6),"coat"),
             box((-2,34,0),(7,2.4,4.7),"coat"), box((-2,43,0),(3.5,4,3.5),"iron")]
    for sign in (-1,1):
        torso.extend([beam((-2+sign*5.8,44,-1),(-2+sign*3.5,40,-2.8),2.2,1.2,"coat"),
                      beam((-2+sign*5,43,-2),(-2,36,-3),0.65,0.7,"brass"),
                      beam((-2+sign*0.5,42,-3.4),(-2+sign*2.8,39,-3.6),1.6,1,"red")])
    torso.extend([box((-2,41.7,-3.7),(1.8,1.9,1.3),"red"),
                  beam((-2,41,-3.9),(-2.6,38.3,-3.9),1.3,0.8,"red")])
    for y in (27,30,32):
        torso.append(box((-1,y,-0.1),(4,1,3.5),"brass"))
    return [bone("chassis",None,[0,16,1],chassis),bone("puppet","chassis",[0,23,0],torso)]


def jester_head():
    face = [box((-2,48.8,-0.8),(10,9,6),"mask"),box((-2,53.2,-0.7),(8,1.4,5),"mask"),
            box((-2,44.2,-0.8),(7.7,1.5,5),"mask"),
            box((-2,46,-3.95),(7.6,2.1,0.6),"socket")]
    for sign in (-1,1):
        x = -2+sign*2.35
        face.extend([box((x,50.4,-3.95),(3.5,2.5,0.7),"socket"),
                     box((x,50.4,-3.98),(2.6,3.5,0.7),"socket"),
                     box((-2+sign*3.9,47,-4),(0.9,1.6,0.7),"socket"),
                     box((-2+sign*4.3,47.9,-4),(0.6,1,0.7),"teeth")])
    face.append(box((-4.35,50.4,-4.39),(1.8,1.8,0.4),"lamp"))
    face.extend([beam((0.5,53.5,-3.85),(0,52.8,-3.85),0.2,0.24,"rust"),
                 beam((0,52.8,-3.85),(0.45,52.2,-3.85),0.2,0.24,"rust")])
    for i in range(7):
        x = i-3
        face.append(box((-2+x*1.03,46+abs(x)*0.14,-4.34),(0.82,1.25,0.42),"teeth"))
    for tip, shoulder, end, color in [
        ((-5,53,0),(-8,55,0),(-12,50,-0.5),"coat"),
        ((1,53,0),(4,54,-0.4),(7.8,50,-1),"ochre"),
        ((-3,53,1),(-8,51,1),(-10.5,45,1),"red")]:
        face.extend([beam(tip,shoulder,3.5,3.5,color),beam(shoulder,end,1.9,2,color),
                     box(end,(2,2,2),"brass")])
    return bone("mask","puppet",[-2,44,0],face)


def kissy_arm():
    # The plush limb hangs below the thinner pink hand on the front of the chassis.
    shoulder = (-4, 16, -7)
    elbow = (-7.2, 13.6, -10.4)
    wrist = (-9.0, 9.4, -12.0)
    return bone("kissy_arm", "chassis", shoulder, [
        beam(shoulder, elbow, 3.1, 3.0, "kissy_fur"),
        beam(elbow, wrist, 3.8, 3.6, "kissy_fur"),
        box(wrist, (3.3, 1.1, 3.0), "kissy_fur"),
        box((-9.1, 8.0, -12.2), (3.6, 2.8, 2.6), "yellow_mitten"),
        box((-9.4, 6.65, -12.4), (2.9, 1.2, 2.2), "yellow_mitten"),
        beam((-7.8, 8.5, -12.4), (-6.9, 7.6, -13.2), 1.2, 1.2, "yellow_mitten"),
    ])


def arms(sign, side):
    # One hand reaches high while the other hangs near the rib cage.
    high = sign == 1
    anchor = (-2+sign*6,42,0)
    elbow = (-2+sign*14,39 if high else 31,-1)
    palm = (-2+sign*23,44 if high else 32,-4)
    sleeve = [beam(anchor,elbow,1.7,1.7,"iron")]
    for i,color in enumerate(["red","coat","ochre"]):
        t = (i+0.5)/3
        center = [a+(b-a)*t for a,b in zip(anchor,elbow)]
        sleeve.append(box(center,(3.6-i*0.25,3.1,3.4-i*0.2),color))
    wrist = [beam(elbow,palm,1.5,1.5,"steel"),
             beam((elbow[0],elbow[1]-1,elbow[2]),(palm[0],palm[1]-1,palm[2]),0.6,0.7,"cable"),
             box(elbow,(2.8,2.8,2.8),"brass"),box(palm,(3,2.8,2.8),"iron")]
    fingers = []
    for i in range(4):
        spread = i-1.5
        a = (palm[0]+sign, palm[1]+spread*0.65,palm[2]+spread*0.8)
        b = (a[0]+sign*(2.8+i*0.4),a[1]+2.5+spread*1.2,a[2]+spread)
        c = (b[0]+sign*(3.8+i*0.3),b[1]-0.5+spread*1.3,b[2]-2.5+spread)
        fingers.extend([beam(a,b,0.7,0.75,"steel"),box(b,(1,1,1),"brass"),
                        beam(b,c,0.42,0.55,"steel")])
    return [bone(side+"_sleeve","puppet",anchor,sleeve),bone(side+"_forearm",side+"_sleeve",elbow,wrist),
            bone(side+"_claw",side+"_forearm",palm,fingers)]


def legs():
    bones, walking = [], {}
    for side,sign in [("left",1),("right",-1)]:
        for i,(z,reach,splay) in enumerate([(-5,17,-7),(-1.5,22,-2),(3,23,4),(7,17,9)]):
            root = (sign*6,16,z)
            knee = (sign*reach,20,z+splay*0.78)
            ankle = (sign*(reach+3),8,z+splay)
            toe = (sign*(reach+1),0.4,z+splay-2)
            name = f"{side}_leg_{i+1}"
            upper = [beam(root,knee,3,3,"iron"),box(knee,(3.4,3.4,3.4),"brass"),
                     beam((root[0],15,z-1),(knee[0],18.6,knee[2]-1),0.95,1,"cable")]
            lower = [beam(knee,ankle,2.6,2.7,"iron"),box(ankle,(3,2.9,3),"rust"),
                     beam((knee[0]+sign,19.4,knee[2]-0.8),(ankle[0]+sign,9,ankle[2]-0.8),0.85,1,"steel"),
                     beam(ankle,toe,1.5,2,"steel")]
            bones.extend([bone(name,"chassis",root,upper),bone(name+"_shin",name,knee,lower)])
            phase = (i + (sign == -1)) % 2
            step = f"math.sin(variable.phase + {phase*180})"
            walking[name] = {"rotation":[0,f"{12*sign} * {step}",f"{-7*sign} * math.max(0, {step})"]}
            walking[name+"_shin"] = {"rotation":[0,0,f"{6*sign} * math.max(0, {step})"]}
    return bones, walking


def save_texture():
    image = Image.new("RGB", ATLAS_SIZE)
    rng = Random(1006)
    for i,(material,color) in enumerate(PALETTE.items()):
        base = ImageColor.getrgb(color)
        tile = Image.new("RGB",(64,64))
        for y in range(64):
            for x in range(64):
                variation = rng.randint(-5,5)
                if material in ("iron","steel","brass","rust"):
                    variation += 8 if (x+2*y)%19==0 else -3
                if material in ("coat","ochre","red","plush"):
                    variation += 5 if (x+y)%4==0 else -2
                if material == "kissy_fur" and (x + y//2) % 5 == 0 and y % 4 < 3:
                    variation += 16
                tile.putpixel((x,y),tuple(max(0,min(255,v+variation)) for v in base))
        image.paste(tile,(i%4*64,i//4*64))
    image.save(RP/"textures/entity/prototype.png")


def generate():
    supports, walk = legs()
    walk["kissy_arm"] = {"rotation": ["9 * math.sin(variable.phase)", 0, 0]}
    bones = body()+[kissy_arm(),jester_head()]+arms(-1,"right")+arms(1,"left")+supports
    desc = {"identifier":"geometry."+MODEL,"texture_width":ATLAS_SIZE[0],"texture_height":ATLAS_SIZE[1],
            "visible_bounds_width":15,"visible_bounds_height":13,"visible_bounds_offset":[0,4.6,0]}
    geo = {"format_version":"1.12.0","minecraft:geometry":[{"description":desc,"bones":bones}]}
    (RP/"models/entity/prototype.geo.json").write_text(json.dumps(geo,indent=2)+"\n")
    clips = {
        "idle":{"loop":True,"bones":{
            "mask":{"rotation":["2 * math.sin(query.life_time * 75)",
                                "math.clamp(query.target_y_rotation,-22,22)", "11 + 4 * math.sin(query.life_time * 62)"]},
            "puppet":{"rotation":[0,"3 * math.sin(query.life_time * 45)",-3]},
            "left_claw":{"rotation":[0,"7 * math.sin(query.life_time * 105)",0]}}},
        "walk":{"loop":True,"bones":walk},
        "swipe":{"animation_length":0.65,"bones":{
            "puppet":{"rotation":{"0.0":[0,0,0],"0.18":[-3,12,3],"0.32":[8,-16,-4],"0.65":[0,0,0]}},
            "left_sleeve":{"rotation":{"0.0":[0,0,0],"0.18":[0,-15,-12],"0.32":[5,55,12],"0.65":[0,0,0]}},
            "left_forearm":{"rotation":{"0.0":[0,0,0],"0.18":[0,-18,0],"0.32":[0,28,-8],"0.65":[0,0,0]}}}}}
    animations = {"format_version":"1.8.0","animations":{"animation."+MODEL+"."+k:v for k,v in clips.items()}}
    (RP/"animations/prototype.animation.json").write_text(json.dumps(animations,indent=2)+"\n")
    save_texture()


if __name__ == "__main__":
    generate()
