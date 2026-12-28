"""
The printed pages that lie on the desks: estimates, checks, letters, logs.
Every name, number and company here is made up, and each page says SAMPLE.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from kit import CACHE, _get

INK, SOFT, RULE, BLUE = "#1c1b1a", "#5d5852", "#c9c4bd", "#23479a"
PX = 1100  # letter width


def font(size, bold=False, mono=False):
    base = Path("/usr/share/fonts/truetype")
    names = (["dejavu/DejaVuSansMono.ttf"] if mono else []) + (
        ["liberation/LiberationSans-Bold.ttf", "dejavu/DejaVuSans-Bold.ttf"] if bold else ["liberation/LiberationSans-Regular.ttf", "dejavu/DejaVuSans.ttf"]
    )
    for n in names:
        if (base / n).exists():
            return ImageFont.truetype(str(base / n), size)
    raise SystemExit("Install the Liberation or DejaVu fonts.")


def hand(size):
    """Handwriting: Caveat, an open font (SIL OFL), from Fontsource."""
    f = _get("https://cdn.jsdelivr.net/fontsource/fonts/caveat@latest/latin-500-normal.ttf", CACHE / "fonts" / "caveat.ttf")
    return ImageFont.truetype(str(f), int(size * 1.25))


def page(w=PX, h=None, color="#fbfaf6"):
    im = Image.new("RGB", (w, h or int(w * 11 / 8.5)), color)
    return im, ImageDraw.Draw(im)


def save(im, name):
    p = CACHE / "papers" / f"{name}.png"
    p.parent.mkdir(parents=True, exist_ok=True)
    im.save(p)
    return p


def table(d, x, y, widths, rows, head=True, size=25, lh=50, right=()):
    for r, row in enumerate(rows):
        if r == 0 and head:
            d.rectangle((x, y, x + sum(widths), y + lh), fill="#e9e5de")
        cx = x
        for c, cell in enumerate(row):
            f = font(size, bold=(r == 0 and head))
            tw = d.textlength(cell, font=f)
            tx = cx + widths[c] - tw - 12 if c in right else cx + 12
            d.text((tx, y + (lh - size) / 2 - 2), cell, font=f, fill=INK)
            cx += widths[c]
        d.line((x, y + lh, x + sum(widths), y + lh), fill=RULE, width=2)
        y += lh
    return y


def estimate(name, who, rows, total, color="#2f3b4a"):
    im, d = page()
    d.rectangle((0, 0, PX, 130), fill=color)
    d.text((60, 38), who, font=font(46, True), fill="white")
    d.text((PX - 250, 48), "SAMPLE", font=font(34, True), fill="white")
    d.text((60, 165), "Kitchen, water damage", font=font(30, True), fill=INK)
    d.text((60, 208), "Room 12 ft x 10 ft, ceiling 8 ft", font=font(26), fill=SOFT)
    y = table(d, 60, 270, [500, 160, 140, 180], [["Item", "Quantity", "Unit", "Total"], *rows], right=(1, 3), lh=56)
    d.text((620, y + 34), "Total", font=font(34, True), fill=INK)
    t = font(34, True)
    d.text((1028 - d.textlength(total, font=t), y + 34), total, font=t, fill=INK)
    for i in range(5):
        d.line((60, y + 150 + i * 34, 60 + [860, 900, 780, 880, 420][i], y + 150 + i * 34), fill="#d8d3cb", width=9)
    return save(im, name)


def insurer_estimate():
    return estimate("est-insurer", "Insurer's estimate", [
        ["Remove wet drywall", "88", "sq ft", "$160"],
        ["Hang and finish drywall", "88", "sq ft", "$420"],
        ["Paint wall, 2 coats", "88", "sq ft", "$130"],
        ["Baseboard", "44", "ft", "$300"],
        ["Vinyl plank floor", "60", "sq ft", "$480"],
    ], "$1,490")


def contractor_estimate():
    return estimate("est-contractor", "Contractor's bid", [
        ["Remove wet drywall", "176", "sq ft", "$320"],
        ["Hang and finish drywall", "176", "sq ft", "$840"],
        ["Paint walls, 2 coats", "352", "sq ft", "$520"],
        ["Baseboard", "44", "ft", "$300"],
        ["Vinyl plank floor", "120", "sq ft", "$960"],
        ["Detach and reset dishwasher", "1", "each", "$240"],
        ["Haul debris", "1", "load", "$210"],
    ], "$3,390", "#7a4a1d")


def acv_estimate():
    im, d = page()
    d.rectangle((0, 0, PX, 130), fill="#2f3b4a")
    d.text((60, 38), "Insurer's estimate", font=font(46, True), fill="white")
    d.text((PX - 250, 48), "SAMPLE", font=font(34, True), fill="white")
    d.text((60, 165), "Kitchen, water damage", font=font(32, True), fill=INK)
    rows = [["Item", "Repair cost", "Depreciation", "Cash value"], ["Cabinets", "$9,000", "$2,700", "$6,300"], ["Flooring", "$5,000", "$1,500", "$3,500"], ["Drywall", "$3,500", "$350", "$3,150"], ["Paint", "$2,500", "$450", "$2,050"], ["Total", "$20,000", "$5,000", "$15,000"]]
    y = table(d, 60, 240, [310, 220, 230, 220], rows, right=(1, 2, 3), size=33, lh=74)
    for k, (a, b) in enumerate((("Less deductible", "$1,000"), ("First payment", "$14,000"))):
        f = font(38, True)
        d.text((560, y + 50 + k * 66), a, font=f, fill=INK)
        d.text((1028 - d.textlength(b, font=f), y + 50 + k * 66), b, font=f, fill=INK)
    for i in range(6):
        d.line((60, y + 260 + i * 38, 60 + [900, 930, 860, 910, 880, 420][i], y + 260 + i * 38), fill="#d8d3cb", width=9)
    return save(im, "est-acv")


def check(name, payees, amount, words, memo):
    w, h = 1400, 610
    im, d = page(w, h, "#e6efe9")
    for i in range(0, h, 9):
        d.line((0, i, w, i + 40), fill="#dfe9e3", width=2)
    d.rectangle((14, 14, w - 14, h - 14), outline="#8fae9e", width=4)
    d.text((60, 44), "Example Insurance Company", font=font(38, True), fill="#274a3a")
    d.text((60, 94), "Claim payment", font=font(27), fill="#4d6b5d")
    d.text((w - 460, 44), "SAMPLE", font=font(46, True), fill="#a33b2c")
    d.text((w - 460, 104), "No. 000000", font=font(26), fill="#4d6b5d")
    d.text((60, 178), "PAY TO THE", font=font(22), fill="#4d6b5d")
    d.text((60, 204), "ORDER OF", font=font(22), fill="#4d6b5d")
    y = 172 if len(payees) > 1 else 190
    for p in payees:
        d.text((210, y), p, font=font(42, True), fill=INK)
        y += 54
    d.line((200, 288, 1000, 288), fill="#4d6b5d", width=3)
    d.rectangle((1040, 200, w - 60, 282), outline="#4d6b5d", width=3, fill="#f5faf7")
    d.text((1062, 214), amount, font=font(48, True), fill=INK)
    d.text((60, 326), words, font=font(32), fill=INK)
    d.line((60, 376, 1160, 376), fill="#4d6b5d", width=3)
    d.text((60, 440), "MEMO", font=font(22), fill="#4d6b5d")
    d.text((150, 430), memo, font=font(30), fill=INK)
    d.line((140, 476, 640, 476), fill="#4d6b5d", width=3)
    d.line((820, 476, w - 60, 476), fill="#4d6b5d", width=3)
    d.line([(880, 460), (910, 410), (930, 470), (965, 420), (990, 462), (1040, 430), (1070, 465), (1150, 440)], fill=BLUE, width=5, joint="curve")
    d.text((60, 530), "000000000   000000000000   0000", font=font(34, mono=True), fill="#3a3a3a")
    return save(im, name)


def contract():
    im, d = page()
    d.text((70, 70), "WORK AUTHORIZATION", font=font(50, True), fill=INK)
    d.text((820, 80), "SAMPLE", font=font(36, True), fill="#a33b2c")
    d.line((70, 145, PX - 70, 145), fill=INK, width=4)
    y = 185
    secs = [("1. Work to be done", 3), ("2. Price and payment", 3), ("3. Direction to pay", 2), ("4. Assignment of insurance benefits", 5), ("5. Canceling this agreement", 2)]
    for t, n in secs:
        if t.startswith("4"):
            d.rectangle((58, y - 10, PX - 58, y + 54 + n * 36), fill="#fdeb9c")
        d.text((70, y), t, font=font(33, True), fill=INK)
        y += 54
        for i in range(n):
            d.line((70, y + 8, 70 + (930 if i < n - 1 else 520), y + 8), fill="#a9a39b" if t.startswith("4") else "#cfc9c1", width=10)
            y += 36
        y += 30
    d.line((70, PX * 11 / 8.5 - 130, 620, PX * 11 / 8.5 - 130), fill=INK, width=3)
    d.text((70, PX * 11 / 8.5 - 118), "Owner's signature", font=font(26), fill=SOFT)
    d.line((720, PX * 11 / 8.5 - 130, 1030, PX * 11 / 8.5 - 130), fill=INK, width=3)
    d.text((720, PX * 11 / 8.5 - 118), "Date", font=font(26), fill=SOFT)
    return save(im, "contract")


def letter():
    im, d = page()
    d.text((80, 80), "Example Insurance Company", font=font(38, True), fill="#23364f")
    d.text((840, 84), "SAMPLE", font=font(34, True), fill="#a33b2c")
    d.line((80, 145, PX - 80, 145), fill="#23364f", width=4)
    d.text((80, 200), "Claim number: 00-000000", font=font(28), fill=INK)
    d.text((80, 244), "Re: Decision on your claim", font=font(32, True), fill=INK)
    y = 330
    for n in (4, 5):
        for i in range(n):
            d.line((80, y, 80 + (930 if i < n - 1 else 560), y), fill="#cfc9c1", width=10)
            y += 38
        y += 34
    d.rectangle((66, y - 14, PX - 66, y + 200), fill="#fdf3c4")
    d.text((80, y), "Policy section: Exclusions, water damage", font=font(30, True), fill=INK)
    y += 62
    for i in range(4):
        d.line((80, y, 80 + (930 if i < 3 else 480), y), fill="#a9a39b", width=10)
        y += 38
    y += 60
    for i in range(6):
        d.line((80, y, 80 + (930 if i < 5 else 380), y), fill="#cfc9c1", width=10)
        y += 38
    return save(im, "letter")


def notebook():
    im, d = page(900, 1200, "#fbf8ec")
    for i in range(22):
        d.line((0, 130 + i * 50, 900, 130 + i * 50), fill="#b9cbe0", width=2)
    d.line((110, 0, 110, 1200), fill="#d99a9a", width=3)
    f = hand(37)
    for i, t in enumerate(["Call log", "Dec 3, 10:15  Claims line", "Asked for the denial in writing", "", "Dec 5, 2:40  Adjuster", "Asked which policy section", "Will email it by Friday", "", "Dec 8  Letter arrived"]):
        d.text((135, 80 + i * 50), t, font=f, fill=BLUE, stroke_width=1)
    return save(im, "notebook")


def drying_log():
    im, d = page()
    d.text((60, 56), "Daily drying log", font=font(46, True), fill=INK)
    d.text((850, 64), "SAMPLE", font=font(34, True), fill="#a33b2c")
    d.text((60, 122), "Living room, north wall.  Dry standard 9%", font=font(28), fill=SOFT)
    rows = [["Day", "Room F", "Room RH", "Out RH", "Wall A", "Wall B", "Floor"], ["1", "72", "61%", "70%", "38", "31", "24"], ["2", "78", "44%", "66%", "26", "20", "19"], ["3", "80", "36%", "58%", "15", "11", "14"], ["4", "80", "33%", "61%", "9", "9", "10"]]
    y = table(d, 60, 190, [90, 150, 160, 140, 150, 150, 140], rows, right=(1, 2, 3, 4, 5, 6), size=30, lh=66)
    d.text((60, y + 50), "Equipment", font=font(32, True), fill=INK)
    d.text((60, y + 100), "2 air movers, 1 dehumidifier", font=hand(36), fill=BLUE, stroke_width=1)
    d.rectangle((60, y + 190, 1040, y + 700), outline=INK, width=4)
    d.text((80, y + 206), "Reading points", font=font(28, True), fill=INK)
    for x, yy, t in ((250, y + 190, "A"), (640, y + 190, "B"), (560, y + 440, "Floor")):
        d.ellipse((x - 18, yy - 18, x + 18, yy + 18), fill="#a33b2c")
        d.text((x + 28, yy + 6), t, font=font(32, True), fill="#a33b2c")
    return save(im, "drying-log")


def sketch():
    im, d = page()
    for i in range(0, PX, 44):
        d.line((i, 0, i, 1424), fill="#dfe8ee", width=2)
    for i in range(0, 1424, 44):
        d.line((0, i, PX, i), fill="#dfe8ee", width=2)
    d.text((70, 56), "Kitchen, floor plan", font=font(42, True), fill=INK)
    d.text((840, 62), "SAMPLE", font=font(34, True), fill="#a33b2c")
    x0, y0, x1, y1 = 180, 260, 930, 900
    d.rectangle((x0, y0, x1, y1), outline=INK, width=12)
    d.rectangle((400, y0 - 10, 660, y0 + 10), fill="#cfe0f5", outline=INK, width=4)
    d.rectangle((x0 - 10, 640, x0 + 10, 800), fill="#fbfaf6")
    d.arc((x0 - 160, 640, x0 + 160, 960), 270, 360, fill=INK, width=4)
    d.line((x0, 640, x0, 800), fill="#fbfaf6", width=14)
    d.rectangle((x0 + 12, y0 + 12, x0 + 150, y0 + 300), outline=SOFT, width=4)
    d.polygon([(x1 - 300, y0 + 8), (x1 - 8, y0 + 8), (x1 - 8, y0 + 420), (x1 - 200, y0 + 380), (x1 - 330, y0 + 170)], fill="#b9d0f0")
    d.text((x1 - 255, y0 + 160), "Wet area", font=hand(38), fill=BLUE, stroke_width=1)
    f = hand(42)
    d.text((500, 190), "12' 4\"", font=f, fill=BLUE, stroke_width=1)
    d.text((950, 560), "10' 2\"", font=f, fill=BLUE, stroke_width=1)
    for a, b in (((x0, 232), (x1, 232)), ((x1 + 24, y0), (x1 + 24, y1))):
        d.line((*a, *b), fill=BLUE, width=4)
    d.text((180, 960), "Ceiling 8' 0\"    Cut line 2' 0\"", font=f, fill=BLUE, stroke_width=1)
    d.text((180, 1024), "Window 3' 0\" x 4' 0\"", font=f, fill=BLUE, stroke_width=1)
    d.text((180, 1088), "Door 2' 8\"", font=f, fill=BLUE, stroke_width=1)
    return save(im, "sketch")


def inventory():
    im, d = page()
    d.text((60, 56), "Contents inventory", font=font(46, True), fill=INK)
    d.text((850, 64), "SAMPLE", font=font(34, True), fill="#a33b2c")
    d.text((60, 122), "Box K-04, kitchen, upper left cabinet", font=font(28), fill=SOFT)
    rows = [["No.", "Item", "Qty", "Condition"], ["1", "Dinner plates, white", "8", "1 chipped"], ["2", "Soup bowls", "6", "Good"], ["3", "Glass pitcher", "1", "Scratched"], ["4", "Coffee mugs", "5", "Good"], ["5", "Mixing bowl, steel", "2", "Dent, rim"], ["6", "Serving tray, oak", "1", "Water ring"]]
    table(d, 60, 190, [90, 470, 110, 310], rows, size=30, lh=68)
    return save(im, "inventory")


def damage_list():
    im, d = page()
    d.text((60, 56), "Damage list", font=font(54, True), fill=INK)
    d.text((850, 64), "SAMPLE", font=font(34, True), fill="#a33b2c")
    d.text((60, 130), "Kitchen supply line burst, December 3", font=font(30), fill=SOFT)
    rows = [["Room", "What is damaged", "Photo"], ["Kitchen", "Sink cabinet, floor", "1-6"], ["Kitchen", "Wall by the window", "7-9"], ["Dining", "Wall and baseboard", "10-13"], ["Dining", "Wood floor by the wall", "14-15"], ["Dining", "Rug, carton of books", "16-18"]]
    y = table(d, 60, 210, [240, 540, 200], rows, size=36, lh=84)
    f = hand(46)
    for i, t in enumerate(["Ask: does the rug go on this list?", "Ask: who checks under the floor?"]):
        d.text((70, y + 60 + i * 74), t, font=f, fill=BLUE, stroke_width=1)
    return save(im, "damage-list")


def question_page():
    im, d = page(900, 1200, "#fbf8ec")
    for i in range(22):
        d.line((0, 130 + i * 50, 900, 130 + i * 50), fill="#b9cbe0", width=2)
    d.line((110, 0, 110, 1200), fill="#d99a9a", width=3)
    f = hand(44)
    for i, t in enumerate(["Adjuster visit", "", "Name, phone, email", "", "What happens next?", "", "When will I hear back?", "", "What else do you need?", "", "What can I throw out?"]):
        d.text((135, 74 + i * 50), t, font=f, fill=BLUE, stroke_width=1)
    return save(im, "question-page")


def part_tag():
    im, d = page(560, 300, "#fdfdfb")
    d.rectangle((8, 8, 552, 292), outline=INK, width=5)
    for i, t in enumerate(["Supply line", "Kitchen sink", "Dec 3"]):
        d.text((36, 18 + i * 84), t, font=hand(64), fill=BLUE, stroke_width=2)
    return save(im, "part-tag")


def box_label(code, room, items):
    im, d = page(900, 560, "#fdfdfb")
    d.rectangle((12, 12, 888, 548), outline=INK, width=6)
    d.text((44, 30), code, font=font(150, True), fill=INK)
    d.text((44, 210), room, font=font(62, True), fill=INK)
    d.text((44, 300), items, font=font(50), fill=INK)
    d.text((44, 370), "Condition: see list", font=font(42), fill=SOFT)
    x = 44
    for i in range(70):
        w = 3 + (i * 7 % 5) * 2
        d.rectangle((x, 440, x + w, 520), fill=INK)
        x += w + 3 + (i * 5 % 3) * 2
        if x > 840:
            break
    return save(im, f"label-{code}")


def photo_print(name, scene, box):
    """A small print with a white border: a part of a finished scene in public/scenes. `box` is in percent."""
    im, _ = page(700, 500, "#ffffff")
    src = Image.open(Path(__file__).resolve().parents[2] / "public/scenes" / f"{scene}.jpg")
    x0, y0, x1, y1 = (v / 100 * src.size[i % 2] for i, v in enumerate(box))
    im.paste(src.crop((int(x0), int(y0), int(x1), int(y1))).resize((652, 452), Image.LANCZOS), (24, 24))
    return save(im, name)


def receipt():
    im, d = page(400, 960, "#f8f7f3")
    d.text((90, 40), "RECEIPT", font=font(46, True), fill=INK)
    d.text((120, 104), "SAMPLE", font=font(30, True), fill="#a33b2c")
    y = 180
    for a, b in (("Room, 1 night", "$140"), ("Parking", "$12"), ("Tax", "$18")):
        d.text((30, y), a, font=font(30), fill=INK)
        d.text((370 - d.textlength(b, font=font(30)), y), b, font=font(30), fill=INK)
        y += 56
    d.line((30, y + 10, 370, y + 10), fill=INK, width=3)
    d.text((30, y + 30), "Total", font=font(38, True), fill=INK)
    d.text((370 - d.textlength("$170", font=font(38, True)), y + 30), "$170", font=font(38, True), fill=INK)
    for i in range(9):
        d.line((30, y + 140 + i * 40, 30 + [330, 280, 320, 200, 310, 260, 330, 240, 150][i], y + 140 + i * 40), fill="#cfcbc4", width=9)
    return save(im, "receipt")


def landscape_print(name="print-hills", sky="#dfe4e2", hills=("#b9c4c4", "#93a5a4", "#6d8482", "#4b6260")):
    """Layered hills in soft colours, for a picture on a wall."""
    im, d = page(900, 660, sky)
    d.ellipse((610, 110, 710, 210), fill="#f0e2c8")
    for i, color in enumerate(hills):
        base = 300 + i * 85
        top = [(x, base + 46 * math.sin(x / (150 - i * 14) + i * 1.9) + 20 * math.sin(x / 61 + i * 4)) for x in range(0, 901, 6)]
        d.polygon([(0, 660), *top, (900, 660)], fill=color)
    return save(im, name)


def tag(name, text):
    im, d = page(400, 300, "#f3e48f")
    d.text((40, 110), text, font=hand(120), fill="#1d1d1d", stroke_width=3)
    return save(im, name)


def tape_blade(inches=26):
    """The printed side of a tape blade, one inch wide, with zero at the bottom."""
    u = 96
    im, d = page(u, u * inches, "#f2c318")
    for i in range(1, inches * 8):
        y, w = u * inches - i * u / 8, {0: u, 4: 40, 2: 28, 6: 28}.get(i % 8, 16)
        d.line((0, y, w, y), fill="#1a1a1a", width=3)
        if i % 8 == 0:
            d.text((40, y - 50), str(i // 8), font=font(44, True), fill="#b01c12" if i // 8 in (12, 24) else "#1a1a1a")
    return save(im, "tape-blade")
