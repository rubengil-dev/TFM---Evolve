"""Tests: App - Functions shared within the app.

- BMI from kilos and centimetres
- Routine values missing and Extras known, ignoring the rest
- Most missing in a mode: from the bundle of its level
"""

# Imports
import pytest

from bioage.app.utils import bmi, extras_known, max_missing, routine_missing


def test_bmi_from_kilos_and_centimetres() -> None:
    assert bmi(80, 175) == pytest.approx(26.12, abs=0.01)


def test_routine_missing_and_extras_known() -> None:
    assert routine_missing(set()) == 15
    assert routine_missing({"glucose", "hdl", "ggt", "bmi"}) == 13
    assert extras_known({"glucose", "ggt", "vitamin_d"}) == 2


def test_max_missing_comes_from_the_level_of_the_mode() -> None:
    bundles = {
        "routine": {"margin": {"routine_missing": [0, 1, 2]}},
        "questionnaire": {"margin": {"routine_missing": [0]}},
    }
    assert max_missing(bundles, "quick") == 2
    assert max_missing(bundles, "full") == 0
