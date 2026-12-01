"""Tests: App - PDF reader - Value of each biomarker (made-up values, in the layouts of real labs).

- Number and unit in one cell or two, flags between them, glued or not; unit converted with its factor
- A range between number and unit, a number per cell: skipped, if the unit after it is known for the biomarker
- Only a limit ("<0.2") → missing; unknown or missing unit → no factor (doubtful)
- Blood values not read from sections of other fluids; the albumin/creatinine ratio, yes; the first one wins
- White cells: the count if it has a known unit, or if it is its % of the leukocytes; else from the %;
  without leukocytes, a count without unit is doubtful
- An impossible value does not work out its pair, nor impossible leukocytes a count from its %
- Flags or a range after the unit are dropped only if the unit is unknown as written
- Name and value in the same cell: split only if the value has a known unit or is a %
- Vitamin D: the total, or D3 + D2, or D3; urea from urea nitrogen only if urea is missing
- Numbers: comma or point; "7.130" is thousands only if 7.13 is impossible
"""

# Imports
import pytest

from bioage.app.pdf_reader.extract_values import LabValue, extract_values, to_number

LEUKOCYTES = ["Leucocitos (A)", "7.00 103/µl", "(3.9 - 10.2)"]


def value_of(rows: list[list[str]], variable: str) -> tuple[float, float | None] | None:
    found = extract_values(rows).get(variable)
    return (found.number, found.factor) if found else None


@pytest.mark.parametrize(
    "row",
    [
        ["Glucosa (A)", "90", "mg/dl", "(74 - 106)"],
        ["Glucosa basal", "90 mg/dl", "(70 - 110)"],
        ["Glucosa", "90mg/dl"],
        ["Glucosa", "90", "H", "mg/dl"],
        ["Glucosa", "90", "*", "mg/dl", "*", "(70 - 110)"],
        ["S-Glucosa", "90,0", "mg/dL"],
        ["Glucosa", "* 90", "mg/dL", "60 - 100"],
        ["Glucosa basal", "90", "mg/dL", "< 100"],
    ],
)
def test_number_and_unit_in_any_layout(row: list[str]) -> None:
    assert value_of([row], "glucose") == (90, 1)


@pytest.mark.parametrize(
    ("row", "variable", "number"),
    [
        (["Hematíes", "5,5", "4.3", "5.6", "·10^6/µl"], "erythrocytes", 5.5),
        (["GGT", "20,0", "60", "UI/l"], "ggt", 20.0),
        (["GPT (ALT)", "42", ">", "5", "41", "UI/l"], "alt", 42),
    ],
)
def test_unit_after_a_range_in_cells_of_its_own(row: list[str], variable: str, number: float) -> None:
    assert value_of([row], variable) == (number, 1)


def test_unit_after_more_numbers_than_a_range_is_not_taken() -> None:
    assert value_of([["Glucosa", "90", "70", "110", "95", "mg/dl"]], "glucose") == (90, None)


def test_percent_of_another_column_is_not_the_unit_of_a_count() -> None:
    rows = [LEUKOCYTES, ["Neutrófilos", "4.20", "60.0", "%"]]
    assert value_of(rows, "neutrophils") == (4.20, 1)


def test_unit_converted_with_its_factor() -> None:
    number, factor = value_of([["Glucosa", "5,0", "mmol/L"]], "glucose")
    assert (number, round(number * factor)) == (5.0, 90)


def test_only_a_limit_is_missing() -> None:
    assert value_of([["Creatinina", "<0.2", "mg/dl"]], "creatinine") is None


@pytest.mark.parametrize("row", [["Glucosa", "90", "mg/L"], ["Glucosa", "90"], ["Glucosa", "90", "(70 - 110)"]])
def test_unknown_or_missing_unit_has_no_factor(row: list[str]) -> None:
    assert value_of([row], "glucose") == (90, None)


def test_blood_values_not_read_from_other_fluids() -> None:
    rows = [["SISTEMÁTICO DE ORINA"], ["Glucosa", "150", "mg/dl"], ["Cociente albúmina/creatinina", "12", "mg/g"]]
    assert (value_of(rows, "glucose"), value_of(rows, "urine_acr")) == (None, (12, 1))


def test_first_value_wins() -> None:
    assert value_of([["Glucosa", "90", "mg/dl"], ["Glucosa", "120", "mg/dl"]], "glucose") == (90, 1)


def test_count_with_unit() -> None:
    assert value_of([["Linfocitos", "2100", "/µL"]], "lymphocytes") == (2100, 0.001)


def test_count_with_unit_after_percent_and_range_without_brackets() -> None:
    rows = [["Linfocitos:", "34.6 %", "2000 /µl", "1000 - 4500"]]
    assert value_of(rows, "lymphocytes") == (2000, 0.001)


def test_count_without_unit_matching_its_percent() -> None:
    rows = [LEUKOCYTES, ["Linfocitos (A)", "30.0 %", "(20 - 44)", "2.10", "(1.1 - 4.5)"]]
    assert value_of(rows, "lymphocytes") == (2.10, 1)


def test_count_and_percent_both_without_unit() -> None:
    rows = [LEUKOCYTES, ["Neutrófilos", "50.0 (40 - 74)", "3.50 (1.90 - 8.0)"]]
    assert value_of(rows, "neutrophils") == (3.50, 1)


def test_count_and_percent_in_two_rows() -> None:
    rows = [LEUKOCYTES, ["Neutrófilos", "3.6", "x10^3/µL"], ["Neutrófilos %", "50", "%"]]
    assert value_of(rows, "neutrophils") == (3.6, 1)


def test_count_with_unknown_unit_gives_way_to_its_percent() -> None:
    rows = [LEUKOCYTES, ["Neutrófilos", "3.6", "G/L"], ["Neutrófilos %", "50", "%"]]
    assert value_of(rows, "neutrophils") == (3.5, 1)


def test_impossible_value_does_not_work_out_its_pair() -> None:
    rows = [["Hemoglobina", "150", "g/dL"], ["HCM", "30", "pg"]]
    assert value_of(rows, "erythrocytes") is None


def test_count_from_percent() -> None:
    assert value_of([LEUKOCYTES, ["Monocitos %", "8.0"]], "monocytes") == (0.56, 1)


def test_count_without_unit_not_matching_comes_from_its_percent() -> None:
    rows = [LEUKOCYTES, ["Linfocitos", "30.0 %", "2100"]]
    assert value_of(rows, "lymphocytes") == (2.1, 1)


def test_count_without_unit_and_without_leukocytes_is_doubtful() -> None:
    assert value_of([["Linfocitos", "2.10"]], "lymphocytes") == (2.10, None)


@pytest.mark.parametrize(
    ("rows", "expected"),
    [
        ([["Vitamina D total", "30", "ng/ml"], ["25-OH Vitamina D3", "20", "ng/ml"]], 30),
        ([["25-OH Vitamina D3", "20", "ng/ml"], ["25-OH Vitamina D2", "4", "ng/ml"]], 24),
        ([["25-OH Vitamina D3", "50", "nmol/L"]], 20.03),
        ([["25-OH Vitamina D2", "4", "ng/ml"]], None),
    ],
)
def test_vitamin_d(rows: list[list[str]], expected: float | None) -> None:
    found = value_of(rows, "vitamin_d")
    assert (found and round(found[0] * found[1], 2)) == expected


def test_urea_from_urea_nitrogen_only_if_urea_is_missing() -> None:
    nitrogen = ["BUN (Nitrógeno ureico)", "14", "mg/dl"]
    from_nitrogen = value_of([nitrogen], "urea")
    assert (round(from_nitrogen[0]), value_of([["Urea", "40", "mg/dl"], nitrogen], "urea")) == (30, (40, 1))


def test_only_model_values_come_out() -> None:
    rows = [LEUKOCYTES, ["BUN", "14", "mg/dl"], ["Hematocrito", "45", "%"], ["25-OH Vitamina D3", "20", "ng/ml"]]
    assert set(extract_values(rows)) == {"urea", "vitamin_d"}


@pytest.mark.parametrize(
    ("text", "variable", "factor", "number"),
    [
        ("4,5", None, None, 4.5),
        ("4.5", None, None, 4.5),
        ("1.008,95", None, None, 1008.95),
        ("1,008.95", None, None, 1008.95),
        ("1.234.567", None, None, 1234567),
        ("7.130", "leukocytes", 0.001, 7130),
        ("5.250", "erythrocytes", 1, 5.25),
        ("1.500", "glucose", 1, 1.5),
    ],
)
def test_to_number(text: str, variable: str | None, factor: float | None, number: float) -> None:
    assert to_number(text, variable, factor) == number


def test_lab_value_number_uses_its_variable() -> None:
    assert LabValue("leukocytes", "7.130", "/µL", 0.001).number == 7130


@pytest.mark.parametrize(
    ("row", "variable", "number"),
    [
        (["Glucosa 95 mg/dL", "70 - 110"], "glucose", 95),
        (["Glucosa 95", "mg/dL"], "glucose", 95),
        (["Glucosa 95 mg/dL H"], "glucose", 95),
        (["25-OH Vitamina D 30 ng/mL"], "vitamin_d", 30),
        (["Vitamina D 25 OH 30 ng/mL"], "vitamin_d", 30),
    ],
)
def test_name_and_value_in_the_same_cell(row: list[str], variable: str, number: float) -> None:
    assert extract_values([row])[variable].number == number


def test_note_with_numbers_in_the_name_cell_is_not_a_value() -> None:
    assert "glucose" not in extract_values([["Glucosa 70 a 110"]])


def test_limit_with_a_space_in_the_name_cell_is_not_a_value() -> None:
    rows = [["Vitamina D < 20 ng/mL"], ["Vitamina D", "35", "ng/mL"]]
    assert extract_values(rows)["vitamin_d"].number == 35


def test_impossible_leukocytes_do_not_give_counts_from_their_percent() -> None:
    rows = [["Leucocitos", "713", "10^3/µL"], ["Neutrófilos", "60", "%"], ["Linfocitos", "30", "%"]]
    assert {"neutrophils", "lymphocytes"}.isdisjoint(extract_values(rows))


@pytest.mark.parametrize("cell", ["95 mg/dL H", "95 mg/dL *", "95 mg/dL (70-110)", "95 mg/dL H (70 - 110)"])
def test_marks_after_a_unit_are_dropped(cell: str) -> None:
    value = extract_values([["Glucosa", cell]])["glucose"]
    assert (value.number, value.unit, value.factor) == (95, "mg/dL", 1)


@pytest.mark.parametrize(
    ("row", "variable", "unit", "factor"),
    [
        (["Hemoglobina", "150", "g/L"], "hemoglobin", "g/L", 0.1),  # "L" is a unit here, not a flag
        (["Urea", "25 g/24h H"], "urea", "g/24h H", None),  # unknown with or without the flag
    ],
)
def test_units_without_marks_are_not_touched(row: list[str], variable: str, unit: str, factor: float | None) -> None:
    value = extract_values([row])[variable]
    assert (value.unit, value.factor) == (unit, factor)


def test_value_in_a_result_row_under_its_title() -> None:
    rows = [
        ["(LC) GLUCOSA / SUERO"],
        ["Amparado por la acreditación Enac."],
        ["Espectrofotometría Ultravioleta-Visible"],
        ["RESULTADO........................", "85", "mg/dL", "(74-106)"],
    ]
    assert value_of(rows, "glucose") == (85, 1)


def test_result_row_without_a_title_of_the_model_is_not_taken_for_the_one_before() -> None:
    rows = [
        ["(LC) GLUCOSA / SUERO"],
        ["RESULTADO........................", "85", "mg/dL"],
        ["(LC) FERRITINA / SUERO"],
        ["Quimioluminiscencia"],
        ["RESULTADO........................", "138,40", "ng/mL"],
    ]
    assert value_of(rows, "glucose") == (85, 1)


def test_sample_after_a_comma_and_arrows_as_control_characters() -> None:
    rows = [
        ["Glucosa, Suero/Pl", "91", "mg/dL"],
        ["(LC) VITAMINA D 25-OH / SUERO"],
        ["RESULTADO....", "11,46 \x93", "ng/mL"],
    ]
    assert (value_of(rows, "glucose"), value_of(rows, "vitamin_d")) == ((91, 1), (11.46, 1))


def test_value_over_its_name_after_a_mark() -> None:
    rows = [["‡", "92", "mg/dl"], ["Glucosa plasma"], ["‡", ">90", "ml/min/1.73"], ["Filtrado glomerular"]]
    assert value_of(rows, "glucose") == (92, 1)
