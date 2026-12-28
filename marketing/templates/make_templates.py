#!/usr/bin/env python3
"""Build the free Excel templates that the guides link to.

    python3 marketing/templates/make_templates.py        (needs openpyxl)

Writes frontend/public/templates/*.xlsx, plus a printable drying log PDF when
LibreOffice (soffice) is installed. Every file has a blank sheet to use and
an "Example" sheet with made-up quantities. Prices stay empty on purpose: we
don't publish prices, and there are no tax lines. Don't rename a file once a
guide links to it. If an example quantity changes, change the guide too.
"""
import shutil
import subprocess
import tempfile
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(__file__).resolve().parents[2] / 'frontend' / 'public' / 'templates'
NAVY, GRAY, INPUT, SECTION = '111827', '6B7280', 'FFF9E5', 'E8EDF5'
LINE = Side(style='thin', color='D1D5DB')
BOX = Border(top=LINE, bottom=LINE, left=LINE, right=LINE)
FONT = 'Calibri'
SPARE = 2  # empty lines at the end of each section


def cell(ws, ref, value=None, bold=False, size=11, color=NAVY, fill=None, box=False, wrap=False, h=None, fmt=None):
    c = ws[ref]
    c.value = value
    c.font = Font(name=FONT, bold=bold, size=size, color=color)
    c.alignment = Alignment(wrap_text=wrap, vertical='center', horizontal=h, indent=1 if box and h is None and isinstance(value, str) and not value.startswith('=') else 0)
    if fill:
        c.fill = PatternFill('solid', fgColor=fill)
    if box:
        c.border = BOX
    if fmt:
        c.number_format = fmt
    return c


def setup(ws, widths, title, intro, fields, wide_input=False):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.sheet_view.showGridLines = False
    last = get_column_letter(len(widths))
    cell(ws, 'A1', title, bold=True, size=16)
    ws.merge_cells(f'A2:{last}2')
    cell(ws, 'A2', intro, color=GRAY, wrap=True)
    ws.row_dimensions[2].height = 32
    row = 4
    for left, right in fields:
        for ref, label, value in ((f'A{row}', left, f'B{row}'), (f'D{row}', right, f'F{row}')):
            if not label:
                continue
            cell(ws, ref, label, bold=True, size=10, color=GRAY)
            cell(ws, value, None, fill=INPUT, box=True)
        if wide_input:
            ws.merge_cells(f'B{row}:C{row}')
            ws[f'C{row}'].border = BOX
        ws.merge_cells(f'D{row}:E{row}')
        ws.merge_cells(f'F{row}:{last}{row}')
        for col in range(6, len(widths) + 1):
            ws.cell(row, col).border = BOX
        ws.row_dimensions[row].height = 19
        row += 1
    ws.page_setup.orientation = 'landscape'
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.oddFooter.left.text = 'Free template from scopit.work'
    ws.oddFooter.right.text = 'Page &P of &N'
    return row + 1


UNITS = ['SF', 'LF', 'EA', 'SY', 'HR', 'DAY', 'LOAD', 'ROOM']


def estimate_sheet(ws, title, intro, sections, example, last_field):
    """sections: [(name, [(description, unit, example quantity, how measured)])]"""
    fields = [('Company', 'Estimate no.'), ('Customer', 'Date'), ('Job address', last_field)]
    r = setup(ws, [18, 54, 11, 9, 13, 15, 54], title, intro, fields)
    head = r
    for i, h in enumerate(['No.', 'Work', 'Quantity', 'Unit', 'Unit price', 'Total', 'How it was measured, photo no.'], 1):
        cell(ws, f'{get_column_letter(i)}{r}', h, bold=True, color='FFFFFF', fill=NAVY, box=True, wrap=True)
    ws.freeze_panes = f'A{r + 1}'
    ws.print_title_rows = f'{r}:{r}'
    units = DataValidation(type='list', formula1='"' + ','.join(UNITS) + '"', allow_blank=True, showErrorMessage=False)
    ws.add_data_validation(units)
    r += 1
    subtotals = []
    for s, (name, lines) in enumerate(sections, 1):
        for col in 'ABCDEFG':
            cell(ws, f'{col}{r}', None, fill=SECTION, box=True)
        cell(ws, f'A{r}', f'{s}. {name}', bold=True, fill=SECTION, box=True)
        ws.merge_cells(f'A{r}:E{r}')
        ws.row_dimensions[r].height = 20
        header, r = r, r + 1
        first = r
        for n, line in enumerate(lines + [(None, None, None, None)] * SPARE, 1):
            work, unit, qty, note = line
            cell(ws, f'A{r}', f'{s}.{n}', color=GRAY, box=True, h='left')
            cell(ws, f'B{r}', work, box=True, wrap=True)
            cell(ws, f'C{r}', qty if example else None, fill=INPUT, box=True, fmt='#,##0.##' if isinstance(qty, float) else '#,##0')
            cell(ws, f'D{r}', unit, box=True, h='center')
            cell(ws, f'E{r}', None, fill=INPUT, box=True, fmt='$#,##0.00')
            cell(ws, f'F{r}', f'=IF(OR(C{r}="",E{r}=""),"",ROUND(C{r}*E{r},2))', box=True, fmt='$#,##0.00')
            cell(ws, f'G{r}', note if example else None, size=10, color=GRAY, box=True, wrap=True)
            ws.row_dimensions[r].height = 18
            units.add(f'D{r}')
            r += 1
        cell(ws, f'F{header}', f'=SUM(F{first}:F{r - 1})', bold=True, fill=SECTION, box=True, fmt='$#,##0.00')
        subtotals.append(f'F{header}')
    r += 1
    sub = r
    rows = [
        ('Subtotal', '=' + '+'.join(subtotals), None, None),
        ('Overhead', f'=ROUND(F{sub}*E{sub + 1},2)', 'pct', 'Type your percentage. Leave it empty if overhead is already in your unit prices.'),
        ('Profit', f'=ROUND(F{sub}*E{sub + 2},2)', 'pct', 'Both percentages are taken from the same subtotal.'),
        ('Total', f'=SUM(F{sub}:F{sub + 2})', None, None),
    ]
    for label, formula, kind, note in rows:
        strong = label in ('Subtotal', 'Total')
        cell(ws, f'B{r}', label, bold=strong, h='right')
        if kind:
            cell(ws, f'E{r}', None, fill=INPUT, box=True, fmt='0.0%')
        cell(ws, f'F{r}', formula, bold=strong, box=True, fmt='$#,##0.00', fill=SECTION if label == 'Total' else None)
        if note:
            cell(ws, f'G{r}', note, size=10, color=GRAY, wrap=True)
            ws.row_dimensions[r].height = 28
        r += 1
    r += 1
    for label in ('Not included', 'Payment schedule', 'Price good until'):
        cell(ws, f'A{r}', label, bold=True, size=10, color=GRAY)
        ws.merge_cells(f'B{r}:G{r}')
        for col in 'BCDEFG':
            ws[f'{col}{r}'].border = BOX
            ws[f'{col}{r}'].fill = PatternFill('solid', fgColor=INPUT)
        ws.row_dimensions[r].height = 24
        r += 1
    r += 1
    cell(ws, f'A{r}', 'Customer signature', bold=True, size=10, color=GRAY)
    cell(ws, f'D{r}', 'Date', bold=True, size=10, color=GRAY)
    ws[f'B{r}'].border = Border(bottom=Side(style='thin', color=NAVY))
    ws[f'F{r}'].border = Border(bottom=Side(style='thin', color=NAVY))
    ws.row_dimensions[r].height = 30
    ws.print_area = f'A1:G{r}'
    return head


def estimate_book(filename, title, intro, example_intro, sections, last_field, blank=None):
    wb = Workbook()
    estimate_sheet(wb.active, title, intro, blank or sections, False, last_field)
    wb.active.title = 'Estimate'
    estimate_sheet(wb.create_sheet('Example'), f'{title}: example', example_intro, sections, True, last_field)
    save(wb, filename, title)


def save(wb, filename, title):
    wb.properties.title, wb.properties.creator = title, 'Scopit'
    OUT.mkdir(parents=True, exist_ok=True)
    wb.save(OUT / filename)
    print('wrote', (OUT / filename).relative_to(OUT.parents[2]))


FILL = 'Fill in the yellow cells. Totals add up on their own. Delete the lines you don\'t need, and use the empty ones for work that isn\'t listed.'

# ---------------------------------------------------------------- water damage
# One bedroom, 12 x 14 ft, 8 ft ceiling, one 3 x 7 ft door, one 3 x 4 ft window
# with its sill above the cut, two outside walls. Drywall cut 2 ft up.
WATER = [
    ('Drying and emergency work', [
        ('Emergency call: stop the water, move or block furniture', 'EA', 1, 'First visit'),
        ('Extract water from the floor', 'SF', 168, '12 x 14 ft'),
        ('Air movers', 'DAY', 12, '4 machines x 3 days, from the drying log'),
        ('Dehumidifier', 'DAY', 3, '1 machine x 3 days, from the drying log'),
        ('Daily visit: moisture readings and drying log', 'EA', 3, 'Days 1 to 3'),
    ]),
    ('Protection and tear-out', [
        ('Protect the path from the room to the outside door', 'EA', 1, 'Hall and front entry'),
        ('Remove baseboard', 'LF', 49, 'Walls 52 ft, less the 3 ft door'),
        ('Remove wet drywall, 2 ft high', 'SF', 98, '49 LF x 2 ft. Readings are dry above 18 in.'),
        ('Remove wet insulation', 'SF', 52, 'Two outside walls, 12 + 14 = 26 LF x 2 ft'),
        ('Remove floating floor and underlayment', 'SF', 168, '12 x 14 ft'),
        ('Haul and dump debris', 'LOAD', 1, None),
    ]),
    ('Walls', [
        ('Insulation, outside walls', 'SF', 52, '26 LF x 2 ft'),
        ('Hang, tape and finish drywall', 'SF', 98, '49 LF x 2 ft'),
        ('Prime and paint walls, corner to corner', 'SF', 383, '52 LF x 8 ft = 416, less door 21 and window 12'),
    ]),
    ('Floor and trim', [
        ('Underlayment', 'SF', 168, '12 x 14 ft'),
        ('Floating floor, same kind as before', 'SF', 185, '168 SF plus 10% waste, rounded up'),
        ('Baseboard, installed', 'LF', 49, 'Same as removed. Add waste if your price needs it.'),
        ('Door casing, one side', 'LF', 17, '7 + 7 + 3 ft'),
        ('Paint baseboard and casing', 'LF', 66, '49 + 17'),
    ]),
    ('Finish and paperwork', [
        ('Outlet and switch covers, detach and reset', 'EA', 5, None),
        ('Final cleaning', 'SF', 168, None),
        ('Permit, if the job needs one', 'EA', None, 'Ask the local building office'),
    ]),
]

# ------------------------------------------------------------ bathroom remodel
# The 5 x 8 ft bathroom from the guide "itemized-bathroom-estimate-insurance-claim":
# 8 ft ceiling, 5 x 2.5 ft tub, tile 6 ft up, one 2 ft 6 in door, 30 in vanity.
BATH = [
    ('Demo', [
        ('Protect floors and the path to the door', 'EA', 1, None),
        ('Remove tub', 'EA', 1, None),
        ('Remove vanity, top and faucet', 'EA', 1, '30 in.'),
        ('Remove toilet', 'EA', 1, None),
        ('Remove wall tile and backer', 'SF', 60, '5 + 2.5 + 2.5 = 10 LF x 6 ft'),
        ('Remove floor tile', 'SF', 27.5, '5 x 8 = 40, less the tub at 5 x 2.5'),
        ('Haul and dump debris', 'LOAD', 1, None),
    ]),
    ('Rough-in', [
        ('Tub and shower valve', 'EA', 1, None),
        ('Tub drain and overflow', 'EA', 1, None),
        ('Vanity supply and drain', 'EA', 1, None),
        ('Exhaust fan and duct', 'EA', 1, None),
        ('GFCI outlet', 'EA', 1, None),
        ('Subfloor repair', 'SF', None, 'Find out at demo. Agree on a unit price now.'),
    ]),
    ('Waterproofing', [
        ('Cement board or other backer, tub walls', 'SF', 60, '10 LF x 6 ft'),
        ('Waterproof membrane, tub walls', 'SF', 60, '10 LF x 6 ft'),
    ]),
    ('Tile', [
        ('Floor tile, installed', 'SF', 31, '27.5 SF plus 10% waste, rounded up'),
        ('Wall tile, installed', 'SF', 66, '60 SF plus 10% waste'),
        ('Tile edge trim', 'LF', 12, 'Two outside edges x 6 ft'),
    ]),
    ('Fixtures', [
        ('Tub', 'EA', 1, 'Write the model'),
        ('Tub and shower trim kit', 'EA', 1, 'Write the model and finish'),
        ('Vanity with top', 'EA', 1, '30 in. Write the model'),
        ('Faucet', 'EA', 1, None),
        ('Toilet', 'EA', 1, None),
        ('Mirror', 'EA', 1, None),
        ('Vanity light', 'EA', 1, None),
        ('Towel bar, paper holder, hooks', 'EA', 3, None),
    ]),
    ('Paint and trim', [
        ('Drywall repair', 'SF', None, 'Measure after demo'),
        ('Paint walls', 'SF', 111, '16 LF outside the tub x 8 ft, less the door'),
        ('Paint ceiling', 'SF', 40, '5 x 8'),
        ('Baseboard', 'LF', 11, '16 LF, less the door and the vanity'),
    ]),
    ('Finish and paperwork', [
        ('Caulk and adjustments', 'EA', 1, None),
        ('Final cleaning', 'EA', 1, None),
        ('Permit, if the job needs one', 'EA', None, 'Ask the local building office'),
    ]),
]


# ---------------------------------------------------------- contents inventory
def inventory_sheet(ws, title, intro, rows, blank_rows):
    widths = [14, 15, 48, 8, 36, 12, 18, 22, 15]
    fields = [('Job', 'Date'), ('Customer', 'Crew lead'), ('Address', 'Storage unit no.')]
    r = setup(ws, widths, title, intro, fields, wide_input=True)
    heads = ['No.', 'Room', "What's inside", 'Qty', 'Condition before packing', 'Photo no.', 'Handle with care', 'Where it went', 'Back in house']
    for i, h in enumerate(heads, 1):
        cell(ws, f'{get_column_letter(i)}{r}', h, bold=True, color='FFFFFF', fill=NAVY, box=True, wrap=True)
    ws.row_dimensions[r].height = 30
    ws.freeze_panes = f'A{r + 1}'
    ws.print_title_rows = f'{r}:{r}'
    care = DataValidation(type='list', formula1='"Fragile,High value,Takes apart,Electronics"', allow_blank=True, showErrorMessage=False)
    went = DataValidation(type='list', formula1='"Stored,Sent for cleaning,Left in house,Kept by owner,Thrown out (signed off)"', allow_blank=True, showErrorMessage=False)
    ws.add_data_validation(care)
    ws.add_data_validation(went)
    r += 1
    for row in rows + [()] * blank_rows:
        for i in range(len(heads)):
            cell(ws, f'{get_column_letter(i + 1)}{r}', row[i] if i < len(row) else None, box=True, wrap=True)
        ws.row_dimensions[r].height = 30 if row else 21
        care.add(f'G{r}')
        went.add(f'H{r}')
        r += 1
    r += 1
    for who in ('Customer', 'Crew lead'):
        cell(ws, f'A{r}', f'{who} signature', bold=True, size=10, color=GRAY)
        ws.merge_cells(f'A{r}:B{r}')
        ws[f'C{r}'].border = Border(bottom=Side(style='thin', color=NAVY))
        cell(ws, f'E{r}', 'Date', bold=True, size=10, color=GRAY, h='right')
        for col in 'FG':
            ws[f'{col}{r}'].border = Border(bottom=Side(style='thin', color=NAVY))
        ws.row_dimensions[r].height = 30
        r += 1
    ws.print_area = f'A1:I{r - 1}'


INVENTORY_EXAMPLE = [
    ('K-07', 'Kitchen', '8 white dinner plates, 6 bowls, 2 glass pitchers', 16, '1 plate chipped at the rim', '41, 42', 'Fragile', 'Stored'),
    ('K-08', 'Kitchen', 'Stand mixer, 3 attachments, cord', 1, 'Works. Scratch on the base', '43', None, 'Stored'),
    ('L-loose-2', 'Living room', 'Oak side table, 1 drawer', 1, 'Water ring on top, left leg loose', '51, 52', None, 'Stored'),
    ('B1-03', 'Bedroom 1', 'Packed by owner, sealed, not opened', 1, 'Not inspected. Owner initials here', '60', None, 'Stored'),
]

# ------------------------------------------------------------- kitchen cabinets
# An L-shaped kitchen, two 10 ft walls that meet in a corner, 8 ft ceiling.
# Sink wall, from the corner, in inches: LS36 0-36, SB36 36-72, dishwasher 72-96,
#   B21 96-117, filler 117-120. Above: WDC2430 0-24, W1230 24-36, window 36-72
#   (sill 42 in. off the floor), W2430 72-96, W2130 96-117, filler 117-120.
# Range wall: LS36 0-36, range 36-66, B15 66-81, panel, refrigerator 36 in.,
#   panel = 118.5. Above: WDC2430 0-24, W1230 24-36, W3015 36-66, W1530 66-81,
#   W361224 over the refrigerator. Wall cabinets hang 54 in. off the floor.
KITCHEN = [
    ('Protection and demo', [
        ('Protect floors and the path to the door', 'EA', 1, None),
        ('Disconnect sink, faucet, disposal and dishwasher', 'EA', 1, None),
        ('Remove countertop', 'SF', 26, 'Same size as the new one, see 4.1'),
        ('Remove backsplash', 'SF', 22, 'See 4.3, before waste'),
        ('Remove base cabinets', 'EA', 4, 'Old kitchen has the same layout'),
        ('Remove wall cabinets', 'EA', 8, None),
        ('Haul and dump debris', 'LOAD', 1, None),
    ]),
    ('Cabinets, by code', [
        ('LS36 lazy susan corner base', 'EA', 1, '36 in. on each wall'),
        ('SB36 sink base', 'EA', 1, 'Sink wall'),
        ('B21 base', 'EA', 1, 'Sink wall, right of the dishwasher'),
        ('B15 base', 'EA', 1, 'Range wall, right of the range'),
        ('WDC2430 diagonal corner wall cabinet', 'EA', 1, '24 in. on each wall'),
        ('W1230 wall cabinet', 'EA', 2, 'One on each wall, next to the corner'),
        ('W2430 wall cabinet', 'EA', 1, 'Above the dishwasher'),
        ('W2130 wall cabinet', 'EA', 1, 'Above the B21'),
        ('W3015 wall cabinet', 'EA', 1, 'Above the microwave'),
        ('W1530 wall cabinet', 'EA', 1, 'Above the B15'),
        ('W361224 wall cabinet, 24 in. deep', 'EA', 1, 'Above the refrigerator'),
    ]),
    ('Cabinet parts and installation', [
        ('Install base cabinets', 'EA', 4, 'Count of base lines above'),
        ('Install wall cabinets', 'EA', 8, 'Count of wall lines above'),
        ('Filler, 3 in.', 'EA', 2, 'One base, one wall, end of the sink wall'),
        ('Refrigerator end panel', 'EA', 2, 'One on each side'),
        ('Toe kick', 'LF', 11, 'Sink wall 96 in. + range wall 12 + 15 = 123 in.'),
        ('Pulls and knobs', 'EA', 18, 'One for each door and drawer: 7 base, 11 wall'),
        ('Crown or light rail', 'LF', None, 'Only if the design has it'),
    ]),
    ('Countertop and backsplash', [
        ('Countertop, material and edge named', 'SF', 26, '(120 + 10.5 + 15) in. x 25.5 in. = 25.8 SF'),
        ('Sink cutout', 'EA', 1, None),
        ('Backsplash tile, installed', 'SF', 25, '22.1 SF plus 10% waste, rounded up'),
    ]),
    ('Plumbing, electrical and appliances', [
        ('Sink', 'EA', 1, 'Write the model'),
        ('Faucet', 'EA', 1, 'Write the model'),
        ('Connect sink, faucet, disposal and drain', 'EA', 1, None),
        ('Dishwasher, reset and connect', 'EA', 1, None),
        ('Range, reset and connect', 'EA', 1, 'Gas or electric'),
        ('Over-the-range microwave, reset and connect', 'EA', 1, None),
        ('Refrigerator, move out and back', 'EA', 1, 'Water line?'),
        ('Outlets, lights or circuits', 'EA', None, 'If anything moves or has to be added'),
    ]),
    ('Finish and paperwork', [
        ('Drywall repair', 'SF', None, 'Measure after demo'),
        ('Paint walls', 'SF', None, 'Measure what the cabinets and tile leave open'),
        ('Door adjustment, caulk and final cleaning', 'EA', 1, None),
        ('Permit, if the job needs one', 'EA', None, 'Ask the local building office'),
    ]),
]


# The sheet to fill in has no example codes in it.
KITCHEN_BLANK = [KITCHEN[0], (KITCHEN[1][0], [
    *[('Base cabinet, code:', 'EA', None, None)] * 5, ('Corner base cabinet, code:', 'EA', None, None),
    *[('Wall cabinet, code:', 'EA', None, None)] * 6, ('Corner wall cabinet, code:', 'EA', None, None),
    ('Tall cabinet, code:', 'EA', None, None),
]), *KITCHEN[2:]]


# ----------------------------------------------------------------- drying log
DAYS = 7
DAY_COLS = [get_column_letter(5 + i) for i in range(DAYS)]  # E..K
LAST = get_column_letter(5 + DAYS)  # L

# The bedroom of the water damage estimate: set up on day 1, picked up on day 4,
# so 4 air movers and 1 dehumidifier run for 3 days (12 and 3 in the estimate).
LOG_FIELDS = [
    ('Company', 'Customer'), ('Technician', 'Address'), ('Date and cause of loss', 'Claim no. (if any)'),
    ('Moisture meter, make and model', 'Water category and why'),
]
LOG_EXAMPLE = {
    'dates': ['Mon', 'Tue', 'Wed', 'Thu'],
    'times': ['2:30 pm', '9:10 am', '9:00 am', '9:20 am'],
    'air': {
        'Outside': [(48, 55), (45, 60), (50, 48), (47, 52)],
        'Dry room, same house': [(70, 40), (70, 40), (70, 39), (70, 39)],
        'Wet area': [(71, 68), (79, 47), (82, 34), (83, 28)],
        'Air leaving the dehumidifier': [None, (98, 18), (101, 13), (102, 10)],
    },
    'spots': [
        ('A', 'Bedroom 1', 'Bottom plate, east wall (wood %)', 12, [26, 20, 15, 12]),
        ('B', 'Bedroom 1', 'Stud, east wall, 12 in. up (wood %)', 12, [21, 16, 13, 11]),
        ('C', 'Bedroom 1', 'Bottom plate, south wall (wood %)', 12, [24, 19, 14, 12]),
        ('D', 'Bedroom 1', 'Subfloor, center of room (wood %)', 11, [28, 21, 15, 11]),
        ('E', 'Bedroom 1', 'Subfloor, at the door (wood %)', 11, [22, 17, 12, 10]),
        ('F', 'Bedroom 1', 'Drywall above the cut, 30 in. up (drywall scale)', 0.5, [0.4, 0.4, 0.4, 0.4]),
    ],
    'equipment': [('Bedroom 1', 'Air movers', [4, 4, 4, 0]), ('Bedroom 1', 'Dehumidifier, model and size', [1, 1, 1, 0])],
    'notes': [
        'Stopped water, took out baseboard, floor and wet drywall to 2 ft. Set 4 air movers, 1 dehumidifier. Photos 1 to 22.',
        'All spots falling. Moved one air mover toward spot D, the wettest. Photos 23 to 30.',
        'B and E close to target, A, C and D still wet. Left everything running. Photos 31 to 38.',
        'All spots at target. Took out all equipment at 9:40 am. Photos 39 to 47.',
    ],
}


def gpp(temp, rh):
    """Grains of water per pound of dry air, at sea level."""
    c = f'(({temp}-32)/1.8)'
    pw = f'({rh}/100*6.112*EXP(17.62*{c}/(243.12+{c})))'
    return f'=IF(OR({temp}="",{rh}=""),"",ROUND(7000*0.622*{pw}/(1013.25-{pw}),0))'


def drying_log_sheet(ws, title, intro, ex=None):
    for i, w in enumerate([7, 21, 44, 10] + [10] * DAYS + [13], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.sheet_view.showGridLines = False
    cell(ws, 'A1', title, bold=True, size=16)
    ws.merge_cells(f'A2:{LAST}2')
    cell(ws, 'A2', intro, color=GRAY, wrap=True)
    ws.row_dimensions[2].height = 32
    r = 4
    for left, right in LOG_FIELDS:
        cell(ws, f'A{r}', left, bold=True, size=10, color=GRAY)
        ws.merge_cells(f'A{r}:B{r}')
        cell(ws, f'C{r}', None, fill=INPUT, box=True)
        cell(ws, f'E{r}', right, bold=True, size=10, color=GRAY)
        ws.merge_cells(f'E{r}:G{r}')
        ws.merge_cells(f'H{r}:{LAST}{r}')
        for col in 'HIJKL':
            ws[f'{col}{r}'].border = BOX
            ws[f'{col}{r}'].fill = PatternFill('solid', fgColor=INPUT)
        ws.row_dimensions[r].height = 19
        r += 1

    def head(row, texts):
        for col, text in zip(['A', 'B', 'C', 'D', *DAY_COLS, LAST], texts):
            cell(ws, f'{col}{row}', text, bold=True, color='FFFFFF', fill=NAVY, box=True, h='center' if col > 'C' else None)
        ws.row_dimensions[row].height = 20

    def put(ref, value=None, fmt=None, fill=INPUT, bold=False):
        cell(ws, ref, value, box=True, h='center', fmt=fmt, fill=fill, bold=bold)

    def at(values, i):
        return values[i] if ex and i < len(values) else None

    day_names = [f'Day {i + 1}' for i in range(DAYS)]
    r += 1
    head(r, ['1.', 'Air', '', '', *day_names, ''])
    r += 1
    for label, key in (('Date', 'dates'), ('Time', 'times')):
        cell(ws, f'A{r}', label, box=True)
        ws.merge_cells(f'A{r}:D{r}')
        for i, col in enumerate(DAY_COLS):
            put(f'{col}{r}', at(ex[key], i) if ex else None)
        r += 1
    grains = {}
    for place in LOG_EXAMPLE['air']:
        top = r
        for k, what in enumerate(('Temperature, F', 'Relative humidity, %', 'Grains per pound')):
            cell(ws, f'A{r}', place if k == 0 else None, box=True, bold=True)
            ws.merge_cells(f'A{r}:B{r}')
            cell(ws, f'C{r}', what, box=True)
            ws.merge_cells(f'C{r}:D{r}')
            for i, col in enumerate(DAY_COLS):
                pair = at(ex['air'][place], i) if ex else None
                if k < 2:
                    put(f'{col}{r}', pair[k] if pair else None)
                else:
                    put(f'{col}{r}', gpp(f'{col}{top}', f'{col}{top + 1}'), fill=SECTION, bold=True, fmt='0')
            r += 1
        grains[place] = r - 1
    cell(ws, f'A{r}', 'Grain depression: wet area minus air leaving the dehumidifier', bold=True, box=True)
    ws.merge_cells(f'A{r}:D{r}')
    for col in DAY_COLS:
        a, b = f"{col}{grains['Wet area']}", f"{col}{grains['Air leaving the dehumidifier']}"
        put(f'{col}{r}', f'=IF(OR({a}="",{b}=""),"",{a}-{b})', fill=SECTION, bold=True, fmt='0')
    r += 2

    head(r, ['2.', 'Moisture: room', 'Material and exact place', 'Target', *day_names, 'Latest'])
    r += 1
    first = r
    spots = ex['spots'] if ex else []
    for n in range(12 if not ex else len(spots) + 1):
        spot = spots[n] if n < len(spots) else ('ABCDEFGHIJKL'[n], None, None, None, [])
        for col, value in zip('ABC', spot[:3]):
            cell(ws, f'{col}{r}', value, box=True)
        put(f'D{r}', spot[3])
        for i, col in enumerate(DAY_COLS):
            put(f'{col}{r}', at(spot[4], i), fill=None)
        status = '""'
        for col in DAY_COLS:  # the last day with a reading wins
            status = f'IF({col}{r}<>"",IF({col}{r}<=$D{r},"Dry","Still wet"),{status})'
        put(f'{LAST}{r}', f'=IF($D{r}="","",{status})', fill=SECTION, bold=True)
        ws.row_dimensions[r].height = 18
        r += 1
    ws.conditional_formatting.add(
        f'{DAY_COLS[0]}{first}:{DAY_COLS[-1]}{r - 1}',
        FormulaRule(formula=[f'AND({DAY_COLS[0]}{first}<>"",$D{first}<>"",{DAY_COLS[0]}{first}<=$D{first})'],
                    fill=PatternFill('solid', bgColor='CDEBD3')))
    r += 1

    head(r, ['3.', 'Equipment: room', 'Type, model', '', *day_names, 'Total days'])
    r += 1
    gear = ex['equipment'] if ex else []
    for n in range(6 if not ex else len(gear) + 1):
        room, kind, counts = gear[n] if n < len(gear) else (None, None, [])
        cell(ws, f'A{r}', n + 1, box=True, h='left', color=GRAY)
        cell(ws, f'B{r}', room, box=True)
        cell(ws, f'C{r}', kind, box=True)
        ws.merge_cells(f'C{r}:D{r}')
        ws[f'D{r}'].border = BOX
        for i, col in enumerate(DAY_COLS):
            put(f'{col}{r}', at(counts, i))
        span = f'{DAY_COLS[0]}{r}:{DAY_COLS[-1]}{r}'
        put(f'{LAST}{r}', f'=IF(COUNT({span})=0,"",SUM({span}))', fill=SECTION, bold=True)
        ws.row_dimensions[r].height = 18
        r += 1
    cell(ws, f'A{r}', 'Write how many machines are still running when you leave. On the day you take them out, write 0.', size=10, color=GRAY)
    r += 2

    cell(ws, f'A{r}', '4.', bold=True, color='FFFFFF', fill=NAVY, box=True)
    cell(ws, f'B{r}', 'What you did or changed, and why. Photo numbers.', bold=True, color='FFFFFF', fill=NAVY, box=True)
    ws.merge_cells(f'B{r}:K{r}')
    cell(ws, f'{LAST}{r}', 'Initials', bold=True, color='FFFFFF', fill=NAVY, box=True, h='center')
    r += 1
    for i in range(DAYS if not ex else len(ex['notes'])):
        cell(ws, f'A{r}', f'Day {i + 1}', box=True, color=GRAY)
        cell(ws, f'B{r}', at(ex['notes'], i) if ex else None, box=True, wrap=True)
        ws.merge_cells(f'B{r}:K{r}')
        for col in 'CDEFGHIJKL':
            ws[f'{col}{r}'].border = BOX
        ws.row_dimensions[r].height = 24
        r += 1
    r += 1
    for who in ('Technician', 'Customer (shows we were there, not that you agree with the bill)'):
        cell(ws, f'A{r}', who, bold=True, size=10, color=GRAY)
        ws.merge_cells(f'A{r}:C{r}')
        for col in 'DEFGH':
            ws[f'{col}{r}'].border = Border(bottom=Side(style='thin', color=NAVY))
        cell(ws, f'I{r}', 'Date', bold=True, size=10, color=GRAY, h='right')
        for col in 'JKL':
            ws[f'{col}{r}'].border = Border(bottom=Side(style='thin', color=NAVY))
        ws.row_dimensions[r].height = 28
        r += 1
    ws.print_area = f'A1:{LAST}{r - 1}'
    ws.page_setup.orientation = 'portrait'
    ws.page_setup.paperSize = ws.PAPERSIZE_LETTER
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins.left = ws.page_margins.right = 0.4
    ws.page_margins.top, ws.page_margins.bottom, ws.page_margins.footer = 0.4, 0.8, 0.4
    ws.oddFooter.left.text = 'Free template from scopit.work'


LOG_TITLE = 'Water damage drying log'
LOG_INTRO = ('One column for each calendar day, even a day when you could not get in. Read the same spots with the same meter. '
             'A reading at or below its target turns green.')


def drying_log_pdf(name):
    """The blank sheet as a PDF to print. Skipped without LibreOffice."""
    if not shutil.which('soffice'):
        print('no soffice: kept the old', name + '.pdf')
        return
    wb = Workbook()
    drying_log_sheet(wb.active, LOG_TITLE, 'One column for each calendar day, even a day when you could not get in. Read the same spots with the same meter.')
    wb.properties.title, wb.properties.creator = LOG_TITLE, 'Scopit'
    with tempfile.TemporaryDirectory() as tmp:
        wb.save(Path(tmp) / f'{name}.xlsx')
        subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', str(OUT), str(Path(tmp) / f'{name}.xlsx')],
                       check=True, capture_output=True)
    print('wrote', name + '.pdf')


if __name__ == '__main__':
    estimate_book(
        'kitchen-cabinet-estimate-template.xlsx', 'Kitchen cabinet estimate', FILL,
        'A made-up job: an L-shaped kitchen, two 10 ft walls, 8 ft ceiling, 12 new cabinets. Prices are empty: type your own to see the total.',
        KITCHEN, 'Cabinet line, finish', blank=KITCHEN_BLANK)
    wb = Workbook()
    drying_log_sheet(wb.active, LOG_TITLE, LOG_INTRO)
    wb.active.title = 'Drying log'
    drying_log_sheet(wb.create_sheet('Example'), f'{LOG_TITLE}: example', 'Made-up readings for one 12 x 14 ft bedroom, set up on Monday and dry on Thursday. The targets come from the same materials in a dry room.', LOG_EXAMPLE)
    save(wb, 'water-damage-drying-log-template.xlsx', LOG_TITLE)
    drying_log_pdf('water-damage-drying-log-template')
    estimate_book(
        'water-damage-estimate-template.xlsx', 'Water damage estimate', FILL,
        'A made-up job: one 12 x 14 ft bedroom, 8 ft ceiling, one door, one window, drywall cut 2 ft up. Prices are empty: type your own to see the total.',
        WATER, 'Claim no. (if any)')
    estimate_book(
        'bathroom-remodel-estimate-template.xlsx', 'Bathroom remodel estimate', FILL,
        'A made-up job: a 5 x 8 ft bathroom, 8 ft ceiling, tub across the short wall, tile 6 ft up. Prices are empty: type your own to see the total.',
        BATH, 'Phone or email')
    wb = Workbook()
    inventory_sheet(wb.active, 'Contents inventory', 'One row for each carton or loose item. Write the number on the carton and here at the same moment. No values: describe, don\'t price.', [], 40)
    wb.active.title = 'Inventory'
    inventory_sheet(wb.create_sheet('Example'), 'Contents inventory: example', 'Made-up rows that show how much to write.', INVENTORY_EXAMPLE, 2)
    save(wb, 'contents-inventory-worksheet.xlsx', 'Contents inventory')
