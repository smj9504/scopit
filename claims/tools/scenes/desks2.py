"""More close views of paperwork. See desks.py."""
import math

import forms
import papers
from desks import LETTER, table
from kit import *

R = math.radians


def _on(cx, cy, rot, px, py, w=0.216, h=0.279, pw=1100, ph=1424, z=0.002):
    """The table position of a pixel of a page that lies at (cx, cy)."""
    x, y = (px / pw - 0.5) * w, (0.5 - py / ph) * h
    return (cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot), z)


def _notebook(loc, rot, image):
    x, y = loc
    box((0.155, 0.208, 0.009), (x, y, 0), plain("nb", (0.09, 0.13, 0.2), 0.6), 0.002, (0, 0, rot))
    paper((0.148, 0.2), (x, y, 0.0095), image, rot)


def first_job():
    table("white_oak_veneer")
    folder((-0.05, 0.345, 0), R(4))
    paper(LETTER, (-0.18, 0.0, 0.0002), forms.first_job_sheet(), R(3))
    paper(LETTER, (0.075, 0.03, 0.0002), papers.insurer_estimate(), R(-5))
    a = papers.photo_print("print-wall", "kitchen-leak", (59, 52, 78, 78))
    b = papers.photo_print("print-sink", "kitchen-leak", (27, 52, 56, 91))
    paper((0.127, 0.09), (0.29, -0.07, 0.0012), a, R(-12), curl=0.0006)
    paper((0.127, 0.09), (0.29, 0.055, 0.0012), b, R(7), curl=0.0006)
    model("measuring_tape_01", (-0.02, -0.15, 0), 0.7, height=0.062)
    pen((-0.25, -0.17, 0), R(12), (0.55, 0.3, 0.02))
    camera((0.03, -0.46, 0.51), (0.03, 0.0, 0.0), 35, 9)
    spot("checklist", _on(-0.18, 0.0, R(3), 600, 80))
    spot("contract", _on(-0.18, 0.0, R(3), 620, 262))
    spot("deductible", _on(-0.18, 0.0, R(3), 40, 444))
    spot("lender", _on(-0.18, 0.0, R(3), 800, 548))
    spot("change-orders", _on(-0.18, 0.0, R(3), 40, 964))
    spot("insurer-estimate", _on(0.075, 0.03, R(-5), 480, 65))
    spot("photos", (0.29, -0.07, 0.003))
    return "A sample job file on a table: a checklist with the first five items ticked, an insurer's estimate, two photo prints, a tape measure, and a pen."


def contractor_choice():
    table("oak_veneer_02")
    paper(LETTER, (-0.165, 0.02, 0.0002), forms.contractor_list(), R(4))
    paper(LETTER, (0.075, 0.02, 0.0004), forms.own_bid(), R(-3))
    _notebook((0.275, -0.02), R(-8), forms.notes("ref-notes", ["Reference calls", "", "1. Done on time? Yes", "   Would hire again", "", "2. Price changed?", "   Yes, in writing", "", "3. Left message"]))
    pen((0.19, -0.165, 0), R(10))
    mug((0.24, 0.19, 0), rot=0.7)
    camera((0.02, -0.46, 0.50), (0.01, 0.0, 0.0), 35, 9)
    spot("insurer-list", _on(-0.165, 0.02, R(4), 330, 200))
    spot("not-required", _on(-0.165, 0.02, R(4), 700, 256))
    spot("own-bid", _on(0.075, 0.02, R(-3), 330, 60))
    spot("papers", _on(0.075, 0.02, R(-3), 80, 860))
    spot("references", (0.275, 0.03, 0.012))
    return "An insurer's sample list of contractors lies next to a homeowner's own contractor's bid, with a notebook of reference calls and a pen."


def line_items():
    table("plywood", 1.4)
    paper((0.216, 0.157), (-0.165, 0.045, 0.0002), forms.lump_sum(), R(5))
    paper(LETTER, (0.09, 0.0, 0.0002), forms.itemized(), R(-2))
    model("measuring_tape_01", (-0.10, -0.12, 0), -0.6, height=0.062)
    calculator((-0.235, -0.12, 0), R(14))
    pen((0.235, -0.05, 0), R(80), (0.55, 0.3, 0.02))
    camera((-0.02, -0.40, 0.47), (-0.02, -0.005, 0.0), 37, 9)
    spot("lump-sum", _on(-0.165, 0.045, R(5), 860, 540, h=0.157, ph=800))
    spot("room-size", _on(0.09, 0.0, R(-2), 900, 180))
    spot("quantity", _on(0.09, 0.0, R(-2), 545, 385))
    spot("reset", _on(0.09, 0.0, R(-2), 420, 833))
    spot("overhead", _on(0.09, 0.0, R(-2), 1070, 1010))
    spot("not-included", _on(0.09, 0.0, R(-2), 60, 1190))
    return "A handwritten one-price quote for $4,440 next to a sample estimate for the same kitchen that lists ten lines of work and comes to the same total."


def visit_kit():
    table("plywood", 1.4)
    model("clipboard", (-0.12, 0.05, 0.0), 0.05)
    paper(LETTER, (-0.12, 0.02, 0.011), papers.sketch(), 0.05)
    m = moisture_meter((0.105, -0.05, 0), (0, 0, 0.35))
    m.scale = (1.15,) * 3
    model("measuring_tape_01", (0.215, 0.09, 0), 0.6, height=0.068)
    model("pastic_torch_6v", (0.3, 0.2, 0), 0.8, height=0.115)
    a = papers.photo_print("print-inside", "open-wall", (30, 25, 62, 65))
    b = papers.photo_print("print-wall", "kitchen-leak", (59, 52, 78, 78))
    paper((0.127, 0.09), (0.235, -0.11, 0.0004), a, R(-10), curl=0.0006)
    paper((0.127, 0.09), (0.07, 0.13, 0.0004), b, R(8), curl=0.0006)
    pen((0.02, -0.135, 0.0), R(35), (0.55, 0.3, 0.02))
    camera((0.05, -0.46, 0.50), (0.045, 0.02, 0.0), 35, 9)
    spot("sketch", (-0.12, 0.10, 0.012))
    spot("meter", (0.10, -0.02, 0.03))
    spot("tape", (0.215, 0.09, 0.06))
    spot("photos", (0.235, -0.11, 0.002))
    spot("light", (0.3, 0.2, 0.1))
    return "What a contractor brings to an adjuster's visit: a floor plan on a clipboard, a moisture meter, a tape measure, a work light, and photo prints of the damage."


def read_estimate():
    table("oak_veneer_01")
    paper(LETTER, (0.0, 0.0, 0.0002), forms.reading_estimate(), R(1))
    calculator((0.185, -0.03, 0), R(-10))
    pen((-0.14, -0.05, 0), R(76))
    mug((0.21, 0.14, 0), rot=0.6)
    camera((0.0, -0.27, 0.40), (0.0, 0.022, 0.0), 40, 10)
    spot("room", _on(0, 0, R(1), 480, 200))
    spot("quantity", _on(0, 0, R(1), 385, 790))
    spot("repair-cost", _on(0, 0, R(1), 690, 320 - 60))
    spot("depreciation", _on(0, 0, R(1), 835, 320 - 60))
    spot("cash-value", _on(0, 0, R(1), 985, 320 - 60))
    spot("one-line", _on(0, 0, R(1), 45, 709))
    spot("payment", _on(0, 0, R(1), 530, 935))
    return "A sample insurer's estimate for one kitchen with columns for quantity, unit price, repair cost, depreciation, and cash value. The floor line is highlighted."


def photo_set():
    table("plywood", 1.4)
    pics = [("set-room", "drying-room", (4, 4, 96, 96), "1. Whole room"), ("set-source", "burst-line", (20, 8, 72, 60), "2. Source"),
            ("set-close", "open-wall", (6, 40, 40, 74), "3. Close-up"), ("set-inside", "open-wall", (28, 22, 64, 58), "4. Inside the wall"),
            ("set-meter", "moisture-check", (22, 38, 62, 78), "5. Reading and place"), ("set-done", "rebuild", (10, 4, 90, 84), "6. Finished stage")]
    for i, (n, s, b, t) in enumerate(pics):
        x, y, r = -0.19 + (i % 3) * 0.19, 0.085 - (i // 3) * 0.155, R((2, -2, 1, -1, 3, -2)[i])
        paper((0.168, 0.12), (x, y, 0.0004), papers.photo_print(n, s, b), r, curl=0.0005)
        paper((0.105, 0.0225), (x, y - 0.0735, 0.0006), forms.caption_card(n + "-c", t), r, curl=0)
        spot(("room", "source", "close-up", "inside", "reading", "finished")[i], (x - 0.07, y + 0.045, 0.002))
    pen((0.33, -0.02, 0), R(70), (0.02, 0.02, 0.02))
    camera((0.01, -0.41, 0.50), (0.01, 0.0, 0.0), 35, 10)
    return "Six photo prints in two rows on a workbench, each with a handwritten caption: whole room, source, close-up, inside the wall, reading and place, and finished stage. A pen lies next to them."


def claim_calendar():
    table("oak_veneer_03")
    paper((0.36, 0.278), (-0.08, 0.02, 0.0002), forms.calendar_page(), R(2), curl=0.002)
    _notebook((0.22, -0.01), R(-7), forms.notes("status-log", ["Call log", "", "Mar 22  Called, left", "  message. No answer", "Mar 24  Emailed: what", "  is missing? By when?", "", "Mar 29  Asked for", "  the manager"]))
    pen((0.13, -0.155, 0), R(8))
    phone((-0.32, -0.06, 0), R(10))
    mug((0.29, 0.17, 0), rot=0.7)
    camera((0.01, -0.44, 0.50), (0.0, 0.0, 0.0), 35, 9)

    def day(n):
        r, c = divmod(n, 7)
        return _on(-0.08, 0.02, R(2), 49 + c * 186 + 158, 210 + r * 166 + (130 if n in (10, 29) else 26), 0.36, 0.278, 1400, 1080)

    for k, n in (("reported", 3), ("visit", 10), ("estimate-due", 19), ("status-call", 22), ("manager", 29)):
        spot(k, day(n))
    spot("log", (0.22, 0.05, 0.012))
    return "A sample March calendar with the steps of a claim written on it, from the report to a call to the manager, next to a call log, a phone, and a pen."


def proof_of_loss():
    table("american_walnut_veneer")
    box((0.216, 0.279, 0.006), (-0.2, 0.03, 0), plain("booklet", (0.86, 0.85, 0.8), 0.8), 0.0008, (0, 0, R(6)))
    paper(LETTER, (-0.2, 0.03, 0.0062), forms.policy_cover(), R(6), curl=0.001)
    paper(LETTER, (0.06, 0.0, 0.0002), forms.proof_form(), R(-2))
    paper((0.09, 0.216), (0.245, 0.04, 0.0004), papers.receipt(), R(-9))
    pen((0.235, -0.115, 0), R(28))
    camera((0.02, -0.42, 0.49), (0.015, 0.0, 0.0), 37, 9)
    f = lambda x, y: _on(0.06, 0.0, R(-2), x, y)
    spot("policy", (-0.2, 0.0, 0.008))
    spot("cause", f(42, 390))
    spot("lender", f(1058, 550))
    spot("amounts", f(42, 710))
    spot("claimed", f(1058, 950))
    spot("oath", f(700, 1040))
    spot("signature", f(330, 1310))
    return "A sample proof of loss form filled in by hand, with a policy booklet, a receipt, and a pen. The line for the amount claimed is highlighted."


def change_order():
    table("plywood", 1.4)
    model("clipboard", (-0.03, 0.03, 0.0), 0.03)
    paper(LETTER, (-0.03, 0.0, 0.011), forms.change_order(), 0.03)
    a = papers.photo_print("print-inside", "open-wall", (30, 25, 62, 65))
    b = papers.photo_print("print-low", "open-wall", (55, 55, 90, 95))
    paper((0.127, 0.09), (0.195, 0.07, 0.0004), a, R(-6), curl=0.0006)
    paper((0.127, 0.09), (0.205, -0.045, 0.0004), b, R(9), curl=0.0006)
    pen((0.125, -0.13, 0), R(30))
    model("measuring_tape_01", (-0.235, 0.03, 0), 0.5, height=0.064)
    camera((0.01, -0.41, 0.49), (0.0, 0.0, 0.0), 37, 9)
    f = lambda x, y: _on(-0.03, 0.0, 0.03, x, y, z=0.013)
    spot("found", f(45, 235))
    spot("scope", f(1060, 325))
    spot("price", f(1055, 670))
    spot("schedule", f(1055, 930))
    spot("insurance", f(1010, 1110))
    spot("signatures", f(560, 1290))
    spot("photos", (0.195, 0.07, 0.002))
    return "A sample change order on a clipboard, signed by the owner and the contractor, with two photo prints of wet insulation, a tape measure, and a pen."


SCENES = {
    "job-file": first_job,
    "contractor-choice": contractor_choice,
    "line-items": line_items,
    "visit-kit": visit_kit,
    "read-estimate": read_estimate,
    "photo-set": photo_set,
    "claim-calendar": claim_calendar,
    "proof-of-loss": proof_of_loss,
    "change-order": change_order,
}
