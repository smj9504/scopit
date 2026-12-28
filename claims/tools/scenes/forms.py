"""More sample papers. Same rules as papers.py: made-up names and numbers, and each page says SAMPLE."""
from papers import *


def _lines(d, x, y, widths, color="#cfc9c1", gap=36, w=10):
    for v in widths:
        d.line((x, y, x + v, y), fill=color, width=w)
        y += gap
    return y


def _head(d, title, sub=None, color=INK, size=48):
    d.text((60, 56), title, font=font(size, True), fill=color)
    d.text((850, 64), "SAMPLE", font=font(34, True), fill="#a33b2c")
    if sub:
        d.text((60, 124), sub, font=font(29), fill=SOFT)


def _hand(d, x, y, text, size=40):
    d.text((x, y), text, font=hand(size), fill=BLUE, stroke_width=1)


def notes(name, rows, size=42):
    """A ruled notebook page in handwriting."""
    im, d = page(900, 1200, "#fbf8ec")
    for i in range(22):
        d.line((0, 130 + i * 50, 900, 130 + i * 50), fill="#b9cbe0", width=2)
    d.line((110, 0, 110, 1200), fill="#d99a9a", width=3)
    for i, t in enumerate(rows):
        d.text((135, 76 + i * 50), t, font=hand(size), fill=BLUE, stroke_width=1)
    return save(im, name)


def contractor_list():
    im, d = page()
    d.text((70, 70), "Example Insurance Company", font=font(36, True), fill="#23364f")
    d.text((850, 72), "SAMPLE", font=font(34, True), fill="#a33b2c")
    d.line((70, 130, PX - 70, 130), fill="#23364f", width=4)
    d.text((70, 175), "Contractors we work with", font=font(46, True), fill=INK)
    d.text((70, 240), "You can use one of these, or choose your own.", font=font(30), fill=SOFT)
    y = 320
    for n in ("Contractor A", "Contractor B", "Contractor C"):
        d.rectangle((70, y, PX - 70, y + 190), outline=RULE, width=3)
        d.text((100, y + 24), n, font=font(38, True), fill=INK)
        _lines(d, 100, y + 100, (520, 430))
        d.text((760, y + 74), "Repairs", font=font(28), fill=SOFT)
        y += 220
    _lines(d, 70, y + 40, (930, 900, 940, 520))
    return save(im, "contractor-list")


def own_bid():
    im, d = page()
    d.rectangle((0, 0, PX, 130), fill="#7a4a1d")
    d.text((60, 38), "Your contractor's bid", font=font(46, True), fill="white")
    d.text((PX - 250, 48), "SAMPLE", font=font(34, True), fill="white")
    d.text((60, 170), "Kitchen, water damage", font=font(34, True), fill=INK)
    y = table(d, 60, 240, [560, 210, 210], [["Work", "Quantity", "Price"], ["Remove wet drywall", "96 sq ft", "$192"], ["New drywall", "96 sq ft", "$576"], ["Paint", "352 sq ft", "$528"], ["Baseboard", "44 ft", "$308"], ["Plank floor", "120 sq ft", "$1,140"]], right=(1, 2), size=32, lh=68)
    d.text((620, y + 30), "Total   $2,744", font=font(38, True), fill=INK)
    for i, t in enumerate(("License number", "Proof of insurance", "Start and finish dates", "Written guarantee")):
        yy = y + 140 + i * 74
        d.rectangle((62, yy, 102, yy + 40), outline=INK, width=4)
        d.text((130, yy + 2), t, font=font(33), fill=INK)
        if i < 3:
            d.line([(68, yy + 20), (80, yy + 34), (108, yy - 8)], fill=BLUE, width=7, joint="curve")
    return save(im, "own-bid")


def lump_sum():
    im, d = page(PX, 800, "#fbf6e4")
    d.text((60, 50), "Quote", font=font(50, True), fill=INK)
    d.text((850, 58), "SAMPLE", font=font(34, True), fill="#a33b2c")
    for i in range(6):
        d.line((60, 230 + i * 86, PX - 60, 230 + i * 86), fill="#c9d3dd", width=3)
    for i, t in enumerate(("Kitchen, water damage", "Fix wall, floor, and trim. Paint.", "Labor and materials")):
        _hand(d, 80, 152 + i * 86, t, 56)
    _hand(d, 80, 496, "Total", 60)
    _hand(d, 760, 484, "$4,440", 72)
    return save(im, "lump-sum")


LINES = [
    ("Protect floors and set up", "1", "each", "$186.00", "$186"),
    ("Remove wet drywall, 2 walls", "96", "sq ft", "$2.00", "$192"),
    ("Haul debris", "1", "load", "$260.00", "$260"),
    ("Wall insulation", "48", "sq ft", "$2.50", "$120"),
    ("Hang and finish drywall", "96", "sq ft", "$6.00", "$576"),
    ("Prime and paint walls", "352", "sq ft", "$1.50", "$528"),
    ("Baseboard", "44", "ft", "$7.00", "$308"),
    ("Plank floor", "120", "sq ft", "$9.50", "$1,140"),
    ("Detach, reset dishwasher", "1", "each", "$240.00", "$240"),
    ("Final cleaning", "1", "each", "$150.00", "$150"),
]


def itemized():
    im, d = page()
    d.rectangle((0, 0, PX, 130), fill="#2f5b4a")
    d.text((60, 38), "Estimate, line by line", font=font(46, True), fill="white")
    d.text((PX - 250, 48), "SAMPLE", font=font(34, True), fill="white")
    d.text((60, 160), "Kitchen, 12 ft x 10 ft, ceiling 8 ft", font=font(32, True), fill=INK)
    y = table(d, 60, 225, [430, 110, 110, 170, 160], [["Work", "Qty", "Unit", "Price", "Total"], *LINES], right=(1, 3, 4), size=29, lh=64)
    for i, (a, b) in enumerate((("Subtotal", "$3,700"), ("Overhead and profit, 20%", "$740"), ("Total", "$4,440"))):
        f = font(34, True)
        d.text((480, y + 34 + i * 58), a, font=f, fill=INK)
        d.text((1028 - d.textlength(b, font=f), y + 34 + i * 58), b, font=f, fill=INK)
    d.text((60, y + 250), "Not included: work inside closed walls, permits.", font=font(29), fill=SOFT)
    return save(im, "itemized")


def reading_estimate():
    im, d = page()
    d.rectangle((0, 0, PX, 130), fill="#2f3b4a")
    d.text((60, 38), "Insurer's estimate", font=font(46, True), fill="white")
    d.text((PX - 250, 48), "SAMPLE", font=font(34, True), fill="white")
    d.text((60, 160), "Kitchen", font=font(38, True), fill=INK)
    d.text((60, 210), "12 ft x 10 ft, ceiling 8 ft", font=font(29), fill=SOFT)
    rows = [["Work", "Qty", "Unit price", "Repair cost", "Deprec.", "Cash value"],
            ["Remove drywall", "96 sq ft", "$1.50", "$144", "$0", "$144"],
            ["New drywall", "96 sq ft", "$4.50", "$432", "$43", "$389"],
            ["Paint walls", "352 sq ft", "$1.25", "$440", "$110", "$330"],
            ["Baseboard", "44 ft", "$6.00", "$264", "$66", "$198"],
            ["Plank floor", "120 sq ft", "$8.00", "$960", "$240", "$720"],
            ["Total", "", "", "$2,240", "$459", "$1,781"]]
    d.rectangle((60, 280 + 5 * 78, 1040, 280 + 6 * 78), fill="#fdf0b0")
    y = table(d, 60, 280, [225, 150, 145, 160, 145, 155], rows, right=(1, 2, 3, 4, 5), size=26, lh=78)
    for k, (a, b) in enumerate((("Less deductible", "$1,000"), ("First payment", "$781"))):
        f = font(38, True)
        d.text((560, y + 44 + k * 66), a, font=f, fill=INK)
        d.text((1028 - d.textlength(b, font=f), y + 44 + k * 66), b, font=f, fill=INK)
    _lines(d, 60, y + 260, (900, 930, 860, 910, 420))
    return save(im, "reading-estimate")


def calendar_page():
    """March 2027 starts on a Monday."""
    im, d = page(1400, 1080, "#fcfbf8")
    d.rectangle((0, 0, 1400, 150), fill="#2f4a5b")
    d.text((50, 40), "March", font=font(66, True), fill="white")
    d.text((1130, 54), "SAMPLE", font=font(40, True), fill="white")
    w, x0, y0, h = 186, 49, 210, 166
    for i, t in enumerate(("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat")):
        d.text((x0 + i * w + 12, 164), t, font=font(30, True), fill=SOFT)
    for r in range(6):
        d.line((x0, y0 + r * h, x0 + 7 * w, y0 + r * h), fill=RULE, width=3)
    for c in range(8):
        d.line((x0 + c * w, y0, x0 + c * w, y0 + 5 * h), fill=RULE, width=3)
    marks = {3: "Reported", 5: "Adjuster\ncalled", 10: "Visit", 11: "Sent bid", 19: "Estimate\ndue", 22: "Call:\nstatus?", 24: "Email", 29: "Manager"}
    for n in range(1, 32):
        r, c = divmod(n, 7)
        x, y = x0 + c * w, y0 + r * h
        d.text((x + 12, y + 8), str(n), font=font(32, True), fill=INK)
        if n in marks:
            d.multiline_text((x + 14, y + 48), marks[n], font=hand(38), fill=BLUE, stroke_width=1, spacing=0)
    return save(im, "calendar")


def proof_form():
    im, d = page()
    _head(d, "PROOF OF LOSS", "Statement of the amount claimed")
    y = 190
    rows = [("Policy number", "00-000000"), ("Date and time of loss", "December 3, about 6 pm"), ("Cause of loss", "Kitchen supply line burst"),
            ("Owner", "Jordan Lee"), ("Mortgage company", "Example Home Mortgage"), ("Other insurance", "None"),
            ("Full cost of repair", "$18,400"), ("Less depreciation", "$3,100"), ("Less deductible", "$1,000"), ("Amount claimed", "$14,300")]
    for i, (a, b) in enumerate(rows):
        if i == 9:
            d.rectangle((60, y, 1040, y + 80), fill="#fdf0b0")
        d.rectangle((60, y, 1040, y + 80), outline=RULE, width=3)
        d.line((470, y, 470, y + 80), fill=RULE, width=3)
        d.text((80, y + 24), a, font=font(30, True), fill=INK)
        _hand(d, 500, y + 12, b, 42)
        y += 80
    d.text((60, y + 34), "I swear that this statement is true.", font=font(32, True), fill=INK)
    _lines(d, 60, y + 100, (960, 700))
    d.line((60, 1330, 560, 1330), fill=INK, width=3)
    d.text((60, 1340), "Signature", font=font(27), fill=SOFT)
    d.line((640, 1330, 1040, 1330), fill=INK, width=3)
    d.text((640, 1340), "Date / Notary", font=font(27), fill=SOFT)
    return save(im, "proof-form")


def policy_cover():
    im, d = page()
    d.rectangle((0, 0, PX, 420), fill="#23364f")
    d.text((80, 120), "Homeowners policy", font=font(72, True), fill="white")
    d.text((80, 230), "SAMPLE", font=font(44, True), fill="white")
    d.text((80, 330), "Example Insurance Company", font=font(36), fill="#c6d2e2")
    d.text((80, 500), "Your duties after a loss: page 14", font=font(40, True), fill=INK)
    _lines(d, 80, 600, (900, 860, 920, 880, 500), gap=52)
    return save(im, "policy-cover")


def change_order():
    im, d = page()
    _head(d, "CHANGE ORDER  No. 1", "Kitchen repair, sample address")
    y = 190
    for a, b, h in (("What we found", "Wet insulation inside the wall", 90), ("What we will do", "Remove it, replace 48 sq ft", 90), ("Photos", "1 to 6, taken before the work", 90)):
        d.rectangle((60, y, 1040, y + h), outline=RULE, width=3)
        d.text((80, y + 28), a, font=font(29, True), fill=INK)
        _hand(d, 330, y + 16, b, 42)
        y += h
    y = table(d, 60, y + 40, [620, 360], [["Price", ""], ["Contract before this change", "$8,200"], ["This change, 48 sq ft x $8", "$384"], ["New contract total", "$8,584"]], right=(1,), size=34, lh=76)
    y = table(d, 60, y + 40, [620, 360], [["Schedule", ""], ["Days added", "1"], ["New finish date", "March 19"]], right=(1,), size=34, lh=70)
    d.text((60, y + 34), "Insurance: sent to the insurer on March 9. No answer yet.", font=font(30), fill=INK)
    d.text((60, y + 78), "The owner agrees to the price above either way.", font=font(30), fill=INK)
    for x, t, s in ((60, "Owner", 5), (580, "Contractor", 9)):
        d.line((x, 1300, x + 460, 1300), fill=INK, width=3)
        d.text((x, 1312), t + " and date", font=font(27), fill=SOFT)
        random_sign(d, x + 30, 1286, s)
    return save(im, "change-order")


def random_sign(d, x, y, seed):
    import random
    r = random.Random(seed)
    pts = [(x + i * 22, y - r.uniform(0, 56)) for i in range(12)]
    d.line(pts, fill=BLUE, width=5, joint="curve")


def first_job_sheet():
    im, d = page()
    _head(d, "Job file checklist", "Kitchen, water damage")
    rows = ["Signed contract", "Insurer's estimate, every line", "Homeowner's deductible", "Mortgage company: yes / no", "Photos before the work", "Our estimate, same rooms", "Permit", "Change orders, signed", "Final photos and invoice"]
    for i, t in enumerate(rows):
        y = 210 + i * 104
        d.rectangle((66, y, 116, y + 50), outline=INK, width=5)
        d.text((150, y + 4), t, font=font(37), fill=INK)
        d.line((60, y + 78, 1040, y + 78), fill=RULE, width=2)
        if i < 5:
            d.line([(74, y + 26), (90, y + 42), (126, y - 10)], fill=BLUE, width=8, joint="curve")
    return save(im, "job-checklist")


def permit_card():
    im, d = page(850, 1100, "#f4d34e")
    d.rectangle((16, 16, 834, 1084), outline=INK, width=6)
    d.text((60, 60), "BUILDING PERMIT", font=font(66, True), fill=INK)
    d.text((60, 150), "SAMPLE", font=font(48, True), fill="#a33b2c")
    for i, (a, b) in enumerate((("Work", "Kitchen repair"), ("Rough electrical", ""), ("Insulation", ""), ("Final", ""))):
        y = 270 + i * 180
        d.rectangle((60, y, 790, y + 150), outline=INK, width=4, fill="#fbe89a")
        d.text((84, y + 20), a, font=font(40, True), fill=INK)
        if b:
            d.text((84, y + 82), b, font=font(38), fill=INK)
    return save(im, "permit-card")


def correction_notice():
    im, d = page(850, 1100, "#fbfaf6")
    d.rectangle((0, 0, 850, 130), fill="#a33b2c")
    d.text((50, 34), "CORRECTION NOTICE", font=font(56, True), fill="white")
    d.text((50, 160), "SAMPLE", font=font(40, True), fill="#a33b2c")
    for i, t in enumerate(("Kitchen repair", "Add: outlet protection", "at the counter.", "Code section: ______", "Required to pass", "the rough inspection.")):
        d.text((50, 250 + i * 104), t, font=hand(66), fill=BLUE, stroke_width=2)
    d.line((50, 980, 800, 980), fill=INK, width=3)
    d.text((50, 994), "Inspector and date", font=font(30), fill=SOFT)
    return save(im, "correction")


def caption_card(name, text):
    im, d = page(700, 150, "#ffffff")
    d.text((26, 30), text, font=hand(66), fill="#1d1d1d", stroke_width=2)
    return save(im, name)


def thermostat(text="41"):
    im, d = page(380, 250, "#b9c4b0")
    d.text((60, 6), text, font=font(190, True), fill="#20241d")
    d.text((290, 26), "F", font=font(64, True), fill="#20241d")
    return save(im, "thermostat")
