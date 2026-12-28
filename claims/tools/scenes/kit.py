"""
Building blocks for the site's 3D scenes (Blender's Python module, Cycles).

Models, surfaces and skies come from Poly Haven, which releases them under CC0.
They are downloaded once into the cache folder and are never committed.
See README.md in this folder.
"""
import json
import math
import os
import random
import urllib.request
from pathlib import Path

import bpy
import bmesh  # only importable after bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

CACHE = Path(os.environ.get("SCENE_CACHE", Path.home() / ".cache" / "claims-scenes"))
RES = os.environ.get("SCENE_RES", "1k")
UA = {"User-Agent": "scene-renderer/1.0"}
W, H = 1600, 900

SPOTS: dict[str, Vector] = {}
_mats: dict[str, bpy.types.Material] = {}


# ---------- Downloads ----------
def _get(url: str, path: Path) -> Path:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
            data = r.read()
        tmp = path.with_suffix(path.suffix + f".{os.getpid()}.part")
        tmp.write_bytes(data)
        tmp.replace(path)
    return path


def _files(asset: str) -> dict:
    return json.loads(_get(f"https://api.polyhaven.com/files/{asset}", CACHE / asset / "files.json").read_text())


# ---------- Scene setup ----------
def start(hdri="lythwood_room", strength=0.6, hdri_rot=0.0, exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    SPOTS.clear()
    random.seed(7)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.use_denoising = True
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.03
    s.cycles.max_bounces = 8
    s.cycles.sample_clamp_indirect = 6
    s.cycles.caustics_reflective = False
    s.cycles.caustics_refractive = False
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.view_settings.exposure = exposure
    world = bpy.data.worlds.new("w")
    s.world = world
    world.use_nodes = True
    n, l = world.node_tree.nodes, world.node_tree.links
    env = n.new("ShaderNodeTexEnvironment")
    f = _files(hdri)["hdri"]["2k"]["hdr"]
    env.image = bpy.data.images.load(str(_get(f["url"], CACHE / hdri / "2k.hdr")))
    tc, mp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value[2] = hdri_rot
    l.new(tc.outputs["Generated"], mp.inputs["Vector"])
    l.new(mp.outputs["Vector"], env.inputs["Vector"])
    l.new(env.outputs["Color"], n["Background"].inputs["Color"])
    n["Background"].inputs["Strength"].default_value = strength
    return s


def camera(loc, target, lens=28, fstop=None):
    cam = bpy.data.cameras.new("cam")
    o = bpy.data.objects.new("cam", cam)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.lens = lens
    if fstop:
        cam.dof.use_dof = True
        cam.dof.focus_distance = (Vector(target) - Vector(loc)).length
        cam.dof.aperture_fstop = fstop
    bpy.context.scene.camera = o
    return o


def area(loc, target, size=1.5, power=60, color=(1, 0.95, 0.88), size_y=None):
    d = bpy.data.lights.new("area", "AREA")
    d.shape = "RECTANGLE"
    d.size, d.size_y = size, size_y or size
    d.energy, d.color = power, color
    o = bpy.data.objects.new("area", d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    o.visible_glossy = False
    return o


def sun(direction, power=3.0, angle=2.0, color=(1, 0.93, 0.82)):
    d = bpy.data.lights.new("sun", "SUN")
    d.energy, d.angle, d.color = power, math.radians(angle), color
    o = bpy.data.objects.new("sun", d)
    bpy.context.collection.objects.link(o)
    o.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    return o


# ---------- Materials ----------
def _new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]


def plain(name, color, rough=0.5, metal=0.0, bump=0.0, bump_scale=300, coat=0.0, emit=0.0, sheen=0.0):
    key = f"p:{name}"
    if key in _mats:
        return _mats[key]
    m, n, l, b = _new(name)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Sheen Weight"].default_value = sheen
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    if bump:
        nt, bp, tc = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump"), n.new("ShaderNodeTexCoord")
        nt.inputs["Scale"].default_value = bump_scale
        nt.inputs["Detail"].default_value = 4
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.002
        l.new(tc.outputs["Object"], nt.inputs["Vector"])
        l.new(nt.outputs["Fac"], bp.inputs["Height"])
        l.new(bp.outputs["Normal"], b.inputs["Normal"])
    _mats[key] = m
    return m


def surface(asset, size=1.0, tint=None, tint_fac=0.0, rot=0.0, bright=1.0, rough_mul=1.0, wet=None, normal=1.0, sat=1.0):
    """
    A Poly Haven texture set mapped in world metres (box projection), so it
    needs no UVs. `size` is how many metres one repeat covers. `wet` is a
    function (nodes, links) -> socket with 1 where the surface is wet.
    """
    key = f"s:{asset}:{size}:{tint}:{tint_fac}:{rot}:{bright}:{rough_mul}:{id(wet) if wet else 0}:{sat}"
    if key in _mats:
        return _mats[key]
    files = _files(asset)
    m, n, l, b = _new(asset)
    geo = n.new("ShaderNodeNewGeometry")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / size,) * 3
    mp.inputs["Rotation"].default_value = (0, 0, rot)
    l.new(geo.outputs["Position"], mp.inputs["Vector"])

    def tex(kinds, data):
        for k in kinds:
            if k in files:
                f = files[k][RES]["jpg"]
                t = n.new("ShaderNodeTexImage")
                t.image = bpy.data.images.load(str(_get(f["url"], CACHE / asset / f"{k}_{RES}.jpg")), check_existing=True)
                if data:
                    t.image.colorspace_settings.name = "Non-Color"
                t.projection = "BOX"
                t.projection_blend = 0.05
                l.new(mp.outputs["Vector"], t.inputs["Vector"])
                return t.outputs["Color"]
        return None

    col = tex(["Diffuse", "diffuse", "col_1", "Color"], False)
    rough = tex(["Rough", "rough"], True)
    nor = tex(["nor_gl"], True)
    if sat != 1.0 or bright != 1.0:
        hs = n.new("ShaderNodeHueSaturation")
        hs.inputs["Saturation"].default_value = sat
        hs.inputs["Value"].default_value = bright
        l.new(col, hs.inputs["Color"])
        col = hs.outputs["Color"]
    if tint:
        mx = n.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs["Factor"].default_value = tint_fac
        mx.inputs["B"].default_value = (*tint, 1)
        l.new(col, mx.inputs["A"])
        col = mx.outputs["Result"]
    if rough:
        mu = n.new("ShaderNodeMath")
        mu.operation = "MULTIPLY"
        mu.use_clamp = True
        mu.inputs[1].default_value = rough_mul
        l.new(rough, mu.inputs[0])
        rough = mu.outputs[0]
    nsock = None
    if nor:
        nm = n.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = normal
        l.new(nor, nm.inputs["Color"])
        nsock = nm.outputs["Normal"]
    if wet:
        mask = wet(n, l)
        dark = n.new("ShaderNodeMix")
        dark.data_type = "RGBA"
        dark.blend_type = "MULTIPLY"
        dark.inputs["B"].default_value = (0.42, 0.39, 0.36, 1)
        l.new(mask, dark.inputs["Factor"])
        l.new(col, dark.inputs["A"])
        col = dark.outputs["Result"]
        rm = n.new("ShaderNodeMix")
        rm.inputs["B"].default_value = 0.025
        l.new(mask, rm.inputs["Factor"])
        if rough:
            l.new(rough, rm.inputs["A"])
        rough = rm.outputs["Result"]
        l.new(mask, b.inputs["Coat Weight"])
        b.inputs["Coat Roughness"].default_value = 0.01
    l.new(col, b.inputs["Base Color"])
    if rough:
        l.new(rough, b.inputs["Roughness"])
    if nsock:
        l.new(nsock, b.inputs["Normal"])
    _mats[key] = m
    return m


def puddle(center, radius, wobble=0.55, edge=0.03, scale=1.3, stretch=(1, 1)):
    """Wet mask for a floor: an uneven pool around `center`."""

    def build(n, l):
        geo, noise = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = 5
        l.new(geo.outputs["Position"], noise.inputs["Vector"])
        mp = n.new("ShaderNodeMapping")
        mp.vector_type = "POINT"
        mp.inputs["Location"].default_value = (-center[0] / stretch[0], -center[1] / stretch[1], 0)
        mp.inputs["Scale"].default_value = (1 / stretch[0], 1 / stretch[1], 0)
        l.new(geo.outputs["Position"], mp.inputs["Vector"])
        ln = n.new("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        l.new(mp.outputs["Vector"], ln.inputs[0])
        add = n.new("ShaderNodeMath")
        add.operation = "MULTIPLY_ADD"
        add.inputs[1].default_value = wobble * 2
        l.new(noise.outputs["Fac"], add.inputs[0])
        l.new(ln.outputs["Value"], add.inputs[2])
        r = n.new("ShaderNodeMapRange")
        r.inputs["From Min"].default_value = radius + wobble - edge
        r.inputs["From Max"].default_value = radius + wobble + edge
        r.inputs["To Min"].default_value = 1
        r.inputs["To Max"].default_value = 0
        l.new(add.outputs[0], r.inputs["Value"])
        return r.outputs["Result"]

    return build


def wall_paint(name, color, stain=None, stain_color=(0.33, 0.24, 0.14)):
    """
    Painted drywall. `stain` = list of (x, y, z, rx, rz) water marks, each an
    uneven patch with a darker tide line at its edge.
    """
    key = f"w:{name}"
    if key in _mats:
        return _mats[key]
    m, n, l, b = _new(name)
    b.inputs["Roughness"].default_value = 0.62
    geo = n.new("ShaderNodeNewGeometry")
    peel = n.new("ShaderNodeTexNoise")
    peel.inputs["Scale"].default_value = 160
    bp = n.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    bp.inputs["Distance"].default_value = 0.003
    l.new(geo.outputs["Position"], peel.inputs["Vector"])
    l.new(peel.outputs["Fac"], bp.inputs["Height"])
    l.new(bp.outputs["Normal"], b.inputs["Normal"])
    rgb = n.new("ShaderNodeRGB")
    rgb.outputs[0].default_value = (*color, 1)
    col = rgb.outputs[0]
    for (x, y, z, rx, rz) in stain or []:
        noise = n.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 3.2
        noise.inputs["Detail"].default_value = 7
        l.new(geo.outputs["Position"], noise.inputs["Vector"])
        mp = n.new("ShaderNodeMapping")
        s = (1 / rx, 1 / rx, 1 / rz)
        mp.inputs["Scale"].default_value = s
        mp.inputs["Location"].default_value = (-x * s[0], -y * s[1], -z * s[2])
        l.new(geo.outputs["Position"], mp.inputs["Vector"])
        ln = n.new("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        l.new(mp.outputs["Vector"], ln.inputs[0])
        add = n.new("ShaderNodeMath")
        add.operation = "MULTIPLY_ADD"
        add.inputs[1].default_value = 1.1
        l.new(noise.outputs["Fac"], add.inputs[0])
        l.new(ln.outputs["Value"], add.inputs[2])
        ramp = n.new("ShaderNodeValToRGB")
        e = ramp.color_ramp.elements
        e[0].position, e[0].color = 0.0, (0.55, 0.55, 0.55, 1)
        e[1].position, e[1].color = 1.0, (0, 0, 0, 1)
        for p, v in ((0.62, 0.42), (0.735, 0.5), (0.765, 0.95), (0.785, 0.12), (0.83, 0.0)):
            el = e.new(p)
            el.color = (v, v, v, 1)
        half = n.new("ShaderNodeMath")
        half.operation = "MULTIPLY"
        half.inputs[1].default_value = 0.5
        l.new(add.outputs[0], half.inputs[0])
        l.new(half.outputs[0], ramp.inputs["Fac"])
        mx = n.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs["B"].default_value = (*stain_color, 1)
        fac = n.new("ShaderNodeMath")
        fac.operation = "MULTIPLY"
        fac.inputs[1].default_value = 0.75
        l.new(ramp.outputs["Color"], fac.inputs[0])
        l.new(fac.outputs[0], mx.inputs["Factor"])
        l.new(col, mx.inputs["A"])
        col = mx.outputs["Result"]
    l.new(col, b.inputs["Base Color"])
    _mats[key] = m
    return m


def mottled(name, a, b, scale=4.0, rough=0.9, bump=0.5, bump_scale=60, depth=0.004, detail=8, cut=None):
    """
    Two colours broken up by noise: fibreglass, old plaster, dirty wrap. `cut`
    (0..1) makes the change sharp, with raised edges, like chipped paint.
    """
    key = f"m:{name}"
    if key in _mats:
        return _mats[key]
    m, n, l, bs = _new(name)
    geo, ns, rp = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeValToRGB")
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = scale, detail
    e = rp.color_ramp.elements
    e[0].color, e[1].color = (*a, 1), (*b, 1)
    e[0].position, e[1].position = (cut - 0.004, cut + 0.004) if cut else (0.3, 0.7)
    l.new(geo.outputs["Position"], ns.inputs["Vector"])
    l.new(ns.outputs["Fac"], rp.inputs["Fac"])
    l.new(rp.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    n2, bp = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump")
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = bump_scale, 6
    l.new(geo.outputs["Position"], n2.inputs["Vector"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = bump, depth
    l.new(n2.outputs["Fac"], bp.inputs["Height"])
    if cut:
        edge = n.new("ShaderNodeBump")
        edge.inputs["Strength"].default_value, edge.inputs["Distance"].default_value = 0.9, 0.0015
        sep = n.new("ShaderNodeRGBToBW")
        l.new(rp.outputs["Color"], sep.inputs[0])
        l.new(sep.outputs[0], edge.inputs["Height"])
        l.new(bp.outputs["Normal"], edge.inputs["Normal"])
        l.new(edge.outputs["Normal"], bs.inputs["Normal"])
    else:
        l.new(bp.outputs["Normal"], bs.inputs["Normal"])
    _mats[key] = m
    return m


def glass(name="glass", rough=0.0, tint=(1, 1, 1)):
    m, n, l, b = _new(name)
    b.inputs["Base Color"].default_value = (*tint, 1)
    b.inputs["Transmission Weight"].default_value = 1
    b.inputs["Roughness"].default_value = rough
    b.inputs["IOR"].default_value = 1.45
    return m


def film(name="film", opacity=0.35):
    """Clear plastic sheeting: mostly see-through, with soft highlights."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out, tr, tl, gl = (n.new(f"ShaderNode{t}") for t in ("OutputMaterial", "BsdfTransparent", "BsdfTranslucent", "BsdfGlossy"))
    tl.inputs["Color"].default_value = (0.86, 0.9, 0.93, 1)
    gl.inputs["Roughness"].default_value = 0.16
    m1, m2, fr = n.new("ShaderNodeMixShader"), n.new("ShaderNodeMixShader"), n.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.35
    m1.inputs[0].default_value = opacity
    l.new(tr.outputs[0], m1.inputs[1])
    l.new(tl.outputs[0], m1.inputs[2])
    l.new(fr.outputs[0], m2.inputs[0])
    l.new(m1.outputs[0], m2.inputs[1])
    l.new(gl.outputs[0], m2.inputs[2])
    l.new(m2.outputs[0], out.inputs[0])
    return m


# ---------- Shapes ----------
def _finish(o, mat, bevel=0.0, smooth=False):
    if mat:
        o.data.materials.clear()
        o.data.materials.append(mat)
    if bevel:
        md = o.modifiers.new("b", "BEVEL")
        md.width, md.segments = bevel, 3
        md.limit_method = "ANGLE"
    if smooth or bevel:
        for p in o.data.polygons:
            p.use_smooth = True
        if bevel:
            wn = o.modifiers.new("wn", "WEIGHTED_NORMAL")
            wn.keep_sharp = True
    return o


def box(size, loc, mat=None, bevel=0.0, rot=(0, 0, 0)):
    """A box of `size` whose bottom centre sits at `loc`."""
    sx, sy, sz = (v / 2 for v in size)
    v = [(x, y, z) for x in (-sx, sx) for y in (-sy, sy) for z in (0, 2 * sz)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new("box")
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new("box", me)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    return _finish(o, mat, bevel)


def cyl(radius, depth, loc, mat=None, rot=(0, 0, 0), bevel=0.0, verts=48, radius2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=radius, radius2=radius if radius2 is None else radius2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    _finish(o, mat, bevel, True)
    if not bevel:
        o.data.set_sharp_from_angle(angle=math.radians(40))
    return o


def tube(points, radius, mat, smooth=True, cyclic=False):
    """A round pipe, hose or cable through `points`."""
    cu = bpy.data.curves.new("tube", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = radius, 6
    cu.resolution_u = 16
    sp = cu.splines.new("BEZIER" if smooth else "POLY")
    pts = sp.bezier_points if smooth else sp.points
    pts.add(len(points) - 1)
    for p, q in zip(pts, points):
        p.co = q if smooth else (*q, 1)
        if smooth:
            p.handle_left_type = p.handle_right_type = "AUTO"
    sp.use_cyclic_u = cyclic
    o = bpy.data.objects.new("tube", cu)
    bpy.context.collection.objects.link(o)
    cu.materials.append(mat)
    return o


def extrude(outline, width, loc, mat, rot=(0, 0, 0), bevel=0.0):
    """A side profile (y, z points) given `width` along x, centred."""
    k = len(outline)
    v = [(x, y, z) for x in (-width / 2, width / 2) for y, z in outline]
    f = [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)]
    me = bpy.data.meshes.new("extrude")
    me.from_pydata(v, [], f)
    me.validate()
    o = bpy.data.objects.new("extrude", me)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    o.select_set(False)
    return _finish(o, mat, bevel)


def sheet(width, height, loc, mat, rot=(math.pi / 2, 0, 0), ripple=0.03, waves=9, seg=90, sag=0.0):
    """A hanging or lying sheet with soft folds. Flat in its local x/y plane, bottom centre at loc."""
    nx, ny = seg, max(12, int(seg * height / width))
    rnd = [(random.uniform(0.6, 1.4), random.uniform(0, 6.3)) for _ in range(4)]
    v, f = [], []
    for j in range(ny + 1):
        t = j / ny
        for i in range(nx + 1):
            u = i / nx
            z = sum(math.sin(u * waves * a * (k + 1) * 1.7 + p + t * 0.7 * k) / (k + 1) for k, (a, p) in enumerate(rnd)) * ripple * (1.15 - 0.55 * t)
            v.append(((u - 0.5) * width, t * height - sag * math.sin(math.pi * u) * t, z))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            f.append((a, a + 1, a + nx + 2, a + nx + 1))
    me = bpy.data.meshes.new("sheet")
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new("sheet", me)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    return _finish(o, mat, 0, True)


def paper(size, loc, image=None, rot_z=0.0, color=(0.93, 0.92, 0.89), curl=0.004):
    """A sheet of paper lying flat, with an optional picture printed on it."""
    w, h = size
    nx, ny = 16, 20
    v, f, uv = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, t = i / nx, j / ny
            z = curl * ((2 * u - 1) ** 2 * (2 * t - 1) ** 2) * 3 + 0.0006
            v.append(((u - 0.5) * w, (t - 0.5) * h, z))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            f.append((a, a + 1, a + nx + 2, a + nx + 1))
    me = bpy.data.meshes.new("paper")
    me.from_pydata(v, [], f)
    layer = me.uv_layers.new()
    for p in me.polygons:
        for li in p.loop_indices:
            x, y, _ = v[me.loops[li].vertex_index]
            layer.data[li].uv = (x / w + 0.5, y / h + 0.5)
    o = bpy.data.objects.new("paper", me)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, (0, 0, rot_z)
    m, n, l, b = _new("paper")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 0.75
    if image:
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(image))
        l.new(t.outputs["Color"], b.inputs["Base Color"])
    return _finish(o, m, 0, True)


def decal(size, loc, image, rot=(0, 0, 0)):
    o = paper(size, loc, image, curl=0.0)
    o.rotation_euler = rot
    return o


# ---------- Models ----------
def model(asset, loc=(0, 0, 0), rot=0.0, height=None, width=None, longest=None, tilt=(0, 0), part=None):
    """
    A Poly Haven model standing on `loc`. `height`, `width` or `longest` (side)
    scales it to that many metres. `part` keeps only the pieces whose name contains the text.
    """
    g = _files(asset)["gltf"][RES]["gltf"]
    d = CACHE / asset / RES
    main = _get(g["url"], d / f"{asset}.gltf")
    for rel, inc in g["include"].items():
        _get(inc["url"], d / rel)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(main))
    new = [o for o in bpy.data.objects if o not in before]
    if part:
        for o in [o for o in new if o.type == "MESH" and part not in o.name]:
            bpy.data.objects.remove(o)
        new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    lo = Vector(min(p[i] for p in pts) for i in range(3))
    hi = Vector(max(p[i] for p in pts) for i in range(3))
    size = hi - lo
    k = height / size.z if height else width / size.x if width else longest / max(size) if longest else 1.0
    root = bpy.data.objects.new(asset, None)
    bpy.context.collection.objects.link(root)
    root.location = ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)
    bpy.context.view_layer.update()
    for o in new:
        if o.parent is None:
            o.parent = root
            o.matrix_parent_inverse = root.matrix_world.inverted()
    root.scale = (k, k, k)
    root.location = loc
    root.rotation_euler = (tilt[0], tilt[1], rot)
    root["size"] = [size.x * k, size.y * k, size.z * k]
    return root


# ---------- Things a restoration job needs ----------
def group(objs, loc, rot=0.0, scale=1.0):
    root = bpy.data.objects.new("group", None)
    bpy.context.collection.objects.link(root)
    for o in objs:
        o.parent = root
    root.location, root.rotation_euler, root.scale = loc, (0, 0, rot), (scale,) * 3
    return root


def air_mover(loc, rot=0.0, color=(0.03, 0.16, 0.5)):
    """A centrifugal carpet dryer: a snail housing with a low front outlet. The outlet faces -y."""
    body = plain(f"mover{color}", color, 0.38, bump=0.25, bump_scale=700)
    dark = plain("mover-dark", (0.012, 0.012, 0.014), 0.5)
    steel = plain("mover-steel", (0.55, 0.56, 0.58), 0.3, 1.0)
    r = 0.2
    cz = 0.225
    arc = [(r * math.sin(a), cz + r * math.cos(a)) for a in [math.radians(d) for d in range(-28, 200, 8)]]
    outline = [(-0.40, 0.135), (-0.40, 0.02)] + [(y, z) for y, z in reversed(arc)]
    parts = [extrude(outline, 0.27, (0, 0, 0), body, bevel=0.018)]
    parts.append(box((0.232, 0.02, 0.085), (0, -0.396, 0.036), dark))
    for i in range(7):
        parts.append(box((0.232, 0.012, 0.004), (0, -0.405, 0.045 + i * 0.011), steel))
    for side in (-1, 1):
        x = side * 0.137
        q = (0, math.pi / 2, 0)
        parts.append(cyl(0.125, 0.012, (x, 0, cz), dark, q))
        for k in range(1, 6):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.024 * k, minor_radius=0.0022, location=(x + side * 0.008, 0, cz), rotation=q, major_segments=48, minor_segments=8)
            o = bpy.context.object
            o.data.materials.append(steel)
            parts.append(_finish(o, steel, 0, True))
        for a in range(0, 180, 45):
            parts.append(box((0.004, 0.25, 0.004), (x + side * 0.007, 0.125 * math.sin(math.radians(a)) * 0, cz), steel, rot=(math.radians(a), 0, 0)))
    parts.append(tube([(-0.09, 0.05, 0.42), (-0.09, 0.03, 0.475), (0.09, 0.03, 0.475), (0.09, 0.05, 0.42)], 0.012, dark))
    parts.append(box((0.05, 0.03, 0.02), (0, 0.18, 0.33), dark, 0.004))
    parts.append(box((0.24, 0.5, 0.02), (0, -0.1, 0.0), dark, 0.006))
    return group(parts, loc, rot)


def dehumidifier(loc, rot=0.0, color=(0.72, 0.36, 0.03)):
    """A portable refrigerant unit on wheels. Its panel faces -y."""
    body = plain(f"dehu{color}", color, 0.42, bump=0.3, bump_scale=600)
    dark = plain("dehu-dark", (0.018, 0.018, 0.02), 0.55)
    steel = plain("dehu-steel", (0.6, 0.6, 0.62), 0.28, 1.0)
    lcd = plain("dehu-lcd", (0.25, 0.65, 0.85), 0.3, emit=0.8)
    parts = [
        box((0.52, 0.48, 0.60), (0, 0, 0.12), body, 0.045),
        box((0.54, 0.50, 0.08), (0, 0, 0.09), dark, 0.02),
        box((0.40, 0.012, 0.25), (0, -0.242, 0.17), dark, 0.006),
        box((0.30, 0.012, 0.13), (0, -0.242, 0.51), dark, 0.01),
        box((0.10, 0.006, 0.045), (-0.055, -0.250, 0.56), lcd),
    ]
    for i in range(14):
        parts.append(box((0.38, 0.022, 0.005), (0, -0.25, 0.185 + i * 0.0165), dark, rot=(0.6, 0, 0)))
    for i in range(3):
        parts.append(cyl(0.012, 0.01, (0.045 + i * 0.035, -0.252, 0.582), steel, (math.pi / 2, 0, 0)))
    for x in (-0.28, 0.28):
        parts.append(cyl(0.125, 0.05, (x, 0.15, 0.125), dark, (0, math.pi / 2, 0), 0.012))
        parts.append(cyl(0.05, 0.056, (x, 0.15, 0.125), steel, (0, math.pi / 2, 0)))
        parts.append(box((0.05, 0.06, 0.1), (x * 0.8, -0.18, 0), dark, 0.008))
    parts.append(tube([(-0.22, 0.2, 0.68), (-0.22, 0.27, 0.95), (-0.18, 0.29, 1.0), (0.18, 0.29, 1.0), (0.22, 0.27, 0.95), (0.22, 0.2, 0.68)], 0.015, steel))
    return group(parts, loc, rot)


def moisture_meter(loc, rot=(0, 0, 0)):
    """A handheld pin meter, lying or held. Its screen faces +z, pins toward +y."""
    body = plain("meter", (0.85, 0.5, 0.02), 0.45)
    dark = plain("meter-dark", (0.02, 0.02, 0.022), 0.5)
    lcd = plain("meter-lcd", (0.42, 0.55, 0.42), 0.2, emit=0.35)
    steel = plain("meter-steel", (0.7, 0.7, 0.72), 0.2, 1.0)
    parts = [
        box((0.062, 0.15, 0.026), (0, 0, 0), body, 0.009),
        box((0.052, 0.05, 0.004), (0, 0.035, 0.0245), dark, 0.003),
        box((0.042, 0.032, 0.002), (0, 0.037, 0.0282), lcd),
        cyl(0.011, 0.006, (0, -0.02, 0.028), dark),
    ]
    for x in (-0.012, 0.012):
        parts.append(cyl(0.0016, 0.03, (x, 0.09, 0.013), steel, (math.pi / 2, 0, 0)))
    g = group(parts, loc)
    g.rotation_euler = rot
    return g


# ---------- Rooms ----------
def wall_with_opening(length, height, thick, loc, rot, mat, opening=None):
    """A wall along local x, starting at 0. `opening` = (x0, z0, x1, z1)."""
    if not opening:
        parts = [box((length, thick, height), (length / 2, 0, 0), mat)]
    else:
        x0, z0, x1, z1 = opening
        parts = [
            box((x0, thick, height), (x0 / 2, 0, 0), mat),
            box((length - x1, thick, height), ((x1 + length) / 2, 0, 0), mat),
            box((x1 - x0, thick, height - z1), ((x0 + x1) / 2, 0, z1), mat),
        ]
        if z0 > 0:
            parts.append(box((x1 - x0, thick, z0), ((x0 + x1) / 2, 0, 0), mat))
    return group(parts, loc, rot)


def window(x0, z0, x1, z1, loc, rot, trim=None, panes=(2, 2), depth=0.12):
    """Trim, sash bars and sill for an opening in a wall built by wall_with_opening."""
    t = trim or plain("trim", (0.86, 0.85, 0.82), 0.35)
    w, h = x1 - x0, z1 - z0
    cx = (x0 + x1) / 2
    c = 0.09
    p = [
        box((w + 2 * c, 0.022, c), (cx, -depth / 2 - 0.011, z1), t, 0.004),
        box((c, 0.022, h), (x0 - c / 2, -depth / 2 - 0.011, z0), t, 0.004),
        box((c, 0.022, h), (x1 + c / 2, -depth / 2 - 0.011, z0), t, 0.004),
        box((w + 2 * c + 0.06, 0.09, 0.028), (cx, -depth / 2 - 0.03, z0 - 0.028), t, 0.005),
        box((w + 2 * c, 0.018, 0.07), (cx, -depth / 2 - 0.009, z0 - 0.098), t, 0.004),
    ]
    f = 0.045
    p += [box((w, 0.05, f), (cx, 0, z0), t), box((w, 0.05, f), (cx, 0, z1 - f), t), box((f, 0.05, h - 2 * f), (x0 + f / 2, 0, z0 + f), t), box((f, 0.05, h - 2 * f), (x1 - f / 2, 0, z0 + f), t)]
    for i in range(1, panes[0]):
        p.append(box((0.022, 0.03, h - 2 * f), (x0 + w * i / panes[0], 0, z0 + f), t))
    for i in range(1, panes[1]):
        p.append(box((w - 2 * f, 0.036, 0.022 if panes[1] > 2 else 0.05), (cx, 0, z0 + h * i / panes[1]), t))
    return group(p, loc, rot)


def baseboard(p0, p1, mat=None, h=0.13, t=0.016):
    """Baseboard on the floor between two points; it grows to the left of the direction p0 -> p1."""
    m = mat or plain("trim", (0.86, 0.85, 0.82), 0.35)
    a, b = Vector((*p0, 0)), Vector((*p1, 0))
    d = b - a
    ang = math.atan2(d.y, d.x)
    prof = [(0, 0), (t, 0), (t, h * 0.78), (t * 0.55, h * 0.9), (t * 0.45, h), (0, h)]
    o = extrude(prof, d.length, (0, 0, 0), m)
    mid = (a + b) / 2
    o.location, o.rotation_euler = (mid.x, mid.y, 0), (0, 0, ang)
    return o


def tape_up_wall(x, wall_y, inches=26):
    """
    A locked tape measure leaning on a wall that faces -y: hook on the floor in
    front of the baseboard, blade up the wall, case at the top. Zero is at the
    floor, so the blade shows how high the water reached.
    """
    from papers import tape_blade
    high = inches * 0.0254
    foot, head = wall_y - 0.034, wall_y - 0.007
    lean = math.atan2(head - foot, high)
    blade = decal((0.0254, high), (x, (foot + head) / 2, high / 2), tape_blade(inches), (math.pi / 2 - lean, 0, 0))
    box((0.024, 0.008, 0.012), (x, foot - 0.003, 0), plain("hook", (0.62, 0.62, 0.62), 0.3, 1.0), 0.001)
    root = model("measuring_tape_01", (0, 0, 0), 0.0, height=0.075)
    bpy.context.view_layer.update()
    mesh = next(c for c in root.children_recursive if c.type == "MESH")
    ys = [(mesh.matrix_world @ v.co).y for v in mesh.data.vertices]
    front = min(ys)
    # The wrist strap would stand straight up: cut it off behind the case.
    bm = bmesh.new()
    bm.from_mesh(mesh.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if (mesh.matrix_world @ v.co).y > front + 0.098], context="VERTS")
    bm.to_mesh(mesh.data)
    bm.free()
    root.rotation_euler = (math.pi / 2 - lean, 0, 0)
    root.location = (x, head - 0.001, high - front - 0.02)
    return blade


def outlet(loc, rot_z=0.0):
    """A US duplex outlet on a wall that faces -y."""
    w = plain("plate", (0.85, 0.84, 0.8), 0.3)
    d = plain("slot", (0.02, 0.02, 0.02), 0.6)
    p = [box((0.072, 0.006, 0.116), (0, -0.003, -0.058), w, 0.002)]
    for z in (-0.034, 0.008):
        p.append(box((0.034, 0.004, 0.028), (0, -0.007, z), w, 0.003))
        for x in (-0.007, 0.007):
            p.append(box((0.0022, 0.002, 0.009), (x, -0.0095, z + 0.012), d))
    return group(p, loc, rot_z)


def torn_edge(start, end, depth, rough, mat, thick=0.0125, y=0.0004):
    """
    The broken edge of a drywall sheet in the xz plane, from `start` to `end`. The torn side
    is to the right of that direction, `depth` metres out on average.
    """
    (x0, z0), (x1, z1) = start, end
    length = math.hypot(x1 - x0, z1 - z0)
    ux, uz = (x1 - x0) / length, (z1 - z0) / length
    n = max(8, int(length / 0.006))
    v, f, slow = [], [], 0.0
    for i in range(n + 1):
        slow = slow * 0.93 + random.uniform(-1, 1) * 0.3
        out = max(0.002, depth + rough * (0.75 * slow + 0.25 * random.uniform(-1, 1)))
        px, pz = x0 + ux * length * i / n, z0 + uz * length * i / n
        for ox, oz in ((-uz * 0.004, ux * 0.004), (uz * out, -ux * out)):
            v += [(px + ox, y - thick / 2, pz + oz), (px + ox, y + thick / 2, pz + oz)]
    for i in range(n):
        a, b = 4 * i, 4 * i + 4
        f += [(a, a + 2, b + 2, b), (a + 1, b + 1, b + 3, a + 3), (a + 2, a + 3, b + 3, b + 2)]
    me = bpy.data.meshes.new("torn")
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new("torn", me)
    bpy.context.collection.objects.link(o)
    return _finish(o, mat)


def studs(x0, x1, y, z1, mat, spacing=0.406, depth=0.089, z0=0.0, plate=True):
    out = []
    x = x0
    while x <= x1 + 1e-6:
        out.append(box((0.038, depth, z1 - z0 - (0.038 if plate else 0)), (x, y, z0 + (0.038 if plate else 0)), mat, 0.002))
        x += spacing
    if plate:
        out.append(box((x1 - x0 + 0.04, depth, 0.038), ((x0 + x1) / 2, y, z0), mat, 0.002))
    return out


# ---------- Output ----------
def spot(name, p):
    """A place a numbered label can point at."""
    SPOTS[name] = Vector(p)


def render(out: Path, name: str, alt: str, samples=128, scale=100, picture=True):
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = W, H
    s.render.resolution_percentage = scale
    s.cycles.samples = samples
    s.render.image_settings.file_format = "PNG"
    out.mkdir(parents=True, exist_ok=True)
    s.render.filepath = str(out / f"{name}.png")
    bpy.context.view_layer.update()
    cam = s.camera
    spots = {}
    for k, p in SPOTS.items():
        c = world_to_camera_view(s, cam, p)
        if not (0.02 < c.x < 0.98 and 0.03 < c.y < 0.97 and c.z > 0):
            print(f"  WARNING {name}: spot {k} is outside the picture ({c.x:.2f}, {1 - c.y:.2f})")
        spots[k] = [round(c.x * 100, 1), round((1 - c.y) * 100, 1)]
    (out / f"{name}.json").write_text(json.dumps({"alt": alt, "spots": spots}, indent=1))
    if picture:
        bpy.ops.render.render(write_still=True)


# ---------- Furniture and packing ----------
def soft(size, loc, mat, bevel=0.05, puff=0.0, rot=(0, 0, 0)):
    """An upholstered block: rounded, slightly puffed, with a little unevenness."""
    o = box(size, loc, mat, 0, rot)
    md = o.modifiers.new("b", "BEVEL")
    md.width, md.segments = bevel, 4
    sd = o.modifiers.new("s", "SUBSURF")
    sd.levels = sd.render_levels = 3
    t = bpy.data.textures.new("lump", "CLOUDS")
    t.noise_scale = 0.35
    dp = o.modifiers.new("d", "DISPLACE")
    dp.texture, dp.strength, dp.mid_level = t, puff, 0.5
    dp.texture_coords = "GLOBAL"
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def pillow(w, d, h, loc, mat, rot=(0, 0, 0)):
    n = 24
    v, f = [], []
    for side in (1, -1):
        for j in range(n + 1):
            for i in range(n + 1):
                x, y = 2 * i / n - 1, 2 * j / n - 1
                e = max(0.0, (1 - x**4) * (1 - y**4)) ** 0.5
                pinch = 1 - 0.07 * (x * x) * (y * y) * -1 - 0.08 * (1 - abs(x) ** 3) * abs(y) ** 6 - 0.0
                z = side * h / 2 * e * (1 + 0.06 * math.sin(5 * x + 3 * y) * side)
                v.append((x * w / 2 * pinch, y * d / 2 * (1 - 0.08 * (1 - abs(y) ** 3) * abs(x) ** 6), z))
    k = (n + 1) ** 2
    for s in (0, 1):
        for j in range(n):
            for i in range(n):
                a = s * k + j * (n + 1) + i
                q = (a, a + 1, a + n + 2, a + n + 1)
                f.append(q if s == 0 else q[::-1])
    me = bpy.data.meshes.new("pillow")
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new("pillow", me)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    return _finish(o, mat, 0, True)


def sofa(loc, rot=0.0, width=2.0, fabric=None):
    """A plain modern sofa. Its front faces -y."""
    m = fabric or surface("rough_linen", 0.5, bright=0.75)
    leg = plain("leg", (0.12, 0.07, 0.04), 0.4)
    w = width
    p = [soft((w, 0.88, 0.24), (0, 0, 0.14), m, 0.04)]
    p.append(soft((w, 0.22, 0.46), (0, 0.35, 0.34), m, 0.06, 0.015))
    for s in (-1, 1):
        p.append(soft((0.2, 0.88, 0.36), (s * (w / 2 - 0.1), 0, 0.26), m, 0.06))
        cw = (w - 0.42) / 2
        p.append(soft((cw, 0.66, 0.2), (s * cw / 2, -0.1, 0.33), m, 0.07, 0.03))
        p.append(soft((cw, 0.2, 0.42), (s * cw / 2, 0.2, 0.47), m, 0.09, 0.04, (math.radians(-12), 0, 0)))
        for y in (-0.36, 0.36):
            p.append(cyl(0.022, 0.15, (s * (w / 2 - 0.12), y, 0.075), leg, radius2=0.03))
    return group(p, loc, rot)


CARD = (0.48, 0.31, 0.165)


def moving_box(size, loc, rot=0.0, label=None, open_top=False, wet=0.0):
    """A shipping carton, taped shut or open. `wet` darkens it up to that height."""
    w, d, h = size
    key = f"c:{wet}"
    if key not in _mats:
        m, n, l, b = _new("card")
        b.inputs["Roughness"].default_value = 0.85
        geo, ns, rp = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeValToRGB")
        ns.inputs["Scale"].default_value = 60
        ns.inputs["Detail"].default_value = 8
        c = CARD
        rp.color_ramp.elements[0].color = (c[0] * 0.8, c[1] * 0.8, c[2] * 0.8, 1)
        rp.color_ramp.elements[1].color = (c[0] * 1.15, c[1] * 1.15, c[2] * 1.15, 1)
        l.new(geo.outputs["Position"], ns.inputs["Vector"])
        l.new(ns.outputs["Fac"], rp.inputs["Fac"])
        col = rp.outputs["Color"]
        if wet:
            sep, n2, ad, mr, mx = n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMath"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeMix")
            n2.inputs["Scale"].default_value = 9
            l.new(geo.outputs["Position"], sep.inputs[0])
            l.new(geo.outputs["Position"], n2.inputs["Vector"])
            ad.operation = "MULTIPLY_ADD"
            ad.inputs[1].default_value = 0.14
            l.new(n2.outputs["Fac"], ad.inputs[0])
            l.new(sep.outputs["Z"], ad.inputs[2])
            mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = wet + 0.06, wet + 0.075
            mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.85, 0
            l.new(ad.outputs[0], mr.inputs["Value"])
            mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
            mx.inputs["B"].default_value = (0.35, 0.3, 0.27, 1)
            l.new(mr.outputs[0], mx.inputs["Factor"])
            l.new(col, mx.inputs["A"])
            col = mx.outputs["Result"]
        l.new(col, b.inputs["Base Color"])
        _mats[key] = m
    m = _mats[key]
    tape = plain("pack-tape", (0.42, 0.27, 0.13), 0.18, coat=0.6)
    seam = plain("seam", (0.1, 0.06, 0.03), 0.9)
    p = []
    if open_top:
        t = 0.006
        p += [box((w, t, h), (0, s * (d / 2 - t / 2), 0), m) for s in (-1, 1)]
        p += [box((t, d, h), (s * (w / 2 - t / 2), 0, 0), m) for s in (-1, 1)]
        p.append(box((w, d, t), (0, 0, 0), m))
        for s in (-1, 1):
            a = math.radians(118)
            fl = box((w, d * 0.48, t), (0, 0, 0), m)
            fl.data.transform(__import__("mathutils").Matrix.Translation((0, s * d * 0.24, 0)))
            fl.location, fl.rotation_euler = (0, s * d / 2, h), (-s * (a - math.radians(90)) , 0, 0)
            p.append(fl)
            fl = box((d * 0.48, d, t), (0, 0, 0), m)
            fl.data.transform(__import__("mathutils").Matrix.Translation((s * d * 0.24, 0, 0)))
            fl.location, fl.rotation_euler = (s * w / 2, 0, h), (0, s * math.radians(35), 0)
            p.append(fl)
    else:
        p.append(box((w, d, h), (0, 0, 0), m, 0.004))
        p.append(box((w + 0.001, 0.0025, 0.0012), (0, 0, h), seam))
        p.append(box((w + 0.0016, 0.052, 0.0016), (0, 0, h), tape))
        for s in (-1, 1):
            p.append(box((0.0012, 0.052, 0.09), (s * (w / 2 + 0.0004), 0, h - 0.09), tape))
    if label:
        p.append(decal((0.2, 0.125), (0.02, -d / 2 - 0.0015, h * 0.52), label, (math.pi / 2, 0, 0)))
    return group(p, loc, rot)


def flat_tv(loc, rot=0.0, width=1.1):
    h = width * 0.565
    dark, scr = plain("tv", (0.012, 0.012, 0.014), 0.4), plain("tv-screen", (0.006, 0.006, 0.008), 0.08)
    p = [box((width, 0.035, h), (0, 0, 0.07), dark, 0.006), box((width - 0.02, 0.002, h - 0.022), (0, -0.0185, 0.081), scr)]
    for s in (-1, 1):
        p.append(box((0.03, 0.22, 0.012), (s * width * 0.32, 0, 0), dark, 0.004))
        p.append(box((0.02, 0.02, 0.09), (s * width * 0.32, 0, 0), dark))
    return group(p, loc, rot)


def floor_lamp(loc, height=1.55):
    s, sh = plain("lamp-steel", (0.05, 0.05, 0.05), 0.35, 0.8), plain("shade", (0.9, 0.84, 0.72), 0.9)
    p = [cyl(0.14, 0.02, (0, 0, 0.01), s, bevel=0.004), cyl(0.011, height, (0, 0, height / 2), s)]
    bpy.ops.mesh.primitive_cylinder_add(radius=0.19, depth=0.27, end_fill_type="NOTHING", vertices=64, location=(0, 0, height + 0.05))
    p.append(_finish(bpy.context.object, sh, 0, True))
    g = group(p, loc)
    return g


def mug(loc, mat=None, rot=0.0):
    m = mat or plain("mug", (0.12, 0.2, 0.26), 0.2, coat=0.6)
    p = []
    bpy.ops.mesh.primitive_cylinder_add(radius=0.041, depth=0.095, end_fill_type="NOTHING", vertices=64, location=(0, 0, 0.0475))
    o = bpy.context.object
    sm = o.modifiers.new("t", "SOLIDIFY")
    sm.thickness = 0.004
    p.append(_finish(o, m, 0, True))
    p.append(cyl(0.038, 0.004, (0, 0, 0.003), m))
    p.append(cyl(0.0375, 0.002, (0, 0, 0.078), plain("coffee", (0.03, 0.012, 0.005), 0.05)))
    p.append(tube([(0.04, 0, 0.075), (0.07, 0, 0.07), (0.07, 0, 0.035), (0.04, 0, 0.025)], 0.005, m))
    return group(p, loc, rot)


def pen(loc, rot=0.0, color=(0.015, 0.03, 0.12)):
    m, s = plain(f"pen{color}", color, 0.2, coat=0.7), plain("pen-steel", (0.75, 0.75, 0.77), 0.18, 1.0)
    q = (0, math.pi / 2, 0)
    p = [cyl(0.0048, 0.1, (0, 0, 0.0055), m, q), cyl(0.0048, 0.018, (0.059, 0, 0.0055), s, q, radius2=0.0012), cyl(0.0049, 0.008, (-0.02, 0, 0.0055), s, q)]
    p.append(box((0.034, 0.0022, 0.0016), (-0.032, 0, 0.0108), s, 0.0005))
    return group(p, loc, rot)


def calculator(loc, rot=0.0):
    b, k, k2 = plain("calc", (0.03, 0.032, 0.035), 0.4), plain("key", (0.55, 0.55, 0.54), 0.45), plain("key2", (0.75, 0.3, 0.05), 0.45)
    p = [box((0.082, 0.15, 0.014), (0, 0, 0), b, 0.004), box((0.066, 0.026, 0.001), (0, 0.05, 0.0142), plain("calc-lcd", (0.36, 0.42, 0.35), 0.15))]
    for r in range(5):
        for c in range(4):
            p.append(box((0.0125, 0.0115, 0.003), (-0.0265 + c * 0.0177, 0.018 - r * 0.0185, 0.0138), k2 if c == 3 else k, 0.0015))
    return group(p, loc, rot)


def phone(loc, rot=0.0):
    b = plain("phone", (0.012, 0.012, 0.014), 0.25)
    return group([box((0.074, 0.152, 0.0085), (0, 0, 0), b, 0.004), box((0.068, 0.146, 0.0006), (0, 0, 0.0083), plain("phone-glass", (0.004, 0.004, 0.005), 0.03, coat=1))], loc, rot)


def laptop(loc, rot=0.0):
    al, dk = plain("alu", (0.55, 0.56, 0.58), 0.32, 0.9), plain("keys", (0.02, 0.02, 0.022), 0.5)
    p = [box((0.31, 0.22, 0.013), (0, 0, 0), al, 0.005), box((0.27, 0.1, 0.001), (0, 0.035, 0.0128), dk), box((0.1, 0.062, 0.0008), (0, -0.065, 0.0128), plain("pad", (0.48, 0.49, 0.51), 0.25, 0.6))]
    for r in range(5):
        for c in range(13):
            p.append(box((0.0168, 0.0155, 0.0018), (-0.122 + c * 0.0203, 0.076 - r * 0.0195, 0.0134), plain("cap", (0.035, 0.035, 0.038), 0.55), 0.0012))
    lid = [box((0.31, 0.006, 0.205), (0, 0, 0), al, 0.003), box((0.296, 0.0008, 0.19), (0, -0.0034, 0.008), plain("lap-screen", (0.5, 0.6, 0.72), 0.1, emit=0.5))]
    g2 = group(lid, (0, 0.112, 0.012))
    g2.rotation_euler = (math.radians(-18), 0, 0)
    p.append(g2)
    return group(p, loc, rot)


def folder(loc, rot=0.0, color=(0.62, 0.42, 0.18)):
    m = plain(f"folder{color}", color, 0.75, bump=0.1, bump_scale=900)
    return group([box((0.3, 0.235, 0.002), (0, 0, 0), m), box((0.09, 0.012, 0.002), (0.08, 0.122, 0), m), box((0.292, 0.222, 0.006), (0, -0.002, 0.002), plain("stack", (0.88, 0.87, 0.83), 0.8)), box((0.3, 0.228, 0.0015), (0, -0.004, 0.008), m)], loc, rot)


def cabinet(w, h, d, loc, mat, rot=0.0, doors=1, drawer=False, knob=None):
    """A shaker cabinet with its front facing -y."""
    st = knob or plain("knob", (0.05, 0.05, 0.05), 0.35, 0.9)
    p = [box((w, d, h), (0, 0, 0), mat)]
    dw = w / doors
    top = 0.16 if drawer else 0.0
    fr = 0.062

    def front(cx, z0, dw, dh, kx):
        y = -d / 2 - 0.01
        g = 0.003
        q = [box((dw - 2 * g, 0.012, dh - 2 * g), (cx, y + 0.002, z0 + g), mat)]
        if dh > 0.25:
            for s in (-1, 1):
                q.append(box((fr, 0.02, dh - 2 * g), (cx + s * (dw / 2 - g - fr / 2), y, z0 + g), mat, 0.0015))
            for z in (z0 + g, z0 + dh - g - fr):
                q.append(box((dw - 2 * g - 2 * fr, 0.02, fr), (cx, y, z), mat, 0.0015))
            q.append(tube([(cx + kx, y - 0.012, z0 + dh * (0.86 if z0 < 1 else 0.14) - 0.06), (cx + kx, y - 0.032, z0 + dh * (0.86 if z0 < 1 else 0.14) - 0.05), (cx + kx, y - 0.032, z0 + dh * (0.86 if z0 < 1 else 0.14) + 0.05), (cx + kx, y - 0.012, z0 + dh * (0.86 if z0 < 1 else 0.14) + 0.06)], 0.005, st, False))
        else:
            q.append(tube([(cx - 0.06, y - 0.01, z0 + dh / 2), (cx - 0.05, y - 0.032, z0 + dh / 2), (cx + 0.05, y - 0.032, z0 + dh / 2), (cx + 0.06, y - 0.01, z0 + dh / 2)], 0.005, st, False))
        return q

    base = loc[2] if len(loc) > 2 else 0
    for i in range(doors):
        cx = -w / 2 + dw * (i + 0.5)
        kx = (dw / 2 - 0.045) * (1 if i % 2 == 0 and doors > 1 or doors == 1 else -1)
        p += front(cx, 0, dw, h - top, kx)
    if drawer:
        p += front(0, h - top, w, top, 0)
    del base
    return group(p, loc, rot)


def spray(origin, reach=0.32, drop=0.5, count=900, spread=(-1.6, 1.6), size=(0.0006, 0.0026)):
    """Water leaving a broken line at `origin` toward -y: hundreds of small drops along falling paths."""
    m = plain("spray", (0.72, 0.8, 0.86), 0.03, coat=1.0)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1)
    ball = bpy.context.object
    bv, bf = [v.co.copy() for v in ball.data.vertices], [tuple(p.vertices) for p in ball.data.polygons]
    bpy.data.objects.remove(ball)
    v, f = [], []
    paths = [(random.uniform(*spread), random.uniform(0.2, 1.0), random.uniform(0.45, 1.0)) for _ in range(26)]
    for _ in range(count):
        a, up, power = random.choice(paths)
        t = random.random() ** 0.8
        r = reach * power * t
        j = 0.004 + 0.035 * t * t
        z = up * r * 0.9 - drop * t * t * (1.15 - 0.3 * power)
        c = Vector((origin[0] + math.sin(a) * r, origin[1] - abs(math.cos(a)) * r, origin[2] + z)) + Vector(random.gauss(0, j) for _ in range(3))
        s = random.uniform(*size) * (1.25 - 0.5 * t)
        long = random.uniform(1.2, 3.2)
        n = len(v)
        d = Vector((math.sin(a) * reach, -abs(math.cos(a)) * reach, up * reach * 0.9 - 2 * drop * t)).normalized()
        q = d.to_track_quat("Z", "Y")
        v += [c + q @ Vector((p.x * s, p.y * s, p.z * s * long)) for p in bv]
        f += [tuple(i + n for i in t3) for t3 in bf]
    me = bpy.data.meshes.new("spray")
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new("spray", me)
    bpy.context.collection.objects.link(o)
    return _finish(o, m, 0, True)
