"""A bathroom's name: a listed type, or a name typed in.

The bathroom type (designation) is a listed one (master, hall, powder,
three quarter, jack & jill) or a name typed in ("Basement bath"). A listed
type keeps its name ("Master Bathroom") and its label on description lines
("Master"); a typed name shows as typed everywhere: the job's bathrooms, the
PDF, the estimate's notes. (MJ's rebuild estimate, which also shows it,
isn't in Scopit.)"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import main  # noqa: E402,F401
from app.domains.tools.modules.bathroom_estimate.export_service import _bath_desc  # noqa: E402
from app.domains.tools.modules.bathroom_estimate.job_share import bathroom_name, bathroom_type_label  # noqa: E402


def test_a_listed_type_keeps_its_name_and_label():
    assert bathroom_name("master") == "Master Bathroom"
    assert bathroom_name("powder") == "Powder Room"
    assert bathroom_type_label("three_quarter") == "Three Quarter"
    assert bathroom_name(None) == "Bathroom" and bathroom_type_label(None) == ""


def test_a_typed_name_shows_as_typed():
    assert bathroom_name("Basement bath") == "Basement bath"
    assert bathroom_type_label("Basement bath") == "Basement bath"
    # Spaces tidied, the words left alone (no "2Nd Floor")
    assert bathroom_name("  2nd floor   bath ") == "2nd floor bath"


def test_the_pdf_shows_a_typed_name():
    assert _bath_desc({"designation": "Basement bath", "bath_function": "full"}) == "Basement bath - Full"
    assert _bath_desc({"designation": "master", "bath_function": "half"}) == "Master - Half"
