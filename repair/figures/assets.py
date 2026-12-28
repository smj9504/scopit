"""Downloads CC0 assets into figures/.assets and loads them in Blender: materials, models, and studio light from
Poly Haven (polyhaven.com), and materials from ambientCG (ambientcg.com, names like Tiles141).
CC0 means public domain: free for commercial use, no credit needed (polyhaven.com/license, docs.ambientcg.com/license)."""
import json, math, os, random, urllib.request, zipfile
import bpy
from mathutils import Vector

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.assets')
_files = {}


def _get(url, path):
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        req = urllib.request.Request(url, headers={'User-Agent': 'figure-builder/1.0'})
        data = urllib.request.urlopen(req, timeout=90).read()
        tmp = f'{path}.{os.getpid()}'
        with open(tmp, 'wb') as f:
            f.write(data)
        os.replace(tmp, path)
    return path


def files(asset):
    if asset not in _files:
        with open(_get(f'https://api.polyhaven.com/files/{asset}', f'{CACHE}/{asset}/files.json')) as f:
            _files[asset] = json.load(f)
    return _files[asset]


AMBIENT = {'diffuse': 'Color', 'rough': 'Roughness', 'displacement': 'Displacement'}


def texture(asset, kind, res='1k'):
    if asset[0].isupper():  # ambientCG
        name = f'{asset}_1K-JPG'
        with zipfile.ZipFile(_get(f'https://ambientcg.com/get?file={name}.zip', f'{CACHE}/{asset}/{name}.zip')) as z:
            inner = f'{name}_{AMBIENT[kind.lower()]}.jpg'
            if inner not in z.namelist():
                return None
            path = f'{CACHE}/{asset}/{inner}'
            if not os.path.exists(path):
                tmp = f'{path}.{os.getpid()}'
                with open(tmp, 'wb') as f:
                    f.write(z.read(inner))
                os.replace(tmp, path)
            return path
    f = files(asset)
    key = next((k for k in f if k.lower() == kind.lower()), None)
    return _get(f[key][res]['jpg']['url'], f'{CACHE}/{asset}/{kind.lower()}_{res}.jpg') if key else None


def hdri(asset, res='1k'):
    return _get(files(asset)['hdri'][res]['hdr']['url'], f'{CACHE}/{asset}/{res}.hdr')


def _model(asset, res='1k'):
    g = files(asset)['gltf'][res]['gltf']
    d = f'{CACHE}/{asset}'
    for name, inc in g['include'].items():
        _get(inc['url'], f'{d}/{name}')
    return _get(g['url'], f'{d}/{asset}.gltf')


def load(asset, pick=None):
    """Imports a model. pick = index or list of indexes when the file holds a set of separate objects."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=_model(asset))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    meshes = sorted((o for o in new if o.type == 'MESH'), key=lambda o: o.name)
    for o in meshes:
        w = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = w
    if pick is not None:
        keep = {pick} if isinstance(pick, int) else set(pick)
        for i, o in enumerate(meshes):
            if i not in keep:
                bpy.data.objects.remove(o)
        meshes = [o for i, o in enumerate(meshes) if i in keep]
    for o in new:
        try:
            if o.type != 'MESH':
                bpy.data.objects.remove(o)
        except ReferenceError:
            pass
    return meshes


def bounds(objs):
    bpy.context.view_layer.update()
    p = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    return Vector(min(v[i] for v in p) for i in range(3)), Vector(max(v[i] for v in p) for i in range(3))


def prop(asset, x, y, z, h=None, w=None, rot=0, tilt=(0, 0), pick=None, drop_mat=None):
    """Puts a model with its bottom center at (x, y, z). h or w = target height or width; rot = degrees around Z;
    tilt = degrees around X and Y. Models face the viewer (-Y) at rot=0. drop_mat = hide the parts whose material name has this text (glass in front of a photo)."""
    objs = load(asset, pick)
    if drop_mat:
        for ma in {s.material for o in objs for s in o.material_slots if s.material and drop_mat in s.material.name}:
            b = next(n for n in ma.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            for l in list(b.inputs['Alpha'].links):
                ma.node_tree.links.remove(l)
            b.inputs['Alpha'].default_value = 0
    lo, hi = bounds(objs)
    e = bpy.data.objects.new(asset, None)
    bpy.context.collection.objects.link(e)
    e.location = ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)
    bpy.context.view_layer.update()
    for o in objs:
        m = o.matrix_world.copy()
        o.parent = e
        o.matrix_parent_inverse = e.matrix_world.inverted()
        o.matrix_world = m
    s = h / (hi.z - lo.z) if h else (w / (hi.x - lo.x) if w else 1)
    e.scale = (s, s, s)
    e.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(rot))
    e.location = (x, y, z)
    return e


def scatter(asset, x0, x1, y0, y1, z, n, size, seed=1, pick=None):
    """n small copies of a plant set, spread over a rectangle. z = height, or a function of x and y."""
    src = load(asset, pick)
    rnd = random.Random(seed)
    lo, hi = bounds(src[:1])
    k = size / max(hi.z - lo.z, 0.001)
    for _ in range(n):
        o = rnd.choice(src).copy()
        bpy.context.collection.objects.link(o)
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        o.location = (x, y, z(x, y) if callable(z) else z)
        o.rotation_mode = 'XYZ'
        o.rotation_euler = (src[0].rotation_euler.x if src[0].rotation_mode == 'XYZ' else 0, 0, rnd.uniform(0, 6.28))
        s = k * rnd.uniform(0.7, 1.25)
        o.scale = (s, s, s)
    for o in src:
        o.hide_render = True
    return src


def tint(objs, val=1, sat=1, hue=.5):
    """Changes the color of a loaded model. hue .5 = no change."""
    for ma in {s.material for o in objs for s in o.material_slots if s.material}:
        nt = ma.node_tree
        b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not b or not b.inputs['Base Color'].links or 'tint' in ma:
            continue
        src = b.inputs['Base Color'].links[0].from_socket
        h = nt.nodes.new('ShaderNodeHueSaturation')
        h.inputs['Hue'].default_value, h.inputs['Saturation'].default_value, h.inputs['Value'].default_value = hue, sat, val
        nt.links.new(src, h.inputs['Color'])
        nt.links.new(h.outputs[0], b.inputs['Base Color'])
        ma['tint'] = 1
