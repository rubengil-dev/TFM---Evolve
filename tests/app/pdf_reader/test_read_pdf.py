"""Tests: App - PDF reader - From the PDF to what the app needs (made-up PDFs).

- A made-up blood test gives its values in model units, its age, and its sex if written
- The mark of a PDF can be within the first bytes, not later; a PDF without any blood value → too_few
- A PDF without age is accepted (the front asks for it); one out of the ages → too young or too old
- More values missing than the most given → too_few; impossible values count as there and go to odd
- A value with an unknown unit is left out; an impossible one is shown as the lab writes it
"""

# Imports
import pymupdf
import pytest

from bioage.app.pdf_reader.extract_values import LabValue
from bioage.app.pdf_reader.read_pdf import lab_text, read_pdf, sort_values
from bioage.app.schemas import AppError, OddValue
from bioage.config.app import MAX_AGE, MIN_AGE
from bioage.config.pdf_settings import PDF_MARK_WITHIN
from made_up import LAB_VALUES, blood_test_pdf

MOST = 8  # Routine values that can be missing in these tests


def test_made_up_blood_test_is_read() -> None:
    reading = read_pdf(blood_test_pdf(sex="Mujer"), MOST)
    assert (reading.lab_values, reading.age, reading.sex, reading.odd) == (pytest.approx(LAB_VALUES), 45, "female", [])


def test_mark_within_the_first_bytes_is_accepted() -> None:
    assert read_pdf(b" " * (PDF_MARK_WITHIN - 5) + blood_test_pdf(), MOST).age == 45


def test_mark_too_late_is_refused() -> None:
    with pytest.raises(AppError, match="unreadable"):
        read_pdf(b" " * PDF_MARK_WITHIN + blood_test_pdf(), MOST)


def test_pdf_without_blood_values_has_too_few() -> None:
    document = pymupdf.open()
    document.new_page().insert_text((40, 100), "Analítica de orina, sin valores de sangre: " * 5, fontsize=8)
    with pytest.raises(AppError, match="too_few"):
        read_pdf(document.tobytes(), MOST)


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
        read_pdf(pdf, most)
    else:
        with pytest.raises(AppError, match="too_few"):
            read_pdf(pdf, most)


def test_impossible_values_go_to_odd_and_count_as_there() -> None:
    reading = read_pdf(blood_test_pdf({**LAB_VALUES, "glucose": "980"}), 0)
    assert reading.odd == [OddValue(variable="glucose", text="980", unit="mg/dL")]
    assert "glucose" not in reading.lab_values


def test_unknown_unit_is_left_out() -> None:
    assert sort_values({"glucose": LabValue("glucose", "90", "mg/L", None)}) == ({}, [])


@pytest.mark.parametrize(("text", "shown"), [("4,5", "4,5"), ("980", "980"), ("1.008,95", "1008.95")])
def test_lab_text(text: str, shown: str) -> None:
    assert lab_text(LabValue("glucose", text, "mg/dL", 1)) == shown
