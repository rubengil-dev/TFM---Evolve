"""Tests: App - PDF reader - Missing values worked out from their pair (a made-up person whose indices agree).

- Each formula gives the value the person has; a value worked out can give another one
- A value found is never replaced; an impossible estimate or a source at zero gives nothing
- From a PDF: the support values work out a missing one and do not come out themselves
"""

# Imports
import pytest

from bioage.app.pdf_reader.estimate_missing import estimate_missing
from bioage.app.pdf_reader.extract_values import extract_values

# Hemoglobin 15 g/dL, hematocrit 45 %, MCV 90 fL, MCH 30 pg → erythrocytes 5, MCHC 33.33
PERSON = {"hemoglobin": 15, "hematocrit": 45, "mcv": 90, "mch": 30, "erythrocytes": 5, "mchc": 100 / 3}


@pytest.mark.parametrize(
    ("target", "sources"),
    [
        ("hemoglobin", ["mchc", "hematocrit"]),
        ("hemoglobin", ["mch", "erythrocytes"]),
        ("erythrocytes", ["hematocrit", "mcv"]),
        ("erythrocytes", ["hemoglobin", "mch"]),
        ("mchc", ["hemoglobin", "hematocrit"]),
        ("mchc", ["mch", "mcv"]),
    ],
)
def test_blood_count_formulas(target: str, sources: list[str]) -> None:
    assert estimate_missing({source: PERSON[source] for source in sources})[target] == pytest.approx(PERSON[target])


@pytest.mark.parametrize(
    ("values", "target", "expected"),
    [
        ({"total_cholesterol": 200, "non_hdl": 150}, "hdl", 50),
        ({"total_protein": 7.0, "globulin": 2.8}, "albumin", 4.2),
    ],
)
def test_subtractions(values: dict[str, float], target: str, expected: float) -> None:
    assert estimate_missing(values)[target] == pytest.approx(expected)


def test_one_estimate_gives_another() -> None:
    found = estimate_missing({"mchc": PERSON["mchc"], "hematocrit": 45, "mch": 30})
    assert (found["hemoglobin"], found["erythrocytes"]) == (pytest.approx(15), pytest.approx(5))


def test_value_found_is_not_replaced() -> None:
    assert estimate_missing({"hemoglobin": 12, "mchc": PERSON["mchc"], "hematocrit": 45})["hemoglobin"] == 12


@pytest.mark.parametrize("values", [{"total_cholesterol": 150, "non_hdl": 149}, {"hematocrit": 0, "mcv": 90}])
def test_impossible_estimate_or_zero_gives_nothing(values: dict[str, float]) -> None:
    assert estimate_missing(values) == values


def test_support_values_of_a_pdf_work_out_a_missing_one() -> None:
    rows = [["Hematocrito", "45", "%"], ["CHCM", "33.3", "g/dL"], ["Colesterol total", "200", "mg/dL"]]
    values = extract_values(rows)
    assert set(values) == {"hemoglobin", "mchc"}
    assert values["hemoglobin"].number == pytest.approx(14.985, abs=0.01)
