"""Every guide illustration as a Blender scene.

  blender -b --factory-startup --disable-autoexec -P scenes.py -- <cache-dir> <render-dir> [scene ...] [--draft] [--anchors]

Each scene writes <name>.png and <name>.json (label anchor points);
compose.mjs turns those into the published JPEGs.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import kit as k  # noqa: E402
from kit import bpy, box, cyl, pipe, plain, tex, tiles, light, ph, studs, carton, base, wallcab, move, Group  # noqa: E402

SCENES = {}
DRAFT = "--draft" in sys.argv


def scene(f):
    SCENES[f.__name__] = f
    return f


def render(name, *a, **kw):
    if DRAFT:
        kw["samples"], kw["res"] = 16, tuple(int(r * .4) for r in kw.get("res", (1500, 1000)))
    kw.setdefault("res", (1500, 1000))
    k.shoot(name, *a, **kw)


def planks(kind="laminate_floor_02", **kw):
    return tex(kind, 72, **kw)


def room(w, d, h=96, floor=None, wall="#dfe3e4", left=True, base_h=4.5, right=False, t=4):
    """A room corner: floor slab, back wall and side walls, with baseboard."""
    wm, trim = k.wall_paint(wall), k.white_paint()
    box(-t if left else 0, -d, -3, w + (t if left else 0) + (t if right else 0), d + t, 3, floor or planks(), .05)
    box(-t if left else 0, 0, 0, w + (t if left else 0) + (t if right else 0), t, h, wm, .05)
    if base_h:
        box(0, -.6, 0, w, .6, base_h, trim, .1)
    for on, x, bx in ((left, -t, 0), (right, w, w - .6)):
        if on:
            box(x, -d, 0, t, d, h, wm, .05)
            if base_h:
                box(bx, -d, 0, .6, d, base_h, trim, .1)


def rug(x, y, w, d, color, name="rough_linen"):
    box(x, y, 0, w, d, .4, tex(name, 30, tint=color, tint_f=.85), .15)


def blanket(x, y, z, w, d, h, color="#4f6f9f"):
    """A moving blanket wrapped round a piece of furniture, held with tape."""
    m = tex("poly_wool_herringbone", 14, tint=color, tint_f=.72, bump=.9)
    n = max(4, int(h / 2))
    o = k.loft([(x, y, z + h * i / n, w / 2 + .35 * (i % 3 - 1), d / 2 + .3 * ((i + 1) % 3 - 1), 16) for i in range(n + 1)], m, n=120, subsurf=1)
    t = bpy.data.textures.new("folds", "CLOUDS")
    t.noise_scale = .11
    dm = o.modifiers.new("folds", "DISPLACE")
    dm.texture, dm.strength = t, 1.5 * k.IN
    # quilted front: a second pad lapped over the first
    o2 = k.loft([(x + w * .22, y, z + h * (.12 + .88 * i / n) + .5, w * .29 + .2 * (i % 2), d / 2 + 1, 16) for i in range(n + 1)], m, n=120, subsurf=1)
    dm = o2.modifiers.new("folds", "DISPLACE")
    dm.texture, dm.strength = t, 1.2 * k.IN
    for f in (.3, .33, .7, .73):
        k.loft([(x, y, z + h * f - .45, w / 2 + 1.7, d / 2 + 1.9, 14), (x, y, z + h * f + .45, w / 2 + 1.7, d / 2 + 1.9, 14)], plain("#d8dde2", .15, alpha=.45, coat=.6), cap0=False, cap1=False, subsurf=0)


def cartons(rows):
    for r in rows:
        carton(*r[:5], **(r[5] if len(r) > 5 else {}))


SM, MD, LG = (16.4, 12.6, 12.6), (18, 18, 16), (18, 18, 24)


# ------------------------------------------------------------- bathrooms

@scene
def shower_wall_layers():
    k.studio()
    W, H = 96, 84
    studs(0, W, H)
    k.fluff(1.6, 1.6, 13.6, H - 3.2)
    k.fluff(16.9, 1.6, 14.2, H - 3.2)
    box(0, 3.5, 0, W, .5, H, tex("plywood", 60), 0)
    box(30, -.05, 0, 66, .05, H, plain("#cfd8dc", .25, alpha=.38), 0)
    box(37, -.55, 0, W - 37, .5, H, tex("plastered_wall_04", 60, val=1.15), .03)
    for z in range(6, 84, 8):
        for x in (47.9, 63.9, 79.9):
            cyl(x, -.6, z, .28, .06, k.steel(), "y", 16, bevel=0)
    box(56, -.62, 0, W - 56, .07, H, plain("#d9742f", .5, coat=.2), 0)
    box(56, -.66, 40, W - 56, .04, 5, plain("#c4622a", .55), 0)
    box(70, -.78, 0, W - 70, .14, H, tex("plastered_wall", 24, tint="#a9a6a0", tint_f=.6, bump=.6), 0)
    tiles("y", (75, -.78, 0), W - 75, H, 12, 6, plain("#e9edee", .12, coat=.5, vary=.05), "half", bed=False, skip=lambda u, w, i: u < 5 + (i[1] % 2) * 4)
    box(79, -1.03, 0, W - 79, .24, H, plain("#aeb3b4", .9), 0)
    box(-6, -20, -1.5, W + 12, 26, 1.5, k.ply(), .1)
    light(center=(48, 0, 40), span=95)
    render("shower_wall_layers", (14, -210, 62), (48, 0, 43), lens=50, anchors={
        "stud": (16, 0, 58), "ins": (8, 0, 30), "vapor": (33.5, 0, 66), "board": (43, -.6, 20), "mem": (63, -.7, 60), "thin": (74, -.8, 27), "tile": (89, -1.1, 50)})


@scene
def toilet_floor_layers():
    k.studio(z=-13)
    jm = k.lumber()
    for x in (0, 16, 32, 48, 64):
        box(x, -44.4, -12.6, 1.5, 44, 9.25, jm, .08)
    box(0, -46, -12.6, 65.5, 1.5, 9.25, jm, .08)
    box(0, -46, -3.3, 65.5, 46, .75, k.stained(k.ply(), center=(33, -28, -3), radius=9, color="#2a1c12", strength=.9, noise=9), .03)
    box(12, -46, -2.5, 53.5, 46, .25, k.stained(tex("plastered_wall_04", 60, val=1.25), center=(39, -14, -2.3), radius=8, color="#6b5a48", strength=.6), .02)
    box(18, -46, -2.25, 47.5, 46, .12, tex("plastered_wall", 24, tint="#9a978f", tint_f=.6, bump=.8), 0)
    tiles("z", (22, 0, -2.13), 43.5, 46, 12, 12, tex("Marble012", 46, vary=.05, val=1.15, sat=.5, rough=.25), bed=False, t=.38,
          skip=lambda u, w, i: abs(u - 17) < 11 and w < 27)
    box(0, 0, -3.3, 65.5, .5, 34, k.wall_paint("#cfd8d9"), 0)
    box(0, .5, -3.3, 65.5, 3.5, 34, jm, .05)
    box(22, -.6, -1.7, 43.5, .6, 4.5, k.white_paint(), .1)
    cyl(39, -13, -12.6, 2.1, 10.6, plain("#f1f1ee", .35))
    k.loft([(39, -13, -1.95, 2.0, 2.0, 2), (39, -13, -1.95, 3.5, 3.5, 2), (39, -13, -1.6, 3.5, 3.5, 2), (39, -13, -1.6, 2.0, 2.0, 2), (39, -13, -2.05, 1.95, 1.95, 2)], plain("#3d6fb0", .35), cap0=False, cap1=False, subsurf=0)
    for dx in (-3, 3):
        cyl(39 + dx, -13, -1.6, .14, 2.2, plain("#caa44a", .3, 1), seg=16)
    bpy.ops.mesh.primitive_torus_add(major_radius=2.65 * k.IN, minor_radius=.62 * k.IN, major_segments=64, minor_segments=20, location=k.v(39, -13, 1.6))
    bpy.context.object.data.materials.append(plain("#c98a2b", .35, coat=.3))
    bpy.ops.object.shade_smooth()
    k.toilet(39, -1, 9)
    pipe([(27, 0, 4), (27, -2.6, 4)], .35, k.chrome())
    cyl(27, -3.4, 4, .8, 1.3, k.chrome(), "y")
    light(center=(33, -22, 0), span=80)
    render("toilet_floor_layers", (-46, -136, 58), (33, -20, 4), lens=50, res=(1500, 1100), anchors={
        "joist": (24, -46, -8), "ply": (5, -30, -2.55), "under": (14.5, -36, -2.2), "thin": (20, -41, -2.1), "tile": (55, -36, -1.7), "flange": (35.7, -14, -1.7), "wax": (42, -13.5, 1.6), "toilet": (45, -26, 20)})


def side_wall_trim(y, **kw):
    with Group() as g:
        k.shower_trim(y, 0, **kw)
    move(g.objs, rz=90)


@scene
def tub_alcove_dimensions():
    k.studio()
    fl = tex("Marble012", 46, vary=.04, val=1.1, sat=.4, rough=.3)
    box(-4, -62, -3, 68, 66, 3, k.ply(), .05)
    tiles("z", (0, -30, 0), 64, 32, 12, 12, fl)
    box(-4, 0, 0, 68, 4, 96, k.wall_paint("#d5dcdc"), .05)
    box(-4, -62, 0, 4, 62, 96, k.wall_paint("#d5dcdc"), .05)
    box(60, -31, 0, 4, 31, 20, k.wall_paint("#d5dcdc"), .05)
    tw = plain("#f1f3f2", .1, coat=.5, vary=.04)
    tiles("y", (0, 0, 18), 60, 72, 12, 6, tw, "half", grout="#a9b2b3")
    tiles("x+", (0, 0, 18), 30, 72, 12, 6, tw, "half", grout="#a9b2b3")
    k.tub(0.4, -.4, 0, 59.2, 29.8)
    side_wall_trim(-15, zv=44, zh=80, spout=25)
    light(center=(30, -20, 45), span=95)
    render("tub_alcove_dimensions", (112, -190, 84), (27, -14, 44), lens=52, res=(1500, 1150), anchors={
        "bl": (0, -1, 90), "br": (60, -1, 90), "sl": (1, -30, 90), "tb": (60, -1, 18), "wall": (32, 0, 58), "side": (0, -15, 66), "end": (62, -18, 20), "tub": (32, -29, 12), "valve": (3, -15, 44)})


def bathroom():
    """The 98 x 62 in bathroom: tub on the left, toilet, vanity on the right."""
    k.studio()
    W, D = 98, 62
    box(-4, -D, -3, W + 4, D + 4, 3, k.ply(), .05)
    tiles("z", (30, 0, 0), W - 30, D, 24, 12, tex("plastered_wall_04", 60, val=1.35, vary=.04, rough=.35), "third", grout="#8f9496")
    wp = k.wall_paint("#c9d6d6")
    box(-4, 0, 0, W + 4, 4, 92, wp, .05)
    box(-4, -D, 0, 4, D, 92, wp, .05)
    tw = plain("#f3f4f2", .1, coat=.5, vary=.04)
    tiles("y", (0, 0, 18), 31, 66, 12, 4, tw, "half", grout="#a9b2b3")
    tiles("x+", (0, 0, 18), 60, 66, 12, 4, tw, "half", grout="#a9b2b3")
    with Group() as g:
        k.tub(0, 0, 0, 60, 30)
    move(g.objs, rz=-90)            # drain end at the back wall, under the shower trim
    move(g.objs, dy=-.4, dx=30.4)
    k.shower_trim(15, -.4, 44, 78, spout=25)
    box(31.5, -.6, 0, W - 31.5, .6, 5, k.white_paint(), .1)
    k.toilet(47, -.8)
    pipe([(37, 0, 6), (37, -3, 6), (39.5, -5, 14)], .22, k.chrome(), 1)
    vx = 64
    base(vx, 30, mat=plain("#4b5c69", .42), end=True)
    k.counter(vx - .5, 31, tex("Marble012", 40, val=1.2, sat=.2, rough=.12), sink=None)
    k.loft([(vx + 15, -13, 36.05, 8.6, 6.6, 2.2), (vx + 15, -13, 36.6, 8.4, 6.4, 2.2), (vx + 15, -13, 36.6, 7.4, 5.5, 2.2), (vx + 15, -13, 36.1, 6, 4.2, 2.2)], k.ceramic(), cap0=False)
    k.faucet(vx + 15, -4, 36, 6, 5)
    box(vx + 2, -1, 45, 26, 1, 32, plain("#30353a", .4), .1)
    box(vx + 3, -1.1, 46, 24, .2, 30, plain("#dfe7ea", .03, 1), 0)
    box(vx + 4, -3, 81, 22, 3, 1.6, plain("#30353a", .4), .1)
    for i in range(3):
        cyl(vx + 8 + i * 7, -3.4, 82, 2, 4.4, plain("#fff3df", .4, emit=1.6), r2=2.4)
    box(94, -.4, 46, 2.8, .4, 4.6, k.white_paint(), .1)
    pipe([(57, -.4, 60), (57, -3, 60), (77, -3, 60)], .01, k.chrome())


@scene
def bathroom_scope():
    bathroom()
    light(center=(48, -25, 38), span=100)
    render("bathroom_scope", (132, -196, 142), (46, -24, 36), lens=45, res=(1500, 1150), anchors={
        "tub": (22, -40, 18), "tile": (0, -34, 62), "valve": (15, -1, 46), "floor": (52, -52, .4), "toilet": (47, -20, 17), "vanity": (79, -24, 18), "mirror": (74, -1, 66), "light": (72, -4, 85), "paint": (46, 0, 72), "gfci": (95.4, -.5, 49), "base": (96, -.8, 3)})


@scene
def tile_patterns():
    k.studio(z=0)
    cut = plain("#6f9fe8", .2, coat=.4, vary=.05)
    pats = (("grid", 12, 12), ("half", 12, 6), ("diagonal", 12, 12), ("herringbone", 12, 4))
    for i, (p, tw, th) in enumerate(pats):
        x = i * 54
        box(x - 1.2, 0, .1, 47.4, 1.2, 47.4, k.ply(), .1)
        tiles("y", (x, 0, 1.3), 45, 45, tw, th, plain("#eceae5", .15, coat=.4, vary=.04), p, grout="#9ba1a5", gap=.22,
              alt=lambda u, v, i, c: cut if c else None)
    light(center=(108, 0, 28), span=130)
    render("tile_patterns", (103, -420, 60), (103, 0, 22), lens=68, res=(1600, 560), anchors={f"p{i}": (i * 54 + 22.5, -.4, 0) for i in range(4)})


@scene
def tile_mismatch():
    """New tile around the valve, on the short plumbing wall at the drain end of the tub."""
    k.studio()
    old = tex("plastered_wall", 30, tint="#d8c7a2", tint_f=.75, vary=.07, rough=.32)
    new = plain("#efeee9", .1, coat=.5, vary=.02)
    wp = k.wall_paint("#dcdedb")
    box(-4, 0, 0, 68, 4, 92, wp, .05)
    box(-4, -46, -3, 68, 50, 3, k.ply(), .05)
    box(-4, -46, 0, 4, 46, 92, wp, .05)
    tiles("y", (0, 0, 18), 60, 66, 6, 6, old, "grid", grout="#b3a68c")
    tiles("x+", (0, 0, 18), 30, 66, 6, 6, old, "grid", grout="#b3a68c", alt=lambda u, v, i, c: new if 6 < u < 24 and 12 < v < 42 else None)
    k.tub(.4, -.4, 0, 59.2, 29.6)
    with Group() as g:
        k.shower_trim(-15, -.4, 46, 78, spout=25)
    move(g.objs, rz=90)
    light(center=(20, -18, 45), span=90)
    render("tile_mismatch", (142, -122, 78), (17, -13, 45), lens=48, anchors={"new": (.5, -9, 57), "old": (.5, -27, 72), "side": (40, -.5, 66), "edge": (.5, -6, 40)})


def vanity(x, w, mat, dz=0, dy=0, wet=False, kit=True):
    """A bath vanity with its top, bowl, faucet, trap and supplies; dz lifts the top."""
    bm = k.stained(tex("white_maple_veneer", 40), zmax=7, color="#4a3421", strength=.8, noise=8) if wet else None
    fm = k.stained(mat, zmax=5.5, color="#5c4836", strength=.75, noise=10) if wet else mat
    base(x, w, mat=fm, box_mat=bm, fronts=False, end=True, toe=k.stained(mat, zmax=9, color="#3b2a1c", strength=.9) if wet else None)
    k.shaker(x, -23.25, 28, w, 6.4, mat)
    for side in (0, 1):
        with Group() as g:
            k.shaker(x + side * w / 2, -23.25, 4.6, w / 2, 23.3, fm, "tr" if side == 0 else "tl")
        move(g.objs, rz=-105 if side == 0 else 105, pivot=(x + side * w, -23.6, 0))
    c = x + w / 2
    k.counter(x - .5, w + 1, tex("Marble012", 40, val=1.2, sat=.2, rough=.12), z=34.5 + dz)
    k.loft([(c, -13, 36.05 + dz, 8.6, 6.6, 2.2), (c, -13, 36.6 + dz, 8.4, 6.4, 2.2), (c, -13, 36.6 + dz, 7.4, 5.5, 2.2), (c, -13, 36.1 + dz, 6, 4.2, 2.2)], k.ceramic(), cap0=False)
    k.faucet(c, -4, 36 + dz * 1.6, 6, 5)
    if kit:
        p = plain("#f4f4f1", .3)
        cyl(c, -13, 34.5 + dz - 6, .8, 6, k.chrome())
        pipe([(c, -13, 27), (c, -13, 14.5), (c, -9, 14.5), (c, -9, 19), (c, -.6, 19)], .78, p, 2)
        for z in (24, 17.2):
            cyl(c, -13, z, 1.25, 1.2, p)
        for dx in (-5, 5):
            pipe([(c + dx, 0, 20), (c + dx, -2.5, 20)], .4, k.chrome())
            cyl(c + dx, -3.4, 20, .8, 1.4, k.chrome(), "y")
            pipe([(c + dx, -2.8, 20.6), (c + dx, -3, 26), (c + dx * .4, -4, 33)], .22, k.steel(), 2)


@scene
def vanity_water_damage():
    k.studio()
    W = 78
    wall = k.stained(k.wall_paint("#d3dcdb"), center=(39, 0, 2), radius=15, color="#8d7a5f", strength=.55)
    box(-4, -48, -3, W + 4, 52, 3, k.ply(), .05)
    tiles("z", (0, 0, 0), W, 48, 12, 12, tex("Marble012", 46, vary=.05, val=1.1, sat=.4, rough=.3))
    box(-4, 0, 0, W + 4, 4, 84, wall, .05)
    box(-4, -48, 0, 4, 48, 84, wall, .05)
    vanity(18, 36, plain("#eceae4", .42), dz=13, wet=True)
    k.puddle(42, -31, 15, 6, .36)
    light(center=(36, -20, 36), span=90)
    render("vanity_water_damage", (76, -152, 62), (36, -14, 31), lens=52, res=(1500, 1100), anchors={
        "faucet": (36, -7, 62.5), "top": (52, -25, 48.2), "trap": (36, -11, 14.6), "stop": (41, -4.5, 20), "bottom": (27, -14, 5.3), "toe": (24, -21, 2.5), "door": (16, -31, 12), "wall": (62, 0, 9), "floor": (44, -31, .5)})


# ------------------------------------------------------------- kitchens

LAM = lambda: tex("plastered_wall", 20, tint="#8c8579", tint_f=.45, rough=.35, bump=0)  # noqa: E731
QUARTZ = lambda: tex("Marble012", 70, val=1.3, sat=.15, rough=.12, bump=0)  # noqa: E731
GRANITE = lambda: tex("Granite002A", 34, val=.62, rough=.12, bump=0)  # noqa: E731


def splash(x, w, mat=None, z=36, h=18, tw=6, th=3):
    tiles("y", (x, 0, z), w, h, tw, th, mat or plain("#f2f3f1", .1, coat=.5, vary=.03), "half", grout="#c2c6c7")


def kitchen(low, up, top, floor=None, wall="#dfe5e4", tile=None, toe=None, depth=78, skip=(), metal=None, sink=True, base_mats=None, uppers=True, h=96, bake=True):
    """A 150 inch back-wall kitchen: DB18, DW24, SB36, B18, range 30, B24."""
    room(150, depth, h, floor, wall, base_h=0)
    if bake:
        splash(0, 150, tile)
    lo = lambda c: (base_mats or {}).get(c, low)  # noqa: E731
    if "db" not in skip:
        base(0, 18, "drawers", lo("db"), toe=toe, metal=metal)
    if "dw" not in skip:
        k.dishwasher(18)
    if "sb" not in skip:
        base(42, 36, "sink", lo("sb"), toe=toe, metal=metal)
    if "b18" not in skip:
        base(78, 18, "door", lo("b18"), toe=toe, metal=metal)
    if "range" not in skip:
        k.range_(96)
    if "b24" not in skip:
        base(126, 24, "drawers", lo("b24"), toe=toe, metal=metal, end=True)
    if "top" not in skip:
        k.counter(-.1, 96.1, top, sink=(60, 30))
        k.counter(126, 24.6, top)
        k.sinkbowl(60, 30)
        k.faucet(60, -3.2, 36, 13, 7.5)
    if uppers:
        wallcab(0, 21, mat=up, metal=metal)
        wallcab(21, 18, mat=up, metal=metal)
        wallcab(81, 15, mat=up, metal=metal)
        wallcab(96, 30, h=18, z=72, mat=up, metal=metal)
        k.hood_micro(96, z=55.5)
        wallcab(126, 24, mat=up, metal=metal)
    # window over the sink
    box(43, -.9, 50, 34, 1, 36, k.white_paint(), .1)
    box(45.5, -1, 52.5, 29, .3, 31, plain("#eaf3fb", .3, emit=.9), 0)
    box(59.3, -1.3, 52.5, 1.4, .5, 31, k.white_paint(), .05)
    box(45.5, -1.3, 67.5, 29, .5, 1.2, k.white_paint(), .05)


def kitchen_props():
    ph("wooden_cutting_board", 88, -9, 36, rz=90)
    ph("potted_plant_04", 8, -9, 36, h=11)
    ph("wooden_bowl_01", 138, -12, 36, w=11)


def wet_kitchen(**kw):
    white = plain("#e9e6dc", .42)
    st = lambda z: k.stained(white, zmax=z, color="#5e4630", strength=.85, noise=9)  # noqa: E731
    fl = k.stained(planks("laminate_floor_03", val=.95), center=(58, -34, 0), radius=20, color="#2c1d10", strength=.62, noise=4)
    kitchen(white, white, LAM(), fl, "#e3e2d8", base_mats={"sb": st(12), "db": st(4), "b18": st(8)}, toe=k.stained(white, zmax=6, color="#33241a", strength=.95), **kw)
    k.puddle(60, -34, 21, 9)


@scene
def kitchen_water_damage():
    k.studio()
    wet_kitchen()
    kitchen_props()
    light(center=(75, -25, 42), span=130)
    render("kitchen_water_damage", (150, -230, 78), (70, -14, 40), lens=46, anchors={
        "sink": (52, -23.6, 12), "toe": (72, -20.7, 2.4), "floor": (60, -44, .2), "dw": (30, -25, 22), "top": (22, -25, 36), "uppers": (10, -12, 80), "far": (138, -24, 16), "wall": (87, -1, 45)})


@scene
def photo_wide():
    k.studio()
    wet_kitchen()
    kitchen_props()
    light(center=(75, -25, 42), span=130)
    render("photo_wide", (140, -262, 80), (74, -14, 40), lens=46, res=(900, 900))


@scene
def photo_medium():
    k.studio()
    wet_kitchen()
    kitchen_props()
    light(center=(75, -25, 42), span=130)
    render("photo_medium", (92, -112, 46), (60, -14, 16), lens=46, res=(900, 900))


@scene
def photo_close():
    k.studio()
    wet_kitchen()
    ph("measuring_tape_01", 52, -29, .1, rz=90, scale=1)
    box(52.2, -28.2, .1, .05, .05, 13, plain("#f2cf35", .4), 0)
    with Group():
        box(52.6, -28, .1, 1, .05, 13, plain("#f2cf35", .4), 0)
        for i in range(1, 13):
            box(52.6, -28.06, .1 + i, .45 if i % 2 else .7, .04, .06, k.black(), 0)
            if i % 2 == 0:
                k.text(str(i), 53.35, -28.07, i - .3, .5, k.black())
    light(center=(60, -25, 12), span=70)
    render("photo_close", (66, -58, 13), (56, -22, 5.2), lens=50, res=(900, 900))


@scene
def upper_lower_mismatch():
    k.studio()
    new, old = plain("#f1f1ee", .38), tex("oak_veneer_01", 40, tint="#a8702f", tint_f=.45, rough=.4)
    kitchen(new, old, QUARTZ(), planks(), "#e4e3da", metal=None, tile=plain("#eae6da", .15, coat=.4, vary=.04))
    kitchen_props()
    light(center=(75, -25, 42), span=130)
    render("upper_lower_mismatch", (150, -230, 78), (72, -14, 43), lens=46, anchors={
        "up": (10, -12, 78), "up2": (138, -12, 78), "low": (9, -24, 20), "sb": (60, -24, 16), "line": (87, -1, 45), "top": (100, -26, 36)})


@scene
def cabinet_codes():
    k.studio(back=60)
    m = plain("#eef0ee", .4)
    mt = plain("#33373b", .35, .9)
    room(190, 40, 97, planks(), "#cdd7d8", left=False, base_h=0)
    splash(24, 126, h=18)
    k.tall(0, 24, 84, m, metal=mt)
    base(24, 18, "drawers", m, metal=mt)
    base(42, 36, "sink", m, metal=mt)
    k.dishwasher(78)
    base(102, 24, "door", m, metal=mt)
    base(126, 24, "door", m, metal=mt)
    k.counter(24, 126.5, QUARTZ(), sink=(60, 30))
    k.sinkbowl(60, 30)
    k.faucet(60, -3.2, 36, 13, 7.5)
    wallcab(24, 18, 30, 54, m, metal=mt)
    box(43, -.9, 50, 34, 1, 34, k.white_paint(), .1)
    box(45.5, -1, 52.5, 29, .3, 29, plain("#eaf3fb", .3, emit=.9), 0)
    wallcab(78, 24, 30, 54, m, metal=mt)
    wallcab(102, 30, 30, 54, m, metal=mt)
    wallcab(132, 18, 30, 54, m, metal=mt)
    k.fridge(151.5, h=69)
    light(center=(85, -20, 45), span=140)
    names = {"T2484": (12, -24, 70), "W1830": (33, -12, 70), "W2430": (90, -12, 70), "W3030": (117, -12, 70), "W1830b": (141, -12, 70), "DB18": (33, -24, 13), "SB36": (60, -24, 16), "B24": (114, -24, 16), "B24b": (138, -24, 16)}
    render("cabinet_codes", (94, -340, 62), (94, 0, 47), lens=59, res=(1600, 960), anchors=names)


@scene
def under_sink_plumbing():
    k.studio()
    m = plain("#e9ecea", .4)
    room(84, 60, 60, planks(), "#dbe2e2", base_h=0)
    splash(0, 84, h=24)
    base(0, 24, "door", m)
    base(24, 36, "sink", m, fronts=False)
    k.shaker(24, -23.25, 28, 36, 6.4, m)
    base(60, 24, "door", m, end=True)
    for s in (0, 1):
        with Group() as g:
            k.shaker(24 + s * 18, -23.25, 4.6, 18, 23.3, m, "tr" if s == 0 else "tl")
        move(g.objs, rz=-100 if s == 0 else 100, pivot=(24 + s * 36, -23.6, 0))
    k.counter(0, 84.4, QUARTZ(), sink=(42, 30))
    k.sinkbowl(42, 30, depth=7)
    k.faucet(42, -3.2, 36, 13, 7.5)
    p, br, st = plain("#f6f6f2", .3), k.chrome(), k.steel()
    # disposal under the right bowl, trap under the left
    cyl(50, -13, 15.5, 3.9, 8, plain("#3f444a", .35, .4), bevel=.6)
    cyl(50, -13, 23.4, 2.4, 4.2, st)
    pipe([(46.2, -13, 21), (43, -13, 21), (36.5, -13, 20.6)], .75, p, 1)
    pipe([(35, -13, 27.4), (35, -13, 12.2), (35, -8.5, 12.2), (35, -8.5, 16.6), (35, -.8, 16.6)], .8, p, 2.1)
    for z in (25.4, 19.8, 14.6):
        cyl(35, -13, z, 1.3, 1.3, p)
    cyl(35, -8.5, 14.4, 1.3, 1.3, p)
    cyl(35, -1.5, 16.6, 2.2, .5, br, "y")
    for x, c in ((28.6, "#c23b3b"), (31.4, "#2f66c8")):
        pipe([(x, -.5, 21.5), (x, -3.2, 21.5)], .42, br)
        cyl(x, -3.6, 21.5, .75, 1.4, br, "y")
        box(x - .8, -5.4, 21.1, 1.6, .5, .8, plain(c, .4), .15)
        pipe([(x, -3, 22.1), (x, -3.2, 28), (41 + (x - 30) * .3, -3.4, 34)], .24, st, 2)
    pipe([(31.4, -3, 20.8), (32, -4, 9), (24.8, -8, 7.6)], .22, st, 3)
    pipe([(24.8, -6, 9), (30, -4, 31), (44, -5, 31), (46.6, -11, 24.6)], .42, plain("#8d9196", .6), 3)
    box(56, -1, 14, 2.8, .5, 4.6, k.white_paint(), .1)
    pipe([(50, -13, 16), (52, -8, 11), (57.4, -2, 13), (57.4, -1.2, 16)], .18, k.black(), 2)
    ph("all_purpose_cleaner", 55.5, -17.5, 5.2, h=10)
    # shut-offs under the sink light up the cavity
    li = bpy.data.lights.new("in", "AREA")
    li.size, li.energy = 14 * k.IN, 4
    o = bpy.data.objects.new("in", li)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = k.v(42, -24, 27), (.75, 0, 0)
    light(center=(42, -20, 28), span=85)
    render("under_sink_plumbing", (52, -118, 34), (42, -10, 23.5), lens=52, res=(1500, 1100), anchors={
        "trap": (35, -12.5, 11.6), "arm": (35, -4, 17), "stops": (28.6, -5.4, 21.5), "supply": (28.6, -3.1, 25), "disposal": (53, -15.5, 19), "dwdrain": (25.6, -5.7, 12), "outlet": (57.4, -1.6, 17.5), "bottom": (46, -19, 5.3), "faucet": (42, -8, 49)})


@scene
def countertop_lift():
    k.studio()
    m = plain("#e9e6dc", .42)
    room(108, 62, 84, planks(), "#dbe2e2", base_h=0)
    splash(0, 108, h=20)
    base(0, 18, "drawers", m)
    base(18, 24, "door", m)
    base(42, 36, "sink", m)
    base(78, 30, "drawers", m, end=True)
    g = GRANITE()
    dz = 50
    k.counter(-.1, 108.6, g, z=dz, t=1.25, sink=(60, 30))      # thin rails front and back of the sink
    for z in (34.6,):
        for x in (1, 41, 77, 106):
            box(x, -22.6, z, 1, 21, .15, plain("#e9e2cf", .4), 0)       # old adhesive on the boxes
    light(center=(54, -20, 36), span=100)
    render("countertop_lift", (120, -175, 84), (52, -14, 34), lens=50, res=(1500, 1050), anchors={"railf": (60, -23.6, 51.3), "railb": (62, -2.4, 51.3), "slab": (22, -13, 51.3), "glue": (41.5, -14, 34.8), "splash": (20, -.4, 40), "bases": (60, -24, 16), "end": (108.5, -13, 50.6)})


@scene
def kitchen_detach_reset():
    k.studio()
    m, wall = plain("#e9e6dc", .42), "#dfe5e4"
    room(176, 100, 96, planks(), wall, base_h=0)
    splash(0, 126)
    base(0, 18, "drawers", m)
    base(42, 36, "sink", m)
    base(78, 18, "door", m)
    top = GRANITE()
    k.counter(-.1, 96.1, top, sink=(60, 30))
    k.sinkbowl(60, 30)
    k.faucet(60, -3.2, 36, 13, 7.5)
    for a in ((0, 21), (21, 18), (81, 15)):
        wallcab(*a, mat=m)
    wallcab(96, 30, h=18, z=72, mat=m)
    k.hood_micro(96, z=55.5)
    box(43, -.9, 50, 34, 1, 36, k.white_paint(), .1)
    box(45.5, -1, 52.5, 29, .3, 31, plain("#eaf3fb", .3, emit=.9), 0)
    with Group() as g:
        k.dishwasher(18)
    move(g.objs, dy=-30)
    with Group() as g:
        k.range_(96)
    move(g.objs, dy=-34, dx=6)
    with Group() as g:
        k.fridge(132)
    move(g.objs, dy=-42, dx=4)
    # what is left behind on the wall
    cyl(111, -1.4, 5, 1, 1.4, plain("#d5a63a", .35, .8), "y")
    pipe([(111, -1.4, 5), (111, -7, 4), (112, -26, 6), (113, -34, 8)], .42, plain("#d9b23c", .4, .5), 4)
    box(116, -.5, 5, 4.5, .5, 4.5, k.black(), .1)
    box(148, -.5, 24, 5, .5, 5, k.white_paint(), .1)
    pipe([(150, -1, 25), (150, -4, 14), (154, -20, 6), (156, -44, 12)], .2, plain("#7fa7d8", .4), 4)
    pipe([(41, -6, 14), (36, -10, 5), (32, -28, 5)], .5, plain("#8d9196", .6), 3)
    pipe([(41, -8, 10), (38, -14, 3), (30, -28, 4)], .3, k.steel(), 3)
    box(20, -54, .02, 20, 26, .2, tex("Cardboard004", 40), 0)
    box(98, -66, .02, 42, 42, .2, tex("Cardboard004", 40), 0)
    light(center=(88, -30, 40), span=145)
    render("kitchen_detach_reset", (190, -265, 120), (88, -28, 34), lens=46, res=(1500, 1050), anchors={
        "dw": (30, -56, 24), "range": (117, -61, 22), "fridge": (150, -74, 52), "gas": (111, -3, 5), "water": (150, -2, 27), "dwline": (37, -12, 6), "micro": (111, -15, 62), "sink": (60, -13, 36)})


def option_kitchen(low, up, top, tile, floor, metal, z_tile=18, wall="#dfe5e4"):
    k.studio()
    room(96, 66, 96, floor, wall, base_h=0)
    splash(0, 96, tile, h=z_tile) if tile else box(0, -.8, 36, 96, .8, 18, top, .05)
    base(0, 18, "drawers", low, metal=metal)
    base(18, 36, "sink", low, metal=metal)
    k.dishwasher(54)
    base(78, 18, "drawers", low, metal=metal, end=True)
    k.counter(-.1, 96.6, top, sink=(36, 30))
    k.sinkbowl(36, 30)
    k.faucet(36, -3.2, 36, 13, 7.5, m=metal if metal else None)
    wallcab(0, 18, mat=up, metal=metal)
    wallcab(18, 36, mat=up, metal=metal)
    wallcab(54, 24, mat=up, metal=metal)
    wallcab(78, 18, mat=up, metal=metal)
    ph("wooden_cutting_board", 70, -9, 36, rz=90)
    ph("potted_plant_04", 88, -10, 36, h=11)
    light(center=(48, -25, 42), span=105)


OPT_CAM = dict(cam=(108, -196, 70), look=(46, -12, 42), lens=54, res=(900, 1000))


@scene
def option_a():
    w = plain("#eeece5", .42)
    option_kitchen(w, w, LAM(), plain("#f2f3f1", .1, coat=.5, vary=.03), planks("laminate_floor_02"), None)
    render("option_a", **OPT_CAM)


@scene
def option_b():
    w = plain("#46617a", .4)
    option_kitchen(w, plain("#f1f1ee", .38), QUARTZ(), plain("#f2f3f1", .1, coat=.5, vary=.03), planks("laminate_floor_02"), plain("#c9a35a", .3, 1))
    render("option_b", **OPT_CAM)


@scene
def option_c():
    w = tex("Wood049", 50, val=.95, rough=.4)
    option_kitchen(w, w, tex("Marble012", 80, val=1.3, sat=.1, rough=.1, bump=0), None, planks("wood_floor"), k.black())
    render("option_c", **OPT_CAM)


@scene
def kitchen_trades():
    k.studio()
    w = plain("#4d6b62", .4)
    kitchen(w, plain("#f1f1ee", .38), QUARTZ(), planks("laminate_floor_02"), metal=plain("#c9a35a", .3, 1))
    kitchen_props()
    box(84, -.8, 41, 2.8, .4, 4.6, k.white_paint(), .1)
    light(center=(75, -25, 42), span=130)
    render("kitchen_trades", (150, -230, 78), (72, -14, 43), lens=46, anchors={
        "plumb": (60, -9, 50), "elec": (85.4, -1.2, 43.5), "paint": (60, 0, 91), "cab": (9, -24, 20), "top": (30, -25, 36), "tile": (32, -.6, 45), "floor": (100, -42, 0), "gas": (111, -27, 20)})


# ------------------------------------------------------------- openings and small repairs

@scene
def flood_cut():
    k.studio()
    W, D = 72, 60
    box(-4, -D, -3, W + 4, D + 4, 3, k.ply(), .05)
    wp = k.wall_paint("#cbd8d6")
    for z0, h, b in ((24, 60, .05),):
        box(0, -.5, z0, W, .5, h, wp, .03)
        box(0, -D, z0, .5, D, h, wp, .03)
    wetm = k.stained(k.lumber(), zmax=5, color="#4a3423", strength=.85, noise=8)
    studs(0, W, 84, mat=wetm)
    with Group() as g:
        studs(-D, D, 84, mat=wetm)
    move(g.objs, rz=90)
    for x in (1.6, 16.9, 32.9, 48.9):
        k.fluff(x, 1.6, 14, 81, wet=7)
    k.fluff(64.9, 1.6, 5.5, 81, wet=7)
    osb = k.stained(tex("oriented_strand_board", 50), zmax=5, color="#3a2b1e", strength=.7, noise=8)
    box(-4, 3.5, 0, W + 4, .5, 84, osb, 0)
    box(-4, -D, 0, .5, D, 84, osb, 0)
    fl = k.stained(tex("plastered_wall_04", 60, val=1.3, vary=.04), center=(34, -20, 0), radius=16, color="#6d6250", strength=.5)
    tiles("z", (0, 0, 0), W, D, 12, 12, fl, grout="#8f9496")
    # what is still open: capped flange, stops, removed base stacked, air mover
    cyl(26, -13, .3, 3.5, .4, plain("#3d6fb0", .35))
    cyl(26, -13, .5, 2, 1.4, plain("#d9dde0", .4))
    pipe([(17, -.2, 6), (17, -3, 6)], .35, k.chrome())
    cyl(17, -3.8, 6, .8, 1.3, k.chrome(), "y")
    for i in range(4):
        box(38, -56 + i * 1.4, .4 + (i % 2) * .7, 32, 1.1, 5, k.white_paint(), .1)
    k.air_mover(56, -22, .4, rz=-35)
    ph("trashbag", 12, -45, .4, h=20)
    light(center=(34, -25, 34), span=95)
    render("flood_cut", (128, -196, 112), (31, -24, 32), lens=44, res=(1500, 1100), anchors={
        "cut": (44, -.6, 24), "l0": (71, -.6, 0.4), "l1": (71, -.6, 24), "ins": (39, 0, 12), "plate": (66, 0, .8), "flange": (26, -13, 2), "dry": (56, -.6, 60), "base": (52, -53, 5), "fan": (56, -22, 16), "side": (.5, -30, 24)})


@scene
def hidden_damage_wall():
    k.studio()
    m = plain("#e9e6dc", .42)
    W = 108
    room_floor = k.stained(k.ply(), center=(56, -9, 0), radius=17, color="#23170e", strength=.92, noise=7)
    box(0, -58, -3, W, 62, 3, room_floor, .05)
    tiles("z", (0, -27, 0), W, 31, 12, 12, tex("Marble012", 46, vary=.05, val=1.1, sat=.4, rough=.3))
    rot = k.stained(k.lumber(), center=(56, 1, 0), radius=15, color="#1d130c", strength=.95, noise=9)
    studs(0, W, 84, mat=rot)
    box(0, 3.5, 0, W, .5, 84, k.stained(tex("oriented_strand_board", 50), center=(56, 3, 2), radius=20, color="#2b2017", strength=.85, noise=8), 0)
    for x in (1.6, 16.9, 80.9):
        k.fluff(x, 1.6, 14, 81)
    wall = k.wall_paint("#dfe5e4")
    box(0, -.5, 0, 31, .5, 84, wall, .03)
    box(31, -.5, 36, 50, .5, 48, wall, .03)
    box(81, -.5, 0, W - 81, .5, 84, wall, .03)
    base(0, 24, "drawers", m, y=-.6, end=True)
    base(84, 24, "drawers", m, y=-.6, end=True)
    # shut-off and drain stub, tape on the floor
    pipe([(50, 1, 20), (50, -3, 20)], .42, k.chrome())
    cyl(50, -3.8, 20, .8, 1.4, k.chrome(), "y")
    pipe([(50, 1.6, 20), (50, 1.6, 1)], .4, plain("#b8733a", .3, 1))
    pipe([(60, 1.8, 0), (60, 1.8, 17), (60, -4, 17)], 1, plain("#f4f4f1", .35), 2)
    ph("measuring_tape_01", 41, -17, 0, rz=30, scale=1.5)
    li = bpy.data.lights.new("in", "AREA")
    li.size, li.energy = 24 * k.IN, 6
    o = bpy.data.objects.new("in", li)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = k.v(56, -40, 34), (1.1, 0, 0)
    light(center=(54, -15, 34), span=100)
    render("hidden_damage_wall", (74, -168, 62), (54, -8, 27), lens=50, res=(1500, 1050), anchors={
        "plate": (56, 0, .8), "stud": (48.4, 0, 9), "sheath": (56, 3.4, 11), "sub": (62, -13, 0), "line": (31, -.6, 24), "valve": (50, -4, 20), "cab": (12, -24, 18), "tile": (30, -40, .4), "cut": (66, -.6, 36)})


@scene
def small_repair():
    k.studio()
    W = 132
    room(W, 72, 96, planks(), "#c9d5d6", left=False, base_h=0)
    box(0, -.6, 0, 56, .6, 5, k.white_paint(), .1)
    box(98, -.6, 0, W - 98, .6, 5, k.white_paint(), .1)
    # a 3 x 2 ft patch: taped joints sanded, primer band around it
    box(52, -.08, 0, 50, .1, 34, plain("#eef0ee", .9), 0)
    box(59, -.14, 0, 36, .1, 24, plain("#b9c1bd", .85), 0)
    for a in ((55, 21.4, 44, 5), (56.4, 0, 5, 24), (92.6, 0, 5, 24)):
        box(a[0], -.2, a[1], a[2], .1, a[3], plain("#f7f6f1", .95), .05)
    for z in (6, 12, 18):
        for x in (68, 78, 88):
            cyl(x, -.22, z, .7, .06, plain("#f7f6f1", .95), "y", bevel=0)
    box(38, -58, 0, 74, 56, .12, tex("rough_linen", 24, tint="#d9d2c0", tint_f=.9), 0)
    ph("wooden_ladder", 24, -26, .1, rz=25)
    for x, y, c, lid in ((112, -20, "#f3f3ef", "#2c5fb8"), (100, -36, "#f3f3ef", None)):
        cyl(x, y, .1, 5.4, 13.6, plain(c, .4), r2=5.9)
        if lid:
            cyl(x, y, 13.7, 6.2, .8, plain(lid, .4))
        else:
            cyl(x, y, 13, 5.6, .72, plain("#fbfaf5", .5))
    box(60, -42, .2, 14, 5, 4, k.steel(), .3)
    pipe([(84, -44, 1), (92, -48, 1)], .9, k.lumber())
    box(78, -45, .3, 5, 9, .3, k.steel(), .05)
    light(center=(66, -25, 34), span=110)
    render("small_repair", (116, -205, 72), (66, -14, 29), lens=48, res=(1500, 950), anchors={
        "patch": (77, -.3, 13), "mud": (100, -36, 14), "prime": (56, -.2, 30), "base": (126, -.7, 4), "paint": (46, 0, 58), "protect": (54, -50, .3)})


# ------------------------------------------------------------- packing

def sofa_set(sofa="sofa_02"):
    ph(sofa, 62, -22, 0, rz=0)


@scene
def room_half_packed():
    k.studio()
    room(190, 140, 100, planks("wood_floor", val=1.5), "#d6dcd6")
    rug(66, -106, 84, 62, "#c9c0ac")
    ph("sofa_03", 104, -25, 0, w=88)
    ph("wooden_display_shelves_01", 24, -9, 0)
    for i in range(3):
        ph("ceramic_vase_0" + "124"[i], 12 + i * 12, -9, 43, h=9)
    ph("decorative_book_set_01", 24, -9, 30.5, w=30)
    ph("hanging_picture_frame_02", 104, -1.2, 58)
    ph("potted_plant_01", 176, -20, 0)
    ph("modern_coffee_table_01", 108, -74, .4)
    ph("tea_set_01", 106, -74, 15.6, w=24)
    cartons([(26, -48, *MD, dict(rz=8, label="LIVING 04", sub="BOOKS")), (28, -47, *SM, dict(z=16.05, rz=-6, label="LIVING 05", sub="BOOKS")),
             (52, -58, *LG, dict(rz=-10, label="LIVING 06", sub="LINENS / LAMPSHADES")), (156, -66, 18, 18, 28, dict(rz=14, label="LIVING 07", sub="DISHES", fragile=True, open_=True)),
             (30, -92, *LG, dict(rz=5, label="LIVING 01")), (30, -92, *SM, dict(z=24.05, rz=14, label="LIVING 03", sub="DECOR", fragile=True)), (54, -104, *MD, dict(rz=-14, label="LIVING 02", sub="MEDIA"))])
    blanket(166, -106, 0, 34, 20, 30)
    ph("hand_truck", 84, -116, 0, rz=150)
    light(center=(95, -60, 40), span=170)
    render("room_half_packed", (200, -330, 170), (92, -55, 30), lens=48, res=(1500, 1050), anchors={
        "sofa": (110, -40, 30), "box": (30, -101, 14), "dish": (156, -75, 30), "blank": (172, -116, 30), "shelf": (36, -14, 56), "art": (104, -2, 70), "count": (106, -74, 22)})


@scene
def box_sizes():
    k.studio(z=0)
    xs, x = {}, 0
    for name, w, d, h, kw in (("small", *SM, dict(label="SMALL", sub="1.5 CU FT")), ("medium", *MD, dict(label="MEDIUM", sub="3.0 CU FT")), ("large", *LG, dict(label="LARGE", sub="4.5 CU FT")),
                              ("dish", 18, 18, 28, dict(label="DISH PACK", sub="5.2 CU FT", fragile=True)), ("wardrobe", 24, 20, 46, dict(label="WARDROBE", sub="24 IN BAR")), ("mirror", 40, 5, 30, dict(label="PICTURE", sub="FLAT", fragile=True))):
        x += w / 2
        carton(x, -d / 2, w, d, h, **kw)
        xs[name] = (x, -d, h + 1.5)
        x += w / 2 + 9
    ph("tea_set_01", 100, -40, 0, w=26)
    ph("decorative_book_set_01", 14, -34, 0, w=26)
    light(center=(90, -10, 22), span=130)
    render("box_sizes", (100, -330, 70), (x / 2 - 4, -8, 20), lens=60, res=(1600, 720), anchors=xs)


@scene
def storage_unit():
    k.studio()
    rib = plain("#c9ced3", .45, .3)
    box(-3, -120, -3, 126, 123, 3, tex("concrete_floor_worn_001", 90, val=2.1), .05)
    box(-3, 0, 0, 126, 3, 96, rib, .05)
    box(-3, -120, 0, 3, 120, 96, rib, .05)
    for i in range(20):
        box(i * 6 + 1.5, -.8, 0, 3, .8, 96, rib, .3)
        box(0, -i * 6 - 4.5, 0, .8, 3, 96, rib, .3)
    # low right wall and door track so the plan reads
    box(120, -120, 0, 3, 120, 6, rib, .05)
    wood = tex("raw_plank_wall", 50, val=1.2)
    for px, py in ((22, -22), (22, -70), (66, -22)):
        for s in range(5):
            box(px - 20, py - 20 + s * 8.6, 3.6, 40, 5.4, .8, wood, .05)
        for s in (-18, -1, 16):
            box(px + s, py - 20, 0, 2.6, 40, 3.5, wood, .05)
    n = 0
    for px, py, layers in ((22, -22, 3), (22, -70, 2), (66, -22, 3)):
        for lz in range(layers):
            for ix in (0, 1):
                for iy in (0, 1):
                    n += 1
                    h = 16 if lz else 24
                    z = 4.5 + (24.05 + (lz - 1) * 16.05 if lz else 0)
                    carton(px - 9.4 + ix * 18.8, py - 9.4 + iy * 18.8, 18, 18, h, z=z, label=f"{n:03d}" if iy == 0 else None, sub="ROOM TAG")
    ph("sofa_02", 104, -44, 0, rz=-90)
    blanket(102, -14, 0, 32, 20, 40)
    blanket(66, -58, 0, 38, 20, 28, "#7a5f8f")
    ph("dining_chair_02", 97, -96, 0, rz=200)
    ph("dining_chair_02", 97, -98, 18.5, rz=20)
    ph("hanging_picture_frame_03", 58, -44, 0)
    light(center=(60, -60, 40), span=150)
    render("storage_unit", (250, -290, 230), (57, -52, 24), lens=50, res=(1500, 1150), anchors={
        "w0": (0, -121, 0), "w1": (120, -121, 0), "d1": (123, 0, 0), "d0": (123, -120, 0), "pallet": (36, -92, 2), "stack": (22, -90, 30), "aisle": (68, -96, 0), "sofa": (98, -50, 28), "wrap": (102, -14, 42), "h1": (-2, -119, 96), "h0": (-2, -119, 0)})


@scene
def pack_back_entry():
    k.studio()
    room(170, 130, 100, planks("wood_floor", val=1.5), "#dcd9cf")
    # doorway on the back wall
    box(18, -.4, 0, 40, .5, 84, plain("#eef4fa", .5, emit=.75), 0)
    for a in ((14, 0, 4.5, 88), (57.5, 0, 4.5, 88), (14, 84, 48, 4.5)):
        box(a[0], -1.2, a[1], a[2], 1.4, a[3], k.white_paint(), .15)
    for x in (13.2, 57):
        box(x, -2, 0, 5.8, .6, 60, tex("Cardboard004", 40), .1)
    runner = plain("#c9b089", .8)
    box(20, -128, .02, 36, 126, .18, runner, 0)
    box(56, -92, .02, 80, 34, .18, runner, 0)
    with Group() as g:
        ph("hand_truck", 0, 0, 0)
        carton(0, -13, 18, 18, 16, z=2.4, label="KITCHEN 12", sub="COUNT IN")
        carton(0, -13, 18, 18, 16, z=18.5, label="KITCHEN 13", sub="COUNT IN")
        carton(0, -12, *SM, z=34.6, label="KITCHEN 14", sub="FRAGILE")
    move([o for o in g.objs], dx=40, dy=-58, rz=14)
    cartons([(96, -16, *LG, dict(label="BEDROOM 21")), (116, -16, *LG, dict(label="BEDROOM 22")), (96, -16, *MD, dict(z=24.05, label="BEDROOM 23")), (117, -17, *SM, dict(z=24.05, label="BEDROOM 24", rz=5)),
             (138, -18, 24, 20, 46, dict(label="WARDROBE", sub="BEDROOM 25"))])
    blanket(140, -74, .2, 40, 22, 31)
    table = ph("side_table_01", 84, -108, 0, rz=20)
    ph("clipboard", 84, -108, table["size"][2] + .05, rz=20)
    with Group() as g:
        box(-3.9, -5.6, 0, 7.8, 9.6, .03, plain("#fdfdfb", .7), 0)
        for i in range(9):
            box(-3.2, 2.6 - i * .85, .03, 6.4 if i % 3 else 4.6, .16, .01, plain("#7b8490", .7), 0)
    move(g.objs, dx=84, dy=-108, rz=20)
    for o in g.objs:
        o.location.z += (table["size"][2] + .75) * k.IN
    ph("potted_plant_02", 150, -112, 0, h=34)
    light(center=(80, -55, 40), span=155)
    render("pack_back_entry", (170, -300, 140), (78, -44, 32), lens=48, res=(1500, 1050), anchors={
        "runner": (38, -112, .3), "jamb": (60, -2.4, 40), "tag": (40, -76, 28), "stack": (106, -26, 26), "wrap": (140, -86, 24), "clip": (86, -112, table["size"][2] + .4)})


@scene
def fragile_packing():
    k.studio(z=0)
    top = tex("oak_wood_planks", 60)
    box(0, -36, 28, 96, 36, 1.6, top, .3)
    for x in (4, 89):
        for y in (-33, -6):
            box(x, y, 0, 3, 3, 28, top, .1)
    paper = plain("#efece2", .9)
    box(26, -32, 29.65, 30, 24, .12, paper, 0)
    box(28, -30, 29.8, 30, 24, .12, paper, 0)
    ph("antique_ceramic_vase_01", 42, -18, 29.95)
    ph("tea_set_01", 74, -24, 29.6, w=30)
    ph("marble_bust_01", 12, -14, 29.6)
    for i, (x, y) in enumerate(((62, -9), (69, -9), (76, -10), (66, -15))):
        k.loft([(x, y, 29.6, 2.4, 2.4, 2), (x, y, 31.5, 3.3, 3.2, 2.2), (x + .2, y, 34, 2.9, 3.1, 2.1), (x, y + .2, 36, 1.2, 1.4, 2)], paper)
    carton(122, -20, 18, 18, 28, rz=-12, label="DINING 03", sub="CHINA", fragile=True, open_=True)
    # wood crate with foam for the framed picture
    w = k.lumber()
    cx, cy = 160, -22
    for z in (0, 8, 16, 24, 32):
        box(cx - 20, cy + 6, z, 40, .8, 6, w, .08)
        if z < 9:
            box(cx - 20, cy - 7, z, 40, .8, 6, w, .08)
    for x in (cx - 20, cx + 17.4):
        box(x, cy - 6.2, 0, 2.6, 12.2, 38, w, .08)
    fo = tex("polystyrene", 30)
    box(cx - 17.3, cy - 5.8, .8, 34.6, 11.6, 3, fo, .3)
    for x in (cx - 17.3, cx + 14.3):
        box(x, cy - 4.5, 3.9, 3, 9, 30, fo, .3)
    ph("fancy_picture_frame_02", cx, cy, 4, h=29)
    light(center=(88, -20, 28), span=135)
    render("fragile_packing", (120, -250, 84), (90, -14, 24), lens=42, res=(1500, 900), anchors={
        "bust": (12, -16, 46), "vase": (42, -20, 46), "tea": (76, -26, 34), "wrap": (68, -10, 36), "dish": (122, -30, 30), "crate": (178, -28, 38), "foam": (146, -24, 20)})


@scene
def fire_contents_sort():
    k.studio()
    fl = tex("smooth_concrete_floor", 90, tint="#b9bcbe", tint_f=.85, bump=.05)
    box(-10, -96, -3, 262, 96, 3, fl, .1)
    for i, c in enumerate(("#2f9e6e", "#2563eb", "#c0392b")):
        x = i * 82
        for a in ((x, -90, 76, 1.6), (x, -6, 76, 1.6), (x, -90, 1.6, 85.6), (x + 74.4, -90, 1.6, 85.6)):
            box(a[0], a[1], .01, a[2], a[3], .06, plain(c, .6), 0)
    # clean
    k.char(ph("ArmChair_01", 22, -30, .1, rz=15), .3)
    k.char(ph("side_table_01", 56, -26, .1), .3)
    ph("ceramic_vase_02", 56, -26, 21)
    carton(24, -70, *MD, rz=6, label="CLEAN 01", sub="HARD GOODS")
    carton(52, -66, *LG, rz=-8, label="CLEAN 02", sub="TEXTILES")
    # store
    blanket(104, -26, .1, 36, 22, 34)
    cartons([(136, -24, *LG, dict(label="STORE 11")), (136, -24, *MD, dict(z=24.05, label="STORE 12")), (106, -66, 24, 20, 46, dict(rz=4, label="STORE 13", sub="CLOSET"))])
    ph("standing_picture_frame_01", 138, -62, .1, h=22, rz=-10)
    # list as loss
    k.char(ph("sofa_02", 201, -28, .1, w=64))
    k.char(ph("television_02", 186, -64, .1, rz=20), .95)
    k.char(ph("painted_wooden_chair_01", 212, -66, .1, rz=-30), .95)
    ph("clipboard", 231, -78, .1, rz=20)
    light(center=(120, -45, 25), span=190)
    render("fire_contents_sort", (120, -340, 200), (120, -46, 12), lens=48, res=(1600, 900), anchors={"a": (38, -92, 0), "b": (120, -92, 0), "c": (202, -92, 0)})


@scene
def water_loss_room():
    k.studio()
    carpet = tex("Carpet012", 26, tint="#b9ae9c", tint_f=.8)
    wetc = k.stained(carpet, center=(42, -48, 0), radius=62, color="#221c15", strength=.8, noise=1.6, edge=.12)
    room(190, 140, 100, wetc, "#d3dcdc")
    ph("sofa_02", 58, -30, 3.1)
    for x in (32, 84):
        for y in (-40, -21):
            box(x - 4, y - 4, 0, 8, 8, 3, tex("polystyrene", 30, tint="#9fc3ea", tint_f=.6), .3)
    ph("side_table_tall_01", 14, -22, 3.1)
    box(10, -26, 0, 8, 8, 3, tex("polystyrene", 30, tint="#9fc3ea", tint_f=.6), .3)
    k.air_mover(30, -98, 0, rz=150)
    k.air_mover(100, -96, 0, rz=-140)
    ph("steel_frame_shelves_01", 164, -14, 0)
    for z in (17, 35.5):
        carton(154, -14, *SM, z=z, label="LR 0" + str(int(z // 17)), sub="BOOKS")
        carton(173, -14, *SM, z=z, label="LR 0" + str(int(z // 17) + 2), sub="MEDIA")
    ph("wooden_bookshelf_worn", 118, -12, 0, h=70)
    carton(150, -62, *LG, rz=-12, label="LR 07", sub="LINENS")
    ph("vintage_suitcase", 164, -98, 0, w=44, rz=20)
    ph("hanging_picture_frame_01", 58, -1.2, 52)
    box(-.05, -138, 0, .7, 137, 6, k.stained(k.white_paint(), zmax=3, color="#7a6a55", strength=.6), .05)
    light(center=(95, -60, 40), span=170)
    render("water_loss_room", (200, -330, 175), (92, -55, 28), lens=48, res=(1500, 1050), anchors={
        "wet": (60, -80, .2), "dryline": (118, -84, .2), "blocks": (86, -44, 2), "fan": (30, -98, 18), "shelf": (164, -24, 62), "case": (118, -22, 60), "dry": (150, -72, 24)})


@scene
def labelled_carton():
    k.studio()
    box(-20, -60, -1.6, 120, 66, 1.6, tex("oak_wood_planks", 70), .3)
    carton(22, -18, *MD, z=0, rz=0)
    f = -27.1
    ink, white = plain("#1b1d22", .6), plain("#fbfbf8", .6)
    box(14.6, f - .04, 3, 14.8, .05, 10.4, white, 0)
    box(14.6, f - .07, 11.6, 14.8, .04, 1.8, plain("#2563eb", .5), 0)
    k.text("CARTON 17 OF 42", 22, f - .1, 12.5, 1.05, white)
    for i, (a, b) in enumerate((("ROOM", "Kitchen, upper left"), ("ITEMS", "Dinner plates x 12, bowls x 8"), ("PACKED", "MK, 12/14, 10:40"), ("COND.", "1 plate chipped, photo 63"), ("STATUS", "Store, off site"))):
        z = 10.4 - i * 1.45
        k.text(a, 15.2, f - .1, z, .62, plain("#6b7280", .6), align="LEFT")
        k.text(b, 18.6, f - .1, z, .72, ink, align="LEFT")
    carton(44, -14, 18, 18, 28, z=0, rz=-6, label="CARTON 18", sub="GLASSWARE", fragile=True, open_=True)
    # item stickers on a small table lamp and frame
    ph("antique_ceramic_vase_01", 66, -34, 0, h=15)
    box(64.6, -39.6, 5.4, 2.8, .1, 1.7, plain("#ffd54a", .5), .05)
    k.text("0214", 66, -39.75, 6.25, .95, ink)
    # clipboard inventory sheet, tilted toward the camera
    with Group() as g:
        box(0, 0, 0, 12.4, 16.4, .25, tex("Wood049", 30), .1)
        box(.7, .7, .27, 11, 14.2, .03, white, 0)
        box(4.2, 14.6, .3, 4, 1.4, .5, k.steel(), .2)
        k.text("CONTENTS INVENTORY", 6.2, 13.4, .32, .68, ink, rot=(0, 0, 0))
        for i, row in enumerate(("0211  Table lamp, brass    1  Good", "0212  Framed print 18x24   1  Glass cracked", "0213  Dinner plates       12  1 chipped", "0214  Vase, blue / white   1  Good", "0215  Mixing bowls         3  Good", "0216  Stand mixer          1  Water line 2 in", "0217  Cookbooks           14  Damp, dry first")):
            z = 12 - i * 1.5
            box(1, z - .75, .31, 10.4, .03, .01, plain("#cbd2da", .7), 0)
            k.text(row, 1.1, z, .32, .46, ink, rot=(0, 0, 0), align="LEFT")
    move(g.objs, dx=30, dy=-54, rz=-8)
    light(center=(38, -25, 12), span=70)
    render("labelled_carton", (40, -128, 56), (40, -28, 11), lens=48, res=(1500, 950), anchors={
        "label": (29.5, -27.2, 9), "sheet": (42, -46, .4), "tag": (67.4, -39.8, 6), "open": (48, -24, 28)})


@scene
def pack_out_levels():
    """A house cut open: basement, first, second floor and attic, with the stairs between them."""
    k.studio(z=-100.1)
    W, D, H = 230, 90, 96
    wp = [k.wall_paint(c) for c in ("#c8cdd0", "#dfe3da", "#d5dde3", "#d9cdbb")]
    fl = [tex("smooth_concrete_floor", 90, tint="#a9adb0", tint_f=.85), planks("wood_floor", val=1.4), planks("laminate_floor_02"), k.ply()]
    for lv in range(3):
        z = (lv - 1) * H
        box(0, 0, z, W, 4, H, wp[lv], .05)
        box(-4, -D, z, 4, D + 4, H, wp[lv], .05)
        box(W, -D, z, 4, D + 4, 3, wp[lv], .05)
        if lv:
            box(-4, -D, z - 8, 140, D, 8, fl[lv], .05)     # floor, open over the stair
            box(136, -D, z - 8, W - 136 + 4, D - 42, 8, fl[lv], .05)
            box(214, -42, z - 8, 20, 42, 8, fl[lv], .05)
        else:
            box(-4, -D, z - 4, W + 8, D + 4, 4, fl[lv], .05)
    # flights: 13 risers, rising to the right along the back wall
    for lv in range(2):
        z = (lv - 1) * H
        for i in range(13):
            box(136 + i * 6, -38, z, 6.05, 36, (i + 1) * (H / 13), k.lumber() if lv == 0 else plain("#efece4", .5), .05)
            if lv:
                box(135.4 + i * 6, -38.5, z + (i + 1) * (H / 13), 7, 37, .9, planks("wood_floor", val=1.4), .1)
    # contents
    cartons([(30, -24, *LG, dict(z=-H)), (50, -24, *LG, dict(z=-H)), (30, -24, *MD, dict(z=-H + 24)), (72, -30, *MD, dict(z=-H, rz=8))])
    ph("steel_frame_shelves_01", 104, -14, -H)
    ph("sofa_02", 46, -26, 0)
    ph("modern_coffee_table_01", 48, -66, 0)
    cartons([(96, -26, *LG, dict(z=0, rz=5)), (96, -26, *MD, dict(z=24)), (112, -64, *MD, dict(z=0, rz=-9))])
    ph("old_bed_frame", 34, -44, H, rz=0)
    box(18, -80, H + 18, 33, 72, 8, plain("#f2f1ec", .9), 2)
    ph("ClassicNightstand_01", 66, -14, H)
    cartons([(92, -22, 24, 20, 46, dict(z=H, label="WARDROBE")), (118, -24, *MD, dict(z=H, rz=4)), (92, -62, *MD, dict(z=H, rz=9))])
    light(center=(115, -40, 40), span=250)
    render("pack_out_levels", (235, -640, 170), (112, -30, 42), lens=62, res=(1500, 1350), anchors={
        "l0": (4, -88, -92), "l1": (4, -88, 4), "l2": (4, -88, 100), "s0": (170, -40, -56), "s1": (170, -40, 40), "exit": (226, -80, 2)})


@scene
def sparse_vs_full():
    k.studio()

    def bedroom(ox, full):
        with Group() as g:
            room(132, 120, 90, tex("Carpet012", 26, tint="#b7b0a4", tint_f=.85), "#d8dee0")
            ph("old_bed_frame", 60, -44, 0, scale=1.25)
            box(40, -88, 20, 42, 84, 9, plain("#f4f3ee", .95), 2.4)
            box(39.4, -88.6, 21, 43.2, 56, 9.2, tex("rough_linen", 30, tint="#7d93ad", tint_f=.7), 2.4)
            k.loft([(61, -14, 29, 15, 8, 4), (61, -14, 32, 16, 9, 3.4), (61, -14, 34.5, 13, 6.5, 3)], plain("#fbfaf6", .95))
            ph("ClassicNightstand_01", 98, -12, 0)
            if full:
                ph("wooden_display_shelves_01", 14, -40, 0, rz=90)
                ph("decorative_book_set_01", 11, -40, 30.5, rz=90, w=34)
                for i, n in enumerate(("ceramic_vase_01", "brass_vase_01", "ceramic_vase_04")):
                    ph(n, 11, -28 - i * 12, 43.5, h=11)
                ph("wicker_basket_01", 11, -40, 61.3, h=6)
                ph("fancy_picture_frame_01", 60, -1.4, 56, w=30)
                ph("ornate_mirror_01", 98, -1.6, 38, h=36)
                ph("Television_01", 118, -60, 21, rz=-90, h=16)
                ph("side_table_01", 118, -60, 0, rz=90)
                ph("vintage_suitcase", 106, -100, 0, w=46, rz=8)
                ph("boombox", 14, -94, 0, rz=60)
                ph("Ukulele_01", 6, -74, 0, rz=80, h=28)
                ph("throw_pillows_01", 62, -34, 30, w=34)
                ph("wicker_basket_01", 28, -104, 0, h=9)
                ph("potted_plant_04", 98, -12, 27, h=9)
        move(g.objs, dx=ox)

    bedroom(0, False)
    bedroom(168, True)
    light(center=(150, -50, 30), span=210)
    render("sparse_vs_full", (150, -520, 330), (148, -50, 26), lens=56, res=(1600, 900), anchors={"a": (66, -121, -3), "b": (234, -121, -3)})


@scene
def signing_documents():
    k.studio()
    box(-30, -40, -1.6, 90, 60, 1.6, tex("oak_wood_planks", 70), .3)
    ink, white, grey = plain("#1b1d22", .6), plain("#fdfdfb", .7), plain("#b9c0c9", .7)

    def sheet(title, x, y, rz, z, signed):
        with Group() as g:
            box(0, 0, z, 8.5, 11, .04, white, 0)
            k.text(title, .8, 9.9, z + .05, .46, ink, rot=(0, 0, 0), align="LEFT")
            box(.8, 9.35, z + .04, 6.9, .04, .01, plain("#2563eb", .5), 0)
            for i in range(11):
                box(.8, 8.7 - i * .52, z + .04, 6.9 if i % 4 != 3 else 4.2, .1, .008, grey, 0)
            box(.8, 1.5, z + .04, 3.6, .04, .01, ink, 0)
            k.text("Customer signature", .8, 1.1, z + .05, .24, plain("#6b7280", .6), rot=(0, 0, 0), align="LEFT")
            box(5.4, 1.5, z + .04, 2.2, .04, .01, ink, 0)
            k.text("Date", 5.4, 1.1, z + .05, .24, plain("#6b7280", .6), rot=(0, 0, 0), align="LEFT")
            if signed:
                pts = [(1 + i * .16, 1.95 + .34 * ((i * 7) % 5 - 2) / 2 * (1 - i / 26), z + .08) for i in range(18)]
                pipe(pts, .025, plain("#1d3f9e", .4), .12)
        move(g.objs, dx=x, dy=y, rz=rz)

    sheet("CERTIFICATE OF COMPLETION", 25, -16, -9, .02, False)
    sheet("CHANGE ORDER", 13.5, -13.5, -4, .1, False)
    with Group() as g:
        box(-.6, -1, .1, 9.7, 13.4, .25, tex("Wood049", 30), .12)
        box(2.4, 11, .4, 3.8, 1.4, .5, k.steel(), .2)
    move(g.objs, dx=0, dy=-15, rz=5)
    sheet("WORK AUTHORIZATION", 0, -15, 5, .38, True)
    pipe([(5.2, -14.4, .8), (9.6, -10.6, 1.1)], .19, plain("#1b2a4a", .25, coat=.6))
    cyl(9.4, -10.8, 1.1, .01, .01, k.black())
    # phone with the same paper on it
    with Group() as g:
        box(0, 0, .05, 6.8, 9.8, .3, plain("#1d2024", .3), .25)
        box(.3, .3, .36, 6.2, 9.2, .02, plain("#ffffff", .15, emit=.55), .1)
        k.text("Sign here", 3.4, 3.1, .4, .5, plain("#2563eb", .5), rot=(0, 0, 0))
        box(1, 2.2, .385, 4.8, 1.9, .005, plain("#dbe7ff", .4, emit=.4), 0)
        for i in range(6):
            box(.9, 8.3 - i * .55, .385, 4.9 if i % 3 != 2 else 3, .12, .006, plain("#9aa3af", .6), 0)
        box(.9, 9, .385, 3, .22, .006, ink, 0)
    move(g.objs, dx=-13, dy=-13, rz=9)
    ph("measuring_tape_01", 33, 0, 0, rz=40, scale=1)
    light(center=(10, -10, 0), span=45)
    render("signing_documents", (10, -43, 39), (10.6, -8.6, 0), lens=35, res=(1500, 850), anchors={"tablet": (-8.4, -3, .5), "auth": (4.6, -12.6, .5), "co": (17.6, -12.2, .3), "coc": (28, -15.2, .2)})


# ------------------------------------------------------------- second pictures

def paper(w=8.5, h=11, z=.02):
    box(0, 0, z, w, h, .04, plain("#fdfdfb", .7), 0)


def write(s, x, y, size=.3, color="#1b1d22", align="LEFT", z=.08):
    k.text(s, x, y, z, size, plain(color, .6), rot=(0, 0, 0), align=align)


def rule(x, y, w, color="#cbd2da", t=.03, z=.065):
    box(x, y, z, w, t, .008, plain(color, .7), 0)


@scene
def storage_map():
    """A 10 x 10 unit from above, one bay per room."""
    k.studio()
    W = 120
    box(-4, -W - 4, -3, W + 8, W + 8, 3, tex("smooth_concrete_floor", 90, tint="#c4c7c9", tint_f=.8, bump=.05), .1)
    wall = plain("#dfe5ea", .5, .1)
    for a in ((-4, 0, W + 8, 4), (-4, -W, 4, W), (W, -W, 4, W)):
        box(a[0], a[1], 0, a[2], a[3], 40, wall, .1)
    for i, (c, x, y, w, d) in enumerate((("#2563eb", 2, -40, 38, 38), ("#2f9e6e", 42, -40, 38, 38), ("#b45309", 82, -40, 36, 38), ("#2563eb", 2, -114, 34, 68), ("#c0392b", 84, -114, 34, 68))):
        for a in ((x, y, w, 1.3), (x, y + d - 1.3, w, 1.3), (x, y, 1.3, d), (x + w - 1.3, y, 1.3, d)):
            box(a[0], a[1], .02, a[2], a[3], .06, plain(c, .6), 0)
    for bx in (3, 43):
        for ix in (0, 1):
            for iy in (0, 1):
                for z in ((0, 16.05) if (bx, ix, iy) != (43, 1, 0) else (0,)):
                    carton(bx + 9 + ix * 18.2, -12 - iy * 18.2, *MD, z=z)
    for ix in (0, 1):
        carton(92 + ix * 17, -12, *SM, z=0)
        carton(92 + ix * 17, -12, *SM, z=12.7)
        carton(92 + ix * 17, -28, *SM, z=0)
    blanket(18, -62, 0, 26, 22, 30)
    ph("dining_chair_02", 14, -92, 0, rz=70)
    ph("dining_chair_02", 25, -103, 0, rz=100)
    blanket(101, -64, 0, 26, 24, 26, "#5d4a7a")
    ph("steel_frame_shelves_01", 104, -100, 0, rz=-90, h=44)
    light(center=(60, -60, 10), span=130)
    render("storage_map", (60, -165, 315), (60, -56, 6), lens=56, res=(1500, 1150), anchors={
        "kit": (21, -21, 32), "bed": (56, -16, 32), "off": (101, -12, 25), "din": (18, -62, 31), "liv": (101, -64, 27), "aisle": (60, -86, .3)})


@scene
def countertop_materials():
    """Five 14 in cut samples at real thickness, front edge toward the camera."""
    k.studio(z=0)
    W, D, G, Z = 14, 12, 15.8, 4
    chips = tex("oriented_strand_board", 5, tint="#c9a878", tint_f=.5, val=1.1)
    # laminate on particleboard, its front left corner swollen by water
    vs, nx = [], 30
    for i in range(nx + 1):
        up = .85 * max(0, 1 - i / nx * 1.8) ** 1.6
        vs += [(i / nx * W, -D, Z), (i / nx * W, 0, Z), (i / nx * W, 0, Z + 1.4), (i / nx * W, -D, Z + 1.4 + up)]

    def prism(name, vs, mat):
        fs = [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(nx) for j in range(4)] + [(0, 1, 2, 3), tuple(nx * 4 + j for j in range(4))]
        k.mesh(name, vs, fs, mat)

    prism("board", vs, k.stained(chips, center=(1, -D, Z + .6), radius=2.6, color="#4a3018", strength=.75, noise=40))
    prism("laminate", [p for i in range(nx + 1) for a, b in ((vs[i * 4 + 3], vs[i * 4 + 2]),) for p in ((a[0], a[1], a[2] + .01), (b[0], b[1], b[2] + .01), (b[0], b[1], b[2] + .08), (a[0], a[1], a[2] + .08))], tex("plastered_wall", 14, tint="#6f7d86", tint_f=.6, rough=.35, bump=0))
    box(G, -D, Z + .5, W, D, .5, plain("#e4e0d6", .35, coat=.2), .1)
    box(G, -D, Z, W, 1.2, .52, plain("#e4e0d6", .35, coat=.2), .08)
    box(2 * G, -D, Z, W, D, 1.25, GRANITE(), .1)
    x = 3 * G
    box(x, -D, Z, W, D, .75, tex("plywood", 24, val=1.05), .01)
    box(x, -D, Z + .76, W, D, .5, tex("plastered_wall_04", 60, val=.95), .01)
    tiles("z", (x + 1, 0, Z + 1.27), W - 1, D - 1.4, 4, 4, plain("#d9c9a6", .15, coat=.5, vary=.06), grout="#8f8a7e")
    x = 4 * G
    for i in range(10):
        box(x + i * 1.4, -D, Z, 1.4, D, 1.5, tex("oak_wood_planks", 40 + i % 3 * 9, rot=(0, 0, 90), val=(.95, 1.15, 1.05)[i % 3]), .02)
    for i in range(5):
        box(i * G + 2, -D + 2.5, 0, W - 4, D - 4, Z, k.white_paint(), .15)
    light(center=(43, -6, 5), span=60)
    render("countertop_materials", (38.6, -108, 56), (38.6, -6, 3), lens=46, res=(1600, 560), anchors={f"p{i}": (i * G + W / 2, -D, 0) for i in range(5)})


@scene
def fire_materials():
    k.studio()
    fl = tex("smooth_concrete_floor", 90, tint="#b9bcbe", tint_f=.85, bump=.05)
    for i in range(4):
        box(i * 74, -58, -3, 66, 58, 3, fl, .3)
    # hard, non-porous
    ph("round_wooden_table_01", 33, -28, 0, h=22)
    k.char(ph("brass_vase_01", 27, -24, 22, h=15), .2)
    k.char(ph("tea_set_01", 37, -34, 22, w=20), .25)
    k.char(ph("ceramic_vase_02", 11, -42, 0, h=12), .3)
    k.char(ph("ceramic_vase_01", 56, -44, 0, h=13), .2)
    # soft, porous
    k.char(ph("ArmChair_01", 103, -28, 0, rz=12), .35)
    k.char(ph("throw_pillows_01", 128, -46, 0, w=24), .3)
    # electronics
    k.char(ph("television_02", 172, -26, 0, rz=8, w=26), .5)
    k.char(ph("boombox", 200, -32, 0, w=20, rz=-10), .35)
    k.char(ph("classic_laptop", 184, -48, 0, w=15, rz=6), .35)
    # paper and photographs
    k.char(ph("decorative_book_set_01", 244, -22, 0, w=36), .2)
    k.char(ph("standing_picture_frame_01", 277, -24, 0, h=20, rz=-14), .1)
    for i in range(9):
        with Group() as g:
            box(-3, -2, .02 + i * .03, 6, 4, .03, plain("#efeadf" if i % 2 else "#e4dccb", .6), 0)
            box(-2.7, -1.7, .055 + i * .03, 5.4, 3.4, .006, plain(("#7d8b93", "#a08d70", "#5f6e5c")[i % 3], .5), 0)
        move(g.objs, dx=238 + (i * 13) % 34, dy=-46 + (i * 7) % 12, rz=(i * 41) % 60 - 30)
    light(center=(144, -30, 20), span=190)
    render("fire_materials", (144, -400, 150), (144, -28, 14), lens=45, res=(1600, 640), anchors={f"p{i}": (i * 74 + 33, -58, 0) for i in range(4)})


@scene
def sink_base_fit():
    """Two sink bases cut open at the front: a double bowl in a 36, a single in a 24."""
    k.studio()
    m = plain("#e9ecea", .4)
    room(92, 50, 58, planks(), "#d5dede", base_h=0)
    for x, w, n in ((8, 36, 2), (58, 24, 1)):
        base(x, w, "sink", m, fronts=False, end=True)
        k.counter(x - .5, w + 1, QUARTZ(), sink=(x + w / 2, w - 6))
        sw = (w - 6 - (1.4 if n == 2 else 0)) / n
        for i in range(n):
            k.sinkbowl(x + 3 + sw / 2 + i * (sw + 1.4), sw, depth=8 if n == 2 else 7.5)
            cyl(x + 3 + sw / 2 + i * (sw + 1.4), -13, 20.5, .8, 6, k.chrome())
        k.faucet(x + w / 2, -3.2, 36, 12, 7)
    li = bpy.data.lights.new("in", "AREA")
    li.size, li.energy = 40 * k.IN, 5
    o = bpy.data.objects.new("in", li)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = k.v(45, -52, 14), (1.35, 0, 0)
    light(center=(46, -20, 26), span=90)
    render("sink_base_fit", (46, -190, 37), (46, -10, 25), lens=62, res=(1500, 900), anchors={
        "al": (8, -23.4, 4), "ar": (44, -23.4, 4), "bl": (58, -23.4, 4), "br": (82, -23.4, 4),
        "sl": (11, -21, 33.5), "sr": (41, -21, 33.5), "tl": (61, -21, 33.5), "tr": (79, -21, 33.5),
        "dbl": (18, -20, 29), "sgl": (70, -20, 29), "side": (44, -23.4, 18)})


@scene
def two_estimates():
    k.studio()
    box(-16, -14, -1.6, 54, 34, 1.6, tex("oak_wood_planks", 70), .3)
    with Group() as g:
        paper()
        write("ESTIMATE", .8, 9.9, .5)
        rule(.8, 9.4, 6.9, "#2563eb", .05)
        write("Repair vanity wall and", .8, 8.7, .42)
        write("replace vanity", .8, 8.1, .42)
        write("1 LS", 7.7, 8.7, .42, align="RIGHT")
        rule(.8, 7.6, 6.9)
    move(g.objs, dx=0, dy=0, rz=3)
    rows = (("Protect floor and path", "1 LS"), ("Remove vanity and top", "1 EA"), ("Remove wet drywall", "18 SF"), ("New drywall, finished", "18 SF"), ("Base trim", "6 LF"),
            ("New vanity, 30 in", "1 EA"), ("Connect faucet, trap", "1 EA"), ("New mirror", "1 EA"), ("Prime and paint wall", "48 SF"))
    with Group() as g:
        paper()
        write("ESTIMATE", .8, 9.9, .5)
        rule(.8, 9.4, 6.9, "#2563eb", .05)
        for i, (a, b) in enumerate(rows):
            y = 8.75 - i * .92
            write(a, .8, y, .42)
            write(b, 7.7, y, .42, align="RIGHT")
            rule(.8, y - .42, 6.9)
    move(g.objs, dx=12.5, dy=0, rz=-2)
    pipe([(23.6, 2, .25), (24.9, 7.6, .25)], .19, plain("#1b2a4a", .25, coat=.6))
    ph("measuring_tape_01", -5.5, 7.5, 0, rz=30)
    light(center=(11, 5, 0), span=42)
    render("two_estimates", (10.6, -10, 32), (10.6, 5.1, 0), lens=48, res=(1500, 900), anchors={
        "lump": (5.4, 8.5, .1), "mirror": (17.3, 1.85, .1), "base": (17.0, 4.6, .1), "dry": (17.8, 6.5, .1)})


@scene
def house_ready():
    k.studio()
    room(170, 120, 96, planks("wood_floor", val=1.5), "#dbe2df")
    # closet alcove with its rod and shelf
    box(104, -26, 0, 3, 26, 90, k.wall_paint("#dbe2df"), .05)
    box(107, -24, 70, 63, 24, 1, k.white_paint(), .1)
    pipe([(107, -13, 66), (170, -13, 66)], .65, k.chrome(), .1)
    box(166.5, -26, 0, 3.5, 26, 90, k.wall_paint("#dbe2df"), .05)
    box(104, -26, 86, 66, 3, 6, k.wall_paint("#dbe2df"), .05)
    # window and door casing
    box(20, -.9, 38, 38, 1, 44, k.white_paint(), .1)
    box(22.5, -1, 40.5, 33, .3, 39, plain("#eaf3fb", .3, emit=.9), 0)
    box(38.3, -1.3, 40.5, 1.4, .5, 39, k.white_paint(), .05)
    box(22.5, -1.3, 59.5, 33, .5, 1.2, k.white_paint(), .05)
    ph("wooden_display_shelves_01", 78, -10, 0)
    box(8, -.5, 14, 2.8, .5, 4.6, plain("#c9ced1", .5), .1)
    box(44, -120, .02, 32, 84, .16, plain("#c9b089", .8), 0)
    light(center=(85, -45, 40), span=150)
    render("house_ready", (112, -300, 128), (84, -36, 40), lens=46, res=(1500, 1000), anchors={
        "paint": (80, 0, 82), "power": (9.4, -.5, 17), "floor": (118, -66, .2), "shelf": (88, -18, 40), "rod": (138, -13, 66), "path": (60, -92, .3), "trim": (12, -.7, 3)})


@scene
def packing_supplies():
    k.studio()
    box(-8, -58, -1.6, 156, 62, 1.6, tex("oak_wood_planks", 70), .3)
    kraft, white = tex("Cardboard004", 30, val=1.05, sat=.7, bump=.03), plain("#fbfbf8", .6)
    # bundle of packing paper
    for i in range(26):
        box(2 + (i * 7 % 5) * .08, -28 + (i * 3 % 4) * .08, i * .26, 26, 20, .26, plain("#ece7da" if i % 2 else "#e2dccd", .9), .02)
    box(13.5, -28.2, 0, 2, 20.6, 6.85, plain("#2563eb", .5), 0)

    def roll(x, y, r, h, core, mat, z=0):
        k.loft([(x, y, z, r, r, 2), (x, y, z + h, r, r, 2), (x, y, z + h, core, core, 2), (x, y, z, core, core, 2)], mat, cap0=False, cap1=False, subsurf=0)
        k.loft([(x, y, z + .02, core, core, 2), (x, y, z + h - .02, core, core, 2), (x, y, z + h - .02, core - .25, core - .25, 2), (x, y, z + .02, core - .25, core - .25, 2)], kraft, cap0=False, cap1=False, subsurf=0)

    tape = plain("#c08e4c", .22, coat=.4)
    for x, y, z in ((38, -40, 0), (38, -40, 2.1), (38.2, -39.8, 4.2), (45, -43, 0)):
        roll(x, y, 2.9, 2, 1.55, tape, z)
    # bubble wrap: a clear roll with rows of bubbles
    clear = plain("#e6f0f5", .12, alpha=.42, coat=.8)
    roll(48, -14, 8.5, 24, 1.6, plain("#dfe9ee", .2, alpha=.55, coat=.6))
    vs, fs = [], []
    n, seg = 34, 6
    for r in range(17):
        for i in range(n):
            a = 2 * k.math.pi * (i + r % 2 / 2) / n
            c, s = k.math.cos(a), k.math.sin(a)
            if s > .3:
                continue
            b = len(vs)
            zc = 1.1 + r * 1.36
            for q in range(seg):
                t = 2 * k.math.pi * q / seg
                du, dz = .62 * k.math.cos(t), .62 * k.math.sin(t)
                vs.append((48 + 8.5 * c - s * du, -14 + 8.5 * s + c * du, zc + dz))
            vs.append((48 + 9.0 * c, -14 + 9.0 * s, zc))
            fs += [(b + q, b + (q + 1) % seg, b + seg) for q in range(seg)]
    k.mesh("bubbles", vs, fs, clear, smooth=True, subsurf=1)
    roll(68, -16, 2.6, 20, 1.5, plain("#cfe0ea", .06, alpha=.75, coat=1))      # stretch wrap
    # a box of corner protectors, ten of them out on the table
    carton(92, -16, 20, 16, 12, label="CORNERS", sub="BOX OF 100")
    for i in range(10):
        x, y = 80 + (i % 5) * 5.6, -36 - (i // 5) * 6
        with Group() as g:
            for a in ((0, 0, 0, 4, 4, .25), (0, 0, 0, 4, .25, 2.2), (0, 0, 0, .25, 4, 2.2)):
                box(*a, kraft, .03)
        move(g.objs, dx=x, dy=y, rz=(i * 37) % 40 - 20)
    # folded moving pads and a folded mattress cover
    for i, c in enumerate(("#4f6f9f", "#3f5c88", "#5b7bab", "#4f6f9f")):
        k.loft([(120, -18, i * 2.6, 11.5, 9, 10), (120, -18, i * 2.6 + 1.3, 12, 9.5, 8), (120, -18, i * 2.6 + 2.6, 11.5, 9, 10)], tex("poly_wool_herringbone", 14, tint=c, tint_f=.72, bump=.9))
    box(112, -48, 0, 20, 14, 1.4, plain("#eef3f6", .1, alpha=.7, coat=.8), .4)
    box(117, -44, 1.42, 10, 6, .03, white, 0)
    k.text("MATTRESS", 122, -40.3, 1.48, 1.15, plain("#1b1d22", .6), rot=(0, 0, 0))
    k.text("COVER, QUEEN", 122, -42.3, 1.48, .8, plain("#1b1d22", .6), rot=(0, 0, 0))
    # labels and markers
    roll(14, -44, 2.4, 3, 1.1, white)
    box(16.4, -46.2, .02, 9, 3, .03, white, 0)
    k.text("KITCHEN 01", 20.8, -44.7, .08, .95, plain("#1b1d22", .6), rot=(0, 0, 0))
    for i in range(2):
        pipe([(4, -40 - i * 2.4, .45), (9.6, -39.4 - i * 2.4, .45)], .42, k.black())
        pipe([(9.6, -39.4 - i * 2.4, .45), (11.2, -39.2 - i * 2.4, .45)], .44, plain("#c0392b" if i else "#2563eb", .4))
    light(center=(70, -26, 8), span=120)
    render("packing_supplies", (70, -205, 118), (70, -26, 3), lens=50, res=(1600, 900), anchors={
        "paper": (8, -26, 7), "labels": (21, -46, .3), "tape": (38, -40, 6.4), "bubble": (48, -14, 24.5), "wrap": (68, -16, 20.4), "corner": (92, -42, 1), "cbox": (94, -16, 12.3), "pads": (120, -20, 10.6), "cover": (128, -46, 1.6)})


@scene
def picture_layers():
    """The layers of a packed picture, pulled apart from the wall side to the front."""
    k.studio()
    box(-16, -44, -1.6, 190, 60, 1.6, tex("oak_wood_planks", 70), .3)
    ph("fancy_picture_frame_02", 12, 0, 0, h=30, rz=28)
    kraft = tex("Cardboard004", 30, val=1.05, sat=.7, bump=.03)

    def pane(x, w, h, t, mat, rz=28, z=0, d=0):
        with Group() as g:
            box(-w / 2, -t / 2 + d, z, w, t, h, mat, .05)
        move(g.objs, dx=x, dy=0, rz=rz)

    pane(47, 32, 34, .12, plain("#eef2f1", .3, alpha=.62, coat=.4))
    with Group() as g:
        for sx in (-1, 1):
            for z in (0, 26):
                fo = plain("#2f343a", .85)
                box(sx * 16.4 - 3.5 + (-sx * 3.0), -2.4, z if z == 0 else z - .0, 7, 4.8, 7, fo, .4)
    move(g.objs, dx=80, rz=28)
    fo = tex("polystyrene", 30)
    pane(112, 36, 37, 2, fo)
    with Group() as g:
        carton(0, 0, 40, 6, 40, label="ART 02", sub="THIS SIDE UP", fragile=True)
    move(g.objs, dx=148, rz=28)
    light(center=(80, -8, 18), span=130)
    render("picture_layers", (70, -250, 74), (79, -4, 17), lens=52, res=(1600, 800), anchors={
        "art": (12, -4, 28), "sheet": (47, -2, 28), "corner": (92, 4, 30), "foam": (112, -2, 34), "box": (150, -5, 5)})


@scene
def shower_pan_layers():
    k.studio(z=-13)
    W, D = 60, 42
    jm = k.lumber()
    for x in (0, 14.6, 29.2, 43.8, 58.5):
        box(x, -D - 8, -12.6, 1.5, D + 8, 9.25, jm, .08)
    box(0, -D - 9.5, -12.6, W, 1.5, 9.25, jm, .08)
    box(0, -D - 9.5, -3.3, W, D + 9.5, .75, k.ply(), .03)
    wall = tex("plastered_wall_04", 60, val=1.15)
    box(0, 0, -2.5, W, .5, 38, wall, .03)
    box(0, .5, -2.5, W, 3.5, 38, jm, .05)
    # sloped bed: high at the edges, low at the drain
    cx, cy = 34, -20
    mortar = tex("plastered_wall", 24, tint="#a9a6a0", tint_f=.6, bump=.7)

    def slope(x0, x1, lift, mat, t=None):
        n, vs, fs = 26, [], []
        for j in range(n + 1):
            for i in range(n + 1):
                x, y = x0 + (x1 - x0) * i / n, -D + D * j / n
                d = max(abs(x - cx) / 34, abs(y - cy) / 22)
                vs.append((x, y, -2.5 + 1.0 + 1.5 * min(1, d) + lift))
        q = n + 1
        fs = [(j * q + i, j * q + i + 1, (j + 1) * q + i + 1, (j + 1) * q + i) for j in range(n) for i in range(n)]
        b = len(vs)
        edge = [i for i in range(q)] + [j * q + n for j in range(1, q)] + [n * q + i for i in range(n - 1, -1, -1)] + [j * q for j in range(n - 1, 0, -1)]
        vs += [(vs[e][0], vs[e][1], -2.5 if t is None else vs[e][2] - t) for e in edge]
        m = len(edge)
        fs += [(edge[i], edge[(i + 1) % m], b + (i + 1) % m, b + i) for i in range(m)]
        return k.mesh("slope", vs, fs, mat, smooth=False)

    slope(10, W, 0, mortar)
    mem = plain("#d9742f", .5, coat=.2)
    slope(22, W, .08, mem, .06)
    box(22, -.12, -.5, W - 22, .12, 26, mem, 0)
    # floor tile: 2 in squares that follow the slope
    tm = plain("#b9c3c4", .15, coat=.4, vary=.12)
    for i in range(13):
        for j in range(20):
            x, y = 35 + i * 2.1, -1.6 - j * 2.1
            if x + 2 > W or y < -D + .5 or (abs(x + 1 - cx) < 2.6 and abs(y - 1 - cy) < 2.6):
                continue
            d = max(abs(x + 1 - cx) / 34, abs(y - 1 - cy) / 22)
            box(x, y - 2, -2.5 + 1.12 + 1.5 * min(1, d), 2, 2, .3, tm, .04)
    tiles("y", (40, -.12, 1.2), W - 40, 34, 12, 6, plain("#eef0ee", .12, coat=.5, vary=.04), "half", grout="#a9b2b3")
    box(cx - 2.2, cy - 2.2, -1.42, 4.4, 4.4, .34, k.steel(), .1)
    for i in range(4):
        for j in range(4):
            cyl(cx - 1.35 + i * .9, cy - 1.35 + j * .9, -1.09, .25, .03, k.black(), seg=12, bevel=0)
    cyl(cx, cy, -12, 1.5, 9, plain("#f1f1ee", .35))
    # curb: framed, membrane over it, then tile
    box(0, -D - 5, -2.5, W, 4.6, 4.6, jm, .08)
    box(22, -D - 5.15, -2.5, W - 22, 4.95, 4.75, mem, .05)
    for i in range(2):
        box(40 + i * 10.1, -D - 5.5, 2.3, 10, 5.5, .4, tm, .05)
        box(40 + i * 10.1, -D - 5.6, -2.5, 10, .4, 4.75, tm, .05)
    light(center=(32, -24, 4), span=80)
    render("shower_pan_layers", (-34, -158, 74), (31, -22, 6), lens=50, res=(1500, 1100), anchors={
        "sub": (5, -24, -2.5), "bed": (16, -26, -.4), "mem": (28, -34, -.2), "up": (30, -.2, 18), "tile": (48, -30, .2), "drain": (cx, cy, -1), "curb": (50, -D - 3, 2.6), "wall": (52, -.6, 30)})


@scene
def bathroom_shots():
    """The bathroom from above, with the field of view of each photo on the floor."""
    bathroom()
    for x, y, z, a, r, half, c in ((92, -58, .5, 146, 52, 24, "#2563eb"), (40, -50, 19, 158, 38, 26, "#15803d"), (56, -44, .56, 118, 20, 22, "#b45309"), (82, -45, .62, 90, 20, 26, "#b91c1c")):
        pts = [(x, y)] + [(x + r * k.math.cos(k.math.radians(a + half * t / 5)), y + r * k.math.sin(k.math.radians(a + half * t / 5))) for t in range(-5, 6)]
        k.poly(pts, z, .05, plain(c, .6, alpha=.38, emit=.25), 0)
        cyl(x, y, .5, .35, z, k.black())
        cyl(x, y, z, 1.7, 2.2, plain(c, .4))
    light(center=(48, -25, 38), span=100)
    render("bathroom_shots", (76, -170, 236), (48, -26, 22), lens=46, res=(1500, 1150), anchors={
        "door": (92, -58, 2.8), "wet": (40, -50, 21), "toilet": (56, -44, 2.8), "vanity": (82, -45, 2.8), "valve": (15, -1, 46), "tile": (0, -30, 60), "gfci": (95.4, -.5, 49)})


@scene
def shower_types():
    """Prefab unit and tiled shower, each in its own alcove. Head and valve on the end wall."""
    k.studio()
    wp = k.wall_paint("#d5dcdc")
    W, D, G = 48, 34, 78
    box(-6, -58, -3, G + W + 12, 64, 3, planks("laminate_floor_03", val=1.05), .05)
    for x in (0, G):
        box(x - 4, 0, 0, W + 8, 4, 92, wp, .05)
        box(x - 4, -D - 2, 0, 4, D + 2, 92, wp, .05)
        box(x + W, -D - 2, 0, 4, D + 2, 30, wp, .05)
    # prefab: base, three smooth panels with a moulded shelf
    pf = plain("#f4f5f3", .16, coat=.5)
    c = (W / 2, -D / 2)
    k.loft([(c[0], c[1], 0, W / 2 - .1, D / 2 - .1, 40), (c[0], c[1], 4.6, W / 2 - .1, D / 2 - .1, 40), (c[0], c[1], 5, W / 2 - .4, D / 2 - .4, 40), (c[0], c[1], 5, W / 2 - 2.6, D / 2 - 2.6, 14),
            (c[0], c[1], 2.4, W / 2 - 3.4, D / 2 - 3.4, 12), (c[0], c[1], 1.8, 3, 3, 3)], pf, n=96, subsurf=0)
    cyl(c[0], c[1], 1.8, 2, .3, k.chrome())
    box(.05, -.9, 5, W - .1, .9, 72, pf, .3)
    box(.05, -D, 5, .9, D, 72, pf, .3)
    box(W - .95, -D, 5, .9, D, 26, pf, .3)
    for z in (36, 50):
        box(W / 2 - 9, -4.4, z, 18, 3.6, 1.2, pf, .5)
    box(W / 2 - .15, -.96, 5, .3, .08, 31, plain("#c9cecd", .4), 0)
    # tiled: sloped pan, curb, niche
    x = G
    tw = plain("#dfe5e4", .1, coat=.5, vary=.05)
    niche = lambda u, w_, i: 14 < u < 34 and 40 < w_ < 54  # noqa: E731
    tiles("y", (x, 0, 2), W, 78, 12, 6, tw, "half", grout="#93a0a1", skip=niche)
    tiles("x+", (x, 0, 2), D, 78, 12, 6, tw, "half", grout="#93a0a1")
    box(x + 13, -.5, 39.6, 22, .3, 14.6, plain("#6f7f83", .4), 0)
    for a in ((12.4, 39, 23, .7), (12.4, 53.6, 23, .7), (12.4, 39, .7, 15), (34.7, 39, .7, 15)):
        box(x + a[0], -.9, a[1], a[2], .6, a[3], k.steel(), .03)
    tiles("z", (x, 0, 1.4), W, D, 2, 2, plain("#7d8b8e", .3, vary=.12), grout="#c2c7c6")
    cyl(x + 24, -D / 2, 1.75, 2.1, .15, k.chrome())
    box(x, -D - 4.6, 0, W, 4.6, 5, tw, .1)
    box(x + W - .4, -D, 5, .4, D, 25, tw, .02)
    for px in (0, G):
        with Group() as g:
            k.shower_trim(-17, -1 if px == 0 else -.5, 42, 76)
        move(g.objs, rz=90, dx=px)
    light(center=(64, -20, 42), span=125)
    render("shower_types", (128, -290, 96), (60, -14, 40), lens=54, res=(1500, 1000), anchors={
        "base": (30, -30, 5), "panel": (32, -1, 60), "seam": (24, -1, 24), "pan": (G + 32, -20, 1.8), "wall": (G + 38, -.6, 66), "curb": (G + 28, -D - 3, 5), "niche": (G + 28, -1, 46)})


@scene
def move_order():
    """One room from above: what goes first, what goes next and what stays."""
    k.studio()
    carpet = tex("Carpet012", 26, tint="#c3b9a8", tint_f=.8)
    wetc = k.stained(carpet, center=(32, -52, 0), radius=52, color="#221c15", strength=.78, noise=1.6, edge=.12)
    room(200, 130, 60, wetc, "#d3dcdc")
    # wet: boxes, rug, books on the floor, chair
    cartons([(24, -58, *MD, dict(rz=12)), (26, -57, *SM, dict(z=16.05, rz=-8)), (44, -74, *SM, dict(rz=-20))])
    ph("ArmChair_01", 22, -92, 0, rz=140)
    ph("decorative_book_set_01", 56, -48, 0, w=24, rz=14)
    ph("throw_pillows_01", 60, -92, 0, w=22, rz=30)
    # next: against the wet wall, in the way of the work
    ph("wooden_display_shelves_01", 26, -10, 0)
    ph("ClassicNightstand_01", 62, -12, 0)
    ph("hanging_picture_frame_01", 92, -1.2, 32, h=20)
    # stays
    ph("sofa_03", 154, -30, 0, w=84)
    ph("modern_coffee_table_01", 152, -76, 0)
    ph("potted_plant_01", 188, -108, 0, h=34)
    for i, (c, x, y, w, d) in enumerate((("#b91c1c", 6, -112, 72, 78), ("#b45309", 6, -26, 100, 22), ("#15803d", 110, -120, 86, 116))):
        for a in ((x, y, w, 1.6), (x, y + d - 1.6, w, 1.6), (x, y, 1.6, d), (x + w - 1.6, y, 1.6, d)):
            box(a[0], a[1], .05, a[2], a[3], .08, plain(c, .6), 0)
    light(center=(100, -60, 20), span=180)
    render("move_order", (108, -262, 300), (100, -52, 4), lens=50, res=(1500, 1050), anchors={
        "first": (30, -64, 20), "next": (30, -14, 40), "stay": (152, -50, 18), "path": (92, -84, .2)})


@scene
def vanity_materials():
    """Four 12 in cabinet panels, each showing what water does at the bottom edge."""
    k.studio(z=0)
    W, L, G, Z = 12, 12, 14.2, 4
    chips = tex("oriented_strand_board", 4, tint="#c9a878", tint_f=.5, val=1.1)
    skin = plain("#eceae4", .4)

    def strip(x, z0, t, lift, swell, mat, n=40, wob=0):
        """A panel along y; toward its front end it rises by `lift` and thickens by `swell`."""
        vs, m = [], 12
        for i in range(n + 1):
            f = max(0, (i / n - .4) / .6) ** 2
            for c in range(m + 1):
                q = 1 + wob * k.math.sin(c * 1.9)
                vs += [(x + W * c / m, -L * i / n, z0 + lift * f), (x + W * c / m, -L * i / n, z0 + t + (lift + swell * q) * f)]
        at = lambda i, c, top: (i * (m + 1) + c) * 2 + top  # noqa: E731
        fs = [(at(i, c, top), at(i, c + 1, top), at(i + 1, c + 1, top), at(i + 1, c, top)) for i in range(n) for c in range(m) for top in (0, 1)]
        fs += [(at(i, c, 0), at(i + 1, c, 0), at(i + 1, c, 1), at(i, c, 1)) for i in range(n) for c in (0, m)]
        fs += [(at(i, c, 0), at(i, c + 1, 0), at(i, c + 1, 1), at(i, c, 1)) for i in (0, n) for c in range(m)]
        return k.mesh("strip", vs, fs, mat)

    wet = lambda m, x: k.stained(m, center=(x + W / 2, -L - 2.5, Z), radius=3.6, color="#5a3d22", strength=.5, noise=26)  # noqa: E731
    # particleboard: swollen edge, crumbs under it
    strip(0, Z, .75, 0, .95, wet(chips, 0), wob=.12)
    strip(0, Z + .76, .04, 1.1, 0, skin)
    rng = k.random.Random(4)
    for _ in range(60):
        q = rng.uniform(.08, .3)
        box(rng.uniform(.5, W - .5), -L - rng.uniform(.1, 2.4), .01, q, q * .8, q * .5, chips, .02)
    # plywood: layers opening like a book
    x = G
    for i in range(7):
        strip(x, Z + i * .125, .115, max(0, i - 2) * .33, 0, wet(tex("plywood", 24 + i, rot=(0, 0, 90 * (i % 2)), val=(1.25, .85)[i % 2]), x))
    # solid wood: a split board that has cupped
    x = 2 * G
    wood = wet(tex("oak_wood_planks", 34, rot=(0, 0, 90)), x)
    for a, b, d in ((0, 6.6, -1), (6.6, 5.4, 1)):
        vs, n, m = [], 16, 12
        for j in range(n + 1):
            for i in range(m + 1):
                cx = a + b * i / m
                vs.append((x + cx + d * .26 * (j / n) ** 2, -L * j / n, Z + .8 + .02 * abs(cx - 6) ** 2 * (.3 + .7 * j / n)))
        q = m + 1
        o = k.mesh("solid", vs, [(j * q + i, j * q + i + 1, (j + 1) * q + i + 1, (j + 1) * q + i) for j in range(n) for i in range(m)], wood)
        so = o.modifiers.new("t", "SOLIDIFY")
        so.thickness, so.offset = .8 * k.IN, -1 if o.data.polygons[0].normal.z > 0 else 1
    # laminate skin lifting off its board
    x = 3 * G
    box(x, -L, Z, W, L, .75, wet(chips, x), .01)
    strip(x, Z + .77, .05, 1.9, 0, plain("#5f7484", .35, coat=.2))
    for i in range(4):
        box(i * G + 2, -L + 3, 0, W - 4, L - 4, Z, k.white_paint(), .15)
    light(center=(31, -6, 5), span=52)
    render("vanity_materials", (27.3, -86, 38), (27.3, -6, 3.2), lens=48, res=(1600, 620), anchors={f"p{i}": (i * G + W / 2, -L, 0) for i in range(4)})


@scene
def cut_line_reply():
    """The changed line, the sketch and the photo. The print shows flood_cut.png from the render folder."""
    k.studio()
    box(-16, -14, -1.6, 54, 34, 1.6, tex("oak_wood_planks", 70), .3)
    with Group() as g:
        paper()
        write("ESTIMATE, REVIEWED", .7, 9.9, .44)
        rule(.7, 9.4, 7.1, "#2563eb", .05)
        for i, (a, b) in enumerate((("Baseboard", "11 LF"), ("Remove wet drywall", "22 SF"), ("New drywall", "22 SF"), ("Paint two walls", "88 SF"), ("Paint baseboard", "11 LF"))):
            y = 8.6 - i * 1.15
            write(a, .7, y, .42)
            write(b, 6.4 if i == 2 else 7.8, y, .42, align="RIGHT")
            rule(.7, y - .5, 7.1)
            if i == 2:
                box(4.55, y - .04, .085, 2.0, .09, .01, plain("#b91c1c", .5), 0)
                write("12 SF", 7.95, y + .02, .44, "#b91c1c", "RIGHT")
    move(g.objs, dx=-1, dy=0, rz=2)
    with Group() as g:
        paper(9, 7.4)
        blue = "#1d3f9e"
        for a in ((1.2, 5.2, 6, .09), (1.2, 1.2, .09, 4.09)):
            box(a[0], a[1], .065, a[2], a[3], .01, plain("#1b1d22", .6), 0)
        for a in ((1.2, 4.6, 6, .5), (1.4, 1.2, .5, 3.9)):
            box(a[0], a[1], .062, a[2], a[3], .006, plain("#f3b0a8", .7), 0)
        write("6 LF", 4.2, 5.75, .5, blue, "CENTER")
        write("5 LF", .15, 3.2, .4, blue)
        write("(5 + 6) x 2 ft", 5.0, 3.2, .52, blue, "CENTER")
        write("= 22 SF", 5.0, 2.3, .56, blue, "CENTER")
    move(g.objs, dx=9.8, dy=4.6, rz=-3)
    with Group() as g:
        box(0, 0, .02, 6.6, 5.2, .04, plain("#fdfdfb", .5), 0)
        im = bpy.data.materials.new("print")
        im.use_nodes = True
        t = im.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(k.OUT / "flood_cut.png"))
        im.node_tree.links.new(t.outputs["Color"], im.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
        o = k.mesh("print", [(.25, .8, .075), (6.35, .8, .075), (6.35, 4.95, .075), (.25, 4.95, .075)], [(0, 1, 2, 3)], im)
        uv = o.data.uv_layers.new()
        for li, vi in zip(o.data.loops, range(4)):
            uv.data[li.index].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][li.vertex_index]
        write("PHOTO 9", .3, .42, .36)
    move(g.objs, dx=11.2, dy=-1.8, rz=4)
    pipe([(21.4, 5.5, .25), (22.6, 11, .25)], .19, plain("#1b2a4a", .25, coat=.6))
    light(center=(10, 5, 0), span=42)
    render("cut_line_reply", (9.6, -9.5, 32), (9.6, 5, 0), lens=48, res=(1500, 900), anchors={
        "line": (3.6, 6.35, .1), "sketch": (17.4, 7.2, .1), "photo": (16.6, 1.2, .1)})


if __name__ == "__main__":
    args = [a for a in sys.argv[sys.argv.index("--") + 1:] if a not in ("--draft", "--anchors")]
    k.setup(args[0], args[1])
    for name in args[2:] or SCENES:
        k.reset()
        try:
            SCENES[name]()
        except Exception as e:  # keep the batch going; the failure is printed and the PNG is missing
            print(f"FAILED {name}: {type(e).__name__}: {e}")
