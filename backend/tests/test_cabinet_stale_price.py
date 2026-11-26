"""Found redrawing a SimpleWorks kitchen by hand: a price made from what has
since changed must not stay "calculated" (it would go out on a PDF or To
estimate with the old total), and an island top left on "Same as perimeter"
is priced in the perimeter's material. On a throwaway SQLite database."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.domains.tools.modules.cabinet_estimate.schemas import (  # noqa: E402
    CabinetBoxCreate,
    CabinetEstimateCreate,
    CabinetEstimateUpdate,
)
from app.domains.tools.modules.cabinet_estimate.service import CabinetEstimateService  # noqa: E402
from tests.cabinet_db import COMPANY_ID, make_session  # noqa: E402


@pytest.fixture
def service(tmp_path):
    s = make_session(tmp_path)
    yield CabinetEstimateService(s, COMPANY_ID)
    s.close()


BOXES = [
    CabinetBoxCreate(code="B30", cab_type="base", width_inches=30, height_inches=34.5),
    CabinetBoxCreate(code="SB36", cab_type="base", width_inches=36, height_inches=34.5,
                     is_specialty=True, specialty_type="sink_base"),
    CabinetBoxCreate(code="W3030", cab_type="wall", width_inches=30, height_inches=30),
    CabinetBoxCreate(code="B36", cab_type="base", location="island", width_inches=36, height_inches=34.5),
]


def kitchen(service, **fields):
    data = dict(
        project_type="insurance", property_address="12 Elm St", zip_code="20850",
        tier="Stock", boxes=BOXES, include_countertop=True, countertop_material="Quartz",
        countertop_sqft=30, island_countertop_sqft=17.4,
    )
    data.update(fields)
    return service.create_estimate(CabinetEstimateCreate(**data))


def calculated(service, **fields):
    est = kitchen(service, **fields)
    out = service.calculate(est["id"])
    assert out["status"] == "calculated"
    return out


def status(service, est):
    return service.get_estimate(est["id"])["status"]


def test_a_new_profit_puts_the_estimate_back_to_draft(service):
    est = calculated(service)
    service.update_estimate(est["id"], CabinetEstimateUpdate(profit_pct=0.1))
    assert status(service, est) == "draft"


def test_a_cabinet_taken_off_puts_the_estimate_back_to_draft(service):
    est = calculated(service)
    service.update_estimate(est["id"], CabinetEstimateUpdate(boxes=BOXES[:-1]))
    assert status(service, est) == "draft"


def test_a_save_of_the_same_scope_or_of_job_details_keeps_it_calculated(service):
    est = calculated(service)
    # The form sends everything back as read (30 for 30.0, boxes in another
    # order), with a new note and claim number: nothing the price is made from
    service.update_estimate(est["id"], CabinetEstimateUpdate(
        tier="Stock", countertop_sqft=30.0, countertop_material="Quartz",
        boxes=list(reversed(BOXES)), notes="Call before 9", claim_number="C-1",
        overview_text="Kitchen", property_address="12 Elm St",
    ))
    assert status(service, est) == "calculated"


def test_a_zip_code_moved_on_one_estimate_puts_the_whole_job_back_to_draft(service):
    est = calculated(service)
    option = service.add_option(est["id"])
    service.calculate(option["id"])
    service.update_estimate(est["id"], CabinetEstimateUpdate(zip_code="22030"))
    assert status(service, est) == "draft"
    assert status(service, option) == "draft"


def test_an_island_top_on_same_as_perimeter_is_the_perimeter_material(service):
    est = calculated(service)
    island_top = next(li for li in est["line_items"] if li["description"].startswith("Island Countertop"))
    perimeter_top = next(li for li in est["line_items"] if li["description"].startswith("Countertop - "))
    assert "Quartz" in island_top["description"]
    assert island_top["unit_price"] == perimeter_top["unit_price"]


def test_an_island_top_given_its_own_material_keeps_it(service):
    est = calculated(service, island_countertop_material="Granite")
    island_top = next(li for li in est["line_items"] if li["description"].startswith("Island Countertop"))
    assert "Granite" in island_top["description"]


def test_an_angled_island_top_on_same_as_perimeter_is_cut_in_the_perimeter_material(service):
    est = calculated(service, angled_joint_count=2)
    cut = next(li for li in est["line_items"] if li["description"].startswith("Countertop Angled Cut"))
    assert cut["description"] == "Countertop Angled Cut - Quartz"


def test_drywall_ticked_with_no_area_says_it_isnt_priced(service):
    est = calculated(service, include_drywall_repair=True)
    assert not any(li["description"].startswith("Drywall") for li in est["line_items"])
    assert any("Drywall Repair is ticked but has no area" in w for w in est["warning_flags"])


def test_drywall_with_an_area_is_priced_without_a_warning(service):
    est = calculated(service, include_drywall_repair=True, drywall_repair_sqft=60)
    assert any(li["description"].startswith("Drywall") for li in est["line_items"])
    assert not any("ticked but has no area" in w for w in est["warning_flags"])
