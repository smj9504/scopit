"""More rooms, and the outside of a house. Built from the same pieces as rooms.py. Units are metres."""
import math

import forms
import papers
from kit import *
from rooms import GYP, OUT, PI2, blue_tape, insulation, shell, tops, trim, wall_picture

R = math.radians


# ---------- Pieces ----------
def masked(name, base, mark, areas, soft_edge=0.35, noise_scale=2.2, wobble=0.5, strength=0.9, speckle=None, rough=0.62):
    """
    A painted surface with marks that fade out: soot, mold. `areas` = (x, y, z, rx, ry, rz) blobs.
    `speckle` breaks a mark up into spots of that noise scale.
    """
    key = f"k:{name}"
    if key in _mats_():
        return _mats_()[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    geo = n.new("ShaderNodeNewGeometry")
    ns = n.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = noise_scale, 7
    l.new(geo.outputs["Position"], ns.inputs["Vector"])
    total = None
    for x, y, z, rx, ry, rz in areas:
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1 / rx, 1 / ry, 1 / rz)
        mp.inputs["Location"].default_value = (-x / rx, -y / ry, -z / rz)
        l.new(geo.outputs["Position"], mp.inputs["Vector"])
        ln = n.new("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        l.new(mp.outputs["Vector"], ln.inputs[0])
        ad = n.new("ShaderNodeMath")
        ad.operation = "MULTIPLY_ADD"
        ad.inputs[1].default_value = wobble * 2
        l.new(ns.outputs["Fac"], ad.inputs[0])
        l.new(ln.outputs["Value"], ad.inputs[2])
        mr = n.new("ShaderNodeMapRange")
        mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 1 + wobble - soft_edge, 1 + wobble + soft_edge
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1, 0
        l.new(ad.outputs[0], mr.inputs["Value"])
        out = mr.outputs["Result"]
        if total:
            mx = n.new("ShaderNodeMath")
            mx.operation = "MAXIMUM"
            l.new(total, mx.inputs[0])
            l.new(out, mx.inputs[1])
            out = mx.outputs[0]
        total = out
    if speckle:
        s2 = n.new("ShaderNodeTexNoise")
        s2.inputs["Scale"].default_value, s2.inputs["Detail"].default_value = speckle, 5
        l.new(geo.outputs["Position"], s2.inputs["Vector"])
        # Few spots at the edge of a mark, more in the middle
        su = n.new("ShaderNodeMath")
        su.operation = "MULTIPLY_ADD"
        su.inputs[1].default_value, su.inputs[2].default_value = 0.34, 0.0
        l.new(total, su.inputs[0])
        a2 = n.new("ShaderNodeMath")
        l.new(su.outputs[0], a2.inputs[0])
        l.new(s2.outputs["Fac"], a2.inputs[1])
        mr = n.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.76, 0.84
        l.new(a2.outputs[0], mr.inputs["Value"])
        total = mr.outputs["Result"]
    st = n.new("ShaderNodeMath")
    st.operation = "MULTIPLY"
    st.inputs[1].default_value = strength
    l.new(total, st.inputs[0])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value, mix.inputs["B"].default_value = (*base, 1), (*mark, 1)
    l.new(st.outputs[0], mix.inputs["Factor"])
    l.new(mix.outputs["Result"], b.inputs["Base Color"])
    _mats_()[key] = m
    return m


def _mats_():
    import kit
    return kit._mats


def washer(loc, rot=0.0):
    """A front-loading washing machine, 0.6 wide. Its front faces -y."""
    white, dark = plain("washer", (0.78, 0.78, 0.77), 0.3, coat=0.4), plain("washer-dark", (0.03, 0.03, 0.035), 0.15, coat=0.8)
    ring = plain("washer-ring", (0.62, 0.62, 0.63), 0.25, 0.9)
    p = [box((0.6, 0.6, 0.85), (0, 0, 0.012), white, 0.012), box((0.56, 0.006, 0.09), (0, -0.302, 0.75), plain("washer-panel", (0.68, 0.68, 0.68), 0.35), 0.002)]
    p.append(cyl(0.205, 0.03, (0, -0.31, 0.43), ring, (PI2, 0, 0), bevel=0.006))
    p.append(cyl(0.165, 0.036, (0, -0.313, 0.43), dark, (PI2, 0, 0), bevel=0.012))
    p.append(cyl(0.026, 0.022, (0.02, -0.313, 0.795), ring, (PI2, 0, 0), bevel=0.004))
    p.append(box((0.11, 0.003, 0.034), (0.17, -0.306, 0.778), dark))
    for x in (-0.25, 0.25):
        for y in (-0.25, 0.25):
            p.append(cyl(0.02, 0.014, (x, y, 0.007), dark))
    return group(p, loc, rot)


def toilet(loc, rot=0.0):
    """A two-piece toilet. Its back is at y = 0 and it faces -y."""
    c = plain("china-white", (0.8, 0.8, 0.78), 0.12, coat=0.7)
    p = [soft((0.44, 0.18, 0.36), (0, -0.11, 0.41), c, 0.025), box((0.47, 0.205, 0.03), (0, -0.112, 0.775), c, 0.01)]
    p.append(cyl(0.012, 0.05, (-0.15, -0.215, 0.70), plain("chrome", (0.8, 0.8, 0.82), 0.12, 1.0), (0, PI2, 0)))
    rings = [(0.0, 0.115, 0.23, -0.34), (0.05, 0.10, 0.21, -0.34), (0.18, 0.105, 0.20, -0.36), (0.28, 0.15, 0.235, -0.42), (0.36, 0.182, 0.25, -0.45), (0.395, 0.186, 0.252, -0.45)]
    k, v, f = 48, [], []
    for z, rx, ry, cy in rings:
        v += [(rx * math.cos(2 * math.pi * i / k), cy + ry * math.sin(2 * math.pi * i / k), z) for i in range(k)]
    for r in range(len(rings) - 1):
        f += [(r * k + i, r * k + (i + 1) % k, (r + 1) * k + (i + 1) % k, (r + 1) * k + i) for i in range(k)]
    f.append(tuple(range((len(rings) - 1) * k, len(rings) * k)))
    me = bpy.data.meshes.new("bowl")
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new("bowl", me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(c)
    for q in me.polygons:
        q.use_smooth = len(q.vertices) == 4
    p.append(o)
    p.append(box((0.2, 0.2, 0.36), (0, -0.14, 0.05), c, 0.03))
    for z, h, s in ((0.395, 0.018, 1.03), (0.4145, 0.016, 1.02)):  # seat and lid, closed
        lid = cyl(0.19 * s, h, (0, -0.45, z + h / 2), c, bevel=0.005, verts=64)
        lid.scale = (1, 1.34, 1)
        p.append(lid)
    return group(p, loc, rot)


def extinguisher(loc, rot=0.0):
    """A plain dry-chemical extinguisher, 0.46 tall, with no label text."""
    red, black = plain("ext-red", (0.5, 0.012, 0.01), 0.22, coat=0.6), plain("ext-black", (0.015, 0.015, 0.015), 0.5)
    steel, white = plain("ext-steel", (0.6, 0.6, 0.62), 0.3, 1.0), plain("ext-label", (0.75, 0.75, 0.72), 0.5)
    p = [cyl(0.066, 0.31, (0, 0, 0.165), red, bevel=0.008, verts=64), cyl(0.063, 0.012, (0, 0, 0.006), black)]
    p.append(cyl(0.066, 0.05, (0, 0, 0.345), red, radius2=0.024, verts=64))
    p.append(cyl(0.0666, 0.11, (0, 0, 0.19), white, verts=64))
    p.append(cyl(0.018, 0.04, (0, 0, 0.385), steel))
    p.append(box((0.022, 0.13, 0.012), (0, -0.03, 0.404), black, 0.003, (-0.12, 0, 0)))
    p.append(box((0.022, 0.13, 0.01), (0, -0.035, 0.436), black, 0.003, (-0.42, 0, 0)))
    p.append(cyl(0.013, 0.012, (0.02, 0.012, 0.386), white, (0, PI2, 0)))
    p.append(tube([(0, 0.018, 0.388), (0, 0.075, 0.37), (0, 0.088, 0.28), (0, 0.08, 0.15), (0, 0.074, 0.1)], 0.008, black))
    return group(p, loc, rot)


def water_heater(loc, height=1.45, r=0.24):
    m, cu = plain("heater", (0.62, 0.62, 0.6), 0.35, coat=0.3), plain("copper", (0.72, 0.32, 0.16), 0.28, 1.0)
    x, y, z = loc
    cyl(r, height, (x, y, z + 0.06 + height / 2), m, bevel=0.012, verts=64)
    for i in range(3):
        a = i * 2.1 + 0.4
        cyl(0.02, 0.06, (x + 0.17 * math.cos(a), y + 0.17 * math.sin(a), z + 0.03), plain("leg-dark", (0.1, 0.1, 0.1), 0.5))
    box((0.16, 0.01, 0.2), (x, y - r - 0.001, z + 0.28), plain("heater-panel", (0.5, 0.5, 0.49), 0.4), 0.003)
    for dx in (-0.1, 0.1):
        tube([(x + dx, y, z + 0.06 + height), (x + dx, y, 2.6)], 0.011, cu, False)
    return m


def bark():
    return surface("bark_brown_02", 0.9)


def limb(points, r0, r1, mat):
    """A branch or trunk through `points` that gets thinner from r0 to r1."""
    o = tube(points, r0, mat)
    for i, p in enumerate(o.data.splines[0].bezier_points):
        p.radius = 1 + (r1 / r0 - 1) * i / (len(points) - 1)
    return o


def shingles(x0, x1, foot, ridge, z_foot, z_ridge, skip=(), seed=3, tilt_out=0.004):
    """
    Asphalt shingles on a roof slope that rises from y = foot to y = ridge. `skip` = (x, t, rx, rt)
    ovals without shingles, with t from 0 at the eave to 1 at the ridge.
    """
    rnd = random.Random(seed)
    length = math.hypot(ridge - foot, z_ridge - z_foot)
    a = math.atan2(z_ridge - z_foot, ridge - foot)
    rows, tab = int(length / 0.145) + 1, 0.305
    greys = [(0.10, 0.10, 0.105), (0.075, 0.075, 0.08), (0.125, 0.12, 0.115), (0.09, 0.085, 0.08)]
    ms = [plain(f"shingle{i}", c, 0.95, bump=0.9, bump_scale=420) for i, c in enumerate(greys)]
    data = [([], []) for _ in ms]
    for r in range(rows):
        s = r * 0.145
        off = (r % 2) * tab / 2
        for c in range(int((x1 - x0) / tab) + 2):
            xa, xb = max(x0, x0 + c * tab - off + 0.003), min(x1, x0 + (c + 1) * tab - off - 0.003)
            if xb - xa < 0.03:
                continue
            xm, t = (xa + xb) / 2, (s + 0.08) / length
            wob = rnd.uniform(-0.25, 0.25)
            if any(((xm - q[0]) / q[2]) ** 2 + ((t - q[1]) / q[3]) ** 2 < 1 + wob for q in skip):
                continue
            v, f = data[rnd.choice((0, 0, 1, 1, 2, 3))]
            e = min(s + 0.29, length)
            k = len(v)
            for (sx, lift) in ((s, tilt_out + 0.009), (e, tilt_out)):
                for xx in (xa, xb):
                    v.append((xx, foot + math.cos(a) * sx - math.sin(a) * lift, z_foot + math.sin(a) * sx + math.cos(a) * lift))
            for xx in (xa, xb):
                v.append((xx, foot + math.cos(a) * s - math.sin(a) * tilt_out, z_foot + math.sin(a) * s + math.cos(a) * tilt_out))
            f += [(k, k + 1, k + 3, k + 2), (k + 4, k + 5, k + 1, k)]
    for m, (v, f) in zip(ms, data):
        me = bpy.data.meshes.new("shingles")
        me.from_pydata(v, [], f)
        o = bpy.data.objects.new("shingles", me)
        bpy.context.collection.objects.link(o)
        o.data.materials.append(m)
    return a, length


def lap_siding(x0, x1, y, z0, z1, mat, holes=()):
    """Lap siding on a wall that faces -y. `holes` = (x0, z0, x1, z1)."""
    h = 0.155
    for i in range(int((z1 - z0) / h) + 1):
        a = z0 + i * h
        b = min(a + h, z1)
        if b - a < 0.02:
            continue
        spans = [(x0, x1)]
        for hx0, hz0, hx1, hz1 in holes:
            if b > hz0 + 0.001 and a < hz1 - 0.001:
                spans = [s for p, q in spans for s in ((p, min(q, hx0)), (max(p, hx1), q)) if s[1] - s[0] > 0.01]
        for p, q in spans:
            o = extrude([(0, 0), (-0.016, 0), (-0.003, b - a), (0, b - a)], q - p, ((p + q) / 2, y, a), mat)
            del o


def house(skip=(), sky="suburban_field_01", strength=1.0, rot=0.0, exposure=0.0):
    """The front of a one-story house: x 0..9, wall face at y = 0, eave at y = -0.45, ridge at y = 3.6."""
    start(sky, strength, rot, exposure=exposure)
    white = trim()
    side = plain("siding", (0.42, 0.5, 0.55), 0.6)
    holes = ((1.1, 0.95, 2.9, 2.2), (4.0, 0.0, 5.0, 2.12), (6.2, 0.95, 8.0, 2.2))
    lap_siding(0, 9, 0, 0.3, 2.6, side, [h if h[1] else (h[0], 0, h[2], h[3]) for h in holes])
    box((9, 0.12, 0.3), (4.5, 0.07, 0), surface("concrete_wall_004", 1.5))
    for a, b, c, d in ((0, 0, 1.1, 2.7), (2.9, 0, 4.0, 2.7), (5.0, 0, 6.2, 2.7), (8.0, 0, 9, 2.7), (1.1, 0, 2.9, 0.95), (6.2, 0, 8.0, 0.95), (1.1, 2.2, 2.9, 2.7), (4.0, 2.12, 5.0, 2.7), (6.2, 2.2, 8.0, 2.7)):
        box((c - a, 0.12, d - b), ((a + c) / 2, 0.062, b), side)
    dark = plain("inside", (0.05, 0.05, 0.055), 0.9)
    pane = plain("pane", (0.05, 0.06, 0.07), 0.04, coat=1.0)
    for i in (0, 2):
        x0, z0, x1, z1 = holes[i]
        window(x0, z0, x1, z1, (0, 0.06, 0), 0, white, (2, 2))
        box((x1 - x0, 0.004, z1 - z0), ((x0 + x1) / 2, 0.07, z0), pane)
    door = plain("door", (0.32, 0.09, 0.07), 0.4)
    box((1.0, 0.045, 2.065), (4.5, 0.03, 0.058), door)
    for z, h in ((0.25, 0.62), (1.05, 0.82)):
        for x in (4.28, 4.72):
            box((0.3, 0.012, h), (x, 0.006, z), door, 0.006)
    cyl(0.028, 0.05, (4.86, -0.02, 1.02), plain("brass", (0.72, 0.5, 0.2), 0.3, 1.0), (PI2, 0, 0), bevel=0.006)
    for x in (3.955, 5.045):
        box((0.09, 0.03, 2.06), (x, -0.015, 0.06), white, 0.004)
    box((1.18, 0.03, 0.09), (4.5, -0.015, 2.12), white, 0.004)
    box((1.5, 0.9, 0.06), (4.5, -0.42, 0), surface("concrete_pavement", 1.5))
    for x in (0.0, 9.0):
        box((0.1, 0.1, 2.4), (x + (0.03 if x else -0.03), -0.005, 0.3), white, 0.003)
    # Roof: deck, fascia, soffit, shingles
    ef, er, zf, zr = -0.45, 3.6, 2.62, 4.62
    a = math.atan2(zr - zf, er - ef)
    ln = math.hypot(er - ef, zr - zf)
    felt = plain("felt", (0.035, 0.035, 0.04), 0.9, bump=0.3, bump_scale=120)
    deck = box((9.6, ln, 0.03), (4.5, (ef + er) / 2 + 0.5 * 0.03 * math.sin(a), (zf + zr) / 2 - 0.03 * math.cos(a)), felt, rot=(a, 0, 0))
    del deck
    box((9.6, 0.022, 0.17), (4.5, ef + 0.0, zf - 0.19), white, 0.002)
    box((9.6, 0.46, 0.012), (4.5, ef + 0.24, zf - 0.17), white)
    for x in (-0.3, 9.3):  # rake boards and the gable ends
        extrude([(ef, zf - 0.17), (er, zr - 0.17), (er, zr - 0.01), (ef, zf - 0.01)], 0.022, (x, 0, 0), white)
    for x in (0.02, 8.98):
        extrude([(0, 0.3), (7.2, 0.3), (7.2, 2.6), (3.6, 4.4), (0, 2.7)], 0.05, (x, 0, 0), side)
    shingles(-0.31, 9.31, ef - 0.03, er, zf, zr, skip)
    # Gutter and downspout
    g = plain("gutter", (0.8, 0.8, 0.78), 0.35, 0.1)
    extrude([(0, 0), (-0.075, 0), (-0.115, 0.05), (-0.115, 0.105), (-0.105, 0.105), (-0.105, 0.055), (-0.072, 0.012), (-0.01, 0.012), (-0.01, 0.115), (0, 0.115)], 9.6, (4.5, ef - 0.012, zf - 0.135), g)
    for x in (-0.3, 9.3):
        extrude([(0, 0), (-0.075, 0), (-0.115, 0.05), (-0.115, 0.105), (0, 0.115)], 0.004, (x, ef - 0.012, zf - 0.135), g)
    x = 8.72
    box((0.075, 0.055, 2.0), (x, -0.047, 0.24), g, 0.006)
    for q in ((x, ef - 0.06, zf - 0.13), (x, ef - 0.06, zf - 0.21), (x, -0.06, 2.3), (x, -0.047, 2.2)), ((x, -0.047, 0.26), (x, -0.05, 0.16), (x, -0.32, 0.07)):
        tube(q, 0.032, g, False)
    return ef, er, zf, zr


def lawn(x0=-8, x1=17, y0=-12, y1=0.02):
    """Grass: a ground surface with short blades in front of the camera."""
    ground = surface("aerial_grass_rock", 5.0, tint=(0.09, 0.16, 0.035), tint_fac=0.55)
    box((x1 - x0, y1 - y0 + 14, 0.05), ((x0 + x1) / 2, (y0 + y1) / 2 + 7, -0.05), ground)


def blades(x0, x1, y0, y1, count, keep=lambda x, y: True, h=(0.05, 0.11)):
    v, f = [], []
    rnd = random.Random(5)
    for _ in range(count):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if not keep(x, y):
            continue
        a, t, w = rnd.uniform(0, 6.28), rnd.uniform(*h), rnd.uniform(0.0022, 0.004)
        lx, ly = rnd.uniform(-0.04, 0.04), rnd.uniform(-0.04, 0.04)
        k = len(v)
        v += [(x - w * math.cos(a), y - w * math.sin(a), 0), (x + w * math.cos(a), y + w * math.sin(a), 0), (x + lx * 0.4 + w * 0.6 * math.cos(a), y + ly * 0.4 + w * 0.6 * math.sin(a), t * 0.6), (x + lx, y + ly, t)]
        f += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    me = bpy.data.meshes.new("blades")
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new("blades", me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(plain("blade", (0.075, 0.15, 0.028), 0.6))
    return o


# ---------- Scenes ----------
def frozen_pipe():
    start("snowy_park_01", 0.8, 1.2, exposure=0.35)
    paint = wall_paint("away", (0.6, 0.63, 0.62), [(1.4, 0, 0.45, 0.8, 0.75)])
    w, h = 4.8, 2.55
    shell(w, 0.0, h, paint, surface("laminate_floor_02", 2.2, wet=puddle((1.75, -0.65), 0.55, 0.5, 0.05, 1.3, (1.5, 0.8))), None)
    box((5, 4, 0.05), (2.4, -2.0, -0.052), surface("laminate_floor_02", 2.2, wet=puddle((1.75, -0.65), 0.55, 0.5, 0.05, 1.3, (1.5, 0.8))))
    ox0, ox1, oz = 0.95, 1.95, 1.05
    box((ox0, 0.013, h), (ox0 / 2, 0.0065, 0), paint)
    box((ox1 - ox0, 0.013, h - oz), ((ox0 + ox1) / 2, 0.0065, oz), paint)
    wx0, wx1, wz0, wz1 = 2.6, 3.8, 0.95, 2.1
    box((wx0 - ox1, 0.013, h), ((ox1 + wx0) / 2, 0.0065, 0), paint)
    for a, b, c, d in ((wx0, 0, wx1, wz0), (wx0, wz1, wx1, h), (wx1, 0, w, h)):
        box((c - a, 0.12, d - b), ((a + c) / 2, 0.06, b), paint)
    window(wx0, wz0, wx1, wz1, (0, 0.06, 0), 0, trim(), (2, 2))
    area((3.2, 0.5, 1.8), (2.6, -1.4, 0.2), 1.1, 70, (0.86, 0.93, 1.0), 1.0)
    gyp = plain("gyp-edge", (0.72, 0.7, 0.66), 0.95)
    torn_edge((ox0, oz), (ox1, oz), 0.013, 0.012, gyp)
    torn_edge((ox0, 0), (ox0, oz), 0.007, 0.004, gyp)
    torn_edge((ox1, oz), (ox1, 0), 0.007, 0.004, gyp)
    pine = surface("coated_pine", 1.2, bright=1.1)
    studs(0.8, 2.2, 0.062, 1.2, pine)
    box((1.5, 0.013, 1.3), (1.45, 0.115, 0), surface("oriented_strand_board", 1.2, bright=0.9))
    xs = [0.8 + 0.406 * i for i in range(4)]
    insulation(xs[0] + 0.17, xs[1] - 0.02, 0.04, 1.2, 0.062, 0.6)
    insulation(xs[2] + 0.02, xs[3] - 0.03, 0.04, 1.2, 0.062, 0.45)
    # The split: a bulge with a dark slit along the pipe
    cu = plain("copper", (0.72, 0.32, 0.16), 0.28, 1.0, bump=0.1, bump_scale=60)
    x = xs[1] + 0.2
    tube([(x, 0.05, 0.0), (x, 0.05, 1.3)], 0.0145, cu, False)
    bulge = cyl(0.0205, 0.13, (x, 0.05, 0.68), cu, bevel=0.012)
    bulge.scale = (1, 1, 1)
    box((0.006, 0.006, 0.085), (x + 0.002, 0.0285, 0.638), plain("slit", (0.01, 0.008, 0.006), 0.9), 0.002)
    box((0.36, 0.012, 0.1), (x, 0.09, 0.35), pine)
    water = glass("water", 0.0, (0.85, 0.93, 1))
    for i in range(6):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.006, location=(x + 0.004, 0.022, 0.61 - i * i * 0.017), segments=16, ring_count=10)
        bpy.context.object.scale = (1, 1, 1.4)
        bpy.context.object.data.materials.append(water)
    baseboard((ox0 - 0.02, -0.0), (0, -0.0), trim())
    baseboard((w, -0.0), (ox1 + 0.02, -0.0), trim())
    # Thermostat, luggage by the wall, a bucket
    box((0.125, 0.022, 0.1), (2.27, -0.011, 1.42), plain("stat", (0.82, 0.82, 0.8), 0.35), 0.008)
    decal((0.076, 0.05), (2.27, -0.0232, 1.475), forms.thermostat(), (PI2, 0, 0))
    model("vintage_suitcase", (4.15, -0.5, 0), -0.35, height=0.55)
    model("wooden_bucket_01", (1.0, -0.42, 0), 0.4, height=0.27)
    moisture_meter((2.2, -0.42, 0), (0, 0, 0.5))
    area((0.3, -2.6, 2.2), (1.7, 0, 0.6), 1.1, 60, (1, 0.94, 0.86))
    camera((2.3, -3.3, 1.3), (2.3, 0, 0.82), 26, 11)
    spot("split", (x, 0.02, 0.68))
    spot("insulation", (xs[0] + 0.28, 0, 0.42))
    spot("thermostat", (2.27, -0.02, 1.33))
    spot("window", (3.2, 0, 1.75))
    spot("floor", (1.75, -0.6, 0))
    spot("luggage", (4.0, -0.55, 0.35))
    return ("A wall opened in winter. A copper pipe inside has split along its length, the insulation and the floor are wet, a thermostat on the wall reads 41 degrees, "
            "and there is snow outside the window. Suitcases stand by the wall.")


def ceiling_leak():
    start(OUT, 0.8, 0.9, exposure=0.3)
    paint = wall_paint("clay", (0.62, 0.55, 0.47), [(2.55, 4.0, 2.55, 0.75, 0.75)])
    ceil = wall_paint("ceiling-condo", (0.8, 0.79, 0.77), [(2.7, 3.2, 2.55, 0.95, 0.95), (2.6, 3.4, 2.55, 0.5, 0.5)])
    shell(5.2, 4.0, 2.55, paint, surface("wood_floor", 2.6, wet=puddle((2.75, 2.75), 0.32, 0.45, 0.05)), (1.1, 0.6, 2.9, 2.2), ceil)
    box((5.4, 0.1, 2.55), (2.6, 4.05, 0), paint)
    baseboard((5.2, 4.0), (0, 4.0), trim())
    baseboard((5.2, -1), (5.2, 3.98), trim())
    # Drips into a bucket under the stain
    model("wooden_bucket_01", (2.72, 2.85, 0), 0.4, height=0.3)
    water = glass("water", 0.0, (0.85, 0.93, 1))
    for z in (2.535, 2.1, 1.35, 0.72):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.008, location=(2.72, 2.85, z), segments=16, ring_count=10)
        bpy.context.object.scale = (1, 1, 1.5)
        bpy.context.object.data.materials.append(water)
    sofa((1.05, 2.6, 0), PI2, 1.9, plain("condo-sofa", (0.2, 0.27, 0.22), 0.95, bump=0.25, bump_scale=260))
    model("mid_century_lounge_chair", (4.35, 2.55, 0), -0.7, height=0.85)
    model("side_table_01", (3.75, 3.55, 0), 0, height=0.5)
    model("wooden_display_shelves_01", (1.75, 3.8, 0), PI2, height=1.35)
    model("book_encyclopedia_set_01", (1.7, 3.8, 1.35), 0, width=0.55)
    model("potted_plant_04", (3.75, 3.55, tops("side_table_01")), 0.3, height=0.22)
    model("potted_plant_01", (4.8, 3.6, 0), 0.4, height=1.1)
    moving_box((0.42, 0.34, 0.3), (3.45, 2.9, 0), 0.3, wet=0.09)
    camera((2.75, -0.95, 1.5), (2.7, 3.4, 1.28), 23)
    spot("ceiling", (2.75, 2.75, 2.55))
    spot("drip", (2.72, 2.85, 0.3))
    spot("wall", (2.65, 4.0, 2.2))
    spot("floor", (2.95, 2.45, 0))
    spot("belongings", (3.45, 2.75, 0.3))
    spot("shelf", (1.75, 3.6, 0.95))
    return ("A condo living room with a leak from the unit above. A wide brown stain covers the ceiling and the top of the wall, water drips into a bucket, "
            "and a cardboard box on the floor is wet. The room has a sofa, a chair, and shelves.")


def drain_backup():
    start(OUT, 0.45, 2.2, exposure=0.85)
    block = surface("concrete_block_wall", 2.4, tint=(0.66, 0.65, 0.61), tint_fac=0.6)
    dirty = puddle((2.35, 1.55), 0.62, 0.5, 0.06, 1.4, (1.35, 0.85))
    floor = surface("concrete_floor_worn_001", 3.0, wet=dirty, bright=1.15)
    shell(5.0, 3.6, 2.4, block, floor, None, surface("coated_pine", 1.2, bright=0.8), 1.25)
    box((5.2, 0.1, 2.4), (2.5, 3.65, 0), block)
    box((0.02, 5.2, 2.4), (0.012, 1.1, 0), block)
    for i in range(12):
        box((0.045, 5.2, 0.2), (0.2 + i * 0.42, 1.2, 2.2), surface("coated_pine", 1.2, bright=1.0))
    # Drain with a grate; dark deposits around it
    steel = plain("grate", (0.25, 0.25, 0.25), 0.45, 0.9)
    cyl(0.115, 0.006, (2.35, 1.6, 0.003), plain("drain-dark", (0.01, 0.01, 0.01), 0.7))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.115, minor_radius=0.007, location=(2.35, 1.6, 0.006))
    bpy.context.object.data.materials.append(steel)
    for i in range(-4, 5):
        half = math.sqrt(0.11 ** 2 - (i * 0.024) ** 2)
        box((0.011, 2 * half, 0.006), (2.35 + i * 0.024, 1.6, 0.005), steel)
    mud = plain("silt", (0.045, 0.032, 0.02), 0.5, bump=0.8, bump_scale=60)
    rnd = random.Random(2)
    for _ in range(46):
        a, r = rnd.uniform(0, 6.28), rnd.uniform(0.15, 0.75)
        s = rnd.uniform(0.006, 0.022)
        o = cyl(s, 0.004, (2.35 + 1.3 * r * math.cos(a), 1.55 + 0.8 * r * math.sin(a), 0.002), mud, bevel=0.0015, verts=14)
        o.scale = (1, rnd.uniform(0.4, 1), 1)
        o.rotation_euler = (0, 0, rnd.uniform(0, 3))
    # Main drain line with a cleanout, water heater, washer, laundry sink
    pvc = plain("pvc", (0.72, 0.72, 0.69), 0.35)
    cyl(0.055, 2.4, (0.55, 3.45, 1.2), pvc)
    for z in (0.42, 0.62, 1.5):
        cyl(0.066, 0.05, (0.55, 3.45, z), pvc)
    cyl(0.055, 0.14, (0.55, 3.36, 0.52), pvc, (PI2, 0, 0))
    cyl(0.064, 0.04, (0.55, 3.28, 0.52), pvc, (PI2, 0, 0), bevel=0.005)
    box((0.032, 0.03, 0.032), (0.55, 3.25, 0.504), pvc, 0.003)
    water_heater((1.3, 3.2, 0))
    washer((3.05, 3.2, 0))
    tub = plain("tub", (0.74, 0.74, 0.71), 0.45)
    box((0.58, 0.55, 0.34), (3.85, 3.25, 0.52), tub, 0.03)
    for x in (3.61, 4.09):
        for y in (3.03, 3.47):
            cyl(0.016, 0.53, (x, y, 0.265), steel)
    tube([(3.85, 3.52, 0.86), (3.85, 3.5, 1.02), (3.85, 3.38, 1.05), (3.85, 3.33, 0.98)], 0.01, plain("chrome", (0.8, 0.8, 0.82), 0.12, 1.0))
    moving_box((0.5, 0.4, 0.36), (1.15, 1.9, 0), 0.25, wet=0.12)
    moving_box((0.42, 0.36, 0.3), (1.15, 1.9, 0.36), 0.1)
    model("rubber_boots", (3.75, 1.75, 0), 0.5, height=0.36)
    model("plunger", (3.3, 2.05, 0), 0, height=0.45)
    area((2.4, 0.4, 2.15), (2.4, 2.6, 0), 1.2, 60, (1, 0.95, 0.88))
    camera((2.5, -1.15, 1.52), (2.35, 2.5, 0.62), 25)
    spot("drain", (2.35, 1.6, 0.01))
    spot("cleanout", (0.55, 3.25, 0.55))
    spot("washer", (3.05, 2.9, 0.6))
    spot("boxes", (1.2, 1.75, 0.2))
    spot("floor", (2.95, 1.3, 0))
    spot("wall", (2.3, 3.6, 0.35))
    spot("boots", (3.75, 1.7, 0.33))
    return ("A basement after a drain backup. Dirty water has come up through a floor drain and spread across the concrete, reaching a cardboard box. "
            "A washer, a laundry sink, a water heater, and the main drain pipe with its cleanout stand along the wall.")


def kitchen_fire():
    start(OUT, 0.8, 2.6, exposure=0.75)
    soot = (0.012, 0.011, 0.01)
    sx = 2.55
    d, h = 3.2, 2.5
    paint = masked("sooty-wall", (0.64, 0.62, 0.55), soot, [(sx, d, 1.75, 0.75, 2, 0.95), (sx, d, 2.45, 1.5, 2, 0.5)], 0.55, 2.0, 0.45, 0.94)
    ceil = masked("sooty-ceiling", (0.8, 0.79, 0.77), soot, [(sx, d - 0.2, h, 1.25, 1.0, 1)], 0.6, 1.6, 0.45, 0.85)
    white = masked("sooty-cab", (0.62, 0.64, 0.6), soot, [(sx, d - 0.3, 1.9, 0.72, 2, 0.8), (sx, d - 0.3, 0.92, 0.42, 1, 0.12)], 0.5, 2.6, 0.4, 0.93, rough=0.42)
    floor = surface("laminate_floor_03", 2.2)
    shell(5.0, d, h, plain("side-paint", (0.62, 0.6, 0.54), 0.7), floor, None, ceil)
    wall_with_opening(5.2, h, 0.12, (-0.1, d + 0.06, 0), 0, paint, (0.55, 1.12, 1.6, 2.02))
    window(0.55, 1.12, 1.6, 2.02, (-0.1, d + 0.06, 0), 0, trim(), (2, 1))
    area((1.0, d + 0.4, 1.8), (1.8, 0.8, 0.2), 1.0, 75, (0.92, 0.96, 1.0), 0.85)
    y = d - 0.3
    for x in (0.55, 1.3, 1.95 - 0.02):
        cabinet(0.72 if x < 1.9 else 0.5, 0.76, 0.58, (x, y, 0.1), white, doors=2 if x < 1.9 else 1, drawer=True)
    for x in (3.13, 3.8, 4.5):
        cabinet(0.6 if x < 3.2 else 0.7, 0.76, 0.58, (x, y, 0.1), white, doors=1 if x < 3.2 else 2, drawer=True)
    top = masked("sooty-top", (0.55, 0.54, 0.51), soot, [(sx, y, 0.9, 0.7, 0.6, 1)], 0.5, 2.5, 0.4, 0.85, rough=0.25)
    box((2.03, 0.63, 0.035), (1.175, y - 0.01, 0.86), top, 0.004)
    box((2.05, 0.63, 0.035), (3.855, y - 0.01, 0.86), top, 0.004)
    for a, b in ((0.18, 2.18), (2.83, 4.86)):
        box((b - a, 0.5, 0.1), ((a + b) / 2, y + 0.03, 0), plain("kick", (0.25, 0.25, 0.24), 0.6))
    st = model("electric_stove", (2.51, d - 0.34, 0), 0, width=0.6)
    stz = st["size"][2]
    st.scale.z *= 0.915 / stz
    # Scorched pan, and a hood
    model("brass_pan_01", (2.4, d - 0.42, 0.915), 2.6, longest=0.42)
    hood = masked("sooty-hood", (0.5, 0.5, 0.5), soot, [(sx, d - 0.2, 1.6, 0.6, 1, 0.3)], 0.5, 3, 0.4, 0.95, rough=0.35)
    box((0.62, 0.45, 0.09), (2.51, d - 0.23, 1.6), hood, 0.006)
    cabinet(0.62, 0.5, 0.32, (2.51, d - 0.16, 1.7), white, doors=2)
    cabinet(0.42, 0.75, 0.32, (1.96, d - 0.16, 1.45), white, doors=1)
    cabinet(0.6, 0.75, 0.32, (3.14, d - 0.16, 1.45), white, doors=2)
    cabinet(0.72, 0.75, 0.32, (3.82, d - 0.16, 1.45), white, doors=2)
    extinguisher((3.35, 1.85, 0), 0.4)
    box((0.085, 0.008, 0.075), (2.283, 2.474, 0.824), plain("stove-white", (0.72, 0.72, 0.7), 0.35), 0.001)  # no maker's name
    model("wooden_bowl_01", (3.75, y - 0.02, 0.895), 0, width=0.24)
    model("food_apple_01", (3.72, y - 0.03, 0.925), 0, height=0.07)
    model("vintage_electric_kettle", (1.25, y, 0.895), 0.5, height=0.22)
    model("dining_chair_02", (0.75, 1.55, 0), 2.6, height=0.9)
    # Powder from the extinguisher on the floor and range
    pw = plain("powder", (0.72, 0.7, 0.64), 1.0)
    rnd = random.Random(4)
    for _ in range(420):
        a, r = rnd.uniform(0, 6.28), abs(rnd.gauss(0, 0.42))
        s = rnd.uniform(0.002, 0.008)
        cyl(s, 0.0015, (2.6 + r * math.cos(a) * 1.2, 2.25 + r * math.sin(a) * 0.55, rnd.uniform(0.0004, 0.0016)), pw, verts=8)
    area((1.5, -0.4, 2.2), (2.6, 3.0, 0.9), 1.4, 58, (1, 0.96, 0.9))
    camera((2.55, -1.35, 1.45), (2.5, 3.0, 1.06), 26)
    spot("range", (2.51, d - 0.65, 0.8))
    spot("wall", (2.23, d, 1.25))
    spot("ceiling", (2.2, d - 0.45, h))
    spot("cabinets", (3.14, d - 0.33, 1.8))
    spot("food", (3.75, y - 0.1, 0.96))
    spot("floor", (2.7, 2.1, 0))
    spot("far-side", (4.4, d - 0.6, 0.5))
    return ("A kitchen after a small stove fire. Soot covers the wall, the hood, the ceiling, and the cabinets around the range. "
            "A fire extinguisher stands on the floor in a patch of white powder, and food is still on the counter.")


def fallen_tree():
    ef, er, zf, zr = house(skip=((6.1, 0.18, 0.75, 0.2),), rot=0.6, strength=1.0, exposure=0.1)
    lawn()
    b = bark()
    # The trunk leans on the eave and lies up the roof
    base, eave = Vector((8.9, -5.2, 0.25)), Vector((6.25, -0.62, 2.78))
    d = (eave - base).normalized()
    top = eave + Vector((-1.7, 2.7, 1.55))
    pts = [tuple(base), tuple(base + d * 2.6 + Vector((0.08, 0, 0.03))), tuple(eave + Vector((0, 0, 0.12))), tuple(eave + Vector((-0.8, 1.3, 0.86))), tuple(top)]
    limb(pts, 0.21, 0.07, b)
    model("tree_stump_01", (9.15, -5.6, 0), 0.4, longest=1.5)
    rnd = random.Random(11)
    leaf_v, leaf_f = [], []

    def leaves(p, n, spread):
        for _ in range(n):
            q = p + Vector((rnd.gauss(0, spread), rnd.gauss(0, spread), rnd.gauss(0, spread * 0.7)))
            roof = zf + (q.y - ef) * (zr - zf) / (er - ef) + 0.05 if q.y > ef else 0.05
            q.z = max(q.z, roof)
            s = rnd.uniform(0.045, 0.085)
            u = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 0.7))).normalized()
            w = u.cross(Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))).normalized()
            k = len(leaf_v)
            leaf_v.extend([tuple(q), tuple(q + u * s * 0.5 + w * s * 0.34), tuple(q + u * s), tuple(q + u * s * 0.5 - w * s * 0.34)])
            leaf_f.append((k, k + 1, k + 2, k + 3))

    def grow(p, dr, length, r, depth):
        mid = p + dr * length * 0.5 + Vector((rnd.gauss(0, 0.05), rnd.gauss(0, 0.05), rnd.gauss(0, 0.05))) * length
        end = p + dr * length
        for q in (mid, end):
            if q.y > ef - 0.05:
                q.z = max(q.z, zf + (q.y - ef) * (zr - zf) / (er - ef) + 0.09)
        limb([tuple(p), tuple(mid), tuple(end)], r, r * 0.45, b)
        if depth == 0 or r < 0.014:
            leaves(end, 80, 0.12)
            leaves(mid, 50, 0.1)
            return
        for t in (0.5, 0.75, 1.0):
            s = p.lerp(end, t)
            nd = (dr + Vector((rnd.gauss(0, 0.55), rnd.gauss(0, 0.55), rnd.gauss(0.05, 0.45)))).normalized()
            grow(s, nd, length * rnd.uniform(0.5, 0.68), r * 0.5, depth - 1)

    axis = (Vector(pts[4]) - Vector(pts[2])).normalized()
    for t, side in ((0.0, -1), (0.12, 1), (0.28, -1), (0.42, 1), (0.55, -1), (0.7, 1), (0.85, -1), (1.0, 0)):
        p = Vector(pts[2]).lerp(Vector(pts[4]), t)
        cross = axis.cross(Vector((0, 0, 1))).normalized() * side
        grow(p, (axis * 0.75 + cross * 0.8 + Vector((0, 0, 0.32))).normalized(), rnd.uniform(1.0, 1.4) * (1 - 0.3 * t), 0.062 * (1 - 0.4 * t), 2)
    me = bpy.data.meshes.new("leaves")
    me.from_pydata(leaf_v, [], leaf_f)
    o = bpy.data.objects.new("leaves", me)
    bpy.context.collection.objects.link(o)
    lm = plain("leaf", (0.06, 0.13, 0.025), 0.5)
    lm.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.12
    o.data.materials.append(lm)
    # Broken pieces on the lawn, and the gutter pulled down is left alone: the trunk hides it
    for i in range(16):
        s = plain(f"shingle{i % 4}", (0.1, 0.1, 0.1), 0.95)
        box((0.3, 0.17, 0.006), (rnd.uniform(4.6, 7.4), rnd.uniform(-2.4, -0.9), 0.045 + 0.004 * i), s, rot=(rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), rnd.uniform(0, 3)))
    blades(-1, 12, -8.4, -0.5, 170000, lambda x, y: not (3.7 < x < 5.3 and y > -0.95))
    sun((-0.45, 0.75, -0.75), 3.2, 1.5)
    camera((3.3, -8.6, 1.75), (5.0, 0.3, 2.15), 30)
    spot("trunk", tuple(Vector(pts[1]) + Vector((0, 0, 0.1))))
    spot("roof-hole", (5.9, 0.35, 3.05))
    spot("gutter", (7.6, ef - 0.1, zf - 0.08))
    spot("window", (7.1, 0, 1.6))
    spot("door", (4.5, 0, 1.2))
    spot("lawn", (5.9, -1.7, 0.06))
    return "A one-story house with a tree on its roof. The trunk rests on the edge of the roof, the branches lie across the shingles, and broken shingles are on the lawn."


def storm_roof():
    ef, er, zf, zr = house(skip=((6.0, 0.3, 0.8, 0.13), (7.3, 0.52, 0.42, 0.07), (4.0, 0.62, 0.36, 0.06)), sky="suburban_field_01", rot=0.6, exposure=0.1)
    lawn()
    rnd = random.Random(8)
    # Shingles that came off, hail in the grass, and dents along the gutter
    for i in range(9):
        s = plain(f"shingle{i % 4}", (0.1, 0.1, 0.1), 0.95)
        box((0.3, 0.29, 0.006), (rnd.uniform(5.0, 7.6), rnd.uniform(-2.6, -0.9), 0.06 + 0.004 * i), s, rot=(rnd.uniform(-0.08, 0.08), rnd.uniform(-0.08, 0.08), rnd.uniform(0, 3)))
    ice = plain("hail", (0.8, 0.84, 0.88), 0.25, coat=0.6)
    for _ in range(240):
        r = rnd.uniform(0.008, 0.017)
        x, y = rnd.uniform(2.5, 9.5), rnd.uniform(-5.4, -0.5)
        z = 0.06 + r * 0.6 if y < -0.9 or not 3.7 < x < 5.3 else 0.06 + r
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, z), segments=12, ring_count=8)
        bpy.context.object.data.materials.append(ice)
    dent = plain("dent", (0.33, 0.33, 0.33), 0.5, 0.1)
    for _ in range(26):
        s = rnd.uniform(0.007, 0.013)
        o = cyl(s, 0.0016, (rnd.uniform(4.0, 9.2), ef - 0.012 - 0.1156, zf - 0.135 + rnd.uniform(0.062, 0.095)), dent, (PI2, 0, 0), verts=20)
        o.scale = (1, 0.75, 1)
    model("outdoor_table_chair_set_01", (7.75, -2.4, 0.0), 0.5, longest=1.8)
    blades(1, 11, -6.4, -0.5, 190000, lambda x, y: not (3.7 < x < 5.3 and y > -0.95))
    sun((-0.45, 0.75, -0.75), 2.6, 3)
    camera((5.5, -7.9, 1.75), (6.05, 0.3, 1.92), 30)
    a = math.atan2(zr - zf, er - ef)
    ln = math.hypot(er - ef, zr - zf)

    def on_roof(x, t):
        return (x, ef + math.cos(a) * ln * t, zf + math.sin(a) * ln * t + 0.03)

    spot("missing", on_roof(6.0, 0.3))
    spot("ridge", on_roof(5.0, 0.97))
    spot("gutter", (8.0, ef - 0.12, zf - 0.07))
    spot("downspout", (8.72, -0.08, 1.4))
    spot("lawn", (5.6, -1.5, 0.08))
    spot("furniture", (7.75, -2.4, 0.72))
    spot("window", (7.1, 0, 1.6))
    return "The front of a one-story house after a hailstorm. Patches of shingles are missing from the roof, some lie on the lawn between hailstones, and the gutter has small dents."


def mold_wall():
    start("lebombo", 0.5, 1.6, exposure=0.6)
    dark = (0.018, 0.024, 0.017)
    paint = masked("moldy-wall", (0.62, 0.6, 0.53), dark, [(-0.35, 0, 0.05, 0.62, 1, 0.42), (0.35, 0, 0.0, 0.4, 1, 0.24)], 0.5, 3.0, 0.4, 0.86, speckle=26)
    box((7, 0.013, 2.6), (0.5, 0.0065, 0), paint)
    back = plain("base-line", (0.5, 0.47, 0.4), 0.9)
    box((1.9, 0.002, 0.125), (-0.12, -0.001, 0), masked("moldy-low", (0.5, 0.47, 0.4), dark, [(-0.3, 0, 0.0, 0.7, 1, 0.3)], 0.5, 3, 0.4, 0.9, speckle=24))
    del back
    baseboard((4, 0), (0.84, 0), trim(), 0.13)
    baseboard((-1.08, 0), (-2, 0), trim(), 0.13)
    box((8, 5, 0.05), (0, -2.4, -0.05), surface("laminate_floor_02", 2.2))
    b = baseboard((0, 0), (1.35, 0), trim(), 0.13)
    b.location, b.rotation_euler = (0.1, -0.46, 0.0165), (PI2, 0, 0.05)
    cabinet(0.75, 0.78, 0.5, (1.55, -0.255, 0.1), plain("vanity", (0.36, 0.42, 0.45), 0.4), doors=2)
    box((0.75, 0.44, 0.1), (1.55, -0.23, 0), plain("kick", (0.2, 0.2, 0.2), 0.6))
    box((0.79, 0.54, 0.03), (1.55, -0.265, 0.88), plain("vanity-top", (0.75, 0.74, 0.71), 0.2), 0.005)
    # Plastic along the left side, taped to the wall and the floor
    sheet(1.7, 2.3, (-1.55, -0.86, 0.0), film(opacity=0.45), (PI2, 0, PI2), 0.02, 7)
    box((0.004, 1.7, 0.05), (-1.55, -0.86, 2.28), blue_tape())
    dehumidifier((-0.98, -0.62, 0), R(35))
    m = moisture_meter((0.42, -0.72, 0), (0, 0, 0.4))
    m.scale = (1.3,) * 3
    model("garden_gloves_01", (0.75, -0.78, 0), 0.6, longest=0.27)
    decal((0.12, 0.09), (0.55, -0.0015, 0.62), papers.tag("mold-tag", "A  27"), (PI2, 0, 0))
    box((0.09, 0.002, 0.03), (0.55, -0.003, 0.65), blue_tape(), rot=(0, 0.04, 0))
    area((-1.0, -2.0, 1.9), (0, 0, 0.4), 0.8, 44, (0.97, 0.98, 1))
    area((1.6, -2.2, 1.7), (0.6, 0, 0.4), 0.8, 14, (1, 0.9, 0.8))
    camera((0.2, -3.15, 1.25), (0.15, -0.1, 0.55), 28, 14)
    spot("growth", (-0.35, 0, 0.27))
    spot("behind-trim", (0.35, 0, 0.09))
    spot("tag", (0.7, 0, 0.62))
    spot("cabinet", (1.4, -0.5, 0.5))
    spot("dehumidifier", (-0.95, -0.75, 0.66))
    spot("tools", (0.42, -0.72, 0.03))
    return ("A wall with the baseboard taken off. Dark mold spots cover the bottom of the wall next to a bathroom cabinet. "
            "A dehumidifier, a moisture meter, gloves, and a sheet of plastic are set up around it.")


def water_sources():
    start(OUT, 0.7, 2.2, exposure=0.4)
    paint = wall_paint("bath", (0.56, 0.62, 0.62))
    shell(4.6, 3.0, 2.5, paint, surface("interior_tiles", 1.8), None, None, 1.5)
    box((4.8, 0.1, 2.5), (2.3, 3.05, 0), paint)
    baseboard((4.6, 3.0), (0, 3.0), trim())
    chrome = plain("chrome", (0.8, 0.8, 0.82), 0.12, 1.0)
    # 1: a sink with open pipes below
    cab = plain("bath-cab", (0.74, 0.74, 0.71), 0.38)
    ply = surface("plywood", 1.0, bright=1.6, sat=0.6)
    for x in (0.46, 1.34):
        box((0.02, 0.5, 0.74), (x, 2.73, 0.1), cab)
    box((0.86, 0.5, 0.018), (0.9, 2.73, 0.1), ply)
    box((0.86, 0.01, 0.74), (0.9, 2.975, 0.1), ply)
    box((0.9, 0.42, 0.1), (0.9, 2.77, 0), cab)
    box((0.94, 0.54, 0.03), (0.9, 2.715, 0.84), plain("bath-top", (0.75, 0.74, 0.71), 0.2), 0.005)
    box((0.46, 0.33, 0.13), (0.9, 2.7, 0.72), plain("china-white", (0.8, 0.8, 0.78), 0.12, coat=0.7), 0.04)
    box((0.44, 0.3, 0.004), (0.9, 2.69, 0.869), plain("basin", (0.62, 0.63, 0.63), 0.1, coat=0.8), 0.001)
    tube([(0.9, 2.9, 0.87), (0.9, 2.9, 1.02), (0.9, 2.83, 1.08), (0.9, 2.76, 1.02)], 0.012, chrome)
    pvc = plain("pvc", (0.8, 0.8, 0.77), 0.35)
    tube([(0.9, 2.7, 0.72), (0.9, 2.7, 0.52), (0.93, 2.75, 0.45), (0.96, 2.82, 0.52), (0.97, 2.9, 0.56), (0.97, 2.97, 0.56)], 0.018, pvc)
    braid = plain("braid", (0.5, 0.5, 0.52), 0.35, 0.9)
    for x, dx in ((0.68, 0.12), (1.12, -0.12)):
        cyl(0.011, 0.06, (x, 2.94, 0.42), chrome, (PI2, 0, 0))
        cyl(0.016, 0.04, (x, 2.9, 0.425), chrome)
        tube([(x, 2.9, 0.445), (x + dx * 0.1, 2.87, 0.58), (x + dx * 0.8, 2.9, 0.74), (x + dx, 2.91, 0.84)], 0.0065, braid)
    # 2: a washing machine, with its drain hose in the wall box
    washer((2.05, 2.62, 0))
    box((0.24, 0.02, 0.18), (2.05, 2.99, 1.12), plain("wall-box", (0.72, 0.72, 0.7), 0.4), 0.004)
    tube([(2.12, 2.93, 0.72), (2.14, 2.95, 1.0), (2.12, 2.95, 1.24), (2.08, 2.965, 1.24), (2.07, 2.97, 1.17)], 0.014, plain("hose-grey", (0.28, 0.28, 0.29), 0.5))
    for x, c in ((1.99, (0.5, 0.03, 0.03)), (2.02, (0.03, 0.08, 0.4))):
        tube([(x, 2.975, 1.2), (x - 0.02, 2.94, 1.1), (x - 0.03, 2.94, 0.8), (x - 0.02, 2.93, 0.7)], 0.009, plain(f"feed{c}", c, 0.5))
    # 3: a toilet, and a floor drain
    toilet((3.35, 2.98, 0))
    cyl(0.011, 0.05, (3.1, 2.96, 0.2), chrome, (PI2, 0, 0))
    tube([(3.1, 2.93, 0.21), (3.12, 2.92, 0.33), (3.19, 2.9, 0.42)], 0.0065, braid)
    steel = plain("grate", (0.35, 0.35, 0.35), 0.4, 0.9)
    cyl(0.075, 0.004, (2.75, 1.75, 0.002), steel, bevel=0.001)
    for i in range(-2, 3):
        box((0.008, 0.1 - abs(i) * 0.02, 0.001), (2.75 + i * 0.022, 1.75, 0.0036), plain("drain-dark", (0.01, 0.01, 0.01), 0.7))
    model("plunger", (3.85, 2.75, 0), 0, height=0.45)
    area((2.3, -0.2, 2.3), (2.3, 2.6, 0.6), 1.8, 120, (1, 0.96, 0.9))
    wall_picture(3.35, 3.0, 1.45, 0.5)
    box((0.62, 0.018, 0.78), (0.9, 2.99, 1.2), plain("mirror-frame", (0.12, 0.09, 0.06), 0.4), 0.004)
    box((0.56, 0.004, 0.72), (0.9, 2.979, 1.23), plain("mirror", (0.85, 0.87, 0.88), 0.02, 1.0))
    camera((2.35, -0.95, 1.42), (2.3, 2.7, 0.78), 27)
    spot("supply-line", (0.7, 2.85, 0.58))
    spot("washer-drain", (2.05, 2.32, 0.43))
    spot("toilet-bowl", (3.5, 2.45, 0.4))
    spot("toilet-tank", (3.2, 2.77, 0.7))
    spot("floor-drain", (2.75, 1.75, 0.01))
    return "A bathroom with laundry: an open sink cabinet with its supply lines, a washing machine with a drain hose, a toilet, and a drain in the tile floor."


def rental_room():
    start(OUT, 0.8, 0.9, exposure=0.3)
    paint = wall_paint("rental", (0.66, 0.64, 0.58), [(3.55, 3.8, 1.5, 0.55, 1.0), (3.5, 3.8, 2.5, 0.8, 0.5)])
    ceil = wall_paint("rental-ceiling", (0.8, 0.79, 0.77), [(3.5, 3.4, 2.5, 0.7, 0.7)])
    shell(5.0, 3.8, 2.5, paint, surface("laminate_floor_03", 2.2, wet=puddle((3.45, 2.75), 0.4, 0.5, 0.05)), (1.0, 0.7, 2.7, 2.15), ceil)
    box((5.2, 0.1, 2.5), (2.5, 3.85, 0), paint)
    baseboard((5.0, 3.8), (0, 3.8), trim())
    wood = surface("american_walnut_veneer", 1.2, bright=0.9)
    linen = surface("cotton_jersey", 0.5, tint=(0.8, 0.79, 0.76), tint_fac=0.85)
    box((1.4, 0.06, 0.95), (1.35, 3.75, 0), wood, 0.01)
    box((1.36, 1.95, 0.26), (1.35, 2.74, 0.06), wood, 0.01)
    for x in (0.74, 1.96):
        for y in (1.86, 3.6):
            box((0.07, 0.07, 0.062), (x, y, 0), wood, 0.004)
    soft((1.38, 1.96, 0.24), (1.35, 2.74, 0.3), linen, 0.06, 0.02)
    soft((1.56, 1.45, 0.12), (1.35, 2.5, 0.47), surface("rough_linen", 0.5, tint=(0.35, 0.16, 0.1), tint_fac=0.7), 0.05, 0.08)
    for x in (1.02, 1.68):
        pillow(0.6, 0.42, 0.17, (x, 3.42, 0.72), linen, (0.62, 0, 0.03))
    # Desk under the leak
    t = model("wooden_table_02", (3.45, 3.3, 0), 0, width=1.25)
    t.scale.z *= 0.74 / tops("wooden_table_02")
    laptop((3.4, 3.2, 0.74), 0.1)
    model("desk_lamp_arm_01", (3.88, 3.42, 0.74), -0.6, height=0.5)
    model("book_encyclopedia_set_01", (3.05, 3.45, 0.74), 0.0, width=0.35)
    model("dining_chair_02", (3.4, 2.55, 0), 3.0, height=0.9)
    moving_box((0.42, 0.34, 0.32), (4.35, 2.75, 0), 0.25, wet=0.12)
    model("vintage_suitcase", (4.55, 3.35, 0), -0.3, height=0.5)
    floor_lamp((2.42, 3.5, 0))
    wall_picture(1.35, 3.8, 1.4, 0.7)
    camera((2.75, -0.95, 1.5), (2.55, 3.2, 1.0), 24)
    spot("ceiling", (3.55, 3.2, 2.5))
    spot("wall", (3.55, 3.8, 1.75))
    spot("floor", (3.05, 2.6, 0))
    spot("bed", (1.35, 2.2, 0.6))
    spot("electronics", (3.4, 3.15, 0.85))
    spot("boxes", (4.35, 2.6, 0.3))
    return ("A small rented room after a leak from above. Water has stained the ceiling and the wall behind a desk with a laptop and books. "
            "The floor and a cardboard box are wet. A made bed is on the dry side.")


def cabinet_mismatch():
    start(OUT, 0.9, 2.6, exposure=0.75)
    paint = wall_paint("match-wall", (0.58, 0.62, 0.62))
    old, new = plain("cab-old", (0.62, 0.53, 0.37), 0.42), plain("cab-new", (0.76, 0.76, 0.74), 0.32)
    d, h = 3.2, 2.5
    shell(5.0, d, h, paint, surface("laminate_floor_03", 2.2), None)
    wall_with_opening(5.2, h, 0.12, (-0.1, d + 0.06, 0), 0, paint, (2.0, 1.12, 3.1, 2.02))
    window(2.0, 1.12, 3.1, 2.02, (-0.1, d + 0.06, 0), 0, trim(), (2, 1))
    area((2.45, d + 0.4, 1.8), (2.4, 0.8, 0.2), 1.0, 85, (0.92, 0.96, 1.0), 0.85)
    y = d - 0.3
    knob = plain("knob-old", (0.55, 0.4, 0.16), 0.3, 0.9)
    for x, w, m, k in ((0.62, 0.7, old, knob), (1.35, 0.74, old, knob), (2.13, 0.8, new, None), (2.95, 0.82, new, None), (3.74, 0.74, old, knob), (4.49, 0.74, old, knob)):
        cabinet(w, 0.76, 0.58, (x, y, 0.1), m, doors=2, drawer=True, knob=k)
    box((4.6, 0.5, 0.1), (2.56, y + 0.03, 0), plain("kick", (0.25, 0.25, 0.24), 0.6))
    box((4.64, 0.63, 0.035), (2.56, y - 0.01, 0.86), surface("granite_tile", 1.4, bright=0.75), 0.005)
    steel, chrome = plain("stainless", (0.6, 0.6, 0.61), 0.3, 1.0), plain("chrome", (0.8, 0.8, 0.82), 0.12, 1.0)
    box((0.62, 0.42, 0.004), (2.45, y - 0.01, 0.894), steel, 0.001)
    tube([(2.45, y + 0.24, 0.895), (2.45, y + 0.24, 1.17), (2.45, y + 0.17, 1.25), (2.45, y + 0.08, 1.2), (2.45, y + 0.07, 1.13)], 0.012, chrome)
    for x, w in ((0.62, 0.7), (1.35, 0.74), (3.74, 0.74), (4.49, 0.74)):
        cabinet(w, 0.8, 0.32, (x, d - 0.16, 1.42), old, doors=2, knob=knob)
    # An old door that came off, swollen at the bottom, leaning on the new cabinets
    g = cabinet(0.4, 0.58, 0.02, (0, 0, 0), masked("door-swollen", (0.62, 0.53, 0.37), (0.2, 0.13, 0.07), [(3.55, y - 0.4, 0.0, 0.4, 1, 0.16)], 0.3, 6, 0.4, 0.8, rough=0.45), knob=knob)
    g.location, g.rotation_euler = (3.5, y - 0.46, 0.002), (R(-12), 0, 0)
    model("potted_plant_04", (3.3, d - 0.25, 0.895), 0.3, height=0.2)
    model("vintage_electric_kettle", (1.3, y, 0.895), 0.5, height=0.22)
    model("wooden_cutting_board", (4.1, y + 0.02, 0.895), 0.2, longest=0.4)
    area((1.2, -0.4, 2.2), (2.6, 3.0, 0.9), 1.4, 52, (1, 0.96, 0.9))
    camera((2.6, -1.3, 1.42), (2.55, 3.0, 1.0), 27)
    spot("replaced", (2.13, y - 0.31, 0.6))
    spot("old-base", (1.35, y - 0.31, 0.6))
    spot("uppers", (3.74, d - 0.34, 1.85))
    spot("door", (3.5, y - 0.47, 0.35))
    spot("counter", (4.35, y - 0.2, 0.9))
    spot("handles", (2.95, y - 0.33, 0.78))
    return ("A kitchen where two base cabinets under the sink were replaced. The new ones are white with black handles, and the older cabinets around and above them are cream with brass handles. "
            "An old door with a swollen bottom edge leans against the cabinets.")


def _open_wall_run(x0, x1, y, h, seed=0):
    """Bare studs along a back wall whose room side is at `y`."""
    pine = surface("coated_pine", 1.2, bright=1.1)
    studs(x0, x1, y + 0.05, h, pine)
    box((x1 - x0, 0.013, h), ((x0 + x1) / 2, y + 0.105, 0), surface("oriented_strand_board", 1.2, bright=0.9))
    return [x0 + 0.406 * i for i in range(int((x1 - x0) / 0.406) + 1)]


def _outlet_box(x, y, z, cable):
    blue = plain("e-box", (0.03, 0.12, 0.45), 0.5)
    for p in (((0.056, 0.06, 0.004), (x, y + 0.03, z - 0.05)), ((0.056, 0.06, 0.004), (x, y + 0.03, z + 0.046)), ((0.004, 0.06, 0.1), (x - 0.028, y + 0.03, z - 0.05)), ((0.004, 0.06, 0.1), (x + 0.028, y + 0.03, z - 0.05)), ((0.056, 0.004, 0.1), (x, y + 0.058, z - 0.05))):
        box(p[0], p[1], blue)
    for dx, c in ((-0.012, (0.02, 0.02, 0.02)), (0.0, (0.8, 0.8, 0.78)), (0.012, (0.6, 0.3, 0.12))):
        tube([(x + dx * 0.3, y + 0.05, z + 0.03), (x + dx, y + 0.02, z + 0.012), (x + dx * 1.4, y - 0.015, z - 0.012)], 0.0014, plain(f"wire{dx}", c, 0.4))


def trades_room():
    start(OUT, 0.9, 2.2, exposure=0.35)
    paint = wall_paint("fresh", (0.6, 0.65, 0.62))
    shell(5.4, 4.0, 2.6, wall_paint("light", (0.66, 0.65, 0.6)), surface("oriented_strand_board", 1.22, bright=0.95), (1.1, 0.8, 2.7, 2.2))
    xs = _open_wall_run(0.0, 1.9, 4.0, 2.6)
    # Plumbing and wiring in the open part
    cu, pvc = plain("copper", (0.72, 0.32, 0.16), 0.28, 1.0), plain("pvc", (0.8, 0.8, 0.77), 0.35)
    for x in (xs[1] + 0.12, xs[1] + 0.27):
        tube([(x, 4.045, 0), (x, 4.045, 0.55), (x, 3.93, 0.55)], 0.011, cu, False)
        cyl(0.016, 0.03, (x, 3.94, 0.55), cu, (PI2, 0, 0))
    tube([(xs[2] + 0.2, 4.05, 0), (xs[2] + 0.2, 4.05, 2.6)], 0.028, pvc, False)
    yellow = plain("cable-yellow", (0.75, 0.55, 0.05), 0.5)
    for x, z in ((xs[3] + 0.06, 1.12), (xs[0] + 0.32, 1.12)):
        _outlet_box(x, 4.0, z, yellow)
        tube([(x, 4.045, z + 0.05), (x + 0.02, 4.05, z + 0.3), (x + 0.015, 4.05, 2.0), (x + 0.015, 4.05, 2.6)], 0.006, yellow)
    # Taped drywall, then painted wall
    new, mud = plain("drywall", (0.55, 0.53, 0.5), 0.9), plain("mud", (0.80, 0.79, 0.76), 0.85, bump=0.4, bump_scale=25)
    box((1.55, 0.1, 2.6), (2.675, 4.05, 0), new)
    for x in (2.05, 3.27):
        box((0.2, 0.002, 2.6), (x, 3.999, 0), mud, 0.001)
    box((1.55, 0.002, 0.2), (2.675, 3.998, 1.2), mud, 0.001)
    for x in (2.45, 2.85):
        for z in (0.35, 0.75, 1.7, 2.1):
            cyl(0.035, 0.003, (x + random.uniform(-0.01, 0.01), 3.998, z), mud, (PI2, 0, 0))
    box((2.05, 0.1, 2.6), (4.475, 4.05, 0), paint)
    # Tile started on the floor at the right, with boxes of tile
    tile = plain("floor-tile", (0.5, 0.52, 0.52), 0.25, coat=0.4)
    for i in range(6):
        for j in range(3 if i > 1 else 2):
            box((0.298, 0.298, 0.01), (5.24 - i * 0.302, 3.84 - j * 0.302, 0), tile, 0.001)
    for i in range(3):
        moving_box((0.33, 0.32, 0.1), (4.85, 2.35, i * 0.1), 0.06 * i)
    model("wooden_ladder", (3.0, 3.35, 0), 0.35, height=1.65)
    model("metal_toolbox", (1.35, 3.0, 0), 0.2, width=0.52)
    can = plain("paint-can", (0.6, 0.6, 0.61), 0.3, 0.9)
    for x, y in ((3.85, 3.35), (4.08, 3.2)):
        cyl(0.085, 0.19, (x, y, 0.095), can, bevel=0.003)
        cyl(0.088, 0.012, (x, y, 0.188), can, bevel=0.003)
    b = plain("bucket", (0.78, 0.77, 0.73), 0.45)
    cyl(0.135, 0.36, (2.2, 3.7, 0.18), b, radius2=0.15, bevel=0.004)
    cyl(0.158, 0.03, (2.2, 3.7, 0.365), b, bevel=0.006)
    c = plain("cable", (0.75, 0.33, 0.03), 0.5)
    tube([(0.6, 2.7, 0.01), (0.9, 2.5, 0.01), (1.3, 2.6, 0.01), (1.7, 2.35, 0.01), (2.2, 2.5, 0.01)], 0.006, c)
    camera((2.75, -1.15, 1.5), (2.7, 3.6, 0.98), 25)
    spot("plumbing", (xs[1] + 0.2, 3.95, 0.55))
    spot("electrical", (xs[3] + 0.2, 4.0, 1.12))
    spot("drywall", (2.6, 4.0, 1.7))
    spot("paint", (4.3, 4.0, 1.6))
    spot("tile", (4.6, 3.6, 0.01))
    return ("One room with the work of five trades: pipes and wires in open studs on the left, taped drywall in the middle, a painted wall on the right, "
            "and floor tile that has been started. Tools, paint cans, and boxes of tile stand around.")


def code_work():
    start(OUT, 0.9, 2.2, exposure=0.35)
    paint = wall_paint("code-paint", (0.64, 0.62, 0.55))
    shell(4.6, 3.4, 2.5, paint, surface("oriented_strand_board", 1.22, bright=0.95), (0.7, 0.8, 2.3, 2.15))
    xs = _open_wall_run(0.0, 3.3, 3.4, 2.5)
    box((1.35, 0.1, 2.5), (3.95, 3.45, 0), paint)
    baseboard((4.6, 3.4), (3.32, 3.4), trim())
    yellow = plain("cable-yellow", (0.75, 0.55, 0.05), 0.5)
    for i in (1, 3, 5):
        x = xs[i] + 0.05
        _outlet_box(x, 3.4, 1.12, yellow)
        tube([(x, 3.445, 1.17), (x + 0.02, 3.45, 1.5), (x + 0.015, 3.45, 2.0), (x + 0.015, 3.45, 2.5)], 0.006, yellow)
    for i in (0, 6, 7):
        insulation(xs[i] + 0.02, xs[i + 1] - 0.02, 0.04, 2.46, 3.45)
    # Cards fixed to the studs with tape
    px, cx = xs[4], xs[2]
    for x, im, z, a in ((px, forms.permit_card(), 1.62, 0.02), (cx, forms.correction_notice(), 1.62, -0.03)):
        box((0.27, 0.003, 0.35), (x, 3.398, z - 0.175), plain("card-back", (0.8, 0.78, 0.7), 0.8), rot=(0, a, 0))
        decal((0.26, 0.336), (x, 3.3955, z), im, (PI2, a, 0))
        box((0.1, 0.002, 0.03), (x, 3.394, z + 0.152), blue_tape(), rot=(0, a, 0))
    # Smoke alarm on the wall that stayed
    wh = plain("alarm", (0.82, 0.82, 0.8), 0.4)
    cyl(0.068, 0.036, (3.9, 3.382, 2.25), wh, (PI2, 0, 0), bevel=0.008)
    cyl(0.028, 0.004, (3.9, 3.363, 2.25), plain("alarm-grey", (0.5, 0.5, 0.5), 0.5), (PI2, 0, 0))
    t = model("wooden_table_02", (3.35, 2.1, 0), 0.12, width=1.15)
    t.scale.z *= 0.76 / tops("wooden_table_02")
    paper((0.216, 0.279), (3.2, 2.0, 0.7603), forms.change_order(), 0.2)
    folder((3.62, 2.12, 0.76), 0.1)
    pen((3.42, 1.92, 0.76), 0.9)
    model("metal_toolbox", (1.75, 2.75, 0), 0.25, width=0.52)
    model("Drill_01", (2.35, 2.65, 0), 1.2, width=0.2)
    roll = plain("cable-roll", (0.75, 0.55, 0.05), 0.5)
    for i in range(5):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.13 + 0.012 * (i % 3), minor_radius=0.006, location=(1.05, 2.55, 0.008 + i * 0.011))
        bpy.context.object.data.materials.append(roll)
    camera((2.35, -0.75, 1.5), (2.2, 3.2, 1.17), 28)
    spot("notice", (cx - 0.2, 3.39, 1.62))
    spot("permit", (px + 0.2, 3.39, 1.62))
    spot("outlet", (xs[3] + 0.17, 3.4, 1.12))
    spot("alarm", (3.9, 3.36, 2.25))
    spot("papers", (3.2, 2.0, 0.765))
    spot("undamaged", (4.1, 3.4, 1.2))
    return ("An open wall during a repair. A sample building permit and a correction notice from an inspector are taped to the studs above new electrical boxes. "
            "A smoke alarm is on the finished wall, and paperwork lies on a table.")


SCENES = {
    "frozen-pipe": frozen_pipe,
    "ceiling-leak": ceiling_leak,
    "drain-backup": drain_backup,
    "kitchen-fire": kitchen_fire,
    "fallen-tree": fallen_tree,
    "storm-roof": storm_roof,
    "mold-wall": mold_wall,
    "water-sources": water_sources,
    "rental-room": rental_room,
    "cabinet-mismatch": cabinet_mismatch,
    "trades-room": trades_room,
    "code-work": code_work,
}
