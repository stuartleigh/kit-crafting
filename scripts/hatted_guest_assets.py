"""Convert the supplied Forge 0.11.0 costume, audio, and text to Bedrock resources.

uv run --with numpy --with pillow --with scipy scripts/hatted_guest_assets.py PATH_TO_JAR
"""
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import sys
import json
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

ROOT = Path(__file__).resolve().parents[1]
RP = ROOT / 'hatted_guest_rp'
BP = ROOT / 'hatted_guest_bp'
JAR = ZipFile(sys.argv[1])


def read(name):
    return JAR.read('assets/hattedguest/' + name)


def data(name):
    return json.loads(read('costume_data/' + name + '.json'))


def write(path, value):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(value, separators=(',', ':')) + '\n')


def xyz(a):
    return np.round(a, 4).tolist()


def vec(p):
    return xyz(np.array(p) * [-16, -16, 16])


costume = data('costume')
bones = {}
for bone in costume['bones']:
    b = {'name': bone['name'], 'pivot': vec(bone['rest'])}
    if bone['parent'] >= 0:
        b['parent'] = costume['bones'][bone['parent']]['name']
    bones[b['name']] = b
bones['saw'] = dict(name='saw', parent='hand_r', pivot=bones['hand_r']['pivot'])

# Bake the original triangle UVs onto fitted rigid sections. Each side is a
# separate orthographic Z-buffer, sharing pixel coordinates across section seams.
textures = [np.asarray(Image.open(BytesIO(read('textures/costume/' + name + '.png'))).convert('RGB'))
            for name in ['fabric', 'face', 'chainsaw']]
meshes = []
for m in costume['meshes'] + data('chainsaw')['meshes']:
    v = np.array(m['vertices']).reshape(-1, 11)
    v[:, :3] *= [-16, -16, 16]
    meshes.append((v, np.array(m['triangles']).reshape(-1, 3), textures[m['texture']]))

sides = {'north': (-1, -2, -3), 'south': (1, -2, 3), 'east': (-3, -2, 1),
         'west': (3, -2, -1), 'up': (-1, -3, 2), 'down': (-1, 3, -2)}
atlas = Image.new('RGB', (2048, 1024))
x = y = row = 0


def allocate(img):
    global x, y, row
    h, w = img.shape[:2]
    if x + w + 4 > atlas.width:
        x, y, row = 0, y + row, 0
    assert y + h + 4 <= atlas.height, 'atlas overflow'
    atlas.paste(Image.fromarray(np.pad(img, ((2, 2), (2, 2), (0, 0)), mode='edge')), (x, y))
    x += w + 4
    row = max(row, h + 4)
    return x - w - 2, y + 2


def project(indices, scale):
    maps = {}
    for side, axes in sides.items():
        ax = np.abs(axes) - 1
        sign = np.sign(axes)
        verts = np.vstack([meshes[i][0][:, ax] for i in indices]) * sign
        low = np.floor(verts.min(0)[:2] * scale) - 1
        w, h = (np.ceil(verts.max(0)[:2] * scale) - low + 1).astype(int)
        depth = np.full((h, w), -np.inf)
        rgb = np.zeros((h, w, 3), dtype=np.uint8)
        for i in indices:
            v, tris, tex = meshes[i]
            p = v[:, ax] * sign
            p[:, :2] = p[:, :2] * scale - low - 0.5
            tri = p[tris]
            lo = np.ceil(tri[:, :, :2].min(1)).astype(int)
            hi = np.floor(tri[:, :, :2].max(1)).astype(int)
            for k in np.where((lo <= hi).all(1))[0]:
                a, b, c = tri[k]
                dx, dy, _ = b - a
                ex, ey, _ = c - a
                det = dx * ey - dy * ex
                if abs(det) < 1e-7:
                    continue
                x0, y0 = lo[k]
                x1, y1 = hi[k] + 1
                yy, xx = np.ogrid[y0:y1, x0:x1]
                u = ((xx - a[0]) * ey - (yy - a[1]) * ex) / det
                t = ((yy - a[1]) * dx - (xx - a[0]) * dy) / det
                z = a[2] + u * (b[2] - a[2]) + t * (c[2] - a[2])
                buf = depth[y0:y1, x0:x1]
                mask = (u >= 0) & (t >= 0) & (u + t <= 1) & (z > buf)
                if not mask.any():
                    continue
                buf[mask] = z[mask]
                s, f, g = v[tris[k], 6:8]
                uv = s + u[mask, None] * (f - s) + t[mask, None] * (g - s)
                tc = (uv.clip(0, .999999) * tex.shape[1::-1]).astype(int)
                rgb[y0:y1, x0:x1][mask] = tex[tc[:, 1], tc[:, 0]]
        if not np.isfinite(depth).any():
            rgb[:] = textures[0][100, 100]
        else:
            rgb = rgb[tuple(distance_transform_edt(~np.isfinite(depth), return_indices=True, return_distances=False))]
        maps[side] = (np.array(allocate(rgb)) - low, scale)
    return maps


def box(name, maps, start, end, tilt=0):
    a, b = np.minimum(start, end), np.maximum(start, end)
    uv = {}
    for side, axes in sides.items():
        offset, scale = maps[side]
        ax = np.abs(axes[:2]) - 1
        aa, bb = a[ax] * np.sign(axes[:2]), b[ax] * np.sign(axes[:2])
        uv[side] = dict(uv=xyz(offset + np.minimum(aa, bb) * scale), uv_size=xyz(np.abs(aa - bb) * scale))
    cube = dict(origin=xyz(a), size=xyz(b - a), uv=uv)
    if tilt:
        cube.update(rotation=[0, 0, tilt], pivot=xyz((a + b) / 2))
    bones[name].setdefault('cubes', []).append(cube)


body = project([0, 3, 38], 10)
for name, w, low, high, depth in [
        ('hips', 3.0, 14.35, 17.2, 2.08), ('spine', 2.92, 16.65, 22.7, 2.24),
        ('chest', 3.42, 22.0, 27.65, 2.49), ('chest', 2.94, 27.6, 28.8, 2.0),
        ('neck', 1.63, 28.45, 31.8, 1.47)]:
    box(name, body, [-w, low, -depth], [w, high, depth])
for sign, suffix, palm, shoe, sleeve in [(1, '_l', 4, 10, 1), (-1, '_r', 11, 17, 2)]:
    arm = project([sleeve], 9)
    for name, tex, cx, w, low, high, dz, z in [
            ('thigh', body, 1.94, 1.49, 9, 16.6, 1.57, 0),
            ('shin', body, 2.15, 1.23, 2.1, 9.65, 1.22, 0),
            ('upper_arm', arm, 4.44, 1.38, 21.3, 27.9, 1.35, 0),
            ('forearm', arm, 4.97, 1.12, 16.15, 21.9, 1.04, -.4)]:
        box(name + suffix, tex, [sign * cx - w, low, z - dz], [sign * cx + w, high, z + dz])
    foot = project([shoe], 10)
    box('foot'+suffix, foot, [sign*2.24-1.5, .04, -3.37], [sign*2.24+1.5, 1.68, 1.68])
    box('foot'+suffix, foot, [sign*2.24-1.35, 1.67, -1.64], [sign*2.24+1.35, 2.82, 1.48])
    glove = project(range(palm, palm+6), 12)
    for j in range(6):
        v = meshes[palm+j][0][:, :3]
        a, b = v.min(0), v.max(0)
        if j in (0, 5):
            box(('hand' if j == 0 else 'thumb') + suffix, glove, a, b)
        else:
            finger = 'finger'+suffix+str(j-1)
            cut = bones[finger+'_tip']['pivot'][1]
            box(finger, glove, [a[0], cut, a[2]], b)
            box(finger+'_tip', glove, a, [b[0], cut, b[2]])

face = project([18, 23, 24, 39, 40], 42)
for name, w, lo, hi, front, back in [
        ('jaw', 1.78, 30.98, 31.72, -2.95, 1.22), ('jaw', 2.23, 31.71, 32.65, -3.44, 1.78),
        ('head', 2.52, 32.64, 35.76, -3.64, 2.13), ('head', 2.3, 35.75, 36.85, -2.89, 1.8)]:
    box(name, face, [-w, lo, front], [w, hi, back])
# Leave the inside of the moving jaw dark even when the mouth opens.
mouth = dict(uv=allocate(np.full((4,4,3), [31,16,16], dtype=np.uint8)), uv_size=[4,4])
bones['jaw']['cubes'][-1]['uv']['up'] = mouth
bones['head']['cubes'][0]['uv']['down'] = mouth
box('head', face, [-.49, 33.29, -3.95], [.49, 33.99, -3.63])
for i, s in [(19, 1), (21, -1)]:
    box('head', project([i, i+1], 10), [s*1.64, 36, -.24], [s*2.61, 37.86, .8], -s*17)
for i in range(25, 32):
    v = meshes[i][0][:, :3]
    a, b = v.min(0), v.max(0)
    maps = project([i], 13)
    # Three chords give each curved stripe a narrower front and back.
    for t, u, trim in [(0, .18, .165), (.18, .82, .03), (.82, 1, .165)]:
        box('hat', maps, a + (b-a)*[trim, 0, t], b - (b-a)*[trim, 0, 1-u])
for i, name in enumerate(['bow_l', 'bow_r', 'chest', 'chest', 'chest'], 32):
    v = meshes[i][0][:, :3]
    box(name, project([i], 10), v.min(0), v.max(0), [12,-12,0,-10,10][i-32])
tail = project([37], 8)
rings = np.array_split(meshes[37][0][:, :3], 7)
for i, (r, next_r) in enumerate(zip(rings, rings[1:])):
    group = np.vstack([r, next_r])
    a, b = group.min(0), group.max(0)
    a[1] -= .24
    b[1] += .24
    box('tail' if i < 3 else 'tail_tip', tail, a, b)

# The original saw consists of axis-aligned cuboids with 24 vertices each.
for part in meshes[41][0].reshape(-1, 24, 11):
    maps = {}
    for f in part.reshape(6, 4, 11):
        n = f[0, 3:6] * [-1, -1, 1]
        axis = np.argmax(abs(n))
        side = next(k for k, axes in sides.items() if axes[2] == (axis+1)*np.sign(n[axis]))
        uv = f[:, 6:8] * [128, 64]
        start, end = uv.min(0).astype(int), np.ceil(uv.max(0)).astype(int)
        tex = textures[2][start[1]:end[1], start[0]:end[0]]
        maps[side] = dict(uv=allocate(tex), uv_size=tex.shape[1::-1])
    v = part[:, :3]
    bones['saw'].setdefault('cubes', []).append(dict(origin=xyz(v.min(0)), size=xyz(np.ptp(v, axis=0)), uv=maps))

atlas.save(RP/'textures/entity/guest.png')
geo = dict(description=dict(identifier='geometry.hattedguest.guest', texture_width=2048, texture_height=1024,
                            visible_bounds_width=5, visible_bounds_height=5, visible_bounds_offset=[0, 1.35, 0]),
           bones=list(bones.values()))
write(RP/'models/entity/guest.geo.json', {'format_version':'1.12.0', 'minecraft:geometry':[geo]})

clips = {}
for name, clip in data('costume-animation').items():
    tracks = {}
    frames = clip['frames']
    for bone in frames[0]['bones']:
        track = {}
        for prop, start, factors in [('rotation', 0, np.degrees([1, 1, 1])), ('position', 3, [16,-16,16])]:
            values = np.array([f['bones'][bone][start:start+3] for f in frames]) * factors
            if abs(values).max() < .0001:
                continue
            track[prop] = (xyz(values[0]) if np.allclose(values[0], values) else
                           {str(f['t']):xyz(value) for f, value in zip(frames, values)})
        if track:
            tracks[bone] = track
    clips['animation.hattedguest.'+name] = dict(loop=True, animation_length=clip['duration'], bones=tracks)
write(RP/'animations/guest.animation.json', dict(format_version='1.8.0', animations=clips))

sounds = {}
for key, definition in json.loads(read('sounds.json')).items():
    entries = []
    for spec in definition['sounds']:
        name = spec['name'].split(':')[-1]
        dest = 'sounds/hattedguest/' + name
        (RP/dest).parent.mkdir(exist_ok=True, parents=True)
        (RP/(dest+'.ogg')).write_bytes(read('sounds/'+name+'.ogg'))
        entries.append(dict(name=dest, stream=spec.get('stream', False)))
    sounds['hattedguest.'+key] = dict(category='hostile', sounds=entries, max_distance=spec.get('attenuation_distance', 24))
write(RP/'sounds/sound_definitions.json', dict(format_version='1.14.0', sound_definitions=sounds))
(RP/'SOUND-CREDITS.md').write_bytes(JAR.read('SOUND-CREDITS.md'))
for locale in ('en_US', 'ru_RU'):
    lang = json.loads(read('lang/'+locale.lower()+'.json'))
    lines = {'entity.hattedguest:guest.name':lang['entity.hattedguest.guest'],
             'item.spawn_egg.entity.hattedguest:guest.name':lang['item.hattedguest.guest_spawn_egg']}
    for k,v in lang.items():
        if k.startswith(('item.', 'story.', 'programme.', 'guide.', 'advancement.')):
            lines[k] = v.replace('\n', '~LINEBREAK~')
    (RP/'texts'/(locale+'.lang')).write_text(''.join(f'{k}={v}\n' for k,v in lines.items()))
write(RP/'texts/languages.json', ['en_US', 'ru_RU'])
