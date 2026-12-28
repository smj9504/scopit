"""Rooms after a loss, during the work, and before it. Units are metres."""
import math

import papers
from kit import *

OUT = "suburban_garden"
GYP = ("gyp", (0.42, 0.34, 0.25), 0.9)
PI2 = math.pi / 2


def trim():
    return plain("trim", (0.86, 0.85, 0.82), 0.35)


def wall_picture(x, y, z, w=0.62, frame=None):
    """A framed print hanging flat on a back wall whose face is at `y`. `z` is its lower edge."""
    h = w * 0.76
    wood = frame or plain("frame", (0.16, 0.1, 0.06), 0.4)
    b = 0.028
    for dz in (0, h - b):
        box((w, 0.026, b), (x, y - 0.013, z + dz), wood, 0.002)
    for dx in (-(w - b) / 2, (w - b) / 2):
        box((b, 0.026, h - 2 * b), (x + dx, y - 0.013, z + b), wood, 0.002)
    box((w - b, 0.008, h - b), (x, y - 0.005, z + b / 2), plain("mat-board", (0.82, 0.81, 0.77), 0.8))
    decal((w * 0.7, w * 0.7 * 660 / 900), (x, y - 0.0105, z + h / 2), papers.landscape_print(), (PI2, 0, 0))


def blue_tape():
    return plain("tape", (0.02, 0.12, 0.45), 0.5)


def shell(w, d, h, paint, floor, win=None, ceiling=None, bright=1.0):
    """Floor, ceiling, left wall (x = 0, with a window) and right wall. The back wall at y = d is up to the scene."""
    box((w + 0.2, d + 1.6, 0.05), (w / 2, d / 2 - 0.6, -0.05), floor)
    box((w + 0.2, d + 1.6, 0.05), (w / 2, d / 2 - 0.6, h), ceiling or plain("ceiling", (0.8, 0.79, 0.77), 0.85))
    wall_with_opening(d + 1.4, h, 0.12, (-0.06, -1.4, 0), PI2, paint, win and (win[0] + 1.4, win[1], win[2] + 1.4, win[3]))
    if win:
        window(win[0] + 1.4, win[1], win[2] + 1.4, win[3], (-0.06, -1.4, 0), PI2, trim(), (2, 2))
        cy, cz = (win[0] + win[2]) / 2, (win[1] + win[3]) / 2
        area((-0.35, cy, cz + 0.2), (w * 0.6, cy + 0.4, 0.4), win[2] - win[0], 150 * bright, (0.92, 0.96, 1.0), win[3] - win[1])
    box((0.12, d + 1.6, h), (w + 0.06, d / 2 - 0.6, 0), paint)
    area((w * 0.6, -0.6, h - 0.12), (w * 0.5, d * 0.7, 0.5), 1.6, 62 * bright, (1, 0.93, 0.83))


def drying_room():
    start(OUT, 0.9, 2.2, exposure=0.3)
    paint = wall_paint("sage", (0.62, 0.62, 0.56))
    white, tape = trim(), blue_tape()
    shell(5.2, 4.4, 2.6, paint, surface("laminate_floor_02", 2.2, wet=puddle((3.4, 3.7), 0.75, 0.5, 0.05), rot=PI2), (1.9, 0.75, 3.7, 2.2))
    cut = 0.62
    box((1.55, 0.013, 2.6), (0.775, 4.4, 0), paint)
    box((2.35, 0.013, 2.6 - cut), (2.725, 4.4, cut), paint)
    studs(1.6, 3.9, 4.455, 0.7, surface("coated_pine", 1.2, bright=1.15))
    box((2.4, 0.013, 0.7), (2.7, 4.51, 0), plain(*GYP))
    baseboard((1.5, 4.392), (0.0, 4.392), white)
    baseboard((5.2, 0.0), (5.2, 4.39), white)
    # Doorway closed off with plastic sheeting and a zipper
    for x in (3.94, 4.96):
        box((0.09, 0.03, 2.1), (x, 4.38, 0), white, 0.004)
        box((0.05, 0.004, 2.1), (x, 4.33, 0), tape)
    box((1.11, 0.03, 0.09), (4.45, 4.38, 2.1), white, 0.004)
    box((1.05, 0.013, 0.5), (4.425, 4.4, 2.1), paint)
    box((0.3, 0.013, 2.6), (5.1, 4.4, 0), paint)
    sheet(1.08, 2.14, (4.45, 4.33, 0.0), film(opacity=0.5), ripple=0.02, waves=7)
    box((1.16, 0.004, 0.05), (4.45, 4.305, 2.09), tape)
    tube([(4.45, 4.29, 0.15), (4.45, 4.29, 1.95)], 0.007, plain("zip", (0.55, 0.05, 0.04), 0.5), False)
    box((1.5, 0.05, 2.6), (4.5, 6.2, 0), plain("hall", (0.55, 0.52, 0.47), 0.8))
    area((4.5, 5.6, 2.3), (4.5, 5.2, 0), 0.8, 25)
    outlet((0.9, 4.393, 0.38))
    air_mover((1.55, 3.45, 0), math.radians(205))
    air_mover((3.3, 3.25, 0), math.radians(160))
    dehumidifier((2.35, 2.75, 0), math.radians(18))
    cable = plain("cable", (0.75, 0.33, 0.03), 0.5)
    tube([(2.45, 3.0, 0.2), (2.2, 3.4, 0.012), (1.5, 3.95, 0.012), (1.0, 4.1, 0.012), (0.9, 4.33, 0.1), (0.9, 4.37, 0.35)], 0.006, cable)
    tube([(2.62, 2.8, 0.12), (3.0, 2.6, 0.012), (3.9, 2.8, 0.012), (4.7, 2.3, 0.012), (5.15, 1.6, 0.012)], 0.009, plain("hose", (0.3, 0.45, 0.55), 0.3))
    # Sofa pushed aside and lifted onto foam blocks
    # Uneven cloth: the fine weave of the linen texture makes wavy patterns at this angle
    sofa((0.72, 2.2, 0.05), PI2, 1.9, plain("sofa-cloth", (0.21, 0.33, 0.47), 0.95, bump=0.25, bump_scale=260))
    foam = plain("foam", (0.25, 0.45, 0.75), 0.9)
    for x in (0.38, 1.06):
        for y in (1.37, 3.03):
            box((0.12, 0.12, 0.05), (x, y, 0), foam)
    for i, x in enumerate((1.95, 2.75, 3.45)):
        decal((0.13, 0.0975), (x, 4.389, 0.94), papers.tag(f"mark{i}", f"  {'ABC'[i]}"), (PI2, 0, 0))
        box((0.11, 0.002, 0.03), (x, 4.387, 0.968), tape, rot=(0, math.radians((-3, 2, -1)[i]), 0))
    wall_picture(0.85, 4.393, 1.35)
    camera((4.35, -0.75, 1.55), (2.45, 3.6, 0.72), 25)
    spot("dehumidifier", (2.3, 2.5, 0.72))
    spot("air-mover", (3.25, 3.1, 0.42))
    spot("cut-wall", (2.75, 4.4, 0.55))
    spot("wall-mark", (2.75, 4.39, 1.0))
    spot("doorway", (4.25, 4.3, 1.45))
    spot("wet-floor", (3.85, 3.55, 0.0))
    spot("furniture", (0.95, 1.9, 0.6))
    spot("drain-hose", (4.0, 2.78, 0.0))
    return ("A living room being dried after a water leak. A dehumidifier and two air movers run on a wood floor. "
            "Wet drywall has been cut out along the bottom of one wall, and plastic sheeting closes off the doorway.")


def tops(name):
    """Height of the model placed last under this name."""
    return [o for o in bpy.data.objects if o.name.startswith(name) and "size" in o][-1]["size"][2]


def insulation(x0, x1, z0, z1, y, wet_to=0.0):
    m = mottled("fibreglass", (0.62, 0.24, 0.28), (0.86, 0.5, 0.52), 14, 1.0, 1.0, 95, 0.02)
    w = mottled("fibreglass-wet", (0.2, 0.075, 0.07), (0.42, 0.19, 0.17), 11, 0.45, 1.0, 80, 0.02)
    out = []
    if wet_to > z0:
        out.append(soft((x1 - x0, 0.1, wet_to - z0 + 0.03), ((x0 + x1) / 2, y, z0), w, 0.03, 0.05))
    out.append(soft((x1 - x0, 0.1, z1 - max(z0, wet_to)), ((x0 + x1) / 2, y, max(z0, wet_to)), m, 0.03, 0.05))
    return out


def open_wall():
    start(OUT, 0.5, 2.2, exposure=0.35)
    paint = wall_paint("cream", (0.68, 0.64, 0.55), [(0.45, 0, 0.55, 0.55, 0.5), (3.0, 0, 0.35, 0.5, 0.4)])
    pine = surface("coated_pine", 1.2, bright=1.1)
    floor = surface("laminate_floor_03", 2.2, wet=puddle((1.7, -0.25), 0.35, 0.45, 0.05), rot=0)
    box((6, 4, 0.05), (1.7, -1.6, -0.05), floor)
    # Opening x 0.75..2.6, z 0..1.15, with a rough top edge
    box((3.0, 0.013, 2.6), (-0.75, 0, 0), paint)
    box((2.4, 0.013, 2.6), (3.8, 0, 0), paint)
    box((1.85, 0.013, 1.45), (1.675, 0, 1.15), paint)
    gyp = plain("gyp-edge", (0.72, 0.7, 0.66), 0.95)
    torn_edge((0.75, 1.15), (2.6, 1.15), 0.014, 0.012, gyp)
    torn_edge((0.75, 0), (0.75, 1.15), 0.007, 0.004, gyp)
    torn_edge((2.6, 1.15), (2.6, 0), 0.007, 0.004, gyp)
    studs(0.55, 2.8, 0.055, 1.3, pine)
    box((2.6, 0.013, 1.35), (1.7, 0.108, 0), surface("oriented_strand_board", 1.2, bright=0.9))
    xs = [0.55 + 0.406 * i for i in range(6)]
    insulation(0.765, xs[1] - 0.02, 0.04, 1.2, 0.055, 0.5)
    insulation(xs[1] + 0.02, xs[2] - 0.02, 0.04, 1.2, 0.055, 0.62)
    insulation(xs[3] + 0.02, xs[4] - 0.02, 0.04, 1.2, 0.055, 0.42)
    insulation(xs[4] + 0.02, xs[5] - 0.02, 0.04, 1.2, 0.055, 0.3)
    # Copper line in the bay left open, with a failed elbow
    cu = plain("copper", (0.72, 0.32, 0.16), 0.28, 1.0, bump=0.1, bump_scale=60)
    x = xs[2] + 0.2
    tube([(x, 0.045, 0.0), (x, 0.045, 0.70)], 0.0145, cu, False)
    tube([(x, 0.045, 0.74), (x, 0.045, 1.3)], 0.0145, cu, False)
    for z in (0.69, 0.73):
        cyl(0.0195, 0.045, (x, 0.045, z), cu)
    green = plain("verdigris", (0.12, 0.36, 0.3), 0.8, bump=0.6, bump_scale=200)
    cyl(0.0205, 0.024, (x, 0.045, 0.712), green)
    water = glass("water", 0.0, (0.85, 0.93, 1))
    for i in range(5):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.006, location=(x + 0.004, 0.028, 0.66 - i * i * 0.022), segments=16, ring_count=10)
        bpy.context.object.scale = (1, 1, 1.4)
        bpy.context.object.data.materials.append(water)
    # Baseboard that came off, leaning; cut drywall piece; flashlight; meter on the wall
    baseboard((0.72, -0.008), (-2.0, -0.008), trim())
    baseboard((5, -0.008), (2.63, -0.008), trim())
    b = baseboard((0, 0), (1.5, 0), trim(), 0.13)
    b.location, b.rotation_euler = (1.55, -0.34, 0.013), (PI2 * 0.98, 0, 0.09)
    piece = box((0.5, 0.013, 0.42), (2.95, -0.13, 0.0), paint, rot=(-0.24, 0, 0.1))
    del piece
    moisture_meter((0.62, -0.17, 0.0), (0, 0, -0.35))
    decal((0.12, 0.09), (0.36, -0.009, 0.66), papers.tag("wall-tag", "A  34"), (PI2, 0, 0))
    box((0.09, 0.002, 0.03), (0.36, -0.0105, 0.69), blue_tape(), rot=(0, 0.04, 0))
    model("trashbag", (3.35, -0.55, 0), 0.4, height=0.55)
    area((-1.4, -2.2, 1.9), (1.6, 0, 0.6), 0.9, 75, (0.95, 0.97, 1.0))
    area((3.6, -2.4, 1.6), (1.6, 0, 0.4), 1.0, 22, (1, 0.88, 0.75))
    camera((1.35, -2.15, 1.18), (1.42, 0, 0.56), 32, 11)
    spot("pipe", (x, 0.03, 0.715))
    spot("insulation", (xs[1] + 0.2, 0, 0.35))
    spot("framing", (xs[3], 0, 0.55))
    spot("drywall-edge", (1.95, 0, 1.15))
    spot("wall-stain", (0.42, 0, 0.36))
    spot("meter", (0.62, -0.17, 0.03))
    spot("baseboard", (2.05, -0.25, 0.02))
    spot("floor", (1.25, -0.14, 0))
    spot("sheathing", (x + 0.12, 0.1, 0.95))
    return ("A wall opened after a leak. Behind the drywall are wood studs, wet insulation, and a corroded joint in a copper pipe. "
            "The removed baseboard lies on the wet floor, next to a moisture meter, and a tag with a reading is taped to the stained paint.")


def living_room():
    start(OUT, 0.9, 2.2, exposure=0.3)
    paint = wall_paint("blue-gray", (0.5, 0.55, 0.58), [(3.55, 4.2, 0.0, 0.9, 0.42), (4.6, 4.2, 0.0, 0.8, 0.5)])
    ceil = wall_paint("ceiling-stain", (0.8, 0.79, 0.77), [(3.5, 2.6, 2.6, 0.75, 0.75)])
    floor = surface("wood_floor", 2.6, wet=puddle((3.9, 2.7), 0.75, 0.5, 0.05), bright=0.95)
    shell(5.6, 4.2, 2.6, paint, floor, (1.0, 0.75, 2.8, 2.2), ceil)
    box((5.8, 0.1, 2.6), (2.8, 4.25, 0), paint)
    baseboard((5.6, 4.2), (0, 4.2), trim())
    baseboard((5.6, -1), (5.6, 4.19), trim())
    box((2.6, 1.9, 0.012), (2.05, 2.15, 0), surface("curly_teddy_natural", 0.7, bright=0.85), 0.005)
    sofa((1.75, 3.55, 0.0), 0, 2.15, surface("rough_linen", 0.5, tint=(0.18, 0.24, 0.3), tint_fac=0.75))
    model("throw_pillows_01", (1.25, 3.2, 0.52), 0.1, width=0.62)
    model("modern_coffee_table_01", (1.95, 2.25, 0.012), PI2, longest=1.1)
    ct = tops("modern_coffee_table_01") + 0.012
    laptop((1.8, 2.25, ct), 0.25)
    mug((2.2, 2.15, ct))
    model("modern_wooden_cabinet", (4.35, 3.92, 0), 0, width=1.55)
    tv = tops("modern_wooden_cabinet")
    flat_tv((4.35, 3.9, tv), 0, 1.15)
    model("wooden_display_shelves_01", (5.36, 2.95, 0), math.pi, height=1.35)
    model("book_encyclopedia_set_01", (5.36, 2.95, 1.35), -PI2, width=0.7)
    model("potted_plant_02", (0.42, 3.65, 0), 0.5, height=0.75)
    floor_lamp((3.2, 3.85, 0))
    moving_box((0.46, 0.36, 0.34), (3.55, 2.35, 0), 0.35, wet=0.1)
    moving_box((0.4, 0.32, 0.3), (4.25, 2.2, 0), -0.25, open_top=True, wet=0.1)
    model("vintage_suitcase", (4.75, 2.9, 0), 0.4, height=0.5)
    wall_picture(2.25, 4.2, 1.55)
    camera((2.7, -1.3, 1.5), (2.95, 3.3, 1.12), 22)
    spot("tv", (4.35, 3.88, tv + 0.45))
    spot("sofa", (2.3, 3.1, 0.5))
    spot("rug", (1.3, 1.9, 0.02))
    spot("electronics", (1.8, 2.3, ct + 0.15))
    spot("boxes", (3.6, 2.25, 0.36))
    spot("shelf", (5.2, 2.75, 1.0))
    spot("ceiling", (3.55, 2.85, 2.6))
    spot("walls", (3.7, 4.2, 0.25))
    spot("art", (2.25, 4.15, 1.8))
    return ("A living room after a leak from the ceiling. There is a stain on the ceiling and along the bottom of one wall, and water on the wood floor "
            "around two cardboard boxes and a suitcase. The room also has a sofa, a rug, a laptop, a TV on a cabinet, shelves with books, a lamp, and a plant.")


def old_room():
    start(OUT, 0.9, 2.2, exposure=0.35)
    paint = wall_paint("old-green", (0.48, 0.55, 0.45), [(3.2, 3.6, 0.1, 0.8, 0.75)])
    pop = plain("popcorn", (0.78, 0.76, 0.71), 0.95, bump=1.0, bump_scale=55)
    pop.node_tree.nodes["Bump"].inputs["Distance"].default_value = 0.035
    floor = surface("old_linoleum_flooring_01", 1.8)
    shell(4.6, 3.6, 2.45, paint, floor, None, pop)
    peel = mottled("old-paint", (0.17, 0.1, 0.055), (0.74, 0.71, 0.62), 7, 0.55, 0.35, 40, 0.003, 12, 0.44)
    wall_with_opening(4.8, 2.45, 0.12, (-0.1, 3.66, 0), 0, paint, (0.85, 0.85, 2.15, 2.05))
    window(0.85, 0.85, 2.15, 2.05, (-0.1, 3.66, 0), 0, peel, (2, 2))
    area((1.4, 4.0, 1.7), (1.9, 1.5, 0.3), 1.3, 95, (0.92, 0.96, 1.0), 1.2)
    baseboard((4.6, 3.6), (0, 3.6), peel, 0.17, 0.02)
    # Old heating pipes with a wrapped cover, and a radiator
    wrap = mottled("pipe-wrap", (0.5, 0.47, 0.4), (0.78, 0.76, 0.7), 5, 0.95, 0.9, 45, 0.008)
    cloth = plain("band", (0.3, 0.28, 0.24), 0.6)
    for x in (3.55, 3.85):
        cyl(0.055, 2.45, (x, 3.48, 1.225), wrap)
        for z in (0.35, 0.95, 1.55, 2.15):
            cyl(0.0575, 0.03, (x, 3.48, z), cloth)
    tube([(3.55, 3.42, 1.95), (3.52, 3.41, 1.86), (3.57, 3.415, 1.78)], 0.012, plain("tear", (0.3, 0.28, 0.25), 1.0))
    iron = plain("iron", (0.62, 0.6, 0.54), 0.5, bump=0.3, bump_scale=60)
    for i in range(9):
        x = 1.12 + i * 0.09
        for y in (3.36, 3.48):
            cyl(0.026, 0.5, (x, y, 0.38), iron, bevel=0.01)
        for z in (0.13, 0.63):
            box((0.075, 0.2, 0.075), (x, 3.42, z - 0.035), iron, 0.03)
    # Water damage: torn wall by the floor, wet pile, tools waiting
    m = plain("lath-plaster", (0.55, 0.5, 0.43), 0.95, bump=0.8, bump_scale=40)
    for i in range(16):
        s = random.uniform(0.04, 0.13)
        box((s, s * 0.8, 0.012), (2.85 + random.uniform(-0.35, 0.4), 3.33 + random.uniform(-0.2, 0.16), 0.004 * (i % 4)), paint if i % 2 else m, rot=(random.uniform(-0.2, 0.2), random.uniform(-0.2, 0.2), random.uniform(0, 3)))
    model("metal_trash_can", (4.3, 3.2, 0), 0.3, height=0.62)
    model("metal_toolbox", (0.62, 2.85, 0), 0.5, width=0.5)
    model("wooden_ladder", (4.05, 2.55, 0), -0.6, height=1.45)
    area((0.4, 0.3, 2.0), (2.6, 3.4, 0.8), 1.0, 60, (1, 0.95, 0.88))
    camera((2.15, -0.75, 1.25), (2.3, 3.4, 1.2), 26)
    spot("window-trim", (2.12, 3.58, 1.45))
    spot("baseboard", (2.4, 3.58, 0.08))
    spot("pipe-wrap", (3.55, 3.42, 1.25))
    spot("ceiling", (2.7, 3.0, 2.45))
    spot("floor-tile", (1.7, 2.85, 0))
    spot("wall", (2.75, 3.6, 0.75))
    spot("debris", (2.85, 3.3, 0.03))
    return ("An older room with a water-damaged wall. The window trim and baseboard have peeling paint, the ceiling has a rough sprayed texture, "
            "the floor is old sheet flooring, and two heating pipes are wrapped in old insulation.")


def pack_out():
    start(OUT, 0.9, 2.2, exposure=0.35)
    paint = wall_paint("warm-white", (0.66, 0.63, 0.57))
    shell(4.8, 3.8, 2.6, paint, surface("laminate_floor_03", 2.2, rot=PI2), (1.0, 0.8, 2.7, 2.2))
    box((5.0, 0.1, 2.6), (2.4, 3.85, 0), paint)
    baseboard((4.8, 3.8), (0, 3.8), trim())
    lab = [papers.box_label("K-04", "KITCHEN", "Upper left cabinet"), papers.box_label("K-05", "KITCHEN", "Pantry shelf 2"), papers.box_label("L-01", "LIVING ROOM", "Bookcase, top"), papers.box_label("L-02", "LIVING ROOM", "Lamps, frames")]
    s = (0.52, 0.42, 0.42)
    moving_box(s, (3.05, 3.2, 0), 0.03, lab[0])
    moving_box(s, (3.05, 3.21, 0.42), -0.05, lab[1])
    moving_box(s, (3.72, 3.18, 0), -0.04, lab[2])
    moving_box((0.46, 0.38, 0.34), (3.7, 3.2, 0.42), 0.06, lab[3])
    moving_box((0.5, 0.42, 0.36), (2.05, 2.25, 0), 0.25, open_top=True)
    w = plain("china", (0.85, 0.84, 0.8), 0.15, coat=0.6)
    for i in range(4):
        cyl(0.115, 0.008, (1.94 + i * 0.05, 2.25, 0.30), w, (0, 1.45, 0.25), bevel=0.003)
    wrap = plain("newsprint", (0.72, 0.7, 0.66), 0.95, bump=0.6, bump_scale=30)
    for x, y, r in ((2.18, 2.2, 0.075), (2.2, 2.33, 0.07), (2.1, 2.14, 0.06)):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=r, location=(x, y, 0.33))
        o = bpy.context.object
        t = bpy.data.textures.new("crumple", "VORONOI")
        t.noise_scale = 0.06
        md = o.modifiers.new("d", "DISPLACE")
        md.texture, md.strength = t, 0.035
        o.data.materials.append(wrap)
    model("wooden_table_02", (0.95, 2.5, 0), PI2, width=1.3)
    top = tops("wooden_table_02")
    model("clipboard", (1.05, 2.18, top), -0.35)
    paper((0.216, 0.279), (1.04, 2.15, top + 0.011), papers.inventory(), -0.35)
    model("Camera_01", (0.95, 2.72, top), 0.4, width=0.2)
    pen((1.24, 2.3, top), 0.9)
    model("ceramic_vase_02", (0.8, 3.0, top), 0, height=0.26)
    moving_box((0.6, 0.05, 0.6), (4.45, 3.62, 0), 0.0)
    model("wooden_display_shelves_01", (1.95, 3.6, 0), PI2, height=1.35)
    model("book_encyclopedia_set_01", (1.85, 3.6, 1.35), 0, width=0.55)
    tape = plain("pack-tape", (0.42, 0.27, 0.13), 0.18, coat=0.6)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.05, minor_radius=0.02, location=(2.5, 2.05, 0.022))
    bpy.context.object.data.materials.append(tape)
    camera((2.35, -0.25, 1.62), (2.3, 3.0, 0.62), 28)
    spot("label", (3.0, 2.98, 0.3))
    spot("inventory", (1.05, 2.2, top + 0.02))
    spot("camera", (0.95, 2.7, top + 0.1))
    spot("open-box", (2.0, 2.2, 0.38))
    spot("shelf", (2.4, 3.45, 1.0))
    spot("stack", (3.7, 3.0, 0.6))
    return ("A room during a pack-out. Taped cartons with printed labels are stacked by the wall, one open carton holds plates and wrapped items, "
            "and an inventory list and a camera lie on a table.")


def hotel_room():
    start(OUT, 0.8, 0.6, exposure=0.35)
    paint = wall_paint("hotel", (0.56, 0.5, 0.43))
    shell(4.6, 3.8, 2.55, paint, surface("dirty_carpet", 1.6, tint=(0.24, 0.27, 0.32), tint_fac=0.6), (1.2, 0.6, 2.9, 2.15))
    box((4.8, 0.1, 2.55), (2.3, 3.85, 0), paint)
    baseboard((4.6, 3.8), (0, 3.8), trim())
    linen = surface("cotton_jersey", 0.5, tint=(0.82, 0.81, 0.79), tint_fac=0.85)
    wood = surface("american_walnut_veneer", 1.2, bright=0.8)
    box((2.0, 0.08, 1.15), (2.35, 3.74, 0), wood, 0.01)
    box((1.6, 2.0, 0.28), (2.35, 2.68, 0.05), wood, 0.01)
    soft((1.62, 2.02, 0.26), (2.35, 2.68, 0.32), linen, 0.06, 0.02)
    soft((1.86, 1.5, 0.14), (2.35, 2.42, 0.5), linen, 0.05, 0.09)
    throw = surface("rough_linen", 0.5, tint=(0.12, 0.2, 0.3), tint_fac=0.8)
    soft((1.9, 0.55, 0.05), (2.35, 1.95, 0.615), throw, 0.02, 0.05)
    for x, z, a in ((1.95, 0.68, 0.62), (2.75, 0.68, 0.66), (1.97, 0.72, 0.95), (2.73, 0.72, 0.9)):
        pillow(0.68, 0.46, 0.19, (x, 3.38 if a < 0.8 else 3.5, z + 0.06), linen, (a, 0, 0.03))
    for x in (1.1, 3.6):
        box((0.46, 0.4, 0.5), (x, 3.52, 0), wood, 0.008)
        box((0.4, 0.004, 0.17), (x, 3.317, 0.29), plain("line", (0.05, 0.03, 0.02), 0.5))
        s = plain("lamp-base", (0.6, 0.45, 0.2), 0.25, 0.9)
        cyl(0.075, 0.015, (x, 3.54, 0.508), s)
        cyl(0.012, 0.3, (x, 3.54, 0.65), s)
        bpy.ops.mesh.primitive_cone_add(radius1=0.15, radius2=0.11, depth=0.22, end_fill_type="NOTHING", vertices=64, location=(x, 3.54, 0.87))
        bpy.context.object.data.materials.append(plain("lampshade", (1.0, 0.74, 0.45), 0.9, emit=1.7))
        d = bpy.data.lights.new("bulb", "POINT")
        d.energy, d.color, d.shadow_soft_size = 9, (1, 0.75, 0.48), 0.05
        o = bpy.data.objects.new("bulb", d)
        o.location = (x, 3.5, 1.02)
        bpy.context.collection.objects.link(o)
    model("vintage_suitcase", (3.95, 2.2, 0), -0.5, height=0.62)
    wall_picture(2.35, 3.8, 1.4, 0.7)
    model("round_wooden_table_01", (0.78, 1.75, 0), 0, height=0.62)
    paper((0.09, 0.22), (0.86, 1.62, 0.622), papers.receipt(), 0.3)
    paper((0.09, 0.2), (0.70, 1.72, 0.6235), papers.receipt(), -0.35)
    mug((0.74, 1.98, 0.62))
    cur = surface("caban", 0.5, tint=(0.33, 0.35, 0.36), tint_fac=0.6)
    for y in (0.95, 3.12):
        sheet(0.55, 2.3, (0.1, y, 0.02), cur, (PI2, 0, PI2), 0.035, 12)
    camera((3.75, -0.75, 1.5), (1.95, 2.9, 0.68), 25)
    spot("bed", (2.35, 2.2, 0.66))
    spot("suitcase", (3.6, 2.15, 0.45))
    spot("receipts", (0.86, 1.62, 0.64))
    return "A hotel room with a made bed, two lamps, a pair of suitcases, and receipts on a small table by the window."


def sink_run(leak=True, stained=False):
    """A sink base with its doors open, seen from the front. Cabinet front at y = 0, box x -0.45..0.45."""
    white = plain("cab", (0.72, 0.72, 0.69), 0.38)
    ply = surface("plywood", 1.0, bright=1.9, sat=0.6)
    t, d, h = 0.018, 0.58, 0.76
    z0 = 0.1
    for x in (-0.45 + t / 2, 0.45 - t / 2):
        box((t, d, h), (x, d / 2, z0), ply)
    box((0.9, 0.01, h), (0, d, z0), ply)
    fr = 0.035
    for x in (-0.45 + fr / 2, 0.45 - fr / 2):
        box((fr, 0.02, h), (x, 0, z0), white)
    box((0.9 - 2 * fr, 0.02, fr), (0, 0, z0 + h - fr), white)
    box((0.9 - 2 * fr, 0.02, 0.022), (0, 0, z0), white)
    return ply, white, t, d, h, z0


def under_sink(slow):
    start("lebombo", 0.45, 1.0, exposure=0.6)
    ply, white, t, d, h, z0 = sink_run()
    stain = wall_paint("ply-stain", (0.6, 0.45, 0.29), [(0.02, 0.30, z0 + t, 0.2, 0.2), (-0.12, 0.2, z0 + t, 0.13, 0.13), (0.15, 0.4, z0 + t, 0.15, 0.15)] if slow else None, (0.09, 0.05, 0.025))
    box((0.87, d, t), (0, d / 2, z0), stain if slow else surface("plywood", 1.0, wet=puddle((0, 0.25), 0.2, 0.35, 0.03, 4), bright=1.9, sat=0.6))
    # Doors swung open
    cabs = []
    for s in (-1, 1):
        g = cabinet(0.445, h - 0.01, 0.02, (0, 0, 0), white)
        g.rotation_euler = (0, 0, s * math.radians(100))
        a = s * math.radians(100)
        off = -s * 0.2225
        g.location = (s * 0.45 + off * math.cos(a), -0.015 + off * math.sin(a), z0)
        cabs.append(g)
    cabinet(0.9, 0.86 - 0.1, 0.58, (-0.92, 0.29, z0), white, doors=2, drawer=True)
    cabinet(0.9, 0.86 - 0.1, 0.58, (0.92, 0.29, z0), white, doors=2, drawer=True)
    box((4, 0.5, 0.1), (0, 0.32, 0), plain("kick", (0.3, 0.3, 0.29), 0.6))
    box((4, 0.64, 0.035), (0, 0.29, 0.86), surface("granite_tile", 1.4, bright=0.6), 0.006)
    floor = surface("grey_tiles", 1.5, bright=1.0, wet=None if slow else puddle((0.1, -0.35), 0.42, 0.4, 0.03, 1.8))
    box((5, 4, 0.05), (0, -1.6, -0.05), floor)
    # Bowl, trap, supply valves
    steel = plain("stainless", (0.6, 0.6, 0.61), 0.3, 1.0)
    pvc = plain("pvc", (0.8, 0.8, 0.77), 0.35)
    box((0.62, 0.42, 0.2), (0, 0.29, 0.66), steel, 0.05)
    cyl(0.055, 0.035, (0, 0.29, 0.645), steel)
    cyl(0.021, 0.12, (0, 0.29, 0.58), pvc)
    cyl(0.028, 0.03, (0, 0.29, 0.53), pvc)
    tube([(0, 0.29, 0.52), (0.0, 0.29, 0.44), (0.045, 0.31, 0.385), (0.095, 0.33, 0.44), (0.1, 0.36, 0.49), (0.12, 0.45, 0.5), (0.12, 0.58, 0.5)], 0.021, pvc)
    cyl(0.028, 0.03, (0.102, 0.36, 0.48), pvc, (0.5, 0, 0))
    chrome = plain("chrome", (0.8, 0.8, 0.82), 0.1, 1.0)
    braid = plain("braid", (0.5, 0.5, 0.52), 0.35, 0.9, bump=1.0, bump_scale=900)
    for x, c in ((-0.24, (0.6, 0.03, 0.03)), (-0.15, (0.03, 0.1, 0.5))):
        cyl(0.011, 0.07, (x, 0.545, 0.42), chrome, (PI2, 0, 0))
        cyl(0.017, 0.045, (x, 0.5, 0.425), chrome)
        g = cyl(0.02, 0.012, (x, 0.47, 0.425), plain(f"valve{c}", c, 0.4), (PI2, 0, 0))
        g.scale = (1.0, 0.55, 1)
    tube([(-0.24, 0.5, 0.45), (-0.25, 0.46, 0.56), (-0.2, 0.42, 0.68), (-0.18, 0.4, 0.84)], 0.0065, braid)
    water = glass("water", 0.0, (0.85, 0.93, 1))
    if slow:
        tube([(-0.15, 0.5, 0.45), (-0.17, 0.44, 0.56), (-0.12, 0.42, 0.68), (-0.1, 0.4, 0.84)], 0.0065, braid)
        rust = plain("rust", (0.25, 0.09, 0.03), 0.95, bump=0.8, bump_scale=200)
        cyl(0.0295, 0.007, (0, 0.29, 0.517), rust)
        for z, r in ((0.35, 0.005), (0.24, 0.0045)):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(0.05, 0.312, z))
            bpy.context.object.scale = (1, 1, 1.5)
            bpy.context.object.data.materials.append(water)
        # Swollen, lifted corner and an old dish under the drip
        cyl(0.06, 0.035, (0.05, 0.3, z0 + t + 0.0175), plain("dish", (0.55, 0.53, 0.48), 0.4), radius2=0.075, bevel=0.003)
        model("plastic_bottle_gallon", (0.3, 0.33, z0 + t), 0.5, height=0.25)
    else:
        tube([(-0.15, 0.5, 0.45), (-0.17, 0.46, 0.53)], 0.0065, braid)
        tube([(-0.1, 0.4, 0.84), (-0.12, 0.42, 0.70), (-0.16, 0.41, 0.63)], 0.0065, braid)
        spray((-0.17, 0.455, 0.545), 0.42, 0.5, 2600)
    if not slow:
        model("wooden_bucket_01", (0.3, -0.36, 0), 0.3, height=0.26)
    area((-1.1, -1.5, 1.7), (0, 0.2, 0.4), 0.7, 34, (0.97, 0.98, 1))
    area((0.7, -0.9, 0.9), (0, 0.4, 0.35), 0.35, 5, (1, 0.93, 0.84))
    camera((0.12, -1.62, 0.92), (0.03, 0.1, 0.37), 33, 11)
    spot("trap", (0.0, 0.27, 0.52))
    spot("supply-line", (-0.165, 0.45, 0.545))
    spot("cabinet-floor", (-0.16, 0.13, z0 + t))
    spot("doors", (0.46, -0.2, 0.5))
    spot("room-floor", (-0.12, -0.22, 0))
    spot("wall", (0.27, 0.57, 0.5))


def slow_leak():
    under_sink(True)
    return "Under a kitchen sink with a slow leak. A rusty joint on the drain drips onto a cabinet floor with old, dark, overlapping water stains and a dish left under the drip."


def burst_line():
    under_sink(False)
    return "Under a kitchen sink where a water supply line has just burst. Water sprays from the broken hose and has run across the cabinet and the tile floor."


def rebuild():
    start(OUT, 0.9, 2.2, exposure=0.35)
    new = plain("drywall", (0.55, 0.53, 0.5), 0.9)
    mud = plain("mud", (0.80, 0.79, 0.76), 0.85, bump=0.4, bump_scale=25)
    paint = wall_paint("light", (0.66, 0.65, 0.6))
    shell(5.0, 4.0, 2.6, paint, surface("oriented_strand_board", 1.22, bright=0.95), (1.1, 0.8, 2.8, 2.2))
    box((5.2, 0.1, 2.6), (2.5, 4.05, 0), new)
    for x in (0.95, 2.17, 3.39, 4.61):
        box((0.2, 0.002, 2.6), (x, 3.999, 0), mud, 0.001)
    box((5.0, 0.002, 0.2), (2.5, 3.998, 1.2), mud, 0.001)
    for x in (0.55, 1.35, 1.76, 2.57, 2.98, 3.8, 4.2):
        for z in (0.35, 0.75, 1.7, 2.1):
            cyl(0.035, 0.003, (x + random.uniform(-0.01, 0.01), 3.998, z), mud, (PI2, 0, 0))
    # Floor going down in the back half
    fl = surface("laminate_floor_02", 2.2)
    for r in range(11):
        l = [5.0, 4.4, 4.9, 4.1, 4.7, 3.7, 4.2, 3.3, 3.8, 2.7, 3.1][r]
        box((l, 0.178, 0.012), (l / 2, 3.9 - r * 0.18, 0), fl, 0.0015)
    card = [(0.95, 0.22, 0.06), (0.95, 0.22, 0.06), (0.95, 0.22, 0.06)]
    for i, s in enumerate(card):
        moving_box(s, (4.15 + 0.02 * i, 1.75, i * 0.062), PI2 + 0.05 * i)
    model("wooden_ladder", (3.35, 3.2, 0.012), 0.35, height=1.65)
    model("metal_toolbox", (2.6, 2.15, 0.0), 0.3, width=0.52)
    model("Drill_01", (3.25, 1.95, 0.0), 1.2, width=0.2)
    model("trashbag", (0.55, 1.6, 0), 0.2, height=0.6)
    bucket = plain("bucket", (0.78, 0.77, 0.73), 0.45)
    for x, y in ((1.2, 3.15), (1.62, 3.4)):
        cyl(0.135, 0.36, (x, y, 0.19), bucket, radius2=0.15, bevel=0.004)
        cyl(0.158, 0.03, (x, y, 0.375), bucket, bevel=0.006)
    for i in range(5):
        baseboard((0, 0), (2.2, 0), trim()).location = (2.0 + 0.004 * i, 3.93 - i * 0.02, 0.012)
    camera((3.0, -1.2, 1.5), (2.45, 3.4, 0.85), 25)
    spot("drywall", (2.17, 3.99, 1.55))
    spot("flooring", (2.0, 2.95, 0.012))
    spot("materials", (4.15, 1.7, 0.2))
    spot("tools", (2.6, 2.1, 0.25))
    spot("debris", (0.55, 1.55, 0.5))
    spot("trim", (2.6, 3.85, 0.13))
    return "A room being rebuilt after water damage. New drywall is taped and mudded, plank flooring is half laid, and a ladder, tools, joint compound, and boxes of flooring are in the room."


def moisture_check():
    start("lebombo", 0.45, 1.6, exposure=0.6)
    paint = wall_paint("log-wall", (0.62, 0.6, 0.53), [(0.12, 0, 0.0, 0.75, 0.42)])
    box((4, 0.013, 2.4), (0, 0, 0), paint)
    baseboard((2, -0.008), (-2, -0.008), trim(), 0.12)
    box((4, 2.4, 0.05), (0, -1.0, -0.05), surface("laminate_floor_02", 2.2))
    note, tape = plain("note", (0.92, 0.84, 0.42), 0.8), blue_tape()
    for i, (x, z, t) in enumerate(((-0.42, 0.34, "A  38"), (-0.42, 0.72, "B  31"), (0.62, 0.72, "D  9"))):
        lab = papers.tag(f"tag{i}", t)
        decal((0.1, 0.075), (x, -0.009, z), lab, (PI2, 0.0, 0))
        box((0.075, 0.002, 0.024), (x, -0.0105, z + 0.028), tape, rot=(0, (-0.05, 0.03, -0.02)[i], 0))
    del note
    # Lying on the case. Held to the wall with nobody holding it, it looks as if it floats.
    m = moisture_meter((-0.065, -0.70, 0.22), (0, 0, 0.16))
    m.scale = (1.35,) * 3
    dehumidifier((0.95, -0.42, 0), math.radians(-28))
    air_mover((-1.02, -0.30, 0), math.radians(120))
    # The log on a small case in front
    box((0.64, 0.38, 0.22), (0.13, -0.68, 0), plain("case", (0.05, 0.052, 0.056), 0.5, bump=0.3, bump_scale=500), 0.02)
    model("clipboard", (0.16, -0.66, 0.22), 0.08, width=0.235)
    paper((0.216, 0.279), (0.16, -0.69, 0.232), papers.drying_log(), 0.08)
    pen((0.335, -0.70, 0.22), 1.35)
    area((-1.3, -1.7, 1.7), (0, 0, 0.4), 0.7, 40, (0.97, 0.98, 1))
    camera((0.12, -2.25, 1.18), (0.05, -0.2, 0.40), 32, 14)
    spot("meter", (-0.07, -0.66, 0.26))
    spot("reading-tag", (-0.42, -0.01, 0.40))
    spot("dry-reference", (0.62, -0.01, 0.76))
    spot("log", (0.10, -0.60, 0.235))
    spot("dehumidifier", (0.9, -0.6, 0.6))
    spot("air-mover", (-1.0, -0.4, 0.42))
    return ("A technician's setup by a wet wall: a pin moisture meter, paper tags with readings taped to the wall, "
            "a daily drying log on a clipboard, a dehumidifier, and an air mover.")


def kitchen_leak():
    start(OUT, 0.9, 2.6, exposure=0.85)
    paint = wall_paint("kitchen", (0.64, 0.62, 0.55), [(3.6, 3.2, 0.0, 0.5, 0.5), (3.1, 3.2, 0.0, 0.5, 0.45)])
    white = plain("cab", (0.62, 0.66, 0.64), 0.38)
    top = plain("quartz", (0.68, 0.67, 0.64), 0.18, bump=0.05, bump_scale=200)
    w, d, h = 5.2, 3.2, 2.55
    floor = surface("laminate_floor_03", 2.2, wet=puddle((2.1, 1.85), 0.85, 0.5, 0.05, 1.2, (1.7, 0.75)))
    shell(w, d, h, paint, floor, None)
    # Back wall with a window over the sink; opened at the right
    wall_with_opening(4.05, h, 0.12, (-0.1, d + 0.06, 0), 0, paint, (1.55, 1.12, 2.65, 2.02))
    window(1.55, 1.12, 2.65, 2.02, (-0.1, d + 0.06, 0), 0, trim(), (2, 1))
    area((2.0, d + 0.4, 1.8), (2.2, 0.8, 0.2), 1.1, 85, (0.92, 0.96, 1.0), 0.85)
    box((1.3, 0.013, h - 1.0), (4.6, d, 1.0), paint)
    studs(3.99, 5.2, d + 0.055, 1.1, surface("coated_pine", 1.2, bright=1.1))
    box((1.3, 0.013, 1.1), (4.6, d + 0.108, 0), surface("oriented_strand_board", 1.2, bright=0.9))
    for i in (0, 2):
        insulation(4.01 + 0.406 * i, 4.376 + 0.406 * i, 0.04, 1.02, d + 0.055, 0.45)
    insulation(4.416, 4.782, 0.04, 0.5, d + 0.055, 0.4)
    # Base run: 0.75 fridge gap | 0.8..1.5 | sink 1.5..2.4 | 2.4..3.1
    y = d - 0.3
    cabinet(0.72, 0.76, 0.58, (1.13, y, 0.1), white, doors=2, drawer=True)
    cabinet(0.72, 0.76, 0.58, (2.77, y, 0.1), white, doors=2, drawer=True)
    ply = surface("plywood", 1.0, bright=0.95)
    x0, x1 = 1.5, 2.4
    for x in (x0 + 0.009, x1 - 0.009):
        box((0.018, 0.58, 0.76), (x, y, 0.1), ply)
    box((0.9, 0.58, 0.018), (1.95, y, 0.1), surface("plywood", 1.0, wet=puddle((1.95, y), 0.1, 0.6, 0.05), bright=0.9))
    for x in (x0 + 0.018, x1 - 0.018):
        box((0.036, 0.02, 0.76), (x, y - 0.29, 0.1), white)
    box((0.828, 0.02, 0.04), (1.95, y - 0.29, 0.82), white)
    for s in (-1, 1):
        g = cabinet(0.44, 0.74, 0.02, (0, 0, 0), white)
        a = s * math.radians(105)
        off = -s * 0.22
        g.rotation_euler = (0, 0, a)
        g.location = (1.95 + s * 0.45 + off * math.cos(a), y - 0.305 + off * math.sin(a), 0.11)
    box((2.36, 0.5, 0.1), (1.95, y + 0.03, 0), plain("kick", (0.25, 0.25, 0.24), 0.6))
    box((2.38, 0.63, 0.035), (1.95, y - 0.01, 0.86), top, 0.005)
    box((2.38, 0.012, 0.1), (1.95, d - 0.007, 0.895), top)
    steel, chrome = plain("stainless", (0.6, 0.6, 0.61), 0.3, 1.0), plain("chrome", (0.8, 0.8, 0.82), 0.12, 1.0)
    box((0.6, 0.4, 0.19), (1.95, y, 0.67), steel, 0.05)
    box((0.62, 0.42, 0.004), (1.95, y - 0.01, 0.894), steel, 0.001)
    tube([(1.95, y + 0.24, 0.895), (1.95, y + 0.24, 1.17), (1.95, y + 0.17, 1.25), (1.95, y + 0.08, 1.2), (1.95, y + 0.07, 1.13)], 0.012, chrome)
    pvc = plain("pvc", (0.8, 0.8, 0.77), 0.35)
    tube([(1.95, y, 0.67), (1.95, y, 0.48), (2.0, y + 0.02, 0.42), (2.05, y + 0.04, 0.48), (2.07, y + 0.12, 0.53), (2.07, y + 0.28, 0.53)], 0.021, pvc)
    braid = plain("braid", (0.5, 0.5, 0.52), 0.35, 0.9)
    tube([(1.72, y + 0.24, 0.42), (1.71, y + 0.2, 0.5), (1.73, y + 0.17, 0.545)], 0.009, braid)
    tube([(1.84, y + 0.22, 0.84), (1.8, y + 0.2, 0.7), (1.76, y + 0.17, 0.62)], 0.009, braid)
    water = glass("water", 0.0, (0.85, 0.93, 1))
    spray((1.73, y + 0.17, 0.56), 0.42, 0.42, 2600, size=(0.001, 0.0034))
    # Uppers, fridge
    cabinet(0.72, 0.78, 0.32, (1.05, d - 0.16, 1.45), white, doors=2)
    cabinet(0.42, 0.78, 0.32, (2.93, d - 0.16, 1.45), white, doors=1)
    fr = plain("fridge", (0.55, 0.56, 0.57), 0.32, 0.85)
    box((0.72, 0.66, 1.76), (0.38, d - 0.36, 0.02), fr, 0.012)
    box((0.7, 0.012, 0.006), (0.38, d - 0.695, 1.15), plain("gap", (0.02, 0.02, 0.02), 0.8))
    for z in ((0.7, 1.1), (1.22, 1.55)):
        tube([(0.68, d - 0.70, z[0]), (0.68, d - 0.735, z[0] + 0.02), (0.68, d - 0.735, z[1] - 0.02), (0.68, d - 0.70, z[1])], 0.009, chrome, False)
    baseboard((3.95, d - 0.008), (3.14, d - 0.008), trim())
    # Tape measure up the wet wall
    tape_up_wall(3.52, d - 0.006)
    # Belongings in the water, counter things
    model("dining_chair_02", (0.75, 1.55, 0), 2.6, height=0.9)
    moving_box((0.42, 0.34, 0.32), (1.25, 1.25, 0), 0.3, wet=0.1)
    model("potted_plant_04", (2.85, d - 0.25, 0.895), 0.3, height=0.2)
    mug((1.25, d - 0.35, 0.895), rot=1.0)
    model("trashbag", (4.75, 2.6, 0), 0.9, height=0.42)
    area((1.0, -0.4, 2.3), (2.6, 3.0, 0.9), 1.4, 45, (1, 0.96, 0.9))
    camera((2.55, -1.32, 1.42), (2.4, 3.0, 0.92), 27)
    spot("source", (1.72, y + 0.1, 0.62))
    spot("room", (0.2, 3.0, 2.2))
    spot("close-up", (3.36, d, 0.52))
    spot("belongings", (0.95, 1.5, 0.55))
    spot("work", (4.6, d, 0.98))
    return ("A kitchen with a burst supply line under the sink. Water covers the floor, has soaked the bottom of a wall, and has reached a chair and a box. "
            "A tape measure stands against the wet wall, and part of another wall has been opened.")


def rolled_rug(length, loc, rot, mat, turns=4.5, gap=0.0125, core=0.03):
    """A rug rolled up and lying on the floor: a spiral strip, so the ends show the layers."""
    n = int(turns * 40)
    thick, v, f = gap * 0.8, [], []
    for i in range(n + 1):
        a = i / 40 * 2 * math.pi
        r = core + gap * a / (2 * math.pi)
        for x in (-length / 2, length / 2):
            for q in (r, r + thick):
                v.append((x, q * math.cos(a), q * math.sin(a)))
    for i in range(n):
        a, b = i * 4, i * 4 + 4
        f += [(a, a + 2, b + 2, b), (a + 1, b + 1, b + 3, a + 3), (a, b, b + 1, a + 1), (a + 2, a + 3, b + 3, b + 2)]
    f += [(0, 1, 3, 2), (n * 4, n * 4 + 2, n * 4 + 3, n * 4 + 1)]
    low = min(p[2] for p in v)
    me = bpy.data.meshes.new("rug")
    me.from_pydata([(x, y, z - low) for x, y, z in v], [], f)
    o = bpy.data.objects.new("rug", me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    o.location, o.rotation_euler = loc, (0, 0, rot)
    return o


def adjuster_visit():
    start(OUT, 0.9, 2.2, exposure=0.35)
    paint = wall_paint("dining", (0.64, 0.62, 0.55), [(2.75, 4.0, 0.0, 0.7, 0.55), (3.35, 4.0, 0.0, 0.6, 0.42)])
    shell(4.8, 4.0, 2.6, paint, surface("laminate_floor_03", 2.2), (1.5, 0.8, 3.1, 2.2))
    box((5.0, 0.1, 2.6), (2.4, 4.05, 0), paint)
    baseboard((4.8, 4.0), (0, 4.0), trim())
    baseboard((4.8, -1), (4.8, 3.98), trim())
    tape_up_wall(2.75, 3.994)
    outlet((1.55, 4.0, 0.38))
    wall_picture(1.2, 4.0, 1.12)
    # Kept for the adjuster: the wet rug, rolled up, and a carton with a water line
    rolled_rug(1.5, (3.75, 2.75, 0), 0.32, surface("curly_teddy_natural", 0.5, bright=0.6))
    moving_box((0.46, 0.36, 0.34), (4.3, 3.4, 0), -0.2, wet=0.1)
    # Chairs moved away from the wall
    model("dining_chair_02", (0.5, 3.35, 0), 0.5, height=0.9)
    model("dining_chair_02", (1.12, 3.4, 0), 0.1, height=0.9)
    # The table with everything laid out
    t = model("wooden_table_02", (1.75, 0.95, 0), 0, width=1.5)
    t.scale.z *= 0.76 / tops("wooden_table_02")  # the model is as tall as a bar table
    top = 0.76
    paper((0.216, 0.279), (1.65, 0.92, top + 0.0003), papers.damage_list(), 0.06)
    a = papers.photo_print("print-wall", "kitchen-leak", (59, 52, 78, 78))
    b = papers.photo_print("print-floor", "kitchen-leak", (27, 52, 56, 91))
    paper((0.152, 0.109), (1.41, 1.02, top + 0.0004), a, 0.22, curl=0.0006)
    paper((0.152, 0.109), (1.42, 0.88, top + 0.0034), b, -0.12, curl=0.0008)
    box((0.155, 0.208, 0.009), (1.92, 0.93, top), plain("nb", (0.09, 0.13, 0.2), 0.6), 0.002, (0, 0, -0.1))
    paper((0.148, 0.2), (1.92, 0.93, top + 0.0095), papers.question_page(), -0.1)
    pen((2.04, 0.92, top), 1.25)
    failed_part((2.2, 0.99, top), 0.2)
    mug((1.77, 1.24, top), rot=0.6)
    area((3.6, -0.4, 2.3), (3.0, 3.6, 0.6), 1.2, 30, (1, 0.95, 0.88))
    camera((1.93, -0.02, 1.44), (2.27, 2.3, 0.56), 24)
    spot("list", (1.65, 0.92, top + 0.002))
    spot("photos", (1.41, 1.02, top + 0.002))
    spot("questions", (1.92, 0.93, top + 0.01))
    spot("part", (2.36, 1.0, top + 0.01))
    spot("wall", (3.1, 4.0, 0.3))
    spot("tape", (2.92, 4.0, 0.62))
    spot("kept-items", (3.7, 2.65, 0.14))
    return ("A dining room made ready for an insurance adjuster's visit. A sample damage list, photo prints, a page of questions, and a broken water line in a labeled bag "
            "are laid out on a table. Behind it, a tape measure stands against a water-stained wall, next to a rolled-up rug and a damp box.")


def failed_part(loc, rot):
    """A short piece of split supply line in a clear zip bag, with a paper tag."""
    braid = plain("braid", (0.5, 0.5, 0.52), 0.35, 0.9, bump=1.0, bump_scale=900)
    brass = plain("brass", (0.72, 0.5, 0.2), 0.3, 1.0)
    clear = film("bag", 0.1)
    clear.node_tree.nodes["Fresnel"].inputs["IOR"].default_value = 1.1  # soft shine, or it looks like foil
    p = [
        tube([(-0.063, -0.025, 0.011), (-0.02, -0.012, 0.009), (0.035, -0.035, 0.009), (0.08, -0.02, 0.009)], 0.0065, braid),
        cyl(0.0105, 0.024, (-0.072, -0.027, 0.011), brass, (0, PI2, 0.2)),
        decal((0.084, 0.045), (0.01, 0.03, 0.0075), papers.part_tag(), (0, 0, 0.05)),
        pillow(0.25, 0.17, 0.03, (0, 0, 0.0155), clear),
        box((0.246, 0.006, 0.003), (0, 0.079, 0.014), plain("bag-zip", (0.05, 0.2, 0.6), 0.4), 0.001),
    ]
    return group(p, loc, rot)


SCENES = {
    "adjuster-visit": adjuster_visit,
    "drying-room": drying_room,
    "open-wall": open_wall,
    "living-room": living_room,
    "old-room": old_room,
    "pack-out": pack_out,
    "hotel-room": hotel_room,
    "slow-leak": slow_leak,
    "burst-line": burst_line,
    "rebuild": rebuild,
    "moisture-check": moisture_check,
    "kitchen-leak": kitchen_leak,
}
