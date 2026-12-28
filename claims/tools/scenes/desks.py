"""Close views of paperwork on a table. Pages come from papers.py."""
import math

import papers
from kit import *

LETTER = (0.216, 0.279)


def table(top="oak_veneer_01", size=0.9):
    """A tabletop by a window. The table's surface is z = 0; the reader sits at -y."""
    start("lebombo", 0.55, 2.4, exposure=0.55)
    box((2.2, 1.3, 0.04), (0, 0.1, -0.04), surface(top, size), 0.006)
    box((6, 0.1, 3), (0, 2.6, -0.75), wall_paint("desk-wall", (0.55, 0.54, 0.51)))
    box((6, 5, 0.05), (0, 0.6, -0.8), surface("laminate_floor_03", 2.0))
    area((-1.1, 0.9, 0.75), (0, 0, 0), 0.45, 17, (0.95, 0.97, 1.0), 0.8)


def payment():
    table()
    paper(LETTER, (-0.17, 0.02, 0.0002), papers.acv_estimate(), math.radians(5))
    paper((0.26, 0.1133), (0.13, 0.02, 0.0012), papers.check("check-one", ["Jordan Lee"], "$14,000.00", "Fourteen thousand and 00/100 dollars", "Claim 00-000000, first payment"), math.radians(-7))
    calculator((0.14, -0.135, 0), math.radians(12))
    pen((-0.02, -0.15, 0), math.radians(24))
    mug((0.25, 0.16, 0), rot=0.6)
    model("potted_plant_04", (-0.44, 0.33, 0), 0.4, height=0.2)
    folder((0.02, 0.33, 0), math.radians(-6))
    camera((0.02, -0.46, 0.48), (-0.005, 0.015, 0.0), 38, 8)
    spot("repair-cost", (-0.157, 0.103, 0))
    spot("depreciation", (-0.111, 0.107, 0))
    spot("deductible", (-0.17, 0.003, 0))
    spot("check", (0.215, 0.022, 0))
    spot("calculator", (0.14, -0.11, 0.015))
    return "A sample claim check for a made-up claim lies on a table next to an estimate, a calculator, and a pen."


def mortgage_check():
    table("american_walnut_veneer")
    env = plain("envelope", (0.86, 0.84, 0.78), 0.8)
    box((0.25, 0.118, 0.0012), (-0.09, 0.105, 0), env, rot=(0, 0, math.radians(9)))
    paper((0.36, 0.1568), (0.0, -0.01, 0.0022), papers.check("check-two", ["Jordan Lee AND", "Example Home Mortgage"], "$14,000.00", "Fourteen thousand and 00/100 dollars", "Claim 00-000000, house repairs"), math.radians(-4))
    pen((0.12, -0.125, 0), math.radians(-14))
    phone((0.265, 0.03, 0), math.radians(-12))
    steel = plain("key-steel", (0.7, 0.66, 0.5), 0.25, 1.0)
    for i, a in enumerate((0.3, 0.75)):
        g = [cyl(0.0125, 0.0022, (0, 0, 0.0012), steel), box((0.007, 0.036, 0.0022), (0, -0.026, 0), steel)]
        for j in range(4):
            g.append(box((0.003, 0.004, 0.0022), (0.0045, -0.018 - j * 0.007, 0), steel))
        group(g, (-0.245 + i * 0.005, 0.02, i * 0.0022), a - 0.6)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.016, minor_radius=0.0011, location=(-0.243, 0.035, 0.004), rotation=(0.15, 0, 0))
    bpy.context.object.data.materials.append(steel)
    camera((0.02, -0.40, 0.36), (0.005, 0.005, 0.0), 40, 8)
    spot("owner", (0.075, 0.018, 0))
    spot("lender", (0.093, 0.003, 0))
    spot("amount", (0.168, 0.015, 0))
    spot("memo", (0.0, -0.045, 0))
    return "A sample insurance check made out to both a homeowner and a mortgage company, with house keys, a pen, and a phone beside it."


def contract():
    table("oak_veneer_03")
    model("clipboard", (0.0, 0.03, 0.0), 0.0, tilt=(0, 0))
    paper(LETTER, (0.0, 0.0, 0.011), papers.contract(), 0.0)
    pen((0.15, -0.09, 0), math.radians(70))
    mug((-0.24, 0.16, 0), plain("mug-w", (0.8, 0.79, 0.76), 0.2, coat=0.5), 2.2)
    model("round_spectacles", (0.235, 0.08, 0), 0.5, width=0.13)
    phone((-0.22, -0.06, 0), 0.15)
    camera((0.02, -0.42, 0.50), (0.0, 0.0, 0.0), 40, 9)
    top, step = 0.1395, 0.279 / 1424
    spot("work", (-0.09, top - 200 * step, 0.012))
    spot("price", (-0.09, top - 392 * step, 0.012))
    spot("direction-to-pay", (-0.09, top - 584 * step, 0.012))
    spot("assignment", (-0.09, top - 742 * step, 0.012))
    spot("cancel", (-0.09, top - 1004 * step, 0.012))
    spot("signature", (-0.03, top - 1290 * step, 0.012))
    return "A sample work authorization on a clipboard, with a pen beside it. The section on assignment of insurance benefits is highlighted."


def compare():
    table("white_oak_veneer")
    paper(LETTER, (-0.135, 0.0, 0.0002), papers.insurer_estimate(), math.radians(3))
    paper(LETTER, (0.115, 0.0, 0.0012), papers.contractor_estimate(), math.radians(-3))
    hi = plain("marker", (0.9, 0.75, 0.05), 0.35)
    q = (0, math.pi / 2, 0)
    group([cyl(0.008, 0.095, (0, 0, 0.008), hi, q, bevel=0.002), cyl(0.0088, 0.04, (0.06, 0, 0.0088), hi, q, bevel=0.002)], (0.03, -0.175, 0), 0.25)
    pen((-0.2, -0.17, 0), -0.3, (0.3, 0.02, 0.02))
    model("measuring_tape_01", (0.285, 0.08, 0), -0.5, height=0.062)
    mug((-0.32, 0.12, 0), rot=1.9)
    camera((-0.005, -0.27, 0.42), (-0.007, 0.036, 0.0), 37, 9)
    top, step = 0.1395, 0.279 / 1424
    spot("insurer", (-0.215, top - 65 * step, 0.002))
    spot("contractor", (0.03, top - 65 * step, 0.002))
    spot("quantity", (0.118, top - 262 * step, 0.002))
    spot("extra-items", (0.03, top - 640 * step, 0.002))
    spot("room", (-0.215, top - 220 * step, 0.002))
    return "Two sample estimates for the same room side by side on a table: the insurer's estimate and a longer contractor's bid."


def letter():
    table("oak_veneer_02")
    paper(LETTER, (-0.06, 0.0, 0.0002), papers.letter(), math.radians(3))
    nb = papers.notebook()
    box((0.155, 0.208, 0.009), (0.165, -0.005, 0), plain("nb", (0.09, 0.13, 0.2), 0.6), 0.002, (0, 0, math.radians(-6)))
    paper((0.148, 0.2), (0.165, -0.005, 0.0095), nb, math.radians(-6))
    pen((0.19, -0.13, 0.0), math.radians(12))
    laptop((-0.02, 0.29, 0), math.radians(4))
    phone((-0.245, -0.03, 0), 0.2)
    camera((0.02, -0.47, 0.50), (0.01, 0.03, 0.0), 36, 8)
    top, step = 0.1395, 0.279 / 1424
    spot("claim-number", (-0.15, top - 214 * step, 0.002))
    spot("decision", (-0.02, top - 300 * step, 0.002))
    spot("policy-section", (-0.155, top - 760 * step, 0.002))
    spot("call-log", (0.17, 0.07, 0.01))
    spot("phone", (-0.245, -0.03, 0.01))
    return "A sample decision letter from an insurer on a desk, with the policy section highlighted. A notebook with a call log, a phone, and a laptop are next to it."


def sketch():
    table("plywood", size=1.4)
    model("clipboard", (-0.05, 0.03, 0.0), 0.05)
    paper(LETTER, (-0.05, 0.0, 0.011), papers.sketch(), 0.05)
    model("measuring_tape_01", (0.16, 0.06, 0), 0.7, height=0.066)
    pen((0.13, -0.11, 0), 1.0, (0.55, 0.3, 0.02))
    a = papers.photo_print("print-wall", "#c9c2b4", [("rectangle", 24, 330, 676, 476, "#8a7862"), ("rectangle", 24, 240, 676, 330, "#a99c86"), ("rectangle", 330, 24, 352, 476, "#f0c419"), ("ellipse", 420, 300, 640, 470, "#8b9db5")])
    b = papers.photo_print("print-floor", "#a58560", [("polygon", 24, 300, 676, 200, 676, 220, 24, 322, "#6d5539"), ("polygon", 24, 420, 676, 320, 676, 336, 24, 440, "#6d5539"), ("ellipse", 180, 180, 560, 420, "#6f86a8"), ("rectangle", 60, 60, 150, 90, "#f0c419")])
    paper((0.127, 0.09), (0.22, -0.055, 0.0004), a, -0.2)
    paper((0.127, 0.09), (0.235, -0.13, 0.0014), b, 0.15)
    calculator((-0.255, -0.04, 0), -0.15)
    camera((0.03, -0.45, 0.52), (0.0, 0.0, 0.0), 37, 9)
    c, s = math.cos(0.05), math.sin(0.05)

    def on(px, py):
        x, y = (px / 1100 - 0.5) * 0.216, (0.5 - py / 1424) * 0.279
        return (-0.05 + x * c - y * s, x * s + y * c, 0.012)

    spot("length", on(500, 215))
    spot("width", on(985, 520))
    spot("openings", on(400, 260))
    spot("wet-area", on(760, 420))
    spot("heights", on(180, 985))
    spot("photos", (0.22, -0.055, 0.002))
    spot("tape", (0.16, 0.06, 0.06))
    return "A hand-drawn floor plan on a clipboard with room measurements and a shaded wet area. A tape measure, a calculator, and two photo prints lie next to it."


SCENES = {
    "claim-payment": payment,
    "mortgage-check": mortgage_check,
    "work-authorization": contract,
    "two-estimates": compare,
    "decision-letter": letter,
    "floor-plan": sketch,
}
