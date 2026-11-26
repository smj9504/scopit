"""
Scopit - Packing Tool Line Item Seeder

Seeds default moving/packing prices as LineItem records for a company.
Prices are Xactimate-derived (VAAR8X_MAR26), reconciled to current
market rates.

2026 market adjustment applied per category, rather than as a single
across-the-board figure, because the cost drivers diverged this year:
  labor / room  +3%  -- restoration wage growth; matches the only
                        published Xactimate 2026 labor move (3%).
  box, mattress,
  protective    +8%  -- containerboard up ~$100/ton over 2026 and
                        corrugated box prices +9.7% Apr-May; pulp and
                        resin drive the wrap/paper items alongside.
  transport    var.  -- reconciled to ALL-IN retail cost, not the advertised
                        base day rate. The $50-120 headline excludes mileage
                        ($0.59-0.99/mi), fuel (26' diesel returns 8-10 mpg),
                        the damage waiver (~$15/day) and fees; priced the way
                        a contractor actually pays it, a 50-mile local move
                        runs ~$145 (cargo) to ~$240 (26') mid-range. The 26'
                        line had been billing under its own retail cost.
                        Rates now target ~1.15x that mid, capped at the
                        peak-demand high so each stays quote-defensible.
  storage        0%  -- self-storage rents SOFTENED in 2026
                        (climate-controlled flat YoY), so a raise here
                        would move against the market.
The padlock (2844) is filed under storage but priced as hardware, so it
follows the material adjustment.

IMPORTANT: DEFAULT_MOVING_PRICES below must stay in sync with
service.DEFAULT_PRICES (same codes, prices, names and units).  The
calculator falls back to that table for any code missing from the
database, so a divergence makes the same estimate priced differently
depending on whether this seeder has been run.
"""

from decimal import Decimal
from uuid import UUID

from sqlalchemy.orm import Session

from app.domains.line_item.models import LineItem, LineItemVisibility

# ── Category mapping ─────────────────────────────────────────────────
# Maps original moving_estimate categories to Scopit line item categories
CATEGORY_MAP = {
    "labor": "Moving - Labor",
    "room": "Moving - Room Rates",
    "box": "Moving - Boxes",
    "mattress": "Moving - Mattress",
    "protective": "Moving - Protective",
    "transport": "Moving - Transport",
    "storage": "Moving - Storage",
}


# ── Default prices (Xactimate VAAR8X_MAR26) ─────────────────────────
DEFAULT_MOVING_PRICES = [
    # Labor
    {"code": "2825", "name": "Content Manipulation", "category": "labor", "unit": "HR", "price": 75.0,
     "includes": "Crew labor, per person-hour: wrap, box, label and carry contents, and load and unload the truck. Boxes and wrap billed separately."},
    {"code": "2911", "name": "Supervisor/Admin", "category": "labor", "unit": "HR", "price": 114.04,
     "includes": "Crew lead, per hour: runs the crew, keeps the room-by-room inventory and photo record, and is the contact for the owner and adjuster."},
    {"code": "2912", "name": "Specialty Item Handler", "category": "labor", "unit": "HR", "price": 163.58,
     "includes": "Trained handler, per hour, for high-value, fragile or awkward items such as artwork, instruments, electronics and antiques."},

    # Room rates (composite reference)
    {"code": "2833", "name": "Small Room Pack/Reset", "category": "room", "unit": "EA", "price": 242.1,
     "includes": "Room rate to pack out and later reset one small room, such as a bathroom, laundry room, closet or entryway."},
    {"code": "2834", "name": "Large Room Pack/Reset", "category": "room", "unit": "EA", "price": 372.97,
     "includes": "Room rate to pack out and later reset one standard room, such as a bedroom, kitchen, living room, dining room or office."},
    {"code": "2835", "name": "Extra Large Room Pack/Reset", "category": "room", "unit": "EA", "price": 543.1,
     "includes": "Room rate to pack out and later reset one large or heavily furnished room, such as a primary bedroom, basement, garage or home gym."},

    # Boxes
    {"code": "3025", "name": "Medium Box (3.0cf)", "category": "box", "unit": "EA", "price": 6.44,
     "includes": "New corrugated moving box, about 3.0 cu ft. For kitchen goods, toys and general contents. Box only; paper and tape billed separately."},
    {"code": "3026", "name": "Small Box (1.5cf)", "category": "box", "unit": "EA", "price": 5.21,
     "includes": "New corrugated moving box, about 1.5 cu ft. For heavy, compact items such as books, files and canned goods. Box only."},
    {"code": "3027", "name": "Large Box (4.5cf)", "category": "box", "unit": "EA", "price": 7.71,
     "includes": "New corrugated moving box, about 4.5 cu ft. For linens, lampshades and bulky light items. Box only."},
    {"code": "3028", "name": "XL Box (6.0cf)", "category": "box", "unit": "EA", "price": 9.64,
     "includes": "New corrugated moving box, about 6.0 cu ft. For pillows, comforters and large light items. Box only."},
    {"code": "3029", "name": "Book Box", "category": "box", "unit": "EA", "price": 5.21,
     "includes": "Small heavy-duty box sized for books and records, kept small so a full box stays liftable. Box only."},
    {"code": "3030", "name": "Dish Pack", "category": "box", "unit": "EA", "price": 10.78,
     "includes": "Double-wall dish pack for dishes, glassware and kitchen fragiles. Box only; paper billed separately."},
    {"code": "3031", "name": "Lamp Box Set", "category": "box", "unit": "EA", "price": 9.62,
     "includes": "Lamp box set for floor and table lamps, with the shade packed separately. Box only."},
    {"code": "3033", "name": "Mirror/Picture Box", "category": "box", "unit": "EA", "price": 11.11,
     "includes": "Telescoping box for a mirror, framed picture or artwork. Box only; corner protectors billed separately."},
    {"code": "3039", "name": "Wardrobe Box", "category": "box", "unit": "EA", "price": 19.96,
     "includes": "Wardrobe box with a hanging bar, so clothes move straight from the closet on their hangers."},
    {"code": "3039L", "name": "Wardrobe Box - Large", "category": "box", "unit": "EA", "price": 30.12,
     "includes": "Large wardrobe box with a hanging bar, for long coats and dresses."},
    {"code": "3039S", "name": "Wardrobe Box - Small", "category": "box", "unit": "EA", "price": 17.29,
     "includes": "Small wardrobe box with a hanging bar, for shirts, jackets and children's clothes."},
    {"code": "3899", "name": "TV Box", "category": "box", "unit": "EA", "price": 30.81,
     "includes": "Padded box for a flat-screen TV, keeping the screen upright and protected in transit and storage."},

    # Mattress
    {"code": "3876", "name": "Mattress Bag - Twin", "category": "mattress", "unit": "EA", "price": 9.64,
     "includes": "Heavy plastic bag for a twin mattress; keeps it clean and dry in transit and storage."},
    {"code": "3877", "name": "Mattress Bag - Queen", "category": "mattress", "unit": "EA", "price": 13.5,
     "includes": "Heavy plastic bag for a queen mattress; keeps it clean and dry in transit and storage."},
    {"code": "3878", "name": "Mattress Bag - King", "category": "mattress", "unit": "EA", "price": 15.43,
     "includes": "Heavy plastic bag for a king mattress; keeps it clean and dry in transit and storage."},
    {"code": "3905", "name": "Mattress Bag - Full", "category": "mattress", "unit": "EA", "price": 11.57,
     "includes": "Heavy plastic bag for a full mattress; keeps it clean and dry in transit and storage."},

    # Protective
    {"code": "2915", "name": "Moving Blanket", "category": "protective", "unit": "EA", "price": 15.43,
     "includes": "Quilted moving blanket wrapped around furniture to prevent scratches and dents in transit."},
    {"code": "2916", "name": "Furniture Pad", "category": "protective", "unit": "EA", "price": 14.00,
     "includes": "Padded cover for finished wood, glass tops and corners on furniture."},
    {"code": "2917", "name": "Chair Cover", "category": "protective", "unit": "EA", "price": 5.79,
     "includes": "Plastic cover for an upholstered chair; keeps fabric clean in transit and storage."},
    {"code": "2918", "name": "Couch/Sofa Cover", "category": "protective", "unit": "EA", "price": 9.64,
     "includes": "Plastic cover for a sofa or couch; keeps upholstery clean in transit and storage."},
    {"code": "2936", "name": "Shrink Wrap 20\"", "category": "protective", "unit": "RL", "price": 32.22,
     "includes": "Roll of 20\" stretch wrap. Holds pads in place and keeps drawers and doors shut."},
    {"code": "3018", "name": "Bubble Wrap 24\"", "category": "protective", "unit": "RL", "price": 23.76,
     "includes": "Roll of 24\" bubble wrap for fragile pieces, electronics and decor."},
    {"code": "3022", "name": "Corner Protectors (100)", "category": "protective", "unit": "BX", "price": 37.98,
     "includes": "Box of 100 corner guards for frames, mirrors, tabletops and furniture edges."},
    {"code": "3023", "name": "Bubble Wrap 12\"", "category": "protective", "unit": "RL", "price": 11.88,
     "includes": "Roll of 12\" bubble wrap for glassware, figurines and small fragile pieces."},
    {"code": "3035", "name": "Packing Tape Roll", "category": "protective", "unit": "EA", "price": 5.21,
     "includes": "Roll of packing tape for sealing boxes."},
    {"code": "3089", "name": "Packing Paper Bundle (25 lb)", "category": "protective", "unit": "BN", "price": 34.00,
     "includes": "25 lb bundle of clean, unprinted packing paper for wrapping dishes and fragiles without ink transfer."},

    # Transport
    {"code": "2932", "name": "Moving Van 14'-15'", "category": "transport", "unit": "EA", "price": 201.0,
     "includes": "14'-15' box truck, per day. All-in rate: rental, mileage, fuel and damage waiver. Small jobs."},
    {"code": "2933", "name": "Moving Van 16'-20'", "category": "transport", "unit": "EA", "price": 230.0,
     "includes": "16'-20' box truck, per day. All-in rate: rental, mileage, fuel and damage waiver. Medium jobs."},
    {"code": "2934", "name": "Moving Van 26'", "category": "transport", "unit": "EA", "price": 276.0,
     "includes": "26' box truck, per day. All-in rate: rental, mileage, fuel and damage waiver. Large jobs."},
    {"code": "2935", "name": "Cargo Van", "category": "transport", "unit": "EA", "price": 167.0,
     "includes": "Cargo van, per day, for a few rooms or a single trip. All-in rate: rental, mileage, fuel and damage waiver."},

    # Storage
    {"code": "2840", "name": "Climate-Controlled Storage", "category": "storage", "unit": "SF", "price": 1.35,
     "includes": "Climate-controlled storage, per square foot per month, billed by unit size (a 10x10 unit is 100 SF)."},
    {"code": "2844", "name": "Padlock", "category": "storage", "unit": "EA", "price": 17.33,
     "includes": "Padlock for the storage unit."},
]


def seed_moving_line_items(
    db: Session,
    company_id: UUID,
    created_by: UUID,
    commit: bool = True,
) -> int:
    """
    Seed default moving/packing prices as LineItem records for a company.

    Idempotent: skips items whose code already exists for the company.
    Returns the count of newly created items.

    Args:
        db: Database session
        company_id: Company UUID
        created_by: User UUID recorded as the creator of these items
        commit: Commit the new rows.  Pass False when the caller is
            mid-transaction (e.g. signup, which is still building the
            company and user) and will commit itself.
    """
    # Get existing codes for this company (packing tool items)
    existing_codes = set(
        code for (code,) in db.query(LineItem.code).filter(
            LineItem.company_id == company_id,
            LineItem.tool_id == "packing",
            LineItem.is_active == True,
        ).all()
        if code
    )

    created = 0
    for price_data in DEFAULT_MOVING_PRICES:
        code = price_data["code"]
        if code in existing_codes:
            continue

        item = LineItem(
            code=code,
            name=price_data["name"],
            includes=price_data["includes"],
            unit=price_data["unit"],
            unit_price=Decimal(str(price_data["price"])),
            cat=CATEGORY_MAP[price_data["category"]],
            is_taxable=True,
            company_id=company_id,
            created_by=created_by,
            visibility=LineItemVisibility.COMPANY,
            is_active=True,
            tool_id="packing",
        )
        db.add(item)
        created += 1

    if created and commit:
        db.commit()

    return created


def get_moving_categories() -> list:
    """Return all moving line item category names."""
    return list(CATEGORY_MAP.values())
