"""Render the Bedrock cuboids and atlas directly for pack icons and a rig preview."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation

root = Path(__file__).resolve().parents[1]
rp = root/'hatted_guest_rp'
bp = root/'hatted_guest_bp'
atlas = np.asarray(Image.open(rp/'textures/entity/guest.png'))
geo = json.loads((rp/'models/entity/guest.geo.json').read_text())['minecraft:geometry'][0]
clips = json.loads((rp/'animations/guest.animation.json').read_text())['animations']
sides = {'north': (-1,-2,-3), 'south': (1,-2,3), 'east': (-3,-2,1),
         'west': (3,-2,-1), 'up': (-1,-3,2), 'down': (-1,3,-2)}
saw = json.loads((rp/'animations/poses.json').read_text())['animations']['animation.hattedguest.saw']['bones']


def transform(pivot, rotation, pos=(0,0,0)):
    m = np.eye(4)
    m[:3,:3] = Rotation.from_euler('xyz',np.array(rotation)*[-1,-1,1],degrees=True).as_matrix()
    m[:3,3] = np.array(pos)*[-1,1,1] + pivot - m[:3,:3] @ pivot
    return m


def render(w,h,scale,aim,yaw,clip,time,rage=False):
    yy, xx = np.mgrid[:h,:w]
    r = np.sqrt(((xx-w/2)/w)**2+((yy-h*.38)/h)**2)
    rgb = np.clip(1-1.6*r,0,1)[...,None]*np.array([90,29,23])+[16,13,17]
    depth = np.full((h,w), -np.inf)
    camera = np.diag([-1.,-1.,-1.]) @ Rotation.from_euler('y',yaw,degrees=True).as_matrix()
    bones = clips['animation.hattedguest.'+clip]['bones']
    global_pose = {}
    for bone in geo['bones']:
        name = bone['name']
        if name=='saw' and not rage:
            continue
        track = (saw if rage and name in saw else bones).get(name,{})
        def sample(k):
            value = track.get(k,[0,0,0])
            if isinstance(value,dict):
                return min(value.items(),key=lambda x:abs(float(x[0])-time))[1]
            return [float(i) if not isinstance(i,str) else 0 for i in value]
        pose = global_pose.get(bone.get('parent'),np.eye(4)) @ transform(bone['pivot'],sample('rotation'),sample('position'))
        global_pose[name] = pose
        for c in bone.get('cubes',[]):
            m = pose @ transform(c.get('pivot',[0,0,0]),c.get('rotation',[0,0,0]))
            for side, axes in sides.items():
                u,v,n = np.eye(3)[np.abs(axes)-1]*np.sign(axes)[:,None]
                normal = m[:3,:3] @ n
                if (camera @ normal)[2] < .00001:
                    continue
                start = c['origin'] + (n-u-v+1)*.5*c['size']
                point = (camera @ (m[:3,:3] @ start+m[:3,3]-[0,aim,0]))*scale+[w/2-(60 if rage else 0),h/2,0]
                du,dv = (camera @ m[:3,:3] @ (np.array([u,v])*c['size']).T*scale).T
                quad = np.stack([point,point+du,point+dv,point+du+dv])
                x,y = np.maximum(0,np.floor(quad.min(0)[:2])).astype(int)
                x1,y1 = np.minimum([w,h],np.ceil(quad.max(0)[:2])).astype(int)
                if x>=x1 or y>=y1:
                    continue
                a,b = np.linalg.inv(np.array([du[:2],dv[:2]]).T)
                dy,dx = np.ogrid[y:y1,x:x1]
                dx,dy = dx+.5-point[0],dy+.5-point[1]
                s,t = a[0]*dx+a[1]*dy,b[0]*dx+b[1]*dy
                z = point[2]+s*du[2]+t*dv[2]
                buf = depth[y:y1,x:x1]
                mask = (s>=0)&(s<1)&(t>=0)&(t<1)&(z>buf)
                buf[mask]=z[mask]
                uv = c['uv'][side]
                tx,ty = np.floor(uv['uv']+np.stack([s[mask],t[mask]],axis=1)*uv['uv_size']).astype(int).T
                brightness = .57 + .62*max(0,normal @ [.5,.6,-.72])
                rgb[y:y1,x:x1][mask] = atlas[ty,tx]*brightness + [5,3,3]
    return rgb.clip(0,255).astype('uint8')


icon = Image.fromarray(render(256,256,20,35.65,-9,'idle',0))
for pack in (bp,rp):
    icon.save(pack/'pack_icon.png')
(root/'dist').mkdir(exist_ok=True)
views = [render(480,800,16,22,angle,clip,t,rage)
         for angle,clip,t,rage in [(5,'idle',0,False),(-29,'peek',1,False),(36,'run',.16,True)]]
Image.fromarray(np.hstack(views)).save(root/'dist/Hatted-Guest-preview.png')

# Small inventory sprites drawn on the native 16-pixel grid.
palette = {'.':(0,0,0,0),'#':'271821','r':'982036','+':'e14a36','b':'603036',
           'g':'edaa47','p':'e7d2a2','w':'fff1cb','d':'ad794a','k':'41202b'}
sprites = {
'circus_gift':[
'......##..##....','.....#++##+r#...','.....#r+#+rr#...','......#rrr##....',
'..######g#####..','.#+++++gg+++++#.','.#rrr+rgg+rrrr#.','.##############.',
'..#rrr#gg#rrr#..','..#r+r#gg#rrb#..','..#rrr#gg#rrb#..','..#rrr#gg#rrb#..',
'..#bbb#dd#bbb#..','..###########...','................','................'],
'circus_programme':[
'................','....##########..','...#r++++++rr#..','..#r#bbbbbbbr#..',
'..#r#brrrbbbr#..','..#r#bwwwbbbr#..','..#r#brrrbbbr#..','..#r#bwwwbbbr#..',
'..#r#rrrrrbbr#..','..#r#bbbbbbbr#..','..#r#ggggggbr#..','..#r##########..',
'..##wwppppppd#..','..#bdddpppddd#..','...###########..','................'],
'last_ticket':[
'................','................','................','.##############.',
'.#gggggggggggg#.','.#gwwwwwwwgpwg#.','..#pprrrppdpw#..','...#ppwpppgp#...',
'..#pprrrppdpw#..','.#gppwwwppgpwg#.','.#gpppppppdpwg#.','.#dddddddddddd#.',
'.##############.','................','................','................']}
dest = rp/'textures/items'
dest.mkdir(exist_ok=True)
for name,lines in sprites.items():
    colors = [palette[c] for line in lines for c in line]
    assert len(colors)==256
    img = Image.new('RGBA',(16,16))
    img.putdata([tuple(bytes.fromhex(c))+(255,) if isinstance(c,str) else c for c in colors])
    img.save(dest/(name+'.png'))
