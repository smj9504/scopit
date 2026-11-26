"""
Scopit - Bathroom Estimate service

Ported from MJ Estimate's bathroom_estimate service. Every query is limited
to one company: the service is built for the signed-in user's company and
never sees another's estimates. Callers commit.
"""

import copy
import logging
import string
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional, Tuple
from uuid import UUID

from sqlalchemy import and_, desc, func, or_
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.orm.attributes import flag_modified

from app.domains.unit_prices.service import UnitPriceService
from app.domains.unit_prices.tables import use_prices

from .calculator import calculate_estimate
from .job_share import JobShare, bathroom_name, is_job_line
from .layout_changes import layout_changes
from .models import (
    BathroomEstimate,
    BathroomEstimateHistory,
    BathroomEstimateLineItem,
)
from .schemas import BathroomEstimateCreate, BathroomEstimateUpdate
from .selections import SLOTS, sold_with_top

logger = logging.getLogger(__name__)

# Facts about the job rather than the scope: every estimate of a bathroom
# job shares them, so changing one estimate's changes them all.
GROUP_SHARED_FIELDS = (
    "customer_id", "claim_number", "property_address", "city", "state",
    "zip_code", "building_type", "year_built", "designation",
)

# Facts about the house rather than one bathroom: every bathroom of a job
# (job_share) shares them, so changing one bathroom's changes them all.
JOB_SHARED_FIELDS = (
    "customer_id", "claim_number", "property_address", "city", "state",
    "zip_code", "building_type", "year_built",
)


def _same_value(a: Any, b: Any) -> bool:
    """A form sends every field each save: only a real change counts"""
    return str(a if a is not None else "").strip() == str(b if b is not None else "").strip()


# Fields that only describe the job: changing one leaves the price as it was.
# Any other field is something the calculator reads.
_NOT_PRICED = {
    "customer_id", "claim_number", "property_address", "city", "state",
    "building_type", "designation", "bath_function", "notes", "overview_text",
}


def _canon(value: Any) -> Any:
    """A value as it compares: numbers as floats (4 is 4.0), a dict without
    its empty keys, blank text as nothing"""
    if isinstance(value, dict):
        return {k: _canon(v) for k, v in sorted(value.items()) if _canon(v) is not None}
    if isinstance(value, (list, tuple)):
        return [_canon(v) for v in value]
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float, Decimal)):
        return round(float(value), 6)
    if isinstance(value, str):
        return value.strip() or None
    if isinstance(value, UUID):
        return str(value)
    return value


def _differs(a: Any, b: Any) -> bool:
    return _canon(a) != _canon(b)


def _needs_calculating(estimate) -> None:
    """Its price was made from what just changed: back to a draft, so it
    isn't sent (PDF, To estimate) until it is calculated again. Its old lines
    stay to look at."""
    if estimate.status == "calculated":
        estimate.status = "draft"


# Columns a copy never takes from its source: its identity, its place in a
# job and its bookkeeping. Everything else is the scope and is copied, so a
# column added later is copied without anyone having to list it.
_NOT_COPIED = {
    "id", "created_at", "updated_at", "created_by_id", "status",
    "group_id", "project_type", "kind", "option_label", "option_order",
    "scopit_estimate_id",
}

# The JSON columns an update may replace wholesale
_JSON_FIELDS = (
    "sketch_data", "shower_spec", "bathtub_spec", "vanity_spec", "toilet_spec",
    "floor_spec", "walls_spec", "accessories_spec", "plumbing_spec",
    "electrical_spec", "substrate_spec", "hidden_costs",
)

_LINE_FIELDS = (
    "phase", "description", "quantity", "unit", "unit_price", "total",
    "category", "notes", "display_order",
)

# What an existing (current-layout) member is called
CURRENT_LAYOUT_LABEL = "Current layout"

# The price catalog bathroom estimates are priced from (unit_prices)
PRICE_DOMAIN = "bathroom"


def row_dict(entity) -> Dict[str, Any]:
    """An ORM row's columns as plain JSON-safe values."""
    out: Dict[str, Any] = {}
    for column in entity.__table__.columns:
        value = getattr(entity, column.name, None)
        if isinstance(value, UUID):
            value = str(value)
        elif isinstance(value, Decimal):
            value = float(value)
        elif isinstance(value, datetime):
            value = value.isoformat()
        out[column.name] = value
    return out


def _uuid(value) -> Optional[UUID]:
    if value in (None, ""):
        return None
    try:
        return value if isinstance(value, UUID) else UUID(str(value))
    except (ValueError, TypeError):
        return None


def _next_option_label(members: List[BathroomEstimate]) -> str:
    taken = {m.option_label for m in members}
    for letter in string.ascii_uppercase:
        if f"Option {letter}" not in taken:
            return f"Option {letter}"
    n = len(string.ascii_uppercase) + 1
    while f"Option {n}" in taken:
        n += 1
    return f"Option {n}"


def _renumber(members: List[BathroomEstimate]):
    """The restoration first, then the options in the order they had, and a
    remodel's current layout last (so the job's list row is an option)."""
    ordered = sorted(members, key=lambda m: (m.kind == "existing", m.kind != "restore", m.option_order))
    for i, m in enumerate(ordered):
        m.option_order = i


def _group_key():
    """The job an estimate belongs to; one saved without a group is a job of its own."""
    return func.coalesce(BathroomEstimate.group_id, BathroomEstimate.id)


def _bathroom_key(estimate: BathroomEstimate) -> str:
    """The bathroom (estimate group) an estimate is one of"""
    return str(estimate.group_id or estimate.id)


def _alone(estimate: BathroomEstimate) -> bool:
    """Priced on its own: not one of its job's bathrooms (a copy, a second
    try at the same bathroom), as the estimator said"""
    return bool((estimate.hidden_costs or {}).get("price_alone"))


def _line_sig(description, quantity, unit_price, total, notes) -> tuple:
    return (description, round(float(quantity or 0), 2), round(float(unit_price or 0), 2),
            round(float(total or 0), 2), notes or None)


def _made(estimate: BathroomEstimate) -> float:
    """When an estimate was made, to order a job's bathrooms (the first made
    carries the job costs); one not saved yet counts as made now"""
    return estimate.created_at.timestamp() if estimate.created_at else datetime.now().timestamp()


def _claim(value) -> str:
    """A claim number as it's compared: its words, spaced once"""
    return " ".join(str(value or "").split())


class BathroomEstimateService:
    def __init__(self, db: Session, company_id):
        self.db = db
        self.company_id = company_id

    # ── Queries (always this company's) ──

    def _query(self):
        return self.db.query(BathroomEstimate).filter(BathroomEstimate.company_id == self.company_id)

    def find(self, estimate_id) -> Optional[BathroomEstimate]:
        """This company's estimate, with its current line items.

        Line items are added and deleted with bulk deletes and new rows,
        which don't touch an estimate already in the session, so its list is
        expired to be read afresh the next time it's used.
        """
        eid = _uuid(estimate_id)
        if eid is None:
            return None
        estimate = (
            self._query()
            .options(selectinload(BathroomEstimate.line_items))
            .filter(BathroomEstimate.id == eid)
            .first()
        )
        if estimate is not None:
            self.db.expire(estimate, ["line_items"])
        return estimate

    def _group_members(self, estimate: BathroomEstimate) -> List[BathroomEstimate]:
        """Every estimate of a bathroom job, restoration first, then options in order."""
        return (
            self._query()
            .filter(_group_key() == (estimate.group_id or estimate.id))
            .order_by(BathroomEstimate.option_order, BathroomEstimate.created_at)
            .all()
        )

    def _member_summaries(self, group_ids: List[UUID]) -> list:
        if not group_ids:
            return []
        return (
            self.db.query(
                _group_key().label("group_id"),
                BathroomEstimate.id,
                BathroomEstimate.kind,
                BathroomEstimate.option_label,
                BathroomEstimate.option_order,
                BathroomEstimate.status,
                BathroomEstimate.total,
                BathroomEstimate.updated_at,
            )
            .filter(BathroomEstimate.company_id == self.company_id, _group_key().in_(group_ids))
            .order_by(BathroomEstimate.option_order, BathroomEstimate.created_at)
            .all()
        )

    def _check_customer(self, customer_id) -> Optional[UUID]:
        """The customer id if it is one of this company's customers; ValueError otherwise."""
        if customer_id in (None, ""):
            return None
        from app.domains.customer.models import Customer

        cid = _uuid(customer_id)
        found = cid and self.db.query(Customer.id).filter(
            Customer.id == cid, Customer.company_id == self.company_id,
        ).first()
        if not found:
            raise ValueError("That customer isn't in your customer list")
        return cid

    # ── CRUD ──

    def create_estimate(self, data: BathroomEstimateCreate, created_by_id=None) -> Dict[str, Any]:
        """Create a new bathroom estimate, the first of its own job.

        An insurance job starts with its restoration, a remodel job with
        Option A.
        """
        values = data.model_dump()
        values["customer_id"] = self._check_customer(values.get("customer_id"))
        estimate_id = uuid.uuid4()
        remodel = values.get("project_type") == "remodel"
        values.update({
            "id": estimate_id,
            "company_id": self.company_id,
            "group_id": estimate_id,
            "kind": "option" if remodel else "restore",
            "option_label": "Option A" if remodel else None,
            "option_order": 0,
            "created_by_id": created_by_id,
            "status": "draft",
        })
        self.db.add(BathroomEstimate(**values))
        self.db.flush()
        return self._full(estimate_id)

    def get_estimate(self, estimate_id) -> Optional[Dict[str, Any]]:
        return self._full(estimate_id)

    def list_estimates(
        self,
        customer_id: Optional[str] = None,
        status: Optional[str] = None,
        search: Optional[str] = None,
        kind: Optional[str] = None,
        grouped: bool = False,
        page: int = 1,
        page_size: int = 50,
    ) -> Tuple[List[Dict[str, Any]], int]:
        """Estimates with filters.

        grouped: one row per bathroom job (its first member: the
        restoration, or the first option of a remodel), each with the
        summaries of all its estimates.
        """
        query = self._query()
        if grouped:
            first = (
                self.db.query(
                    _group_key().label("group_id"),
                    func.min(BathroomEstimate.option_order).label("option_order"),
                )
                .filter(BathroomEstimate.company_id == self.company_id)
                .group_by(_group_key())
                .subquery()
            )
            query = query.join(first, and_(
                _group_key() == first.c.group_id,
                BathroomEstimate.option_order == first.c.option_order,
            ))
        if kind:
            query = query.filter(BathroomEstimate.kind == kind)
        if customer_id:
            cid = _uuid(customer_id)
            if cid is None:
                return [], 0
            query = query.filter(BathroomEstimate.customer_id == cid)
        if status:
            query = query.filter(BathroomEstimate.status == status)
        if search:
            term = f"%{search}%"
            from app.domains.customer.models import Customer

            matching_customers = self.db.query(Customer.id).filter(
                Customer.company_id == self.company_id, Customer.name.ilike(term),
            )
            query = query.filter(or_(
                BathroomEstimate.property_address.ilike(term),
                BathroomEstimate.city.ilike(term),
                BathroomEstimate.zip_code.ilike(term),
                BathroomEstimate.claim_number.ilike(term),
                BathroomEstimate.notes.ilike(term),
                BathroomEstimate.customer_id.in_(matching_customers),
            ))

        total = query.count()
        estimates = (
            query.options(
                selectinload(BathroomEstimate.line_items),
                selectinload(BathroomEstimate.customer),
            )
            .order_by(desc(BathroomEstimate.created_at))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        members_by_group: Dict[str, List[Dict[str, Any]]] = {}
        for row in self._member_summaries([est.group_id or est.id for est in estimates]):
            members_by_group.setdefault(str(row.group_id), []).append(self._member_summary(row))
        items = []
        for est in estimates:
            item = row_dict(est)
            item["line_items"] = [row_dict(li) for li in est.line_items]
            item["group_members"] = members_by_group.get(str(est.group_id or est.id), [])
            item["client_name"] = est.customer.name if est.customer else None
            items.append(item)
        return items, total

    def update_estimate(
        self, estimate_id, data: BathroomEstimateUpdate, skip_full_read: bool = False,
    ) -> Optional[Dict[str, Any]]:
        """Update estimate fields."""
        estimate = self.find(estimate_id)
        if not estimate:
            return None

        changes = data.model_dump(exclude_unset=True)
        if "customer_id" in changes:
            changes["customer_id"] = self._check_customer(changes["customer_id"])
        # The house's facts that change: the job's other bathrooms take them too
        job_moved = {k: changes[k] for k in JOB_SHARED_FIELDS
                     if k in changes and not _same_value(getattr(estimate, k), changes[k])}
        other_bathrooms = self._other_bathrooms(estimate) if job_moved and not _alone(estimate) else []
        # Something the price is made from changed: its lines are out of date
        repriced = any(k not in _NOT_PRICED and _differs(getattr(estimate, k), v)
                       for k, v in changes.items())
        for key, value in changes.items():
            setattr(estimate, key, value)
            # A JSON column given back the same dict it was read as isn't
            # seen as changed otherwise
            if key in _JSON_FIELDS:
                flag_modified(estimate, key)
        if repriced:
            _needs_calculating(estimate)
        self._share_with_group(estimate, changes)
        for other in other_bathrooms:
            for key, value in job_moved.items():
                if not _same_value(getattr(other, key), value):
                    setattr(other, key, value)
                    if key not in _NOT_PRICED:
                        _needs_calculating(other)

        self.db.flush()
        if skip_full_read:
            return {"id": str(estimate.id)}
        return self._full(estimate.id)

    def _share_with_group(self, estimate: BathroomEstimate, changes: Dict[str, Any]):
        """Carry job facts (customer, claim number, address...) to the job's other estimates."""
        shared = {k: changes[k] for k in GROUP_SHARED_FIELDS if k in changes}
        if not shared:
            return
        for member in self._group_members(estimate):
            if member.id == estimate.id:
                continue
            for key, value in shared.items():
                if getattr(member, key) != value:
                    if key not in _NOT_PRICED and _differs(getattr(member, key), value):
                        _needs_calculating(member)
                    setattr(member, key, value)

    def delete_estimate(self, estimate_id, whole_group: bool = False) -> bool:
        """Delete an estimate and all related data (cascaded).

        whole_group deletes every estimate of the job. A restoration that
        still has options can't go on its own: the options were priced as
        upgrades on it.
        """
        estimate = self.find(estimate_id)
        if not estimate:
            return False
        members = self._group_members(estimate)
        job_of = (estimate.claim_number, estimate.property_address)
        if whole_group:
            for member in members:
                self.db.delete(member)
            self.db.flush()
            # Another bathroom of the job may carry the job costs now
            self._sync_job(*job_of)
            return True
        if estimate.kind == "restore" and len(members) > 1:
            raise ValueError(
                "This restoration still has upgrade options. Delete the "
                "options first, or delete the whole job from the estimate list."
            )
        self.db.delete(estimate)
        _renumber([m for m in members if m.id != estimate.id])
        self.db.flush()
        self._sync_job(*job_of)
        return True

    # ── Calculation ──

    def calculate(
        self, estimate_id, save_history: bool = True, changed_by_id=None,
    ) -> Optional[Dict[str, Any]]:
        """Run the calculator on the estimate and save the line items."""
        estimate = self.find(estimate_id)
        if not estimate:
            return None
        if estimate.kind == "existing":
            raise ValueError(
                "The current layout is the bathroom as it is today; it isn't "
                "priced. Calculate its options instead."
            )

        if save_history:
            self._save_history(estimate, changed_by_id, "Calculation executed")

        baseline = self._layout_baseline(estimate)
        changes = (
            layout_changes(baseline.sketch_data, estimate.sketch_data)
            if baseline is not None else None
        )
        # Priced with the prices it was first priced with (a price book),
        # pinned now if this is the first time
        book = UnitPriceService(self.db).book_for(
            PRICE_DOMAIN, estimate, self._group_members(estimate),
        )
        # One of several bathrooms on the job: whole-job costs on one of them
        alone = _alone(estimate)
        groups = [] if alone else self._job_groups(
            self._job_estimates(estimate), include_group=_bathroom_key(estimate),
        )
        job = self._job_share(estimate, groups, {})
        with use_prices(book.prices):
            result = calculate_estimate(estimate, layout_changes=changes, job=job)

        self._replace_line_items(estimate.id, result["line_items"])

        estimate.subtotal = result["subtotal"]
        estimate.overhead_amount = result["overhead_amount"]
        estimate.profit_amount = result["profit_amount"]
        estimate.tax_amount = result["tax_amount"]
        estimate.total = result["total"]
        estimate.adjustment_factor = result.get("adjustment_factor")
        estimate.methodology_notes = result.get("methodology_notes")
        estimate.warning_flags = result.get("warning_flags", [])
        estimate.status = "calculated"

        self.db.flush()
        # The job's other bathrooms: their share of the job costs may have moved
        updated = self._sync_job(
            estimate.claim_number, estimate.property_address,
            include_group=None if alone else _bathroom_key(estimate), skip_group=_bathroom_key(estimate),
            changed_by_id=changed_by_id,
        )
        full = self._full(estimate.id)
        if full is not None:
            full["job_updated"] = updated
        return full

    def use_current_prices(self, estimate_id, changed_by_id=None) -> Optional[Dict[str, Any]]:
        """Move a whole job onto today's prices (the defaults with the
        company's figures) and reprice every estimate of it that was priced."""
        estimate = self.find(estimate_id)
        if not estimate:
            return None
        members = self._group_members(estimate)
        UnitPriceService(self.db).repin_group(PRICE_DOMAIN, members, self.company_id)
        for member in members:
            if member.kind == "existing" or not member.line_items:
                continue
            self.calculate(member.id, save_history=True, changed_by_id=changed_by_id)
        self.db.flush()
        return self._full(estimate.id)

    def _replace_line_items(self, estimate_id: UUID, line_items: List[Dict[str, Any]]) -> None:
        self.db.query(BathroomEstimateLineItem).filter(
            BathroomEstimateLineItem.estimate_id == estimate_id
        ).delete()
        for i, li in enumerate(line_items):
            self.db.add(BathroomEstimateLineItem(
                estimate_id=estimate_id,
                phase=li["phase"],
                description=li["description"],
                quantity=li["quantity"],
                unit=li["unit"],
                unit_price=li["unit_price"],
                total=li["total"],
                category=li["category"],
                notes=li.get("notes"),
                display_order=i,
            ))
        self.db.flush()

    # ── Clone ──

    def clone_estimate(self, estimate_id, created_by_id=None) -> Optional[Dict[str, Any]]:
        """Clone an existing estimate into a new draft: a bathroom of its own.
        With the same claim number or address it is another bathroom of the
        source's job, so the job's costs are shared out again: the copy
        doesn't pay a second dumpster, permit, trip or lead RRP."""
        source = self.find(estimate_id)
        if not source:
            return None

        new_id = uuid.uuid4()
        remodel = source.project_type == "remodel"
        self._copy_estimate(source, {
            "id": new_id,
            "group_id": new_id,
            "project_type": source.project_type,
            "kind": "option" if remodel else "restore",
            "option_label": "Option A" if remodel else None,
            "option_order": 0,
            "created_by_id": created_by_id,
            "status": "draft",
            "notes": "Cloned from estimate",
            # A clone that starts an insurance job is its restoration: no products
            "selections": copy.deepcopy(source.selections) if remodel else None,
            # A new job is priced at today's prices when it is calculated
            "price_book_id": None,
        })
        self._recalc_estimate_totals(new_id)
        clone = self.find(new_id)
        if not _alone(clone) and len(self._job_groups(self._job_estimates(clone))) > 1:
            # The job lines it copied are the source's job's: another bathroom
            # carries them (its own come when it is calculated), and the job's
            # dumpster grows to take its debris
            for li in list(clone.line_items):
                if is_job_line(li.description):
                    self.db.delete(li)
            self.db.flush()
            self.db.expire(clone)
            self._recalc_estimate_totals(new_id)
            self._sync_job(source.claim_number, source.property_address,
                           skip_group=_bathroom_key(clone), changed_by_id=created_by_id)
        return self._full(new_id)

    def _copy_estimate(self, source: BathroomEstimate, fields: Dict[str, Any]) -> UUID:
        """A new estimate with source's whole scope and line items, plus `fields`."""
        values = {
            col.name: copy.deepcopy(getattr(source, col.name))
            for col in BathroomEstimate.__table__.columns
            if col.name not in _NOT_COPIED
        }
        values.update(fields)
        new_id = values.setdefault("id", uuid.uuid4())
        self.db.add(BathroomEstimate(**values))
        self.db.flush()

        for li in source.line_items:
            self.db.add(BathroomEstimateLineItem(
                estimate_id=new_id, **{f: getattr(li, f) for f in _LINE_FIELDS},
            ))
        self.db.flush()
        return new_id

    # ── Estimate group ──

    @staticmethod
    def _member_summary(member) -> Dict[str, Any]:
        return {
            "id": str(member.id),
            "kind": member.kind,
            "option_label": member.option_label,
            "option_order": member.option_order,
            "status": member.status,
            "total": member.total or 0,
            "updated_at": member.updated_at,
        }

    def add_option(self, estimate_id, created_by_id=None) -> Optional[Dict[str, Any]]:
        """A new option in the same job, starting as a copy of this estimate.

        It doesn't take the source's target total: that pins the total, so a
        recalculated option would come back at the restoration's figure
        whatever was upgraded.
        """
        source = self.find(estimate_id)
        if not source:
            return None
        members = self._group_members(source)
        new_id = self._copy_estimate(source, {
            "group_id": source.group_id or source.id,
            "project_type": source.project_type,
            "kind": "option",
            "option_label": _next_option_label(members),
            "option_order": max((m.option_order for m in members), default=0) + 1,
            "created_by_id": created_by_id,
            "status": "calculated" if source.line_items else "draft",
            "target_total": None,
        })
        return self._full(new_id)

    def rename_option(self, estimate_id, label: str) -> Optional[Dict[str, Any]]:
        estimate = self.find(estimate_id)
        if not estimate:
            return None
        if estimate.kind != "option":
            raise ValueError("The restoration estimate has no option name.")
        estimate.option_label = label.strip()
        self.db.flush()
        return self._full(estimate.id)

    def set_project_type(self, estimate_id, project_type: str) -> Optional[Dict[str, Any]]:
        """Switch the whole job between insurance and remodel.

        To remodel, the restoration becomes an option like the others. To
        insurance, the estimate this is asked from becomes the restoration.
        """
        estimate = self.find(estimate_id)
        if not estimate:
            return None
        members = self._group_members(estimate)
        if project_type == "remodel":
            for member in members:
                if member.kind == "restore":
                    member.kind = "option"
                    member.option_label = _next_option_label(members)
        elif not any(m.kind == "restore" for m in members):
            # The bathroom as it is today is what a restoration puts back;
            # without one drawn, the estimate this is asked from becomes it
            current = next((m for m in members if m.kind == "existing"), None)
            restore = current or estimate
            restore.kind = "restore"
            restore.option_label = None
            # Priced from the rate tables, never from products
            restore.selections = None
        for member in members:
            member.project_type = project_type
        _renumber(members)
        self.db.flush()
        return self._full(estimate.id)

    def get_group(self, estimate_id) -> Optional[Dict[str, Any]]:
        """Every estimate of this one's job, with line items, to compare them."""
        estimate = self.find(estimate_id)
        if not estimate:
            return None
        members = [self._full(m.id) for m in self._group_members(estimate)]
        return {
            "group_id": str(estimate.group_id or estimate.id),
            "project_type": estimate.project_type,
            "members": members,
        }

    def _layout_baseline(self, estimate: BathroomEstimate) -> Optional[BathroomEstimate]:
        """The bathroom as it is, for an option to price its layout changes
        against: the restoration of an insurance job, the current layout of a
        remodel. None for anything but an option, or a remodel without one."""
        if estimate.kind != "option":
            return None
        members = self._group_members(estimate)
        for kind in ("restore", "existing"):
            found = next((m for m in members if m.kind == kind and m.id != estimate.id), None)
            if found is not None:
                return found
        return None

    # ── A job of several bathrooms (job_share) ──

    def _job_estimates(self, estimate_or_claim, address: Optional[str] = None) -> List[BathroomEstimate]:
        """Every priced-or-not bathroom estimate of a job, this company's: on
        the claim (its number), or with no claim at the same address. Read
        fresh: lines replaced in this session must show. The current layout
        isn't priced, so it isn't one."""
        if isinstance(estimate_or_claim, BathroomEstimate):
            claim, address = estimate_or_claim.claim_number, estimate_or_claim.property_address
        else:
            claim = estimate_or_claim
        claim = _claim(claim)
        # (pending changes first: the read below replaces what's loaded)
        self.db.flush()
        query = (
            self._query()
            .options(selectinload(BathroomEstimate.line_items))
            .filter(BathroomEstimate.kind != "existing")
        )
        if claim:
            query = query.filter(func.lower(func.trim(BathroomEstimate.claim_number)) == claim.lower())
        else:
            street = " ".join((address or "").split()).lower()
            if not street:
                return []
            query = query.filter(
                or_(BathroomEstimate.claim_number.is_(None), func.trim(BathroomEstimate.claim_number) == ""),
                func.lower(func.trim(BathroomEstimate.property_address)) == street,
            )
        return query.populate_existing().all()

    @staticmethod
    def _job_groups(estimates: List[BathroomEstimate],
                    include_group: Optional[str] = None) -> List[List[BathroomEstimate]]:
        """The job's bathrooms (estimate groups) that have been priced, plus
        include_group (one being priced now), the first made first"""
        groups: Dict[str, List[BathroomEstimate]] = {}
        for est in estimates:
            groups.setdefault(_bathroom_key(est), []).append(est)
        kept = [g for key, g in groups.items()
                if key == include_group
                or (any(m.line_items for m in g) and not _alone(BathroomEstimateService._job_rep(g)))]
        kept.sort(key=lambda g: (min(_made(m) for m in g), _bathroom_key(g[0])))
        return kept

    @staticmethod
    def _group_names(groups: List[List[BathroomEstimate]]) -> Dict[str, str]:
        """Each bathroom's name by its designation; a second of the same name numbered"""
        names: Dict[str, str] = {}
        seen: Dict[str, int] = {}
        for group in groups:
            rep = BathroomEstimateService._job_rep(group)
            base = bathroom_name(rep.designation)
            seen[base] = seen.get(base, 0) + 1
            names[_bathroom_key(group[0])] = base if seen[base] == 1 else f"{base} {seen[base]}"
        return names

    @staticmethod
    def _job_rep(group: List[BathroomEstimate]) -> BathroomEstimate:
        """What a bathroom brings to the job: its restoration, else its first option"""
        restore = next((m for m in group if m.kind == "restore"), None)
        return restore or min(group, key=lambda m: (m.option_order or 0, _made(m)))

    def _job_inputs(self, estimate: BathroomEstimate) -> Dict[str, Any]:
        baseline = self._layout_baseline(estimate)
        changes = (
            layout_changes(baseline.sketch_data, estimate.sketch_data)
            if baseline is not None else None
        )
        return calculate_estimate(estimate, layout_changes=changes)["job_inputs"]

    def _job_share(self, estimate: BathroomEstimate, groups: List[List[BathroomEstimate]],
                   inputs: Dict[str, Dict[str, Any]],
                   names: Optional[Dict[str, str]] = None) -> Optional[JobShare]:
        """The estimate's place among the job's bathrooms; None with one. The
        first bathroom made carries the job costs. inputs caches each other
        bathroom's debris and flags by its group; names, each bathroom's
        name by its group (else named among `groups`)."""
        if len(groups) < 2 or _alone(estimate):
            return None
        own = _bathroom_key(estimate)
        names = names or self._group_names(groups)
        others = []
        for group in groups:
            key = _bathroom_key(group[0])
            if key == own:
                continue
            if key not in inputs:
                inputs[key] = self._job_inputs(self._job_rep(group))
            others.append({"name": names[key], **inputs[key]})
        carrier = _bathroom_key(groups[0][0])
        return JobShare(carries=carrier == own, carrier_name=names[carrier],
                        bathrooms=len(groups), others=others)

    def _sync_job(self, claim_number: Any, address: Optional[str],
                  include_group: Optional[str] = None, skip_group: Optional[str] = None,
                  changed_by_id=None) -> List[str]:
        """Bring each priced estimate of the job in step with the job's
        bathrooms: its job lines (dumpster, permit, trip, lead RRP) replaced
        where they moved, its other lines left as they are (they may be
        edited by hand). Returns the names of those changed."""
        groups = self._job_groups(self._job_estimates(claim_number, address), include_group)
        names = self._group_names(groups)
        inputs: Dict[str, Dict[str, Any]] = {}
        changed: List[str] = []
        for group in groups:
            key = _bathroom_key(group[0])
            if key == skip_group:
                continue
            for member in group:
                if (member.line_items and not _alone(member)
                        and self._replace_job_lines(member, groups, inputs, changed_by_id)):
                    label = names[key]
                    if member.kind == "option" and member.option_label:
                        label = f"{label} · {member.option_label}"
                    changed.append(label)
        if changed:
            self.db.flush()
        return changed

    def _replace_job_lines(self, member: BathroomEstimate, groups: List[List[BathroomEstimate]],
                           inputs: Dict[str, Dict[str, Any]], changed_by_id) -> bool:
        """Its job lines as the job is now, if they moved; True when they did"""
        fresh = self._fresh_job_lines(member, groups, inputs)
        stored = sorted(member.line_items, key=lambda li: li.display_order or 0)
        old = [li for li in stored if is_job_line(li.description)]
        if ([_line_sig(li.description, li.quantity, li.unit_price, li.total, li.notes) for li in old]
                == [_line_sig(li["description"], li["quantity"], li["unit_price"], li["total"], li.get("notes"))
                    for li in fresh]):
            return False

        self._save_history(member, changed_by_id, "Job costs moved: the job's bathrooms changed")
        order = self._with_job_lines(stored, fresh)
        for li in old:
            self.db.delete(li)
        for i, li in enumerate(order):
            if isinstance(li, dict):
                self.db.add(BathroomEstimateLineItem(
                    estimate_id=member.id, phase=li["phase"], description=li["description"],
                    quantity=li["quantity"], unit=li["unit"], unit_price=li["unit_price"],
                    total=li["total"], category=li["category"], notes=li.get("notes"),
                    display_order=i,
                ))
            else:
                li.display_order = i
        subtotal = round(sum(float(li["total"] if isinstance(li, dict) else li.total or 0) for li in order), 2)
        member.subtotal = subtotal
        member.total = subtotal
        return True

    def _fresh_job_lines(self, member: BathroomEstimate, groups: List[List[BathroomEstimate]],
                         inputs: Dict[str, Dict[str, Any]],
                         names: Optional[Dict[str, str]] = None) -> List[Dict[str, Any]]:
        """Its job lines (dumpster, permit, trip, lead RRP) as `groups` make
        them: with one bathroom or none, its own, as if it were the only one"""
        job = self._job_share(member, groups, inputs, names)
        baseline = self._layout_baseline(member)
        changes = (
            layout_changes(baseline.sketch_data, member.sketch_data)
            if baseline is not None else None
        )
        book = UnitPriceService(self.db).book_for(
            PRICE_DOMAIN, member, self._group_members(member),
        )
        with use_prices(book.prices):
            result = calculate_estimate(member, layout_changes=changes, job=job)
        return [li for li in result["line_items"] if is_job_line(li["description"])]

    @staticmethod
    def _with_job_lines(stored: List[Any], fresh: List[Dict[str, Any]]) -> List[Any]:
        """The stored lines with their job lines swapped for `fresh`: the
        others stay as they are, in their order (they may be edited by
        hand), and each new job line goes after the last of them in its phase"""
        order: List[Any] = [li for li in stored if not is_job_line(li.description)]
        for item in fresh:
            at = max((i for i, li in enumerate(order)
                      if (li["phase"] if isinstance(li, dict) else li.phase) <= item["phase"]), default=-1)
            order.insert(at + 1, item)
        return order

    # ── A PDF of the job's bathrooms ──

    def pdf_bathrooms(self, estimate_id, estimate_ids: List[str]) -> Optional[Dict[str, Any]]:
        """The estimates a PDF of the job's bathrooms shows, one per bathroom,
        the first made first: {"estimates": each a full estimate with its
        "bathroom_name", "carrier": the bathroom with the job costs, None
        when nothing is shared}. Each also has its "saved_total", with the job.

        With every bathroom of the job they are as stored, what each page
        shows. With fewer, the job costs (dumpster, permit, trip, lead RRP)
        are priced for those bathrooms only: one bathroom on its own pays its
        own, its dumpster sized for its own debris, as if it were the only
        bathroom. Nothing is saved."""
        estimate = self.find(estimate_id)
        if not estimate:
            return None
        found = {str(e.id): e for e in self._job_estimates(estimate)}
        # A job with no claim or address is its own bathroom
        for m in self._group_members(estimate):
            if m.kind != "existing":
                found.setdefault(str(m.id), m)
        groups: Dict[str, List[BathroomEstimate]] = {}
        for e in found.values():
            groups.setdefault(_bathroom_key(e), []).append(e)
        ordered = sorted(groups.values(), key=lambda g: (min(_made(m) for m in g), _bathroom_key(g[0])))
        names = self._group_names(ordered)

        picked: Dict[str, BathroomEstimate] = {}
        for eid in dict.fromkeys(str(i) for i in estimate_ids):
            e = found.get(eid)
            if e is None:
                raise ValueError("That estimate isn't one of this job's bathrooms.")
            key = _bathroom_key(e)
            if key in picked:
                raise ValueError(f"Pick one estimate of the {names[key]}.")
            if not e.line_items:
                raise ValueError(f"The {names[key]} isn't calculated yet.")
            picked[key] = e
        if not picked:
            raise ValueError("Pick at least one bathroom.")
        order = [_bathroom_key(g[0]) for g in ordered]
        chosen = sorted(picked.values(), key=lambda e: order.index(_bathroom_key(e)))

        # The bathrooms sharing costs, as the PDF has them (one priced on
        # its own keeps its own costs either way)
        shared = [e for e in chosen if not _alone(self._job_rep(groups[_bathroom_key(e)]))]
        job_keys = [_bathroom_key(g[0]) for g in self._job_groups(list(found.values()))]
        whole = sorted(_bathroom_key(e) for e in shared) == sorted(job_keys)

        out: List[Dict[str, Any]] = []
        if whole:
            for e in chosen:
                full = self._full(e.id)
                full["bathroom_name"] = names[_bathroom_key(e)]
                full["saved_total"] = full["total"]
                out.append(full)
            carrier = names[job_keys[0]] if len(job_keys) > 1 else None
            return {"estimates": out, "carrier": carrier}

        sub_groups = [groups[_bathroom_key(e)] for e in shared]
        inputs: Dict[str, Dict[str, Any]] = (
            {_bathroom_key(e): self._job_inputs(e) for e in shared} if len(shared) > 1 else {}
        )
        for e in chosen:
            full = self._full(e.id)
            full["bathroom_name"] = names[_bathroom_key(e)]
            # As saved, with the job: what its page shows
            full["saved_total"] = full["total"]
            if e in shared:
                stored = sorted(e.line_items, key=lambda li: li.display_order or 0)
                lines = self._with_job_lines(stored, self._fresh_job_lines(e, sub_groups, inputs, names))
                full["line_items"] = [li if isinstance(li, dict) else row_dict(li) for li in lines]
                total = round(sum(float(li.get("total") or 0) for li in full["line_items"]), 2)
                full["subtotal"] = total
                full["total"] = total
            out.append(full)
        carrier = names[_bathroom_key(shared[0])] if len(shared) > 1 else None
        return {"estimates": out, "carrier": carrier}

    def _other_bathrooms(self, estimate: BathroomEstimate) -> List[BathroomEstimate]:
        """Every estimate of the job's other bathrooms (not those priced on their own)"""
        own = _bathroom_key(estimate)
        groups: Dict[str, List[BathroomEstimate]] = {}
        for est in self._job_estimates(estimate):
            groups.setdefault(_bathroom_key(est), []).append(est)
        return [m for key, g in groups.items() if key != own and not _alone(self._job_rep(g)) for m in g]

    def get_job_bathrooms(self, estimate_id) -> Optional[List[Dict[str, Any]]]:
        """The bathrooms of the job the estimate is in, the first made first,
        each with the estimate to open for it (its restoration, else its first
        option). A job is its claim number, or with none its address."""
        estimate = self.find(estimate_id)
        if not estimate:
            return None
        own = _bathroom_key(estimate)
        groups: Dict[str, List[BathroomEstimate]] = {}
        for est in self._job_estimates(estimate):
            groups.setdefault(_bathroom_key(est), []).append(est)
        if own not in groups:
            groups[own] = [m for m in self._group_members(estimate) if m.kind != "existing"] or [estimate]
        ordered = sorted(groups.values(), key=lambda g: (min(_made(m) for m in g), _bathroom_key(g[0])))
        names = self._group_names(ordered)
        out = []
        for group in ordered:
            key = _bathroom_key(group[0])
            rep = self._job_rep(group)
            out.append({
                "group_id": key, "name": names[key], "estimate_id": str(rep.id),
                "designation": rep.designation, "total": float(rep.total or 0),
                "calculated": bool(rep.line_items), "alone": _alone(rep), "current": key == own,
                # Its restoration and options, for a PDF to pick from
                "estimates": [
                    {"id": str(m.id), "kind": m.kind, "option_label": m.option_label,
                     "total": float(m.total or 0), "calculated": bool(m.line_items)}
                    for m in sorted(group, key=lambda m: (m.kind != "restore", m.option_order or 0))
                ],
            })
        return out

    def add_bathroom(self, estimate_id, designation: Optional[str] = None,
                     created_by_id=None) -> Optional[Dict[str, Any]]:
        """Another bathroom on the estimate's job: a new estimate of its own
        with the house's facts (customer, claim, address...) and the job's kind"""
        source = self.find(estimate_id)
        if not source:
            return None
        if not _claim(source.claim_number) and not (source.property_address or "").strip():
            raise ValueError(
                "Set the claim number or the property address first: that's what puts "
                "the job's bathrooms together."
            )
        facts = {k: getattr(source, k) for k in JOB_SHARED_FIELDS}
        if facts.get("customer_id") is not None:
            facts["customer_id"] = str(facts["customer_id"])
        designation = " ".join((designation or "").split()) or None
        return self.create_estimate(
            BathroomEstimateCreate(
                project_type=source.project_type or "insurance",
                designation=designation, **facts,
            ),
            created_by_id=created_by_id,
        )

    def _job_summary(self, estimate: BathroomEstimate) -> Optional[Dict[str, Any]]:
        """The job's bathrooms and which has the job costs, for the page;
        None with one bathroom, or one priced on its own"""
        if estimate.kind == "existing" or _alone(estimate):
            return None
        groups = self._job_groups(self._job_estimates(estimate), include_group=_bathroom_key(estimate))
        if len(groups) < 2:
            return None
        names = self._group_names(groups)
        own, carrier = _bathroom_key(estimate), _bathroom_key(groups[0][0])
        return {
            "bathrooms": [names[_bathroom_key(g[0])] for g in groups],
            "this": names[own], "carrier": names[carrier], "carries": own == carrier,
        }

    def get_layout_changes(self, estimate_id) -> Optional[Dict[str, Any]]:
        """How this option's saved sketch differs from its baseline's, and which changes are left out."""
        estimate = self.find(estimate_id)
        if not estimate:
            return None
        baseline = self._layout_baseline(estimate)
        if baseline is None:
            return {"baseline": None, "changes": [], "skips": []}
        return {
            "baseline": {
                "id": str(baseline.id),
                "kind": baseline.kind,
                "name": "Restoration" if baseline.kind == "restore" else CURRENT_LAYOUT_LABEL,
            },
            "changes": [c.to_dict() for c in layout_changes(baseline.sketch_data, estimate.sketch_data)],
            "skips": list((estimate.plumbing_spec or {}).get("layout_change_skips") or []),
        }

    def add_current_layout(self, estimate_id, created_by_id=None) -> Optional[Dict[str, Any]]:
        """A remodel's bathroom as it is today, unpriced, for its options to
        price moved plumbing and walls against. It starts as a copy of this
        estimate, to be drawn back to how the room is now."""
        source = self.find(estimate_id)
        if not source:
            return None
        if source.project_type != "remodel":
            raise ValueError("An insurance job's restoration is already the bathroom as it is.")
        members = self._group_members(source)
        if any(m.kind == "existing" for m in members):
            raise ValueError("This job already has its current layout.")
        new_id = self._copy_estimate(source, {
            "group_id": source.group_id or source.id,
            "project_type": "remodel",
            "kind": "existing",
            "option_label": CURRENT_LAYOUT_LABEL,
            "option_order": max((m.option_order for m in members), default=0) + 1,
            "created_by_id": created_by_id,
            "status": "draft",
            "target_total": None,
            # The bathroom as it is has none of the option's new products
            "selections": None,
            # It isn't priced: no totals (and no line items, below)
            "subtotal": 0, "overhead_amount": 0, "profit_amount": 0, "tax_amount": 0, "total": 0,
            "adjustment_factor": None, "methodology_notes": None, "warning_flags": [],
        })
        self._replace_line_items(new_id, [])
        return self._full(new_id)

    # ── Selections: the products an option is built from ──

    def set_selection(
        self, estimate_id, slot: str, product_id, includes_top: Optional[bool] = None,
    ) -> Optional[Dict[str, Any]]:
        """Pick a library product for one of an option's slots. The estimate
        keeps a copy of it, so changing the library later doesn't move it.

        LookupError when the product isn't in this company's library.
        """
        from app.domains.product_library.service import ProductError, ProductService, snapshot

        estimate = self.find(estimate_id)
        if not estimate:
            return None
        if estimate.kind != "option":
            raise ValueError(
                "Only an option is built from products; the restoration stays "
                "priced from the rate tables."
            )
        if slot not in SLOTS:
            raise ValueError(f"Unknown product slot {slot!r}")
        try:
            product = ProductService(self.db, self.company_id).get(UUID(str(product_id)))
        except (ProductError, ValueError):
            raise LookupError("That product isn't in the library")
        if product.category not in SLOTS[slot]["categories"]:
            raise ValueError(f"That product isn't a {SLOTS[slot]['label'].lower()}.")
        entry = snapshot(product).model_dump(mode="json")
        if slot == "vanity":
            entry["includes_top"] = sold_with_top(product.title) if includes_top is None else includes_top
        self._write_selections(estimate, {**(estimate.selections or {}), slot: entry})
        return self._full(estimate.id)

    def clear_selection(self, estimate_id, slot: str) -> Optional[Dict[str, Any]]:
        """Take a slot's product off an option; it goes back to the rate table's allowance."""
        estimate = self.find(estimate_id)
        if not estimate:
            return None
        remaining = {k: v for k, v in (estimate.selections or {}).items() if k != slot}
        self._write_selections(estimate, remaining or None)
        return self._full(estimate.id)

    def product_pictures(self, estimates: List[Dict[str, Any]]) -> Dict[str, bytes]:
        """The main picture of each product the options among `estimates`
        picked, by file id, for their PDFs. One that can't be had is left
        out; the PDF goes without it."""
        from app.domains.product_library.service import image_bytes

        wanted = {
            sel["image_file_ids"][0]
            for e in estimates if e.get("kind") == "option"
            for sel in (e.get("selections") or {}).values()
            if isinstance(sel, dict) and sel.get("image_file_ids")
        }
        pictures: Dict[str, bytes] = {}
        for file_id in wanted:
            data = image_bytes(self.db, self.company_id, str(file_id))
            if data:
                pictures[str(file_id)] = data
        return pictures

    def _write_selections(self, estimate: BathroomEstimate, selections: Optional[Dict[str, Any]]):
        estimate.selections = selections
        flag_modified(estimate, "selections")
        self.db.flush()

    # ── Line items, edited by hand ──

    def _line_item(self, estimate_id, item_id) -> Optional[BathroomEstimateLineItem]:
        """One of this company's estimate's line items."""
        estimate = self.find(estimate_id)
        iid = _uuid(item_id)
        if not estimate or iid is None:
            return None
        return (
            self.db.query(BathroomEstimateLineItem)
            .filter(BathroomEstimateLineItem.id == iid, BathroomEstimateLineItem.estimate_id == estimate.id)
            .first()
        )

    def update_line_item(self, estimate_id, item_id, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update a single line item and recalculate totals."""
        item = self._line_item(estimate_id, item_id)
        if not item:
            return None
        update = {k: v for k, v in data.items() if v is not None}
        qty = update.get("quantity", item.quantity)
        rate = update.get("unit_price", item.unit_price)
        if "total" not in update:
            update["total"] = round(qty * rate, 2)
        for key, value in update.items():
            setattr(item, key, value)
        self.db.flush()
        self._recalc_estimate_totals(item.estimate_id)
        return self._full(item.estimate_id)

    def delete_line_item(self, estimate_id, item_id) -> Optional[Dict[str, Any]]:
        """Delete a single line item and recalculate totals."""
        item = self._line_item(estimate_id, item_id)
        if not item:
            return None
        parent_id = item.estimate_id
        self.db.delete(item)
        self.db.flush()
        self._recalc_estimate_totals(parent_id)
        return self._full(parent_id)

    def add_line_item(self, estimate_id, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Add a new line item to the estimate, at the end."""
        estimate = self.find(estimate_id)
        if not estimate:
            return None
        max_order = max((li.display_order or 0 for li in estimate.line_items), default=-1)
        qty = data.get("quantity", 1.0)
        rate = data.get("unit_price", 0.0)
        self.db.add(BathroomEstimateLineItem(
            estimate_id=estimate.id,
            phase=data["phase"],
            description=data["description"],
            quantity=qty,
            unit=data.get("unit") or "EA",
            unit_price=rate,
            total=data.get("total") or round(qty * rate, 2),
            category=data.get("category") or "misc",
            notes=data.get("notes"),
            display_order=max_order + 1,
        ))
        self.db.flush()
        self._recalc_estimate_totals(estimate.id)
        return self._full(estimate.id)

    def delete_phase(self, estimate_id, phase: int) -> Optional[Dict[str, Any]]:
        """Delete all items in a phase and renumber the phases after it."""
        estimate = self.find(estimate_id)
        if not estimate:
            return None
        for li in list(estimate.line_items):
            if li.phase == phase:
                self.db.delete(li)
            elif li.phase > phase:
                li.phase = li.phase - 1
        self.db.flush()
        self._recalc_estimate_totals(estimate.id)
        return self._full(estimate.id)

    def _recalc_estimate_totals(self, estimate_id) -> None:
        """Re-sum the estimate's subtotal and total from its current line items.

        O&P is already absorbed into line item pricing by the calculator.
        The total is never rounded, so no line item is ever changed behind
        the user.
        """
        estimate = self.find(estimate_id)
        if not estimate:
            return
        subtotal = round(sum(li.total for li in estimate.line_items), 2)
        estimate.subtotal = subtotal
        estimate.overhead_amount = 0
        estimate.profit_amount = 0
        estimate.total = subtotal
        self.db.flush()

    # ── History ──

    def get_history(self, estimate_id) -> List[Dict[str, Any]]:
        estimate = self.find(estimate_id)
        if not estimate:
            return []
        rows = (
            self.db.query(BathroomEstimateHistory)
            .filter(BathroomEstimateHistory.estimate_id == estimate.id)
            .order_by(desc(BathroomEstimateHistory.version_number))
            .all()
        )
        return [row_dict(h) for h in rows]

    def _save_history(self, estimate: BathroomEstimate, changed_by_id, description: str):
        """Save a snapshot of the current estimate state."""
        latest = (
            self.db.query(func.max(BathroomEstimateHistory.version_number))
            .filter(BathroomEstimateHistory.estimate_id == estimate.id)
            .scalar()
        )
        snapshot = row_dict(estimate)
        snapshot["line_items"] = [row_dict(li) for li in estimate.line_items]
        self.db.add(BathroomEstimateHistory(
            estimate_id=estimate.id,
            version_number=(latest or 0) + 1,
            snapshot_data=snapshot,
            changed_by_id=changed_by_id,
            change_description=description,
        ))

    # ── Overview note ──

    def generate_overview(self, estimate_id) -> Optional[str]:
        """Write the PDF's overview note from the estimate's scope."""
        estimate = self.find(estimate_id)
        if not estimate:
            return None
        from .note_generator import generate_overview_note

        overview = generate_overview_note(estimate)
        estimate.overview_text = overview
        self.db.flush()
        return overview

    # ── Helpers ──

    def _full(self, estimate_id) -> Optional[Dict[str, Any]]:
        """The estimate with line items, job members, customer and company."""
        estimate = self.find(estimate_id)
        if not estimate:
            return None
        result = row_dict(estimate)
        result["line_items"] = [row_dict(li) for li in estimate.line_items]
        result["group_members"] = [
            self._member_summary(row)
            for row in self._member_summaries([estimate.group_id or estimate.id])
        ]
        result["client_name"] = estimate.customer.name if estimate.customer else None
        result["company_info"] = self._company_info()
        result["price_book"] = UnitPriceService(self.db).book_summary(PRICE_DOMAIN, estimate)
        result["job"] = self._job_summary(estimate)
        return result

    def _company_info(self) -> Optional[Dict[str, Any]]:
        """The company's details for a PDF header, in the shape the PDFs read."""
        from app.domains.company.models import Company

        company = self.db.query(Company).filter(Company.id == self.company_id).first()
        if not company:
            return None
        street = ", ".join(filter(None, [company.address_line1, company.address_line2]))
        return {
            "name": company.name,
            "address": street,
            "city": company.city,
            "state": company.state,
            "zipcode": company.zipcode,
            "phone": company.phone,
            "email": company.email,
            "website": company.website,
            "license_number": None,
            "logo": company.logo_url or None,
        }
