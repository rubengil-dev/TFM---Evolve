"""Tests: App - Unit of a lab value → factor to the unit of the model.

- Every factor, checked against a known clinical equivalence (not against the table itself)
- Units as Rubén's PDFs write them, superscripts lost in the PDF included
- The many spellings of one unit give the same factor
- A unit not known for its variable gives None: never a guess
"""

# Imports
import pytest

from bioage.app.pdf_reader.convert_units import normalize_unit, unit_factor

# fmt: off
EQUIVALENCES = [
    # variable               lab value   lab unit       value in the unit of the model
    ("glucose",              5.55,       "mmol/L",      100),
    ("glucose",              1.0,        "g/L",         100),
    ("creatinine",           88.4,       "µmol/L",      1.0),
    ("creatinine",           0.0884,     "mmol/L",      1.0),
    ("creatinine",           10,         "mg/L",        1.0),
    ("urea",                 5.0,        "mmol/L",      30.0),
    ("urea",                 0.3,        "g/L",         30.0),
    ("urea_nitrogen",        5.0,        "mmol/L",      14.0),
    ("uric_acid",            357,        "µmol/L",      6.0),
    ("uric_acid",            0.357,      "mmol/L",      6.0),
    ("uric_acid",            60,         "mg/L",        6.0),
    ("hdl",                  1.29,       "mmol/L",      50),
    ("hdl",                  0.5,        "g/L",         50),
    ("phosphorus",           1.0,        "mmol/L",      3.1),
    ("phosphorus",           31,         "mg/L",        3.1),
    ("vitamin_d",            75,         "nmol/L",      30),
    ("vitamin_d3",           75,         "nmol/L",      30),
    ("vitamin_d2",           75,         "nmol/L",      31),
    ("vitamin_d",            30,         "µg/L",        30),
    ("hemoglobin",           9.0,        "mmol/L",      14.5),
    ("hemoglobin",           145,        "g/L",         14.5),
    ("mchc",                 340,        "g/L",         34),
    ("mchc",                 34,         "%",           34),
    ("albumin",              40,         "g/L",         4.0),
    ("alt",                  0.5,        "µkat/L",      30),
    ("ast",                  30,         "mU/mL",       30),
    ("ggt",                  0.5,        "µkat/L",      30),
    ("alkaline_phosphatase", 1.5,        "µkat/L",      90),
    ("ldh",                  3.0,        "µkat/L",      180),
    ("urine_acr",            3.0,        "mg/mmol",     26.5),
    ("urine_acr",            30,         "µg/mg",       30),
    ("erythrocytes",         5_000_000,  "/µL",         5.0),
    ("erythrocytes",         5.0,        "x10^12/L",    5.0),
    ("leukocytes",           7130,       "/mm3",        7.13),
    ("leukocytes",           7.13,       "x10^9/L",     7.13),
    ("neutrophils",          4360,       "células/µL",  4.36),
    ("lymphocytes",          1.97,       "10E9/L",      1.97),
    ("monocytes",            490,        "cel/µL",      0.49),
    ("sodium",               140,        "mEq/L",       140),
    ("potassium",            4.4,        "mmol/L",      4.4),
    ("chloride",             103,        "mEq/l",       103),
]

SPELLINGS = [
    # variable           spellings of the same unit
    ("leukocytes",       ["103/µl", "10^3 /µL", "10³/µL", "x10³/µL", "x10^3/uL", "10e3/µl", "x10E3/µL", "10*3/uL",
                          "10^3/mm3", "miles/mm3", "miles/µL", "10^3 cel/µL", "K/µL", "mil/mm³", "10**3/µL",
                          "x 10³ µl", "·10³/µl"]),
    ("erythrocytes",     ["106/µl", "10^6 /µL", "10⁶/µL", "x10^6/µL", "10e6/µl", "millones/mm3", "mill/µL",
                          "10^6/mm³",
                          "x 10^6 µl", "·10^6/µl", "x 10\\S\\6 µl"]),
    ("glucose",          ["mg/dl", "mg/dL", "MG/DL", "mg/ dl", "mg/dl."]),
    ("ast",              ["U/L", "UI/l", "UI/L", "IU/L", "u/l", "U/l", "U/L a 37 ºC", "UI/l a 37ºC"]),
    ("sodium",           ["mEq/l", "mEq/L", "mmol/L", "mmol/l", "MEQ/L"]),
    ("vitamin_d",        ["ng/ml", "ng/mL", "µg/L", "mcg/L", "ug/l", "μg/L"]),
    ("urine_acr",        ["mg/g", "mg/g creat.", "mg/g creatinina", "mg/gCr", "µg/mg"]),
]

UNKNOWN = [
    ("glucose",          "%"),
    ("glucose",          "mg/L"),
    ("leukocytes",       "%"),
    ("neutrophils",      "%"),
    ("sodium",           "mg/dL"),
    ("vitamin_d",        "pg/mL"),
    ("creatinine",       "mmol/mol"),
    ("hemoglobin",       "%"),
    ("urine_acr",        "mg/L"),
    ("ast",              "UI/mL"),
    ("glucose",          ""),
]
# fmt: on


@pytest.mark.parametrize(("variable", "value", "unit", "expected"), EQUIVALENCES)
def test_factor_matches_known_equivalence(variable: str, value: float, unit: str, expected: float) -> None:
    factor = unit_factor(variable, unit)
    assert factor is not None
    assert value * factor == pytest.approx(expected, rel=0.01)


@pytest.mark.parametrize(("variable", "spellings"), SPELLINGS)
def test_spellings_of_one_unit_give_one_factor(variable: str, spellings: list[str]) -> None:
    factors = {unit_factor(variable, spelling) for spelling in spellings}
    assert factors == {1}


@pytest.mark.parametrize(("variable", "unit"), UNKNOWN)
def test_unknown_unit_gives_no_factor(variable: str, unit: str) -> None:
    assert unit_factor(variable, unit) is None


@pytest.mark.parametrize(("unit", "normalized"), [("x10³ /µL", "10^3/ul"), ("103/µl", "10^3/ul"), ("UI/L", "u/l")])
def test_normalize_unit(unit: str, normalized: str) -> None:
    assert normalize_unit(unit) == normalized
