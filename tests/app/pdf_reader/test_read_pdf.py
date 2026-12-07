"""Tests: App - PDF reader - From the PDF to what the app needs (made-up PDFs).

- A made-up blood test gives its values in model units, its age, and its sex if written
- The mark of a PDF can be within the first bytes, not later
- Not a blood test (no biomarker, no lab section) → unreadable; a blood test without our values → too_few
- A PDF without age is accepted (the front asks for it); one out of the ages → too young or too old
- More values missing than the most given → too_few, with the counts for the logs; impossible values count as
  there and go to odd
- A reading keeps its counts for the logs: Routine missing, Extras and values with an unknown unit
- A value with an unknown unit is left out; an impossible one is shown as the lab writes it
- Each real PDF of private/ still gives the values checked by hand (skipped without private/)
"""

# Imports
import json
from pathlib import Path

import pymupdf
import pytest

from bioage.app.pdf_reader.extract_values import LabValue
from bioage.app.pdf_reader.read_pdf import lab_text, read_pdf, sort_values
from bioage.app.schemas import AppError, OddValue
from bioage.config.app import MAX_AGE, MIN_AGE
from bioage.config.paths import REAL_PDF_VALUES, REAL_PDFS
from bioage.config.pdf_settings import PDF_MARK_WITHIN
from made_up import LAB_ROWS, LAB_VALUES, blood_test_pdf

MOST = 8  # Routine values that can be missing in these tests
ALL = 99  # no value is too few: a real PDF is compared whole
CHECKED = sorted(REAL_PDF_VALUES.glob("*.json"))


def test_made_up_blood_test_is_read() -> None:
    reading = read_pdf(blood_test_pdf(sex="Mujer"), MOST)
    assert (reading.lab_values, reading.age, reading.sex, reading.odd) == (pytest.approx(LAB_VALUES), 45, "female", [])


def test_mark_within_the_first_bytes_is_accepted() -> None:
    assert read_pdf(b" " * (PDF_MARK_WITHIN - 5) + blood_test_pdf(), MOST).age == 45


def test_mark_too_late_is_refused() -> None:
    with pytest.raises(AppError, match="unreadable") as error:
        read_pdf(b" " * PDF_MARK_WITHIN + blood_test_pdf(), MOST)
    assert error.value.log == {"reason": "not_pdf"}


@pytest.mark.parametrize(
    ("lines", "code"),
    [
        (["Factura de la luz", "Consumo de enero: 120 kWh", "Total a pagar: 45 euros"], "unreadable"),
        (["HORMONAS", "TSH  2.1  µUI/mL", "T4 libre  1.2  ng/dL"], "too_few"),
        (["SISTEMÁTICO DE ORINA", "Glucosa  Negativo", "Densidad  1020"], "too_few"),
    ],
)
def test_not_a_blood_test_or_one_without_values(lines: list[str], code: str) -> None:
    document = pymupdf.open()
    page = document.new_page()
    for place, line in enumerate([*lines, "texto de relleno " * 8]):
        page.insert_text((40, 100 + 15 * place), line, fontsize=10)
    with pytest.raises(AppError, match=code) as error:
        read_pdf(document.tobytes(), MOST)
    assert error.value.log.get("reason") == ("not_lab" if code == "unreadable" else None)


def test_pdf_without_age_is_accepted() -> None:
    assert read_pdf(blood_test_pdf(age=None), MOST).age is None


@pytest.mark.parametrize(("age", "code"), [(MIN_AGE - 1, "too_young"), (MAX_AGE + 1, "too_old")])
def test_age_out_of_the_model_is_refused(age: int, code: str) -> None:
    with pytest.raises(AppError, match=code):
        read_pdf(blood_test_pdf(age=age), MOST)


@pytest.mark.parametrize(("dropped", "most", "fine"), [(5, 5, True), (6, 5, False), (8, 8, True), (9, 8, False)])
def test_too_many_values_missing(dropped: int, most: int, fine: bool) -> None:
    pdf = blood_test_pdf(dict(list(LAB_VALUES.items())[dropped:]))
    if fine:
        assert read_pdf(pdf, most).counts == {"missing": dropped, "extras": 0, "unknown_unit": 0}
    else:
        with pytest.raises(AppError, match="too_few") as error:
            read_pdf(pdf, most)
        assert error.value.log == {"missing": dropped, "extras": 0, "unknown_unit": 0}


def test_values_with_an_unknown_unit_are_counted(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(LAB_ROWS, "glucose", ("Glucosa", "mg/cucharada"))
    monkeypatch.setitem(LAB_ROWS, "urea", ("Urea", "mg/cucharada"))
    reading = read_pdf(blood_test_pdf({**LAB_VALUES, "ggt": 30}), MOST)
    assert reading.counts == {"missing": 2, "extras": 1, "unknown_unit": 2}


def test_impossible_values_go_to_odd_and_count_as_there() -> None:
    reading = read_pdf(blood_test_pdf({**LAB_VALUES, "glucose": "980"}), 0)
    assert reading.odd == [OddValue(variable="glucose", text="980", unit="mg/dL")]
    assert "glucose" not in reading.lab_values


def test_unknown_unit_is_left_out() -> None:
    assert sort_values({"glucose": LabValue("glucose", "90", "mg/L", None)}) == ({}, [])


@pytest.mark.parametrize(("text", "shown"), [("4,5", "4,5"), ("980", "980"), ("1.008,95", "1008.95")])
def test_lab_text(text: str, shown: str) -> None:
    assert lab_text(LabValue("glucose", text, "mg/dL", 1)) == shown


@pytest.mark.skipif(not CHECKED, reason="no real PDFs checked by hand in private/values/")
@pytest.mark.parametrize("checked", CHECKED, ids=[path.stem for path in CHECKED])
def test_real_pdf_gives_the_values_checked_by_hand(checked: Path) -> None:
    expected = json.loads(checked.read_text(encoding="utf-8"))
    pdf = (REAL_PDFS / f"{checked.stem}.pdf").read_bytes()
    if "error" in expected:
        with pytest.raises(AppError) as error:
            read_pdf(pdf, ALL)
        assert error.value.code == expected["error"]
        return
    reading = read_pdf(pdf, ALL)
    assert (reading.age, reading.sex) == (expected["age"], expected["sex"])
    assert reading.lab_values == pytest.approx(expected["lab_values"], abs=1e-3)
    assert [value.model_dump() for value in reading.odd] == expected["odd"]
