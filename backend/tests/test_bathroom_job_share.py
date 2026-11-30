"""Several bathrooms on one job share its whole-job costs.

Each bathroom is its own estimate. The job's bathrooms are the company's
on the same claim number (or, with none, at the same address) that have
been priced. The first one made carries the dumpster, sized for
every bathroom's debris, the permit, the trip and the lead RRP setup; the
others leave them off and name the estimate that has them. Pricing or
deleting one brings the others' job lines in step, never their other
lines. On a throwaway SQLite database (tests/bathroom_db)."""

import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import main  # noqa: E402,F401
from app.domains.tools.modules.bathroom_estimate import calculator  # noqa: E402
from app.domains.tools.modules.bathroom_estimate.calculator import calculate_estimate  # noqa: E402
from app.domains.tools.modules.bathroom_estimate.job_share import JobShare  # noqa: E402
from app.domains.tools.modules.bathroom_estimate.pricing import DEMO_RATES, HIDDEN_COSTS  # noqa: E402
from app.domains.tools.modules.bathroom_estimate.schemas import BathroomEstimateCreate  # noqa: E402
from app.domains.tools.modules.bathroom_estimate.service import BathroomEstimateService  # noqa: E402
from tests.bathroom_db import COMPANY_ID, OTHER_COMPANY_ID, make_session  # noqa: E402


@pytest.fixture(autouse=True)
def no_material_tax(monkeypatch):
    monkeypatch.setattr(calculator, "get_material_tax_loading", lambda *a, **k: 0)


@pytest.fixture
def session(tmp_path):
    s = make_session(tmp_path)
    yield s
    s.close()


@pytest.fixture
def service(session):
    return BathroomEstimateService(session, COMPANY_ID)


@pytest.fixture
def other_company(session):
    return BathroomEstimateService(session, OTHER_COMPANY_ID)


# A full gut of a tub, vanity and toilet: 3.5 CY of debris
GUT = dict(replace_tub=True, replace_vanity=True, replace_toilet=True,
           bathtub_spec={"type": "alcove", "material": "acrylic"})


_made = []


def bathroom(service, designation, address="12 Elm St", **fields):
    created = service.create_estimate(BathroomEstimateCreate(
        property_address=address, city="Rockville", state="MD", zip_code="20850",
        designation=designation, bath_function="full", length_ft=8, width_ft=5, height_ft=8,
        **{**GUT, **fields},
    ))
    # Made a minute apart (SQLite keeps whole seconds)
    _made.append(created["id"])
    est = service.find(created["id"])
    est.created_at = datetime(2026, 1, 1) + timedelta(minutes=len(_made))
    service.db.flush()
    return created


def lines(estimate):
    return {li["description"]: li for li in estimate["line_items"]}


def dumpster(estimate):
    found = [li for li in estimate["line_items"] if li["description"].startswith("Dumpster rental")]
    return found[0] if found else None


def elsewhere(estimate):
    found = [li for li in estimate["line_items"] if " - on the " in li["description"]]
    return found[0] if found else None


# ── The calculator, given the job ──

def test_one_bathroom_prices_as_before(service):
    est = service.find(bathroom(service, "hall")["id"])
    assert calculate_estimate(est, job=None)["line_items"] == calculate_estimate(est)["line_items"]
    assert calculate_estimate(est)["job_inputs"]["debris_cy"] == 3.5


def test_the_carrier_sizes_one_dumpster_for_every_bathroom(service):
    est = service.find(bathroom(service, "master")["id"])
    job = JobShare(carries=True, carrier_name="Master Bathroom", bathrooms=2,
                   others=[{"name": "Hall Bathroom", "debris_cy": 6.0}])
    items = {li["description"]: li for li in calculate_estimate(est, job=job)["line_items"]}
    line = items["Dumpster rental (15yard, 9.5 CY est.)"]
    assert line["total"] == DEMO_RATES["dumpster_15yard"] + DEMO_RATES["dump_tip_fee"]
    assert "this bathroom 3.5 CY + Hall Bathroom 6.0 CY" in line["notes"]


def test_the_others_name_the_estimate_that_has_the_job_costs(service):
    est = service.find(bathroom(
        service, "hall", year_built=1960, hidden_costs={"mobilization": True, "permit": True})["id"])
    job = JobShare(carries=False, carrier_name="Master Bathroom", bathrooms=2,
                   others=[{"name": "Master Bathroom", "debris_cy": 3.5}])
    items = calculate_estimate(est, job=job)["line_items"]
    names = [li["description"] for li in items if " - on the " not in li["description"]]
    assert not any(n.startswith(("Dumpster", "Debris disposal", "Mobilization", "Lead paint")) for n in names)
    line = next(li for li in items if " - on the " in li["description"])
    assert line["description"].startswith("Dumpster, lead RRP, mobilization")
    assert line["description"].endswith(" - on the Master Bathroom estimate")
    assert line["total"] == 0


def test_the_carrier_has_what_any_bathroom_needs(service):
    est = service.find(bathroom(service, "master")["id"])
    job = JobShare(carries=True, carrier_name="Master Bathroom", bathrooms=2,
                   others=[{"name": "Hall Bathroom", "debris_cy": 1.0, "mobilization": True, "lead_rrp": True}])
    items = {li["description"]: li for li in calculate_estimate(est, job=job)["line_items"]}
    assert items["Mobilization / setup"]["unit_price"] == pytest.approx(HIDDEN_COSTS["mobilization"], rel=0.5)
    assert "Whole job (2 bathrooms)" in items["Mobilization / setup"]["notes"]
    assert "Lead paint RRP compliance (pre-1978)" in items


def test_small_jobs_keep_bagging_their_own(service):
    est = service.find(bathroom(
        service, "powder", replace_tub=False, replace_vanity=False, bathtub_spec=None)["id"])
    job = JobShare(carries=False, carrier_name="Master Bathroom", bathrooms=2,
                   others=[{"name": "Master Bathroom", "debris_cy": 0.5}])
    names = [li["description"] for li in calculate_estimate(est, job=job)["line_items"]]
    assert any(n.startswith("Debris disposal (") for n in names)
    assert not any(" - on the " in n for n in names)


# ── Kept in step on the job ──

def test_pricing_a_second_bathroom_moves_the_job_costs_onto_the_first(service):
    master = bathroom(service, "master")
    hall = bathroom(service, "hall")
    priced = service.calculate(master["id"])
    assert dumpster(priced)["description"] == "Dumpster rental (10yard, 3.5 CY est.)"
    assert priced["job_updated"] == []

    hall_priced = service.calculate(hall["id"])
    assert dumpster(hall_priced) is None
    assert elsewhere(hall_priced)["description"] == "Dumpster - on the Master Bathroom estimate"
    assert hall_priced["job_updated"] == ["Master Bathroom"]

    master_now = service.get_estimate(master["id"])
    assert dumpster(master_now)["description"] == "Dumpster rental (10yard, 7.0 CY est.)"
    assert "Hall Bathroom 3.5 CY" in dumpster(master_now)["notes"]
    assert master_now["total"] == pytest.approx(sum(li["total"] for li in master_now["line_items"]))
    assert any("Job costs moved" in (h.get("change_description") or "") for h in service.get_history(master["id"]))


def test_a_line_edited_by_hand_stays_when_the_job_costs_move(service):
    master = bathroom(service, "master")
    hall = bathroom(service, "hall")
    priced = service.calculate(master["id"])
    first = priced["line_items"][0]
    service.update_line_item(master["id"], first["id"], {"description": "Demo - by hand", "unit_price": 999})

    service.calculate(hall["id"])
    after = lines(service.get_estimate(master["id"]))
    assert after["Demo - by hand"]["unit_price"] == 999
    assert "Dumpster rental (10yard, 7.0 CY est.)" in after


def test_the_first_bathroom_made_carries_once_priced(service):
    master = bathroom(service, "master")
    hall = bathroom(service, "hall")
    # Not priced yet, the master isn't on the job: the hall has its own dumpster
    assert dumpster(service.calculate(hall["id"]))["description"] == "Dumpster rental (10yard, 3.5 CY est.)"

    priced = service.calculate(master["id"])
    assert dumpster(priced)["description"] == "Dumpster rental (10yard, 7.0 CY est.)"
    assert priced["job_updated"] == ["Hall Bathroom"]
    assert elsewhere(service.get_estimate(hall["id"])) is not None


def test_deleting_the_carrier_hands_the_job_costs_on(service):
    master = bathroom(service, "master")
    hall = bathroom(service, "hall")
    service.calculate(master["id"])
    service.calculate(hall["id"])

    service.delete_estimate(master["id"], whole_group=True)
    hall_now = service.get_estimate(hall["id"])
    assert dumpster(hall_now)["description"] == "Dumpster rental (10yard, 3.5 CY est.)"
    assert elsewhere(hall_now) is None


def test_another_address_is_another_job(service):
    master = bathroom(service, "master")
    other = bathroom(service, "hall", address="40 Oak Ave")
    service.calculate(master["id"])
    priced = service.calculate(other["id"])
    assert dumpster(priced)["description"] == "Dumpster rental (10yard, 3.5 CY est.)"
    assert priced["job_updated"] == []


def test_two_bathrooms_of_a_name_are_told_apart(service):
    first = bathroom(service, "hall")
    second = bathroom(service, "hall")
    service.calculate(first["id"])
    priced = service.calculate(second["id"])
    assert elsewhere(priced)["description"] == "Dumpster - on the Hall Bathroom estimate"
    assert "Hall Bathroom 2 3.5 CY" in dumpster(service.get_estimate(first["id"]))["notes"]


def test_a_bathroom_priced_on_its_own_keeps_its_costs_and_stays_off_the_job(service):
    master = bathroom(service, "master")
    second_try = bathroom(service, "master", hidden_costs={"price_alone": True})
    service.calculate(master["id"])
    priced = service.calculate(second_try["id"])
    assert dumpster(priced)["description"] == "Dumpster rental (10yard, 3.5 CY est.)"
    assert priced["job"] is None and priced["job_updated"] == []
    assert dumpster(service.get_estimate(master["id"]))["description"] == "Dumpster rental (10yard, 3.5 CY est.)"


def test_the_page_is_told_the_jobs_bathrooms(service):
    master = bathroom(service, "master")
    hall = bathroom(service, "hall")
    service.calculate(master["id"])
    assert service.get_estimate(master["id"])["job"] is None
    assert service.calculate(hall["id"])["job"] == {
        "bathrooms": ["Master Bathroom", "Hall Bathroom"], "this": "Hall Bathroom",
        "carrier": "Master Bathroom", "carries": False,
    }
    assert service.get_estimate(master["id"])["job"]["carries"] is True


# ── Switching between the job's bathrooms, adding one ──

def test_a_bathroom_added_on_the_job_takes_the_houses_facts(service):
    master = bathroom(service, "master", year_built=1985)
    hall = service.add_bathroom(master["id"], "hall")
    assert hall["group_id"] != master["group_id"]
    assert hall["designation"] == "hall" and hall["kind"] == "restore"
    for field in ("property_address", "city", "state", "zip_code", "year_built"):
        assert hall[field] == master[field]
    # Its scope is its own
    assert not hall["replace_tub"]

    rows = service.get_job_bathrooms(hall["id"])
    assert [(r["name"], r["current"]) for r in rows] == [("Master Bathroom", False), ("Hall Bathroom", True)]
    assert rows[0]["estimate_id"] == master["id"]


def test_a_bathroom_needs_a_claim_or_an_address_to_join(service):
    lone = service.create_estimate(BathroomEstimateCreate(designation="hall"))
    with pytest.raises(ValueError):
        service.add_bathroom(lone["id"], "master")
    assert [r["name"] for r in service.get_job_bathrooms(lone["id"])] == ["Hall Bathroom"]


def test_the_houses_facts_changed_on_one_bathroom_change_on_all(service):
    from app.domains.tools.modules.bathroom_estimate.schemas import BathroomEstimateUpdate
    master = bathroom(service, "master")
    hall = service.add_bathroom(master["id"], "hall")
    service.update_estimate(master["id"], BathroomEstimateUpdate(
        property_address="12 Elm Street", year_built=1960, designation="master", length_ft=9,
    ))
    hall_now = service.get_estimate(hall["id"])
    assert hall_now["property_address"] == "12 Elm Street" and hall_now["year_built"] == 1960
    # One bathroom's own facts stay its own
    assert hall_now["designation"] == "hall" and hall_now["length_ft"] != 9
    assert [r["name"] for r in service.get_job_bathrooms(hall["id"])] == ["Master Bathroom", "Hall Bathroom"]


def test_a_save_that_changes_nothing_of_the_house_leaves_the_others(service):
    from app.domains.tools.modules.bathroom_estimate.schemas import BathroomEstimateUpdate
    master = bathroom(service, "master")
    hall = service.add_bathroom(master["id"], "hall")
    service.update_estimate(hall["id"], BathroomEstimateUpdate(city="Gaithersburg"))
    # The master's form sends its (old) city back with everything else
    service.update_estimate(master["id"], BathroomEstimateUpdate(city="Gaithersburg", length_ft=10))
    assert service.get_estimate(hall["id"])["city"] == "Gaithersburg"
    assert service.get_estimate(master["id"])["city"] == "Gaithersburg"


def test_a_bathroom_priced_on_its_own_keeps_its_own_facts(service):
    from app.domains.tools.modules.bathroom_estimate.schemas import BathroomEstimateUpdate
    master = bathroom(service, "master")
    copy = bathroom(service, "master", hidden_costs={"price_alone": True})
    service.update_estimate(master["id"], BathroomEstimateUpdate(year_built=1950))
    assert service.get_estimate(copy["id"])["year_built"] is None
    assert [r["alone"] for r in service.get_job_bathrooms(master["id"])] == [False, True]


# ── A PDF of the job's bathrooms: every one, or one priced on its own ──

def ids(estimates):
    return [e["id"] for e in estimates]


def test_a_pdf_of_every_bathroom_shows_each_as_its_page_does(service):
    master = bathroom(service, "master")
    hall = bathroom(service, "hall")
    service.calculate(master["id"])
    service.calculate(hall["id"])

    picked = service.pdf_bathrooms(hall["id"], [hall["id"], master["id"]])
    # The first made first, whatever order they were picked in
    assert ids(picked["estimates"]) == [master["id"], hall["id"]]
    assert [e["bathroom_name"] for e in picked["estimates"]] == ["Master Bathroom", "Hall Bathroom"]
    assert picked["carrier"] == "Master Bathroom"
    for e in picked["estimates"]:
        stored = service.get_estimate(e["id"])
        assert e["line_items"] == stored["line_items"] and e["total"] == stored["total"]


def test_one_bathroom_on_its_own_pays_its_own_job_costs(service):
    master = bathroom(service, "master")
    hall = bathroom(service, "hall")
    service.calculate(master["id"])
    service.calculate(hall["id"])
    hall_stored = service.get_estimate(hall["id"])
    master_stored = service.get_estimate(master["id"])

    alone = service.pdf_bathrooms(hall["id"], [hall["id"]])
    assert alone["carrier"] is None
    hall_alone = alone["estimates"][0]
    assert dumpster(hall_alone)["description"] == "Dumpster rental (10yard, 3.5 CY est.)"
    assert elsewhere(hall_alone) is None
    assert hall_alone["total"] == pytest.approx(hall_stored["total"] + dumpster(hall_alone)["total"])
    assert hall_alone["total"] == pytest.approx(sum(li["total"] for li in hall_alone["line_items"]))

    # The carrier on its own: its dumpster sized for its own debris only
    master_alone = service.pdf_bathrooms(hall["id"], [master["id"]])["estimates"][0]
    assert dumpster(master_alone)["description"] == "Dumpster rental (10yard, 3.5 CY est.)"
    assert "whole job" not in (dumpster(master_alone)["notes"] or "")

    # Nothing saved
    assert service.get_estimate(hall["id"])["line_items"] == hall_stored["line_items"]
    assert service.get_estimate(master["id"])["line_items"] == master_stored["line_items"]


def test_a_line_edited_by_hand_stays_in_a_bathroom_priced_on_its_own(service):
    master = bathroom(service, "master")
    hall = bathroom(service, "hall")
    service.calculate(master["id"])
    priced = service.calculate(hall["id"])
    first = next(li for li in priced["line_items"] if " - on the " not in li["description"])
    service.update_line_item(hall["id"], first["id"], {"description": "Demo - by hand", "unit_price": 999})

    hall_alone = service.pdf_bathrooms(hall["id"], [hall["id"]])["estimates"][0]
    assert lines(hall_alone)["Demo - by hand"]["unit_price"] == 999
    assert dumpster(hall_alone) is not None


def test_some_of_the_bathrooms_share_the_job_costs_among_themselves(service):
    master = bathroom(service, "master")
    hall = bathroom(service, "hall")
    powder = bathroom(service, "powder")
    for b in (master, hall, powder):
        service.calculate(b["id"])

    picked = service.pdf_bathrooms(master["id"], [powder["id"], hall["id"]])
    assert picked["carrier"] == "Hall Bathroom"
    hall_pdf, powder_pdf = picked["estimates"]
    assert dumpster(hall_pdf)["description"] == "Dumpster rental (10yard, 7.0 CY est.)"
    assert "Powder Room 3.5 CY" in dumpster(hall_pdf)["notes"]
    assert elsewhere(powder_pdf)["description"] == "Dumpster - on the Hall Bathroom estimate"


def test_an_option_can_stand_for_its_bathroom(service):
    master = bathroom(service, "master")
    hall = bathroom(service, "hall")
    service.calculate(master["id"])
    service.calculate(hall["id"])
    option = service.add_option(master["id"])
    service.calculate(option["id"])

    picked = service.pdf_bathrooms(hall["id"], [option["id"], hall["id"]])
    assert ids(picked["estimates"]) == [option["id"], hall["id"]]
    assert picked["estimates"][0]["kind"] == "option"

    rows = service.get_job_bathrooms(hall["id"])
    assert [(e["kind"], e["calculated"]) for e in rows[0]["estimates"]] == [("restore", True), ("option", True)]
    assert [e["id"] for e in rows[1]["estimates"]] == [hall["id"]]


def test_a_pdf_takes_one_priced_estimate_of_each_of_this_jobs_bathrooms(service):
    master = bathroom(service, "master")
    hall = bathroom(service, "hall")
    unpriced = bathroom(service, "powder")
    elsewhere_job = bathroom(service, "hall", address="40 Oak Ave")
    for b in (master, hall, elsewhere_job):
        service.calculate(b["id"])
    option = service.add_option(master["id"])
    service.calculate(option["id"])

    for picks in ([], [master["id"], option["id"]], [unpriced["id"]], [master["id"], elsewhere_job["id"]]):
        with pytest.raises(ValueError):
            service.pdf_bathrooms(master["id"], picks)


def test_the_job_pdf_has_each_bathroom_and_the_job_total(service):
    from io import BytesIO

    from pypdf import PdfReader

    from app.domains.tools.modules.bathroom_estimate.export_service import BathroomExportService

    master = bathroom(service, "master")
    hall = bathroom(service, "hall")
    service.calculate(master["id"])
    service.calculate(hall["id"])
    picked = service.pdf_bathrooms(master["id"], [master["id"], hall["id"]])

    pdf = BathroomExportService().generate_job_pdf(picked["estimates"], carrier=picked["carrier"])
    pages = [p.extract_text() for p in PdfReader(BytesIO(pdf.getvalue())).pages]
    text = "\n".join(pages)
    total = sum(e["total"] for e in picked["estimates"])
    assert "2 Bathrooms" in pages[0] and f"${total:,.2f}" in pages[0]
    assert "priced once, on the Master Bathroom" in pages[0]
    # Each bathroom starts its own page (under the page header: quote #, address)
    # (the header reads out as one line or two, by the PDF reader)
    starts = [line for p in pages[1:] for line in p.splitlines()[1:3]]
    assert "Master Bathroom" in starts and "Hall Bathroom" in starts
    assert text.count("BATHROOM TOTAL") == 2
    # The terms and the signature once, the payment schedule on the job total
    assert text.count("Customer Signature") == 1 and text.count("Payment Schedule") == 1
    assert f"${round(total * 0.33, 2):,.2f}" in text


def test_a_bathroom_named_by_hand_is_that_on_the_job(service):
    master = bathroom(service, "master")
    service.add_bathroom(master["id"], "Kids bath")
    service.add_bathroom(master["id"], "Kids bath")
    assert [r["name"] for r in service.get_job_bathrooms(master["id"])] == [
        "Master Bathroom", "Kids bath", "Kids bath 2",
    ]


# ── Scopit: the claim number, and only this company's ──

def test_one_claim_number_is_one_job_whatever_the_address(service):
    master = bathroom(service, "master", claim_number="CLM-77")
    hall = bathroom(service, "hall", address="12 Elm Street, Unit B", claim_number=" clm-77 ")
    service.calculate(master["id"])
    priced = service.calculate(hall["id"])
    assert elsewhere(priced)["description"] == "Dumpster - on the Master Bathroom estimate"
    # The same address with another claim is another job
    other_claim = bathroom(service, "powder", claim_number="CLM-88")
    assert dumpster(service.calculate(other_claim["id"]))["description"] == "Dumpster rental (10yard, 3.5 CY est.)"


def test_a_bathroom_added_on_a_claim_takes_its_customer_and_claim_number(service, session):
    from app.domains.customer.models import Customer
    customer = Customer(company_id=COMPANY_ID, name="Pat Doe")
    session.add(customer)
    session.flush()
    master = bathroom(service, "master", claim_number="CLM-9", customer_id=str(customer.id))
    hall = service.add_bathroom(master["id"], "  Basement   bath ")
    assert hall["claim_number"] == "CLM-9" and hall["customer_id"] == str(customer.id)
    assert hall["designation"] == "Basement bath"
    assert [r["name"] for r in service.get_job_bathrooms(master["id"])] == ["Master Bathroom", "Basement bath"]


def test_another_companys_bathroom_at_the_address_is_never_on_the_job(service, other_company):
    master = bathroom(service, "master")
    theirs = other_company.create_estimate(BathroomEstimateCreate(
        property_address="12 Elm St", city="Rockville", state="MD", zip_code="20850",
        designation="hall", bath_function="full", length_ft=8, width_ft=5, height_ft=8, **GUT,
    ))
    other_company.calculate(theirs["id"])
    priced = service.calculate(master["id"])
    assert dumpster(priced)["description"] == "Dumpster rental (10yard, 3.5 CY est.)"
    assert [r["name"] for r in service.get_job_bathrooms(master["id"])] == ["Master Bathroom"]
    with pytest.raises(ValueError):
        service.pdf_bathrooms(master["id"], [theirs["id"]])


# ── A copy, and a price made from what has since changed ──

def test_a_copy_at_the_address_is_another_bathroom_and_pays_no_second_dumpster(service):
    master = bathroom(service, "master", year_built=1960)
    service.calculate(master["id"])
    copy = service.clone_estimate(master["id"])

    assert dumpster(copy) is None
    assert not any("RRP compliance" in li["description"] for li in copy["line_items"])
    assert copy["total"] == pytest.approx(sum(li["total"] for li in copy["line_items"]))
    # A copy starts on today's prices; calculated, it names the carrier
    assert copy["price_book"] is None
    assert elsewhere(service.calculate(copy["id"]))["description"].startswith("Dumpster")
    master_now = service.get_estimate(master["id"])
    assert dumpster(master_now)["description"] == "Dumpster rental (10yard, 7.0 CY est.)"
    assert sum(1 for li in master_now["line_items"] if "RRP compliance" in li["description"]) == 1


def test_a_house_fact_the_price_is_made_from_puts_every_bathroom_back_to_draft(service):
    from app.domains.tools.modules.bathroom_estimate.schemas import BathroomEstimateUpdate
    master = bathroom(service, "master")
    hall = service.add_bathroom(master["id"], "hall")
    service.calculate(master["id"])
    service.calculate(hall["id"])

    # Built before 1978: the job needs lead RRP, which neither price has yet
    service.update_estimate(hall["id"], BathroomEstimateUpdate(year_built=1975))
    assert service.get_estimate(hall["id"])["status"] == "draft"
    assert service.get_estimate(master["id"])["status"] == "draft"

    repriced = service.calculate(master["id"])
    assert repriced["status"] == "calculated"
    assert any("RRP compliance" in li["description"] for li in repriced["line_items"])


def test_a_scope_change_puts_the_estimate_back_to_draft(service):
    from app.domains.tools.modules.bathroom_estimate.schemas import BathroomEstimateUpdate
    master = bathroom(service, "master")
    service.calculate(master["id"])
    service.update_estimate(master["id"], BathroomEstimateUpdate(
        walls_spec={"wall_finish": "paint", "paint_ceiling": True},
    ))
    assert service.get_estimate(master["id"])["status"] == "draft"


def test_a_save_of_the_same_scope_or_of_job_details_keeps_it_calculated(service):
    from app.domains.tools.modules.bathroom_estimate.schemas import BathroomEstimateUpdate
    master = bathroom(service, "master")
    hall = service.add_bathroom(master["id"], "hall")
    service.calculate(master["id"])
    service.calculate(hall["id"])
    saved = service.get_estimate(master["id"])

    # The form sends everything back as read (8 for 8.0, a spec's empty keys
    # left out), with a new note and city: nothing the price is made from
    service.update_estimate(master["id"], BathroomEstimateUpdate(
        length_ft=8, width_ft=5.0, replace_tub=True, year_built=None,
        bathtub_spec={**{k: v for k, v in saved["bathtub_spec"].items() if v is not None}},
        notes="Customer prefers mornings", city="Gaithersburg", designation="master",
    ))
    assert service.get_estimate(master["id"])["status"] == "calculated"
    assert service.get_estimate(hall["id"])["status"] == "calculated"
