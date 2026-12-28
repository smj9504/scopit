"""Scene kit for the guide illustrations: real-size (inch) building parts for Blender.

Axes: x runs along the back wall, y goes INTO the wall (the wall face is y=0,
the room is y<0), z is up. All sizes are inches; IN converts to metres.
Surfaces use CC0 textures from the cache fetch_assets.py fills.
"""
import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

IN = 0.0254
CACHE = Path()
OUT = Path()
_mats = {}
_boxes = 0


def setup(cache, out):
    global CACHE, OUT
    CACHE, OUT = Path(cache), Path(out)
    OUT.mkdir(parents=True, exist_ok=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    random.seed(7)


def v(x, y, z):
    return Vector((x * IN, y * IN, z * IN))


# ---------------------------------------------------------------- materials

def _principled(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)


def plain(color, rough=0.5, metal=0.0, coat=0.0, vary=0.0, emit=0.0, alpha=1.0, trans=0.0):
    key = ("plain", color, rough, metal, coat, vary, emit, alpha, trans)
    if key in _mats:
        return _mats[key]
    m, n, l, p = _principled(f"plain {color}")
    p.inputs["Base Color"].default_value = srgb(color)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Alpha"].default_value = alpha
    p.inputs["Transmission Weight"].default_value = trans
    if emit:
        p.inputs["Emission Color"].default_value = srgb(color)
        p.inputs["Emission Strength"].default_value = emit
    if vary:
        _vary(n, l, p, None, srgb(color), vary)
    _mats[key] = m
    return m


def _vary(n, l, p, col_socket, col, amount):
    """Slightly different brightness for each tile/plank (each mesh island)."""
    geo = n.new("ShaderNodeNewGeometry")
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 1 - amount
    mr.inputs["To Max"].default_value = 1 + amount
    hsv = n.new("ShaderNodeHueSaturation")
    l.new(geo.outputs["Random Per Island"], mr.inputs["Value"])
    l.new(mr.outputs["Result"], hsv.inputs["Value"])
    if col_socket:
        l.new(col_socket, hsv.inputs["Color"])
    else:
        hsv.inputs["Color"].default_value = col
    l.new(hsv.outputs["Color"], p.inputs["Base Color"])


def tex(name, size=48, rot=(0, 0, 0), tint=None, tint_f=0.5, val=1.0, sat=1.0, rough=None, bump=0.15, metal=0.0, vary=0.0, coat=0.0):
    """A cached CC0 texture, box-projected. size = inches one repeat covers."""
    key = ("tex", name, size, rot, tint, tint_f, val, sat, rough, bump, metal, vary, coat)
    if key in _mats:
        return _mats[key]
    d = CACHE / "textures" / name
    if not (d / "diff.jpg").exists():
        raise FileNotFoundError(f"texture not cached: {name}")
    m, n, l, p = _principled(f"tex {name}")
    co = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    s = 1 / (size * IN)
    mp.inputs["Scale"].default_value = (s, s, s)
    mp.inputs["Rotation"].default_value = [math.radians(a) for a in rot]
    l.new(co.outputs["Object"], mp.inputs["Vector"])

    def img(file, color):
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(d / file), check_existing=True)
        t.image.colorspace_settings.name = "sRGB" if color else "Non-Color"
        t.projection = "BOX"
        t.projection_blend = 0.15
        l.new(mp.outputs["Vector"], t.inputs["Vector"])
        return t

    hsv = n.new("ShaderNodeHueSaturation")
    hsv.inputs["Value"].default_value = val
    hsv.inputs["Saturation"].default_value = sat
    l.new(img("diff.jpg", True).outputs["Color"], hsv.inputs["Color"])
    out = hsv.outputs["Color"]
    if tint:
        mx = n.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MIX"
        mx.inputs["Factor"].default_value = tint_f
        l.new(out, mx.inputs["A"])
        mx.inputs["B"].default_value = srgb(tint)
        out = mx.outputs["Result"]
    l.new(out, p.inputs["Base Color"])
    if vary:
        _vary(n, l, p, out, None, vary)
    if rough is not None:
        p.inputs["Roughness"].default_value = rough
    elif (d / "rough.jpg").exists():
        l.new(img("rough.jpg", False).outputs["Color"], p.inputs["Roughness"])
    if bump and (d / "disp.jpg").exists():
        b = n.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump
        b.inputs["Distance"].default_value = 0.004
        l.new(img("disp.jpg", False).outputs["Color"], b.inputs["Height"])
        l.new(b.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Metallic"].default_value = metal
    p.inputs["Coat Weight"].default_value = coat
    _mats[key] = m
    return m


def stained(base, center=None, radius=12, zmax=None, color="#3b2614", strength=0.75, edge=0.35, noise=5.0, rough=None):
    """A copy of a material with a ragged stain: around a point, or up to a height."""
    m = base.copy()
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    geo = n.new("ShaderNodeNewGeometry")
    ns = n.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = noise
    ns.inputs["Detail"].default_value = 6
    l.new(geo.outputs["Position"], ns.inputs["Vector"])
    if center is not None:
        dist = n.new("ShaderNodeVectorMath")
        dist.operation = "DISTANCE"
        dist.inputs[1].default_value = v(*center)
        l.new(geo.outputs["Position"], dist.inputs[0])
        val, r = dist.outputs["Value"], radius * IN
    else:
        sep = n.new("ShaderNodeSeparateXYZ")
        l.new(geo.outputs["Position"], sep.inputs["Vector"])
        val, r = sep.outputs["Z"], zmax * IN
    add = n.new("ShaderNodeMath")
    add.operation = "MULTIPLY_ADD"
    l.new(ns.outputs["Fac"], add.inputs[0])
    add.inputs[1].default_value = r * 0.9
    l.new(val, add.inputs[2])
    mr = n.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value = r * (1.45 - edge)
    mr.inputs["From Max"].default_value = r * (1.45 + edge)
    mr.inputs["To Min"].default_value = strength
    mr.inputs["To Max"].default_value = 0
    l.new(add.outputs["Value"], mr.inputs["Value"])
    mx = n.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    link = p.inputs["Base Color"].links
    if link:
        l.new(link[0].from_socket, mx.inputs["A"])
    else:
        mx.inputs["A"].default_value = p.inputs["Base Color"].default_value
    mx.inputs["B"].default_value = srgb(color)
    l.new(mr.outputs["Result"], mx.inputs["Factor"])
    l.new(mx.outputs["Result"], p.inputs["Base Color"])
    if rough is not None:
        rm = n.new("ShaderNodeMix")
        rl = p.inputs["Roughness"].links
        if rl:
            l.new(rl[0].from_socket, rm.inputs["A"])
        else:
            rm.inputs["A"].default_value = p.inputs["Roughness"].default_value
        rm.inputs["B"].default_value = rough
        l.new(mr.outputs["Result"], rm.inputs["Factor"])
        l.new(rm.outputs["Result"], p.inputs["Roughness"])
    return m


# The finishes most scenes share
def white_paint(): return plain("#eceae4", 0.42)
def wall_paint(c="#dfe3e4"): return plain(c, 0.85)
def ceramic(): return plain("#f7f7f5", 0.08, coat=0.6)
def chrome(): return plain("#d9dcdf", 0.12, 1.0)
def steel(): return plain("#b4b8bc", 0.3, 1.0)
def black(): return plain("#17191c", 0.35)
def glass(): return plain("#ffffff", 0.02, trans=1.0)
def ply(): return tex("plywood", 60, val=1.15)
def lumber(): return tex("raw_plank_wall", 60, tint="#dcb988", tint_f=0.72, val=1.3, bump=0.1)


# ---------------------------------------------------------------- geometry

def mesh(name, verts, faces, mat, bevel=0.0, seg=2, smooth=False, subsurf=0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([v(*p) for p in verts], [], faces)
    me.validate()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if mat:
        me.materials.append(mat)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if subsurf:
        s = o.modifiers.new("s", "SUBSURF")
        s.levels = s.render_levels = subsurf
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width = bevel * IN
        b.segments = seg
        b.limit_method = "ANGLE"
    return o


def box(x0, y0, z0, w, d, h, mat, bevel=0.06, name="box"):
    """A box from its low corner: w along x, d along y, h up."""
    global _boxes
    _boxes += 1
    e = .001 + (_boxes * 7 % 23) * .0007        # a hair smaller each time: touching boxes never share a face
    x0, x1 = sorted((x0, x0 + w))
    y0, y1 = sorted((y0, y0 + d))
    x0, y0, x1, y1, z1 = x0 + e, y0 + e, x1 - e, y1 - e, z0 + h - e
    vs = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    return mesh(name, vs, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, bevel)


def poly(pts, z0, h, mat, bevel=0.06):
    """A flat polygon (x, y) pulled up by h."""
    n = len(pts)
    vs = [(x, y, z0) for x, y in pts] + [(x, y, z0 + h) for x, y in pts]
    fs = [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return mesh("poly", vs, fs, mat, bevel)


def cyl(x, y, z, r, h, mat, axis="z", seg=40, r2=None, bevel=0.05):
    r2 = r if r2 is None else r2
    vs = []
    for k, rr in ((0, r), (h, r2)):
        for i in range(seg):
            a = 2 * math.pi * i / seg
            c, s = rr * math.cos(a), rr * math.sin(a)
            vs.append({"z": (x + c, y + s, z + k), "y": (x + c, y + k, z + s), "x": (x + k, y + c, z + s)}[axis])
    fs = [tuple(range(seg)), tuple(range(seg, 2 * seg))] + [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)]
    o = mesh("cyl", vs, fs, mat, bevel)
    for f in o.data.polygons[2:]:
        f.use_smooth = True
    return o


def pipe(points, r, mat, bend=2.0):
    """A round tube through points, with its corners bent to radius `bend`."""
    pts = [Vector(p) for p in points]
    path = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        t = min(bend, (a - b).length / 2, (c - b).length / 2)
        p, q = b + (a - b).normalized() * t, b + (c - b).normalized() * t
        for i in range(9):
            u = i / 8
            path.append(p * (1 - u) ** 2 + b * 2 * u * (1 - u) + q * u * u)
    path.append(pts[-1])
    cu = bpy.data.curves.new("pipe", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r * IN
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(path) - 1)
    for i, p in enumerate(path):
        sp.points[i].co = (*(p * IN), 1)
    o = bpy.data.objects.new("pipe", cu)
    cu.materials.append(mat)
    bpy.context.collection.objects.link(o)
    return o


def loft(rings, mat, n=56, cap0=True, cap1=True, subsurf=1):
    """Stacked superellipses. Ring = (cx, cy, z, rx, ry, exponent); 2 = oval, 12+ = boxy."""
    vs, fs = [], []
    for cx, cy, z, rx, ry, e in rings:
        for i in range(n):
            a = 2 * math.pi * i / n
            c, s = math.cos(a), math.sin(a)
            k = (abs(c) ** e + abs(s) ** e) ** (-1 / e)
            vs.append((cx + rx * c * k, cy + ry * s * k, z))
    for j in range(len(rings) - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            fs.append((a, b, b + n, a + n))
    if cap0:
        fs.append(tuple(range(n)))
    if cap1:
        fs.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    return mesh("loft", vs, fs, mat, smooth=True, subsurf=subsurf)


def text(s, x, y, z, size, mat, rot=(90, 0, 0), align="CENTER", bold=True):
    cu = bpy.data.curves.new("text", "FONT")
    cu.body = s
    cu.size = size * IN
    cu.align_x = align
    cu.align_y = "CENTER"
    if bold:
        cu.offset = size * IN * 0.018
    cu.materials.append(mat)
    o = bpy.data.objects.new("text", cu)
    o.location = v(x, y, z)
    o.rotation_euler = [math.radians(a) for a in rot]
    bpy.context.collection.objects.link(o)
    return o


def _clip(pts, w, h):
    for ax, lim, keep_less in ((0, 0, False), (0, w, True), (1, 0, False), (1, h, True)):
        out = []
        for i, p in enumerate(pts):
            q = pts[i - 1]
            ip, iq = [(a[ax] <= lim) if keep_less else (a[ax] >= lim) for a in (p, q)]
            if ip != iq:
                t = (lim - q[ax]) / (p[ax] - q[ax])
                out.append((q[0] + (p[0] - q[0]) * t, q[1] + (p[1] - q[1]) * t))
            if ip:
                out.append(p)
        pts = out
        if not pts:
            return []
    return pts


def _pattern(pattern, w, h, tw, th):
    if pattern in ("grid", "half", "third"):
        rows = math.ceil(h / th) + 1
        for r in range(rows):
            off = {"grid": 0, "half": (r % 2) * tw / 2, "third": (r % 3) * tw / 3}[pattern]
            for c in range(-1, math.ceil(w / tw) + 1):
                yield [(c * tw + off, r * th), ((c + 1) * tw + off, r * th), ((c + 1) * tw + off, (r + 1) * th), (c * tw + off, (r + 1) * th)], (c, r)
    elif pattern == "diagonal":
        k = math.sqrt(0.5)
        n = math.ceil((w + h) / min(tw, th)) + 2
        for a in range(-n, n):
            for b in range(-n, n):
                q = [(a * tw, b * th), ((a + 1) * tw, b * th), ((a + 1) * tw, (b + 1) * th), (a * tw, (b + 1) * th)]
                yield [((x - y) * k + w / 2, (x + y) * k + h / 2) for x, y in q], (a, b)
    elif pattern == "herringbone":
        k = math.sqrt(0.5)
        n = math.ceil((w + h) / th) + 4
        ratio = round(tw / th)
        for a in range(-n, n):
            for b in range(-n // ratio - 2, n // ratio + 2):
                ox, oy = a * th + b * tw, a * th - b * tw
                for q in ([(ox, oy), (ox + tw, oy), (ox + tw, oy + th), (ox, oy + th)],
                          [(ox, oy + th), (ox + th, oy + th), (ox + th, oy + th + tw), (ox, oy + th + tw)]):
                    yield [((x - y) * k + w / 2, (x + y) * k + h / 2) for x, y in q], (a, b)


def tiles(plane, origin, w, h, tw, th, mat, pattern="grid", grout="#c9c6bf", gap=0.12, t=0.35, skip=None, alt=None, bed=True):
    """Real tiles, clipped to a w x h area. plane: 'y' wall facing the room, 'x+'/'x-' side
    walls, 'z' floor. skip(cu, cv, index) leaves a tile out; alt(cu, cv, index, cut) may return another material."""
    ox, oy, oz = origin

    def to3(u, vv, d):
        return {"y": (ox + u, oy - d, oz + vv), "x+": (ox + d, oy - u, oz + vv), "x-": (ox - d, oy - u, oz + vv), "z": (ox + u, oy - vv, oz + d)}[plane]

    groups = {}
    for q, idx in _pattern(pattern, w, h, tw, th):
        q = _clip(q, w, h)
        if len(q) < 3:
            continue
        cu, cv = sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)
        if skip and skip(cu, cv, idx):
            continue
        area = abs(sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q)))) / 2
        if area < 0.15:
            continue
        mm = (alt(cu, cv, idx, area < tw * th * .97) if alt else None) or mat
        vs, fs = groups.setdefault(mm, ([], []))

        def inset(d):
            # move each edge inward by d (convex polygon)
            ccw = sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q))) > 0
            es = []
            for i in range(len(q)):
                a, b = Vector(q[i - 1]), Vector(q[i])
                if (b - a).length < 1e-6:
                    continue
                nrm = (b - a).normalized()
                nrm = Vector((-nrm.y, nrm.x)) if ccw else Vector((nrm.y, -nrm.x))
                es.append((a + nrm * d, (b - a)))
            out = []
            for i in range(len(es)):
                (p, r), (q2, s) = es[i - 1], es[i]
                den = r.x * s.y - r.y * s.x
                if abs(den) < 1e-9:
                    out.append(q2)
                else:
                    tt = ((q2.x - p.x) * s.y - (q2.y - p.y) * s.x) / den
                    out.append(p + r * tt)
            return out

        r0, r1 = inset(gap / 2), inset(gap / 2 + 0.05)
        n, b = len(r0), len(vs)
        vs += [to3(*p, 0) for p in r0] + [to3(*p, t - 0.05) for p in r0] + [to3(*p, t) for p in r1]
        for k in (0, n):
            fs += [(b + k + i, b + k + (i + 1) % n, b + k + n + (i + 1) % n, b + k + n + i) for i in range(n)]
        fs.append(tuple(b + 2 * n + i for i in range(n)))
    objs = [mesh("tiles", vs, fs, m) for m, (vs, fs) in groups.items()]
    if bed:
        g = plain(grout, 0.9)
        d = t - 0.1
        c = [to3(0, 0, 0), to3(w, h, d)]
        lo = [min(a, b) for a, b in zip(*c)]
        hi = [max(a, b) for a, b in zip(*c)]
        objs.append(box(*lo, *[b - a for a, b in zip(lo, hi)], g, 0))
    return objs


def studio(color="#f5f7fa", z=-3.05, back=260, x=0):
    """A seamless backdrop: floor, curve, wall."""
    r, n = 90, 12
    prof = [(-900, z)] + [(back - r + r * math.sin(a), z + r - r * math.cos(a)) for a in [math.pi / 2 * i / n for i in range(n + 1)]] + [(back, z + 900)]
    vs = [(x + sx, y, zz) for y, zz in prof for sx in (-1500, 1500)]
    o = mesh("studio", vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)], plain(color, .95), smooth=True)
    return o


def char(root, f=.88):
    """Smoke-black every material of a Poly Haven prop."""
    for o in root.children_recursive:
        for sl in getattr(o, "material_slots", []):
            if not sl.material:
                continue
            m = sl.material = sl.material.copy()
            n, l = m.node_tree.nodes, m.node_tree.links
            p = next((x for x in n if x.type == "BSDF_PRINCIPLED"), None)
            if not p:
                continue
            mx = n.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            nz = n.new("ShaderNodeTexNoise")
            nz.inputs["Scale"].default_value = 6
            mr = n.new("ShaderNodeMapRange")
            mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .3, .7
            mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = f - .25, min(1, f + .1)
            l.new(nz.outputs["Fac"], mr.inputs["Value"])
            l.new(mr.outputs["Result"], mx.inputs["Factor"])
            if p.inputs["Base Color"].links:
                l.new(p.inputs["Base Color"].links[0].from_socket, mx.inputs["A"])
            mx.inputs["B"].default_value = srgb("#15130f")
            l.new(mx.outputs["Result"], p.inputs["Base Color"])
            for li in list(p.inputs["Roughness"].links):
                l.remove(li)
            p.inputs["Roughness"].default_value = .9
    return root


def puddle(cx, cy, rx, ry, z=.02, seed=1):
    rng = random.Random(seed)
    ph_ = [(rng.uniform(.03, .16), rng.uniform(0, 6.3)) for _ in range(5)]
    pts = []
    for i in range(96):
        a = 2 * math.pi * i / 96
        q = 1 + sum(am * math.sin((n + 2) * a + p) for n, (am, p) in enumerate(ph_))
        pts.append((cx + rx * q * math.cos(a), cy + ry * q * math.sin(a)))
    return poly(pts, z, .03, plain("#7f8d92", .02, alpha=.16, coat=1), 0)


def move(objs, dx=0, dy=0, dz=0, rz=0, pivot=(0, 0, 0)):
    """Shift (inches) and turn (degrees, about pivot) a list of kit objects."""
    bpy.context.view_layer.update()
    p = v(*pivot)
    m = Matrix.Translation(v(dx, dy, dz)) @ Matrix.Translation(p) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Translation(-p)
    for o in objs:
        if o.parent is None:
            o.matrix_world = m @ o.matrix_world
    return objs


class Group:
    """with Group() as g: ... build ...; then move(g.objs, ...)"""
    def __enter__(self):
        self.before = set(bpy.data.objects)
        return self

    def __exit__(self, *a):
        self.objs = [o for o in bpy.data.objects if o not in self.before]


# ---------------------------------------------------------------- Poly Haven models

def ph(name, x=0, y=0, z=0, rz=0, h=None, w=None, scale=1.0):
    """Append a cached Poly Haven model, base centre at (x, y, z). h or w resizes it (inches)."""
    path = CACHE / "models" / name / f"{name}.blend"
    if not path.exists():
        raise FileNotFoundError(f"model not cached: {name}")
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        dst.objects = src.objects
    objs = [o for o in dst.objects if o and o.type in {"MESH", "EMPTY", "CURVE"}]
    for o in objs:
        bpy.context.collection.objects.link(o)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    if h:
        scale = h * IN / (hi.z - lo.z)
    elif w:
        scale = w * IN / max(hi.x - lo.x, hi.y - lo.y)
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    for o in objs:
        if o.parent is None:
            o.parent = root
    c = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    root.matrix_world = Matrix.Translation(v(x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Scale(scale, 4) @ Matrix.Translation(-c)
    bpy.context.view_layer.update()
    root["size"] = [(b - a) * scale / IN for a, b in zip(lo, hi)]
    return root


# ---------------------------------------------------------------- bathroom

def toilet(x, y, z=0, lid=True):
    """A two-piece toilet; x = centre, y = wall face behind the tank. Faces -y."""
    c = ceramic()
    with Group() as g:
        loft([(x, y - 15, z, 4.6, 9.5, 3), (x, y - 15, z + 1.2, 4.5, 9.3, 3), (x, y - 14.5, z + 5, 4.0, 8.4, 2.6), (x, y - 15.5, z + 9, 5.2, 9.6, 2.4),
              (x, y - 17, z + 12.5, 6.8, 10.8, 2.3), (x, y - 17.5, z + 14.6, 7.3, 11.3, 2.3), (x, y - 17.5, z + 15.2, 7.2, 11.2, 2.3),
              (x, y - 18, z + 15.2, 5.2, 8.0, 2.2), (x, y - 18, z + 13, 4.8, 7.4, 2.2), (x, y - 17, z + 9, 3.0, 4.5, 2.2)], c)
        box(x - 6, y - 10, z + 11.5, 12, 8, 4, c, 0.9)
        if lid:
            loft([(x, y - 17.6, z + 15.3, 7.3, 11.2, 2.4), (x, y - 17.6, z + 16.1, 7.4, 11.3, 2.4), (x, y - 17.6, z + 16.2, 7.3, 11.2, 2.4),
                  (x, y - 17.6, z + 16.9, 7.2, 11.1, 2.4), (x, y - 17.6, z + 17.1, 6.8, 10.7, 2.4)], c)
        box(x - 8.2, y - 8.4, z + 15.4, 16.4, 7.6, 13.4, c, 0.9)
        box(x - 8.7, y - 8.9, z + 28.8, 17.4, 8.4, 1.4, c, 0.5)
        pipe([(x - 6.2, y - 8.4, z + 26.3), (x - 6.2, y - 9.2, z + 26.3), (x - 3.4, y - 9.3, z + 25.9)], 0.28, chrome(), 0.4)
    return g.objs


def tub(x, y, z=0, w=60, d=30, h=18):
    """An alcove tub from its left-back corner; y = back wall face."""
    cx, cy = x + w / 2, y - d / 2
    with Group() as g:
        loft([(cx, cy, z, w / 2, d / 2, 40), (cx, cy, z + h - 1.0, w / 2, d / 2, 40), (cx, cy, z + h, w / 2 - .25, d / 2 - .25, 40),
              (cx, cy, z + h, w / 2 - 2.6, d / 2 - 2.8, 6), (cx, cy, z + h - 1.2, w / 2 - 3.6, d / 2 - 3.8, 5),
              (cx - 1, cy, z + 5.5, w / 2 - 6.6, d / 2 - 5.6, 4), (cx - 1, cy, z + 3.8, w / 2 - 9.5, d / 2 - 8, 3.5)], ceramic(), n=96, subsurf=0)
        cyl(x + 11, cy, z + 3.7, 1.4, 0.35, chrome())
    return g.objs


def shower_trim(x, y, zv=45, zh=78, spout=None):
    """Valve trim, shower head and optional tub spout, in one line on a wall facing -y.

    Over a tub these always go on the SHORT end wall, the end with the drain, never on the long back wall.
    """
    m = chrome()
    with Group() as g:
        cyl(x, y - 0.4, zv, 3.4, 0.4, m, "y")
        cyl(x, y - 2.2, zv, 1.1, 2, m, "y")
        pipe([(x, y - 2, zv), (x + .1, y - 2.4, zv - 3.6)], 0.32, m, 0.3)
        cyl(x, y - 0.3, zh, 1.3, 0.3, m, "y")
        pipe([(x, y, zh), (x, y - 4.5, zh), (x, y - 7, zh - 2.4)], 0.42, m, 2)
        h = cyl(x, 0, 0, 2.9, 0.9, m, "z", r2=1.4)
        h.matrix_world = Matrix.Translation(v(x, y - 7.6, zh - 3.1)) @ Matrix.Rotation(math.radians(-38), 4, "X") @ Matrix.Translation(v(-x, 0, 0))
        if spout:
            pipe([(x, y, spout), (x, y - 5.2, spout), (x, y - 5.4, spout - 1.2)], 0.95, m, 0.8)
    return g.objs


def faucet(x, y, z, h=6, reach=5, m=None):
    m = m or chrome()
    with Group() as g:
        cyl(x, y, z, 1.0, 0.35, m)
        pipe([(x, y, z), (x, y, z + h), (x, y - reach, z + h), (x, y - reach, z + h - 1.6)], 0.45, m, min(reach / 2, 2.4))
        pipe([(x + 0.4, y, z + 1.6), (x + 2.6, y, z + 2.4)], 0.22, m, 0.3)
    return g.objs


# ---------------------------------------------------------------- cabinets and appliances

def shaker(x, y, z, w, h, mat, pull=None, rail=2.4, metal=None):
    """A shaker front; its back sits at y and it comes 0.75 inch into the room."""
    g, y0 = 0.09, y - 0.75
    x, z, w, h = x + g, z + g, w - 2 * g, h - 2 * g
    r = rail if h > 9 else 0
    if r:
        box(x, y0, z, r, .75, h, mat, .05)
        box(x + w - r, y0, z, r, .75, h, mat, .05)
        box(x + r, y0, z, w - 2 * r, .75, r, mat, .05)
        box(x + r, y0, z + h - r, w - 2 * r, .75, r, mat, .05)
        box(x + r, y0 + .35, z + r, w - 2 * r, .3, h - 2 * r, mat, 0)
    else:
        box(x, y0, z, w, .75, h, mat, .05)
    if pull:
        m = metal or plain("#3a3d41", 0.35, 0.9)
        L = 5
        if pull == "h":
            cx, cz = x + w / 2, z + h / 2 if not r else z + h - r / 2
            pts = [(cx - L / 2, y0, cz), (cx - L / 2, y0 - 1.1, cz), (cx + L / 2, y0 - 1.1, cz), (cx + L / 2, y0, cz)]
        else:
            cx = x + r / 2 if "l" in pull else x + w - r / 2
            cz = z + h - 6 if "t" in pull else z + 6
            pts = [(cx, y0, cz - L / 2), (cx, y0 - 1.1, cz - L / 2), (cx, y0 - 1.1, cz + L / 2), (cx, y0, cz + L / 2)]
        pipe(pts, 0.2, m, 0.3)


def base(x, w, kind="door", mat=None, y=0, toe=None, box_mat=None, fronts=True, metal=None, end=False):
    """A 34.5 x 24 base. kind: door, drawers, sink. Returns its objects."""
    mat = mat or white_paint()
    bm = box_mat or tex("white_maple_veneer", 40)
    with Group() as g:
        t = .7
        box(x, y - 23.2, 4.5, t, 23.2, 30, mat if end else bm, .03)
        box(x + w - t, y - 23.2, 4.5, t, 23.2, 30, mat if end else bm, .03)
        box(x + t, y - 23.2, 4.5, w - 2 * t, 23.2, t, bm, .03)
        box(x + t, y - .5, 4.5, w - 2 * t, .5, 30, bm, 0)
        for zz in ((33, 1.5),):
            box(x, y - 23.25, zz[0], w, .8, zz[1], mat, .03)
        box(x, y - 20.6, 0, w, .7, 4.5, toe or mat, .03)
        if fronts:
            f = y - 23.25
            if kind == "drawers":
                z = 4.6
                for hh in (12, 11.4, 6.4):
                    shaker(x, f, z, w, hh, mat, "h", metal=metal)
                    z += hh
            else:
                shaker(x, f, 28, w, 6.4, mat, None if kind == "sink" else "h", metal=metal)
                if w > 22:
                    shaker(x, f, 4.6, w / 2, 23.3, mat, "tr", metal=metal)
                    shaker(x + w / 2, f, 4.6, w / 2, 23.3, mat, "tl", metal=metal)
                else:
                    shaker(x, f, 4.6, w, 23.3, mat, "tr", metal=metal)
    return g.objs


def wallcab(x, w, h=36, z=54, mat=None, y=0, d=12, metal=None):
    mat = mat or white_paint()
    with Group() as g:
        box(x, y - d + .8, z, w, d - .8, h, mat, .05)
        if w > 22:
            shaker(x, y - d + .8, z, w / 2, h, mat, "r", metal=metal)
            shaker(x + w / 2, y - d + .8, z, w / 2, h, mat, "l", metal=metal)
        else:
            shaker(x, y - d + .8, z, w, h, mat, "r", metal=metal)
    return g.objs


def tall(x, w, h=84, mat=None, y=0, d=24, metal=None):
    mat = mat or white_paint()
    with Group() as g:
        box(x, y - d + .8, 4.5, w, d - .8, h - 4.5, mat, .05)
        box(x, y - d + 3.4, 0, w, .7, 4.5, mat, .03)
        n = 2 if w > 22 else 1
        for i in range(n):
            shaker(x + i * w / n, y - d + .8, 4.6, w / n, 48, mat, "tr" if i == 0 else "tl", metal=metal)
            shaker(x + i * w / n, y - d + .8, 52.6, w / n, h - 52.8, mat, "r" if i == 0 else "l", metal=metal)
    return g.objs


def counter(x, w, mat, y=0, d=25.5, z=34.5, t=1.5, sink=None):
    """A top; sink = (centre x, width) leaves an undermount opening."""
    with Group() as g:
        if not sink:
            box(x, y - d, z, w, d, t, mat, .12)
        else:
            sx, sw = sink[0] - sink[1] / 2, sink[1]
            box(x, y - d, z, sx - x, d, t, mat, .02)
            box(sx + sw, y - d, z, x + w - sx - sw, d, t, mat, .02)
            box(sx, y - d, z, sw, 4.2, t, mat, .02)
            box(sx, y - 4.8, z, sw, 4.8, t, mat, .02)
    return g.objs


def sinkbowl(cx, w, y=0, z=34.5, depth=8.5, mat=None):
    cy, d = y - 13.1, 16.6
    with Group() as g:
        loft([(cx, cy, z, w / 2 + .8, d / 2 + .8, 12), (cx, cy, z, w / 2, d / 2, 12), (cx, cy, z - depth + 1, w / 2 - .5, d / 2 - .5, 9),
              (cx, cy, z - depth, w / 2 - 1.8, d / 2 - 1.8, 7)], mat or steel(), n=72, cap0=False, subsurf=0)
        cyl(cx, cy, z - depth + .02, 1.8, .15, chrome())
    return g.objs


def dishwasher(x, y=0, w=24):
    s, y0 = steel(), y - 24.2
    with Group() as g:
        box(x + .15, y - 23, 4, w - .3, 22, 30.2, plain("#8b9095", .5), .05)
        box(x + .15, y0, 5, w - .3, 1.2, 29.2, s, .15)
        box(x + .15, y0 + 3, 0.3, w - .3, .5, 4.4, black(), .03)
        pipe([(x + 3, y0, 30.6), (x + 3, y0 - 1.7, 30.6), (x + w - 3, y0 - 1.7, 30.6), (x + w - 3, y0, 30.6)], .42, s, .8)
    return g.objs


def range_(x, y=0, w=30):
    s, y0 = steel(), y - 26
    with Group() as g:
        box(x + .1, y0 + 1, 2, w - .2, 24.8, 33.6, plain("#4a4d50", .5), .05)
        box(x, y0 + .6, 35.6, w, 25.4, .7, plain("#101113", .08, coat=.8), .15)
        for cx, cy, r in ((8, 7.5, 4), (22, 7.5, 3.2), (8, 18.5, 3.2), (22, 18.5, 4)):
            for rr in (r, r * .55):
                bpy.ops.mesh.primitive_torus_add(major_radius=rr * IN, minor_radius=.05 * IN, location=v(x + cx, y0 + cy, 36.31))
                bpy.context.object.data.materials.append(plain("#8b8f94", .4))
        box(x, y0, 30.6, w, 1.6, 5, s, .2)
        for i in range(5):
            cyl(x + 4 + i * 5.5, y0 - .9, 33.1, .95, .9, plain("#2b2d30", .3, .5), "y")
        box(x, y0, 9, w, 1.4, 21.2, s, .15)
        box(x + 5, y0 - .06, 13.5, w - 10, .2, 11, plain("#0f1012", .06), .05)
        pipe([(x + 2.5, y0, 28.2), (x + 2.5, y0 - 1.9, 28.2), (x + w - 2.5, y0 - 1.9, 28.2), (x + w - 2.5, y0, 28.2)], .45, s, .8)
        box(x, y0, 2.4, w, 1.4, 6.2, s, .15)
    return g.objs


def fridge(x, y=0, w=36, h=70):
    s, y0 = steel(), y - 30
    with Group() as g:
        box(x + .2, y0 + 2.6, 1, w - .4, 27, h - 1.5, plain("#77797d", .5), .1)
        for i in (0, 1):
            box(x + i * w / 2 + .1, y0, 28, w / 2 - .2, 2.5, h - 28, s, .3)
            hx = x + w / 2 + (-1.6 if i == 0 else 1.6)
            pipe([(hx, y0, 34), (hx, y0 - 2, 34), (hx, y0 - 2, 60), (hx, y0, 60)], .45, s, .8)
        box(x + .1, y0, 2, w - .2, 2.5, 25.7, s, .3)
        pipe([(x + 5, y0, 24.5), (x + 5, y0 - 2, 24.5), (x + w - 5, y0 - 2, 24.5), (x + w - 5, y0, 24.5)], .45, s, .8)
    return g.objs


def hood_micro(x, y=0, w=30, z=54):
    with Group() as g:
        s = steel()
        box(x, y - 15, z, w, 15, 16.4, s, .15)
        box(x + 1, y - 15.2, z + 1.8, w - 9, .4, 13, plain("#0f1012", .06), .1)
        box(x + w - 7.4, y - 15.2, z + 1.8, 6.4, .4, 13, plain("#24262a", .2), .1)
        pipe([(x + w - 8.4, y - 15, z + 3), (x + w - 8.4, y - 16.5, z + 3), (x + w - 8.4, y - 16.5, z + 13.5), (x + w - 8.4, y - 15, z + 13.5)], .35, s, .6)
    return g.objs


# ---------------------------------------------------------------- framing and layers

def studs(x, w, h, y=0, d=3.5, oc=16, mat=None, skip=()):
    """Plates and studs; the room-side face is y, the wall goes back d."""
    m = mat or lumber()
    with Group() as g:
        box(x, y, 0, w, d, 1.5, m, .08)
        box(x, y, h - 1.5, w, d, 1.5, m, .08)
        xs = [x] + [x + i * oc - .75 for i in range(1, int(w / oc) + 1) if i * oc < w - 2] + [x + w - 1.5]
        for i, sx in enumerate(xs):
            if i not in skip:
                box(sx, y, 1.5, 1.5, d, h - 3, m, .08)
    g.xs = xs
    return g


def fluff(x, z, w, h, y=0, d=3.2, color="#e8a7b4", wet=None):
    """Batt insulation: a lumpy block that fills a stud bay."""
    m = plain(color, .95)
    if wet:
        m = stained(m, zmax=wet, color="#7a5048", strength=.8)
    nx, nz = max(3, int(w / 1.2)), max(3, int(h / 1.2))
    rng = random.Random(int(x * 13 + z))
    vs = [(x + w * i / nx, y + .5 + (0 if i in (0, nx) or j in (0, nz) else rng.uniform(-.55, .35)), z + h * j / nz) for j in range(nz + 1) for i in range(nx + 1)]
    k = nx + 1
    fs = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(nz) for i in range(nx)]
    o = mesh("batt", vs, fs, m, smooth=True, subsurf=2)
    t = bpy.data.textures.new("f", "CLOUDS")
    t.noise_scale = .02
    dm = o.modifiers.new("d", "DISPLACE")
    dm.texture, dm.strength = t, .5 * IN
    return o


# ---------------------------------------------------------------- packing

def carton(x, y, w, d, h, z=0, rz=0, label=None, sub=None, fragile=False, open_=False, num=None):
    """A taped moving box, base centre at (x, y, z). Its label faces -y."""
    cb = tex("Cardboard004", 30, val=1.02, sat=.72, vary=.06, bump=.05)
    tape = plain("#c79a5b", .25, coat=.3, alpha=.92)
    X, Y = x - w / 2, y - d / 2
    with Group() as g:
        if open_:
            t = .2
            box(X, Y, z, w, d, t, cb, 0)
            for a in ((X, Y, w, t), (X, Y + d - t, w, t), (X, Y, t, d), (X + w - t, Y, t, d)):
                box(a[0], a[1], z, a[2], a[3], h, cb, .02)
            for (px, py, fw, fd, axis, ang) in ((X, Y, w, -d * .48, "X", 38), (X, Y + d, w, d * .48, "X", -38), (X, Y, -w * .48, d, "Y", -42), (X + w, Y, w * .48, d, "Y", 42)):
                f = box(px, py, z + h - .1, fw, fd, .18, cb, .02)
                pv = v(px, py, z + h)
                f.matrix_world = Matrix.Translation(pv) @ Matrix.Rotation(math.radians(ang), 4, axis) @ Matrix.Translation(-pv)
        else:
            box(X, Y, z, w, d, h, cb, .18)
            box(X - .02, y - 1.05, z + h - 2.6, w + .04, 2.1, 2.63, tape, 0)
            box(X, y - .04, z + h, w, .08, .035, plain("#6b4a27", .9), 0)
        f = Y - .03
        if label:
            lw, lh = w * .74, min(h * .44, 7)
            zc = z + h * (.42 if not open_ else .5)
            box(x - lw / 2, f - .02, zc - lh / 2, lw, .04, lh, plain("#fbfbf8", .6), 0)
            ink = plain("#1b1d22", .6)
            box(x - lw / 2, f - .05, zc + lh / 2 - lh * .1, lw, .04, lh * .1, plain("#2563eb", .5), 0)
            text(label, x, f - .07, zc + (lh * .12 if sub or num else 0), lh * .34, ink)
            if sub or num:
                text(sub or num, x, f - .07, zc - lh * .27, lh * .22, ink, bold=False)
        if fragile:
            sw = min(w * .5, 8)
            box(x - sw / 2, f - .02, z + h * .78 - .9, sw, .05, 1.8, plain("#c62f2f", .5), 0)
            text("FRAGILE", x, f - .08, z + h * .78, 1.25, plain("#ffffff", .5))
    if rz:
        move(g.objs, rz=rz, pivot=(x, y, z))
    return g.objs


def air_mover(x, y, z=0, rz=0, color="#2e5e9e"):
    """A snail-style carpet dryer blowing toward -y."""
    m, b = plain(color, .4), black()
    with Group() as g:
        cyl(x - 4.5, y, z + 9, 8, 9, m, "x", bevel=.8)
        box(x - 4.5, y - 14, z + 1, 9, 15, 5, m, .8)
        box(x - 4, y - 14.2, z + 1.6, 8, 1, 3.8, b, .1)
        for i in range(7):
            box(x + 4.52, y - 5.6, z + 5 + i * 1.3, .12, 11.2, .5, b, 0)
        pipe([(x - 3, y - 3, z + 16.6), (x - 3, y - 3, z + 19), (x + 3, y - 3, z + 19), (x + 3, y - 3, z + 16.6)], .5, b, 1)
        box(x - 6, y - 8, z, 12, 14, 1.2, b, .3)
    if rz:
        move(g.objs, rz=rz, pivot=(x, y, z))
    return g.objs


# ---------------------------------------------------------------- light, camera, render

def light(kind="soft", hdri="studio_small_09", strength=.55, hdri_rot=0, key=1.0, center=(0, -40, 40), span=100):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    co, mp, env = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(CACHE / "hdris" / f"{hdri}.hdr"))
    mp.inputs["Rotation"].default_value[2] = math.radians(hdri_rot)
    l.new(co.outputs["Generated"], mp.inputs["Vector"])
    l.new(mp.outputs["Vector"], env.inputs["Vector"])
    l.new(env.outputs["Color"], n["Background"].inputs["Color"])
    n["Background"].inputs["Strength"].default_value = strength

    def area(pos, size, power, color=(1, 1, 1)):
        li = bpy.data.lights.new("a", "AREA")
        li.shape, li.size, li.energy, li.color = "DISK", size * IN, power, color
        o = bpy.data.objects.new("a", li)
        bpy.context.collection.objects.link(o)
        o.location = v(*pos)
        o.rotation_euler = (v(*center) - o.location).to_track_quat("-Z", "Y").to_euler()

    cx, cy, cz = center
    k = (span / 100) ** 2 * key
    area((cx - span * .9, cy - span * 1.1, cz + span * 1.25), span * .55, 95 * k, (1, .965, .92))
    area((cx + span * 1.1, cy - span * .9, cz + span * .7), span * .9, 30 * k, (.93, .96, 1))


def shoot(name, cam, look, lens=45, res=(1400, 900), samples=44, anchors=None, ortho=None, exposure=0.6, dof=None):
    """Render to OUT/name.png and write where each anchor lands to OUT/name.json."""
    sc = bpy.context.scene
    c = bpy.data.cameras.new("c")
    c.lens = lens
    c.clip_end = 200
    if ortho:
        c.type, c.ortho_scale = "ORTHO", ortho * IN
    o = bpy.data.objects.new("c", c)
    bpy.context.collection.objects.link(o)
    o.location = v(*cam)
    o.rotation_euler = (v(*look) - o.location).to_track_quat("-Z", "Y").to_euler()
    if dof:
        c.dof.use_dof, c.dof.aperture_fstop = True, dof[1]
        c.dof.focus_distance = (v(*dof[0]) - o.location).length
    sc.camera = o
    r = sc.render
    r.engine = "CYCLES"
    r.film_transparent = False
    r.resolution_x, r.resolution_y, r.resolution_percentage = *res, 100
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGB"
    cy = sc.cycles
    cy.device, cy.samples, cy.use_denoising = "CPU", samples, True
    cy.adaptive_threshold = .04
    cy.max_bounces, cy.transparent_max_bounces = 7, 8
    cy.sample_clamp_indirect = 6
    vs = sc.view_settings
    vs.view_transform, vs.look, vs.exposure = "AgX", "AgX - Medium High Contrast", exposure
    r.filepath = str(OUT / f"{name}.png")
    bpy.context.view_layer.update()
    pts = {}
    for k, p in (anchors or {}).items():
        q = world_to_camera_view(sc, o, v(*p))
        pts[k] = [round(q.x * res[0], 1), round((1 - q.y) * res[1], 1)]
    (OUT / f"{name}.json").write_text(json.dumps({"size": res, "anchors": pts}))
    if "--anchors" not in sys.argv:         # --anchors: only refresh the label points
        bpy.ops.render.render(write_still=True)
    print(f"RENDERED {name}")
