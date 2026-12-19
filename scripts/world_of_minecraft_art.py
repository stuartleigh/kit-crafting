"""Generate Bolt's Bedrock geometry, material swatches, Quest Book sprites and a model preview.
Run with uv run --with pillow --with numpy scripts/world_of_minecraft_art.py
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RP = ROOT/'world_of_minecraft_rp'
BP = ROOT/'world_of_minecraft_bp'
palette = dict(ink='10172a', steel='364762', steel2='596a83', rim='91a5b9', silver='cbdfe4',
               white='fff5d8', cream='efce91', amber='ffad32', brass='bf6424', brown='73341f',
               red='df333b', ruby='922438', pink='ff6962', glow='3dfff3', pale='eeffff',
               teal='1385a1', navy='24354d', blue='31528e', gold='ffe46e')
colors = {k:np.array(list(bytes.fromhex(v))) for k,v in palette.items()}
atlas = Image.new('RGB',(64,64))
draw = ImageDraw.Draw(atlas)
uv = {}
for i,(k,c) in enumerate(colors.items()):
    x,y=i%8*8,i//8*8
    uv[k]=[x+1,y+1]
    draw.rectangle([x,y,x+7,y+7],fill=tuple(c))
    draw.line([x+1,y+1,x+6,y+1],fill=tuple(np.minimum(255,c+13)))
    draw.line([x+1,y+6,x+6,y+6],fill=tuple(np.maximum(0,c-14)))
atlas.save(RP/'textures/entity/wom_bolt.png')
sides = ['north','south','up','down','west','east']
bones=[]
parts=[]
def bone(name,pivot,parent=None):
    b=dict(name=name,pivot=pivot)
    if parent:
        b['parent']=parent
    bones.append(b)
def part(color,x,y,z,w,h,d):
    a=[round(v-u/2,3) for v,u in zip([x,y,z],[w,h,d])]
    bones[-1].setdefault('cubes',[]).append(dict(origin=a,size=[w,h,d],
        uv={s:dict(uv=uv[color],uv_size=[6,6]) for s in sides}))
    parts.append((bones[-1]['name'],a,[w,h,d],color))

bone('root',[0,0,0])
for s,name in [(-1,'right'),(1,'left')]:
    bone(name+'_leg',[2.1*s,5,0],'root')
    part('steel',s*2.1,3,0,1.4,4,1.5)
    part('brass',s*2.1,2.4,0,1.8,1,1.9)
    part('amber',s*2.1,.75,-.65,2.7,1.3,3.8)
    for dx in [-.92,0,.92]:
        part('gold',2.1*s+dx,.46,-2.85,.7,.85,1.5)
bone('body',[0,5,0],'root')
part('steel',0,5.2,.8,7.4,2.5,7.7)
part('silver',0,8,.7,8,5.5,8)
part('white',0,8,-2.55,7,5,2)
part('cream',0,10.6,.6,7.7,.7,7.7)
part('brass',0,7.5,-3.65,3.7,3.7,.6)
part('amber',0,7.5,-4,3.1,3.1,.3)
part('ink',0,7.5,-4.2,2.4,2.4,.35)
part('red',0,7.5,-4.45,1,1,.2)
part('steel',0,11,-1.4,4,2.4,4)
part('red',0,10.75,-1.4,5.8,.9,5.1)
for s,name in [(-1,'right'),(1,'left')]:
    bone(name+'_wing',[s*4,9.8,0],'body')
    part('steel2',4.35*s,8,.8,1.35,4.8,6.8)
    part('white',4.7*s,8,.55,1.35,4.15,5.7)
    for i in range(3):
        part('rim',5.4*s,7.35,1.9-i*1.3,.3,1.85,.68)
    part('brass',5.5*s,9,-.95,.6,2.5,2.5)
    part('gold',5.9*s,9,-.95,.35,1.6,1.6)
    part('steel',6.1*s,9,-.95,.2,.45,1.1)
bone('key',[0,8,5],'body')
part('brass',0,8,5.8,1,1,3.4)
part('gold',0,8,7.5,5.6,1,1)
for s in [-1,1]:
    part('amber',2.6*s,8,7.5,.8,2.8,1)
    part('amber',1.5*s,9.2,7.5,2.8,.8,1)
    part('amber',1.5*s,6.8,7.5,2.8,.8,1)
bone('head',[0,11,-1.7],'body')
part('silver',0,14,-2,8.4,6.6,6.5)
part('white',0,14.3,-2.35,8.5,6,6.2)
part('steel',0,14.35,-5.49,7.9,3.65,.7)
part('ink',0,14.38,-5.86,7.3,3.13,.25)
part('brass',0,12.3,-6,3.3,1.35,2.4)
part('amber',0,12.65,-6.3,3.6,.95,2.65)
part('gold',0,13.1,-6.5,3.5,.18,2.25)
part('red',0,11,-5.34,1.7,1.5,1.4)
for s in [-1,1]:
    part('steel2',s*4.35,14,-2,1,3.6,3.6)
    part('amber',s*4.91,14,-2,.65,2.8,2.8)
    part('brass',s*5.26,14,-2,.3,1.5,1.5)
    part('steel',s*5.45,14,-2,.2,.48,1.25)
part('ruby',0,17.45,-2,2.25,1.4,5)
for i,h in enumerate([1.45,2.3,1.55]):
    part('red',0,17.7+h/2,-3.8+1.8*i,1.85,h,1.55)
    part('pink',0,17.7+h,-3.8+1.8*i,1.85,.35,1.55)
bone('aerial',[3,16,-.5],'head')
part('steel',3,18,-.5,.55,4,.55)
part('red',3,20,-.5,1.45,1.45,1.45)
bone('sleepy',[0,14,-6],'head')
for s in [-1,1]:
    part('red',s*2,14,-6.02,1.65,.38,.15)
bone('awake',[0,14,-6],'head')
for s in [-1,1]:
    part('teal',s*2,14.4,-6.04,1.58,2.28,.18)
    part('glow',s*2,14.48,-6.16,1.2,1.95,.16)
    part('pale',s*2+.25,15,-6.26,.6,.62,.12)
bone('charged',[0,7.5,-4],'body')
part('teal',0,7.5,-4.56,2.15,2.15,.22)
part('glow',0,7.5,-4.72,1.45,1.45,.22)
part('pale',0,7.5,-4.86,.7,.7,.14)
geo=dict(description=dict(identifier='geometry.wom.bolt',texture_width=64,texture_height=64,
                          visible_bounds_width=3,visible_bounds_height=3,visible_bounds_offset=[0,.8,0]),bones=bones)
(RP/'models/entity/bolt.geo.json').write_text(json.dumps({'format_version':'1.12.0','minecraft:geometry':[geo]},separators=(',',':'))+'\n')

# Project the six faces of the cuboids for an orthographic inventory portrait.
def portrait(size,zoom,mid,angle):
    yaw,pitch=np.radians([angle,12])
    a,b=np.sin(yaw),np.cos(yaw)
    c,d=np.sin(pitch),np.cos(pitch)
    matrix=np.array([[-b,0,-a],[a*c,-d,-b*c],[a*d,c,-b*d]])
    pixels=np.zeros((size,size,4),dtype='uint8')
    depth=np.full((size,size),-np.inf)
    for name,origin,width,color in parts:
        if name=='sleepy':
            continue
        for axis in range(3):
            u,v=np.delete(np.eye(3),axis,0)
            n=np.eye(3)[axis]*np.sign(matrix[2,axis])
            points=origin+(1+n+np.array([u+v,u-v,-u-v,-u+v]))*.5*width
            projected=(points-[0,mid,0]) @ matrix.T
            xy=projected[:,:2]*zoom + size*.5
            shade=.85+.15*n[1]-.12*n[0]-.11*n[2]
            fill=tuple((colors[color]*shade).clip(0,255).astype(int))
            left,top=np.maximum(0,np.floor(xy.min(0))).astype(int)
            right,bottom=np.minimum(size,np.ceil(xy.max(0))).astype(int)
            if right<=left or bottom<=top:
                continue
            transform=np.column_stack((xy[1]-xy[0],xy[3]-xy[0]))
            if abs(np.linalg.det(transform))<1e-6:
                continue
            yy,xx=np.mgrid[top:bottom,left:right]
            u,v=((np.stack([xx,yy],axis=2)+.5-xy[0])@np.linalg.inv(transform).T).transpose(2,0,1)
            z=projected[:,2]
            front=z[0]+u*(z[1]-z[0])+v*(z[3]-z[0])
            buf=depth[top:bottom,left:right]
            mask=(u>=0)&(v>=0)&(u<=1)&(v<=1)&(front>buf)
            buf[mask]=front[mask]
            pixels[top:bottom,left:right][mask]=fill+(255,)
    return Image.fromarray(pixels)

def badge(size,zoom,mid):
    y,x=np.mgrid[:size,:size]
    r=np.hypot(x/size-.5,y/size-.49)
    rgb=np.array([13,22,47])+np.maximum(0,1-r[...,None]*1.9)*[12,143,161]
    result=Image.fromarray(rgb.astype('uint8')).convert('RGBA')
    g=ImageDraw.Draw(result)
    for i in range(24):
        angle=i*np.pi/12
        dx,dy=np.cos(angle),np.sin(angle)
        g.line([(.5*size,.5*size),((.5+.44*dx)*size,(.5+.44*dy)*size)],fill='#226182',width=max(1,size//65))
    for i,shade in [(0,'ink'),(1,'brass'),(2,'gold'),(3,'navy')]:
        m=i*size//64
        g.rectangle([m,m,size-1-m,size-1-m],outline=tuple(colors[shade]),width=max(1,size//64))
    for x,y in [(10,19),(53,12),(49,46),(14,49)]:
        sx,sy=x*size//64,y*size//64
        g.line([(sx-size//32,sy),(sx+size//32,sy)],fill='#fff5c7',width=max(1,size//100))
        g.line([(sx,sy-size//24),(sx,sy+size//24)],fill='#fff5c7',width=max(1,size//100))
    result.alpha_composite(portrait(size,zoom,mid,24))
    return result
for folder in (BP,RP):
    badge(256,10.3,10).save(folder/'pack_icon.png')
portrait(64,2.8,10,22).save(RP/'textures/ui/wom/bolt.png')
sprites={
'book':[
'   kkkkkkkkkkk  ','  kggggggggggk  ',' kbbbbbbbbbbdk  ',' kgbnnnnnnngdk  ',
' kgngggggggndk  ',' kgnnngggnnndk  ',' kgnnngggnnndk  ',' kgnnnngnnnndk  ',
' kgnnnnnnnnndk  ',' kgnnnggnnnndk  ',' kgbnnnnnnngdk  ',' kggggggggggdk  ',
' kkkkkkkkkkkkk  ',' kwppppppprpwk  ',' kddddddddrdkk  ','  kkkkkkkkrk    '],
'quest':['     kkkkkk     ','    kggggggk    ','    kgwwwggk    ','    kgwwwggk    ','    kgwwggdk    ',
'    kgggggdk    ','     kgggdk     ','     kgggdk     ','     kgggdk     ','      kddk      ','       kk       ',
'      kkkk      ','     kgwgdk     ','     kgggdk     ','      kkkk      ','                ']}
for name,rows in sprites.items():
    sprite=Image.new('RGBA',(16,16))
    lookup=dict(k='ink',g='gold',n='navy',b='blue',w='white',p='cream',d='brass',r='red')
    for y,row in enumerate(rows):
        for x,c in enumerate(row):
            if c!=' ':
                sprite.putpixel((x,y),tuple(colors[lookup[c]])+(255,))
    sprite.save(RP/('textures/items/wom_quest_book.png' if name=='book' else 'textures/ui/wom/quest.png'))
(ROOT/'dist').mkdir(exist_ok=True)
badge(480,19,10).save(ROOT/'dist/Bolt-preview.png')

# Each quest giver has a separate wearable silhouette on a shared animated rig.
def save_json(path, payload):
    path.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n')


npc_colors = dict(skin='f1b880', shade='c37249', hazel='aa6041', tan='cf8058', hair='421f25',
                  ginger='a73620', rust='e85b29', bark='543031', leather='87422d',
                  forest='164331', pine='247350', leaf='52a659', mint='98d765',
                  cloak='56234a', wine='841e3f', regal='bf2442', pewter='7888a5')
for key,value in npc_colors.items():
    i=len(uv)
    x,y=i%8*8,i//8*8
    colors[key]=np.array(list(bytes.fromhex(value)))
    uv[key]=[x+1,y+1]
    draw.rectangle([x,y,x+7,y+7],fill='#'+value)
    draw.line([x+1,y+1,x+6,y+1],fill=tuple(np.minimum(255,colors[key]+15)))
    draw.line([x+1,y+6,x+6,y+6],fill=tuple(np.maximum(0,colors[key]-12)))
atlas.save(RP/'textures/entity/wom_people.png')


def person(kind):
    bones.clear()
    parts.clear()
    pip=kind=='tinker_pip'
    fern=kind=='ranger_fern'
    knight=not (pip or fern)
    cloth,trim,face,hair,boots={
        'tinker_pip':('teal','amber','skin','ginger','leather'),
        'ranger_fern':('forest','leaf','tan','hair','bark'),
        'captain_flint':('navy','gold','hazel','ink','steel')
    }[kind]
    bone('root',[0,0,0])
    for side in (-1,1):
        x=side*2
        part('navy' if not knight else 'steel2',x,7,0,3.96,8,4)
        part(boots,x,2.5,0,4.2,5,4.4)
        part('ink',x,.5,-.35,4.25,1,5.3)
        part('pewter' if knight else 'brown',x,1.4,-1.75,4.2,1.35,2.4)
        part(trim,x,4.6,0,4.3,.65,4.65)
        part('brass',x,3,-2.25,1.1,1,.4)
    bone('torso',[0,11,0],'root')
    part(cloth,0,16.75,0,8.2,12,4.55)
    part('steel2' if knight else 'cream',0,17.3,-2.3,5.6,9,.35)
    if knight:
        part('regal',0,13,3.3,10,19,1.35)
        part('gold',0,4,3.3,10,.8,1.45)
        part('wine',0,13,-2.65,4.8,11,.45)
        part('silver',0,20.65,-2.55,8.6,3.9,.85)
        for side in (-1,1):
            part('pewter',side*3.25,17.35,-2.6,2.25,3.2,.8)
            part('amber',side*3.2,21.05,-3.12,1.25,1.25,.4)
        part('gold',0,19.6,-3.05,2.55,2.55,.48)
        part('glow',0,19.6,-3.35,1.3,1.3,.4)
        part('gold',0,11.3,-3,1,5,.45)
        part('gold',0,12,-3,3,1,.42)
    if pip:
        part('leather',0,14.75,-2.65,7,9,.58)
        part('brass',0,12,-3,4,2,.45)
        part('brown',0,17.25,3.6,7,8,3.5)
        for side in (-1,1):
            part('leather',side*2.7,20.45,-2.5,1.15,4.7,.6)
            part('gold',side*2.7,19.25,-2.9,.8,.8,.3)
            part('steel',side*2.2,20,4,2,6,2.4)
            part('amber',side*2.2,23,4,2.25,1.3,2.5)
        part('gold',0,17.6,-3.06,3,2.6,.3)
        part('steel',0,17.6,-3.27,2,1.7,.2)
        part('glow',0,17.6,-3.42,1,1,.25)
    if fern:
        part('pine',0,15,3,9,15,1.6)
        part('forest',0,8,3,9.2,1.5,1.8)
        for side in (-1,1):
            part('pine',side*2.95,15.5,-2.5,2.6,13,.55)
        for i in range(7):
            part('leather',i-3,21-i,-3,1.5,1.6,.5)
        part('leaf',0,22,0,9.5,2.4,6.8)
        part('gold',0,21,-3.5,1.6,1.65,.5)
        part('bark',-3,19,4,3.4,10,2.8)
        for i in range(3):
            part('cream',i-4,24+i%2,4,.55,5,.65)
            part('mint',i-4,26+i%2,4,.85,2,.9)
    part('bark',0,14.1,0,8.6,1.75,6.3)
    part('gold',0,14.1,-3.3,2.55,1.9,.55)
    part('brown',0,14.1,-3.6,1.4,.86,.25)
    part('leather',3.4,13.25,-3.1,2.3,3,1.4)
    part('brass',3.4,13.8,-3.9,2.4,1.1,.33)
    for side,arm in [(-1,'right'),(1,'left')]:
        x=side*6.1
        bone(arm+'_arm',[x,21,0],'torso')
        part(cloth,x,18,0,3.9,8,4.15)
        part('silver' if knight else face,x,13,0,3.65,4.1,3.9)
        part(boots,x,14.6,0,4.1,2.35,4.4)
        part(trim,x,15.65,0,4.2,.65,4.6)
        part('pewter' if knight else trim,x,19.5,0,4.4,1,4.5)
        if knight:
            part('steel2',x,21.3,0,5.3,3.75,5.8)
            part('gold',x,20,0,5.6,.8,6)
            part('silver',x,23,0,4.55,1,5.2)
            part('navy',x,12.1,0,3.95,2.9,4)
        if fern:
            part('leather',x,21.2,0,4.5,2.65,4.65)
            part('mint',x,21,-2.5,1.3,1.3,.42)
        if pip and side==1:
            part('steel',x,14,-2.65,1.3,8,1.3)
            part('rim',x,17.8,-2.7,3.5,1.2,1.42)
            for s in (-1,1):
                part('silver',x+s*1.3,19,-2.7,.98,2.05,1.42)
    bone('head',[0,23,0],'torso')
    part(face,0,26.8,0,8,8,8)
    part(hair,0,30.4,0,8.45,1.6,8.5)
    part(hair,0,27.2,3.7,8.3,6,1.4)
    part('shade' if not knight else 'bark',0,26,-4.15,1.48,1.35,.65)
    part('bark',0,24.6,-4.12,2,.42,.3)
    for s in (-1,1):
        part(hair,3.75*s,28.4,0,1.1,4.4,8.45)
        part('white',s*2,27,-4.05,2,1.3,.25)
        part('ink',s*1.65,27,-4.25,1,1.35,.25)
        part(hair,s*2,28.3,-4.19,2.3,.55,.38)
        part(face,s*4.1,26,.1,1.1,1.4,1.8)
    if pip:
        part('leather',0,30.7,-.1,8.8,2.9,8.96)
        part('brown',0,32.45,-.15,7,1,7.3)
        part('ink',0,30,0,9.1,1.35,9.2)
        part('ginger',0,23.8,-3.9,6.4,2.4,1.4)
        part('rust',0,22.7,-4.3,4.2,1.4,1.2)
        part('hair',0,24.5,-4.68,2,.65,.3)
        for s in (-1,1):
            part('rust',s*1.75,25.15,-4.64,2.9,.95,.62)
            part('amber',s*2,29.8,-4.78,3.6,3.4,.94)
            part('teal',s*2,29.8,-5.33,2.55,2.4,.4)
            part('glow',s*2+.52,30.38,-5.57,1,1,.2)
            part('brass',s*4.6,27.4,.4,1.8,3.75,3.75)
            part('gold',s*5.55,27.4,.4,.45,2.2,2.2)
    if fern:
        part('forest',0,31,0,10,3.2,10)
        part('pine',0,33.1,1,7.5,1,7.2)
        part('leaf',0,29.8,-4.8,10,1.2,1)
        part('pine',0,27.3,4.4,9.8,6.5,2.2)
        for s in (-1,1):
            part('pine',s*4.5,26.7,0,1.6,7.2,9.6)
            part('hair',s*3.6,25.45,-4.15,1.1,6.45,1.46)
            part('amber',s*3.6,23.3,-4.25,1.25,1,1.5)
            part('forest',s*2.4,27,-4.42,.86,1.25,.3)
        for i in range(4):
            part('mint' if i%2 else 'leaf',3.6+i*.5,31+i,-3.6,1.25,1.78,1)
    if knight:
        part('steel',0,30.5,0,9.4,3.7,9.4)
        part('pewter',0,32.5,0,7.5,1.1,8.1)
        part('gold',0,28.98,-4.64,9.55,1.2,.77)
        part('regal',0,34.4,.8,2.05,3.3,5.6)
        part('wine',0,33.2,4.35,2.05,3.7,2)
        part('gold',0,30,-5,1.55,3.5,.65)
        part('ink',0,24,-4,6.55,2.25,1.26)
        part('hair',0,24.52,-4.65,2.65,.48,.25)
        for s in [-1,1]:
            part('steel2',s*4.26,26.9,0,1.35,5.8,9.35)
            part('gold',s*4.95,27.6,-1,.45,1.65,1.8)
            part('ink',s*2.86,25.04,-4.2,1.35,2.6,.85)
    bone('quest_mark',[0,41,0],'root')
    for y,h in [(43,5),(38.5,2)]:
        part('brass',0,y,0,2.6,h+.4,2.6)
        part('gold',0,y+.26,0,2.7,h,2.7)
    part('white',.53,44,-1.37,.55,1.85,.12)

def write_character(kind,base,accent):
    person(kind)
    rig=dict(description=dict(identifier='geometry.wom.'+kind,texture_width=64,texture_height=64,
                              visible_bounds_width=3,visible_bounds_height=4,visible_bounds_offset=[0,1.5,0]),bones=bones)
    (RP/f'models/entity/{kind}.geo.json').write_text(json.dumps({'format_version':'1.12.0','minecraft:geometry':[rig]},separators=(',',':'))+'\n')
    client=dict(identifier='wom:'+kind,materials=dict(default='entity_alphatest'),textures=dict(default='textures/entity/wom_people'),
                geometry=dict(default='geometry.wom.'+kind),animations=dict(idle='animation.wom.giver.idle'),
                scripts=dict(animate=['idle']),render_controllers=['controller.render.default'],
                spawn_egg=dict(base_color=base,overlay_color=accent))
    save_json(RP/f'entity/{kind}.entity.json',{'format_version':'1.10.0','minecraft:client_entity':dict(description=client)})
    components={
        'minecraft:type_family':dict(family=['wom_quest_giver','mob']),
        'minecraft:health':dict(value=30,max=30),'minecraft:physics':{},'minecraft:persistent':{},
        'minecraft:collision_box':dict(width=.72,height=2),
        'minecraft:damage_sensor':dict(triggers=[dict(cause='all',deals_damage=False)]),
        'minecraft:pushable':dict(is_pushable=False,is_pushable_by_piston=False),
        'minecraft:movement':dict(value=0),'minecraft:movement.basic':{},
        'minecraft:behavior.look_at_player':dict(priority=1,look_distance=9,probability=1),
        'minecraft:interact':dict(interactions=[dict(interact_text='action.interact.wom.talk',cooldown=.5,
                on_interact=dict(event='wom:talk',target='self',filters=dict(test='is_family',subject='other',value='player')))])
    }
    server=dict(description=dict(identifier='wom:'+kind,is_spawnable=True,is_summonable=True),
                components=components,events={'wom:talk':{'play_sound':{'sound':'random.orb'}}})
    save_json(BP/f'entities/{kind}.json',{'format_version':'1.21.100','minecraft:entity':server})
    portrait(64,1.28,22,15).save(RP/f'textures/ui/wom/{kind}.png')

save_json(RP/'animations/givers.json',dict(format_version='1.8.0',animations={'animation.wom.giver.idle':dict(
    loop=True,bones=dict(
        quest_mark=dict(position=[0,'0.65 * math.sin(query.life_time * 145)',0],rotation=[0,'query.life_time * 60',0]),
        head=dict(rotation=['math.clamp(query.target_x_rotation,-18,18)','math.clamp(query.target_y_rotation,-40,40)',0]),
        left_arm=dict(rotation=['-7 + 3 * math.sin(query.life_time * 120)',0,3]),
        right_arm=dict(rotation=['-4 - 3 * math.sin(query.life_time * 120)',0,-3]),
        torso=dict(position=[0,'0.13 * math.sin(query.life_time * 110)',0])))}))

gallery=Image.new('RGBA',(900,430),'#172233')
for i,(kind,base,accent,bg) in enumerate([
        ('tinker_pip','#bc6527','#69e9e6','#164861'),
        ('ranger_fern','#21573b','#bcf979','#164335'),
        ('captain_flint','#393954','#d73d36','#47233d')]):
    write_character(kind,base,accent)
    tile=Image.new('RGBA',(300,430),bg)
    canvas=ImageDraw.Draw(tile)
    canvas.ellipse([68,369,232,403],fill='#10172a')
    tile.alpha_composite(portrait(430,8.15,22.2,[19,4,-19][i]),(-65,0))
    gallery.alpha_composite(tile,(i*300,0))
gallery.save(ROOT/'dist/World-of-Minecraft-quest-givers.png')
