"""Tests: App - PDF reader - Age, sex and date of the blood test (made-up people).

- Age written wins, unless it is a range of a note ("según edad: 18 a 65 años"); else from the birth date
  to the date of the test, birthdays counted
- Without the date of the test there is no age (today is not that day); emission and print dates do not count
- Date of the test by priority: extraction, then registration, then a plain "Fecha"
- Dates day-month-year or year-month-day, with numbers, Spanish month names or words, and years of two digits
- Sex written as a word or a letter; "M" (mujer or masculino) is not clear; a label without a sex is skipped;
  a note that names both sexes is not the sex
"""

# Imports
from datetime import date

import pytest

from bioage.app.pdf_reader.read_patient import Patient, read_patient, to_date

BIRTH = ["Fecha de nacimiento: 15/06/1980"]


@pytest.mark.parametrize(
    ("row", "age"),
    [
        (["Fecha de nacimiento (edad): 12/08/1966 (60 años)"], 60),
        (["Edad: 45"], 45),
        (["Edad", "45 a"], 45),
        (["Edad: 12/08/1966"], None),
        (["Valores de referencia según edad: 18 a 65 años"], None),
        (["Edad", "18-65 años"], None),
    ],
)
def test_written_age(row: list[str], age: int | None) -> None:
    assert read_patient([row]).age == age


def test_written_age_wins() -> None:
    assert read_patient([["DNI:", "Edad: 45 años"], BIRTH, ["Fecha de extracción: 01/01/2024"]]).age == 45


def test_range_of_a_note_does_not_hide_the_age_from_the_dates() -> None:
    rows = [BIRTH, ["Fecha de extracción: 01/01/2024"], ["Valores de referencia según edad: 18 a 65 años"]]
    assert read_patient(rows).age == 43


@pytest.mark.parametrize(("test_day", "age"), [("14/06/2024", 43), ("15/06/2024", 44)])
def test_age_from_birth_date_counts_birthdays(test_day: str, age: int) -> None:
    assert read_patient([BIRTH, [f"Fecha de extracción: {test_day}"]]).age == age


@pytest.mark.parametrize(
    "row", [["Fecha de extracción pendiente de confirmar por el laboratorio: 01/01/2024"], ["Extracción: 31/02/2024"]]
)
def test_date_too_far_from_its_label_or_impossible_is_no_date(row: list[str]) -> None:
    assert read_patient([row]).analysis_date is None


def test_no_age_without_date_of_the_test() -> None:
    rows = [BIRTH, ["Fecha Emisión: 7/Abr/2023"], ["Impreso: 2/feb/2026 12:00"]]
    assert read_patient(rows) == Patient(None, None, None)


@pytest.mark.parametrize(
    ("rows", "expected"),
    [
        ([["Fecha: 01/03/2024"], ["Registro: 02/03/2024"], ["Fecha de extracción: 03/03/2024"]], date(2024, 3, 3)),
        ([["Fecha: 01/03/2024"], ["Registro: 21/Ene/2024", "00:01:21"]], date(2024, 1, 21)),
        ([["Fecha", "18/04/2017"]], date(2017, 4, 18)),
        ([["Fecha de toma de muestra: 29 de marzo de 2023"]], date(2023, 3, 29)),
        ([["Fecha de extracción: 2024-03-05"]], date(2024, 3, 5)),
    ],
)
def test_date_of_the_test_by_priority(rows: list[list[str]], expected: date) -> None:
    assert read_patient(rows).analysis_date == expected


@pytest.mark.parametrize(
    ("parts", "expected"),
    [
        (("17", "jun", "2003"), date(2003, 6, 17)),
        (("1", "septiembre", "2020"), date(2020, 9, 1)),
        (("1", "set", "2020"), date(2020, 9, 1)),
        (("05", "02", "2021"), date(2021, 2, 5)),
        (("31", "02", "2020"), None),
        (("1", "sol", "2020"), None),
    ],
)
def test_to_date(parts: tuple[str, str, str], expected: date | None) -> None:
    assert to_date(*parts) == expected


@pytest.mark.parametrize(("year", "expected"), [("95", 1995), ("03", 2003)])
def test_two_digit_birth_year_not_after_the_test(year: str, expected: int) -> None:
    assert to_date("1", "01", year, date(2024, 1, 1)).year == expected


@pytest.mark.parametrize(
    ("row", "sex"),
    [
        (["Sexo: Mujer"], "female"),
        (["Sexo: V"], "male"),
        (["Sexo", "Hombre"], "male"),
        (["Género: F"], "female"),
        (["Sexo: M"], None),
        (["Paciente: ANA GARCÍA"], None),
    ],
)
def test_sex(row: list[str], sex: str | None) -> None:
    assert read_patient([row]).sex == sex


def test_sex_label_without_a_sex_is_skipped() -> None:
    assert read_patient([["Valores según sexo y edad"], ["Sexo: Mujer"]]).sex == "female"


def test_note_of_both_sexes_is_not_the_sex() -> None:
    note = ["Valores de referencia según sexo: Hombre 13-17 Mujer 12-15"]
    assert read_patient([note]).sex is None
    assert read_patient([["Sexo: Mujer"], note]).sex == "female"


def test_sex_and_birth_date_after_one_label() -> None:
    rows = [["Fnac - Sexo:", "12/02/2003 - (22 Años) Hombre"], ["Fecha:", "2025-11-11 10:17"]]
    assert read_patient(rows) == Patient(22, "male", date(2025, 11, 11))


def test_date_of_the_test_under_its_label_in_a_header_row() -> None:
    rows = [
        ["Fecha Nacimiento : 12/02/2003"],
        ["Nº Análisis", "Fecha toma de muestra", "Fecha recepción", "Fecha edición"],
        ["W01361591", "23/04/2025", "24/04/2025", "25/04/2025"],
    ]
    assert read_patient(rows) == Patient(22, None, date(2025, 4, 23))
