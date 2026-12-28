#!/usr/bin/env python3
"""Build the free Excel templates that the guides link to.

    python3 marketing/templates/make_templates.py        (needs openpyxl)

Writes frontend/public/templates/*.xlsx. Every file has a blank sheet to use and
an "Example" sheet with made-up quantities. Prices stay empty on purpose: we
don't publish prices, and there are no tax lines. Don't rename a file once a
guide links to it. If an example quantity changes, change the guide too.
"""
from pathlib import Path

from openpyxl import Workbook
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


def estimate_book(filename, title, intro, example_intro, sections, last_field):
    wb = Workbook()
    estimate_sheet(wb.active, title, intro, sections, False, last_field)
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

if __name__ == '__main__':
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
