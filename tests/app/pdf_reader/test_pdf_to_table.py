"""Tests: App - PDF → rows of cells.

- Not a PDF, or a PDF without text (a scan) → unreadable, with its reason for the logs
- Pieces on almost the same baseline → one row; wide gaps → cells
- A small digit raised right after a number → superscript ("10^3"); slightly raised → not
- Rows come from top to bottom, also across pages
- A PDF with a password or damaged → unreadable, not a server error
- Two spaces between pieces → cells; close pieces → one cell, with a space only if there is a gap
- Baselines further apart than the tolerance → two rows; raised letters → not a superscript
"""

# Imports
import pymupdf
import pytest

from bioage.app.pdf_reader.pdf_to_table import pdf_to_table
from bioage.app.schemas import AppError
from bioage.config.pdf_settings import MIN_TEXT_CHARS, ROW_TOLERANCE

FILLER = "x" * MIN_TEXT_CHARS  # enough text not to look like a scan
Text = tuple[float, float, str, float]  # left, baseline, text, size


def make_pdf(*pages: list[Text]) -> bytes:
    document = pymupdf.open()
    for texts in pages:
        page = document.new_page()
        page.insert_text((40, 800), FILLER, fontsize=6)
        for left, baseline, text, size in texts:
            page.insert_text((left, baseline), text, fontsize=size)
    return document.tobytes()


def width(text: str, size: float) -> float:
    return pymupdf.get_text_length(text, fontsize=size)


def test_not_a_pdf_is_unreadable() -> None:
    with pytest.raises(AppError, match="unreadable") as error:
        pdf_to_table(b"%PDF- not really")
    assert error.value.log == {"reason": "damaged"}


def test_pdf_without_text_is_unreadable() -> None:
    document = pymupdf.open()
    document.new_page()
    with pytest.raises(AppError, match="unreadable") as error:
        pdf_to_table(document.tobytes())
    assert error.value.log == {"reason": "no_text"}


def test_pdf_with_password_is_unreadable() -> None:
    document = pymupdf.open()
    document.new_page().insert_text((40, 100), FILLER)
    locked = document.tobytes(encryption=pymupdf.PDF_ENCRYPT_AES_256, owner_pw="owner", user_pw="user")
    with pytest.raises(AppError, match="unreadable") as error:
        pdf_to_table(locked)
    assert error.value.log == {"reason": "damaged"}


@pytest.mark.parametrize("damage", ["cut in half", "zeros inside"])
def test_damaged_pdf_is_unreadable(damage: str) -> None:
    whole = make_pdf([(40, 100, "Glucosa", 10)])
    damaged = whole[: len(whole) // 2] if damage == "cut in half" else whole[:200] + b"\0" * 300 + whole[500:]
    with pytest.raises(AppError, match="unreadable") as error:
        pdf_to_table(damaged)
    assert error.value.log["reason"] in {"damaged", "no_text"}  # MuPDF may mend part of it


def test_row_split_into_cells() -> None:
    rows = pdf_to_table(make_pdf([(40, 100, "Glucosa basal", 10), (300, 101.5, "88", 10), (340, 100, "mg/dl", 8)]))
    assert ["Glucosa basal", "88", "mg/dl"] in rows


def test_two_spaces_inside_a_piece_split_cells() -> None:
    assert ["Leucocitos", "5.97", "10"] in pdf_to_table(make_pdf([(40, 100, "Leucocitos  5.97  10", 10)]))


def test_two_spaces_between_close_pieces_split_cells() -> None:
    texts = [(40, 100, "Glucosa", 10), (300, 100, "88  ", 10), (300 + width("88  ", 10), 100, "mg/dl", 10)]
    assert ["Glucosa", "88", "mg/dl"] in pdf_to_table(make_pdf(texts))


@pytest.mark.parametrize(("gap", "joined"), [(0, "mg/dl"), (3, "mg /dl")])
def test_close_pieces_same_cell(gap: float, joined: str) -> None:
    texts = [(40, 100, "Glucosa", 10), (300, 100, "mg", 10), (300 + width("mg", 10) + gap, 100, "/dl", 10)]
    assert ["Glucosa", joined] in pdf_to_table(make_pdf(texts))


ONE_ROW = (ROW_TOLERANCE, [["Glucosa", "88"]])
TWO_ROWS = (ROW_TOLERANCE + 1, [["Glucosa"], ["88"]])


@pytest.mark.parametrize(("apart", "rows"), [ONE_ROW, TWO_ROWS])
def test_row_tolerance(apart: float, rows: list[list[str]]) -> None:
    found = pdf_to_table(make_pdf([(40, 100, "Glucosa", 10), (300, 100 + apart, "88", 10)]))
    assert [row for row in found if row[0] in ("Glucosa", "88")] == rows


def test_superscript_is_joined() -> None:
    texts = [(40, 100, "Leucocitos", 10), (300, 100, "10", 10), (300 + width("10", 10), 96, "3", 7)]
    assert ["Leucocitos", "10^3"] in pdf_to_table(make_pdf(texts))


def test_slightly_raised_digit_is_not_superscript() -> None:
    texts = [(40, 100, "Leucocitos", 10), (300, 100, "10", 10), (300 + width("10", 10), 98.7, "3", 8)]
    assert ["Leucocitos", "103"] in pdf_to_table(make_pdf(texts))


def test_small_raised_unit_after_a_value_is_not_superscript() -> None:
    texts = [(40, 100, "Hematíes", 10), (300, 100, "5.45", 10), (300 + width("5.45", 10) + 1, 98, "10", 6)]
    assert ["Hematíes", "5.45 10"] in pdf_to_table(make_pdf(texts))


def test_raised_superscript_does_not_split_the_row() -> None:
    texts = [
        (40, 100, "Hematíes", 10),
        (300, 100, "5.45", 10),
        (340, 97.5, "10", 7),
        (340 + width("10", 7), 94, "6", 5),
    ]
    assert ["Hematíes", "5.45", "10^6"] in pdf_to_table(make_pdf(texts))


def test_raised_letters_are_not_superscript() -> None:
    texts = [(40, 100, "Leucocitos", 10), (300, 100, "10", 10), (300 + width("10", 10), 96, "x", 7)]
    assert ["Leucocitos", "10x"] in pdf_to_table(make_pdf(texts))


def test_rows_from_top_to_bottom_across_pages() -> None:
    rows = pdf_to_table(make_pdf([(40, 200, "second", 10), (40, 100, "first", 10)], [(40, 100, "third", 10)]))
    assert [row for row in rows if row[0] in ("first", "second", "third")] == [["first"], ["second"], ["third"]]
