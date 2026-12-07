"""PDF → rows of its tables, each as a list of cells.

- `pdf_to_table`   : Rows of every page; a scan, a damaged PDF or one with a password → unreadable.
- `page_pieces`    : Pieces of text of a page, where the PDF puts them.
- `group_rows`     : Pieces → rows, by the height of their baseline.
- `split_cells`    : Pieces of one row → cells.
- `is_superscript` : Whether a piece is a superscript of the one before.
- `is_apart`       : Whether a piece starts another cell.
- `split_spaces`   : Text of a piece → its parts, where it has two spaces or more.
"""

# Imports
import re
from itertools import pairwise
from typing import NamedTuple

import pymupdf

from bioage.app.schemas import AppError
from bioage.config.pdf_settings import (
    CELL_GAP,
    CELL_SPACES,
    MIN_TEXT_CHARS,
    ROW_TOLERANCE,
    SUPERSCRIPT_NEAR,
    SUPERSCRIPT_RISE,
    SUPERSCRIPT_SHRINK,
    WORD_GAP,
)

# MuPDF writes its errors to stderr: they would mix with the JSON logs of the app
pymupdf.TOOLS.mupdf_display_errors(False)
pymupdf.TOOLS.mupdf_display_warnings(False)


class Piece(NamedTuple):
    """A piece of text where the PDF puts it: left and right edges, baseline and size."""

    left: float
    right: float
    baseline: float
    size: float
    text: str


def pdf_to_table(pdf: bytes) -> list[list[str]]:
    """PDF → rows of all its pages, each as its cells.

    Args:
        pdf: Content of the file.

    Returns:
        Rows, from top to bottom and page after page.

    Raises:
        AppError: If it cannot be opened or read, needs a password or has almost no text.
    """
    try:
        with pymupdf.open(stream=pdf, filetype="pdf") as document:
            if document.needs_pass:
                raise AppError("unreadable", log={"reason": "damaged"})
            rows = [split_cells(row) for page in document for row in group_rows(page_pieces(page))]
    except RuntimeError as error:  # MuPDF errors, damaged files included
        raise AppError("unreadable", log={"reason": "damaged"}) from error
    if sum(len(cell) for row in rows for cell in row) < MIN_TEXT_CHARS:
        raise AppError("unreadable", log={"reason": "no_text"})  # a scan or a photo
    return rows


def page_pieces(page: pymupdf.Page) -> list[Piece]:
    """Pieces of text of a page, where the PDF puts them.

    Args:
        page: Page of the PDF.

    Returns:
        Pieces with some text.
    """
    return [
        Piece(span["bbox"][0], span["bbox"][2], span["origin"][1], span["size"], span["text"])
        for block in page.get_text("dict")["blocks"]
        for line in block.get("lines", [])
        for span in line["spans"]
        if span["text"].strip()
    ]


def group_rows(pieces: list[Piece]) -> list[list[Piece]]:
    """Pieces → rows: each piece joins the row of the one before if their baselines are close.

    Compared with the last piece and not the first: a raised superscript ("10⁶") would split the row.

    Args:
        pieces: Pieces of a page.

    Returns:
        Rows from top to bottom.
    """
    rows: list[list[Piece]] = []
    for piece in sorted(pieces, key=lambda piece: piece.baseline):
        if rows and piece.baseline - rows[-1][-1].baseline <= ROW_TOLERANCE:
            rows[-1].append(piece)
        else:
            rows.append([piece])
    return [sorted(row, key=lambda piece: piece.left) for row in rows]


def split_cells(row: list[Piece]) -> list[str]:
    """Pieces of one row → its cells: superscripts joined with "^" ("10^3"), pieces apart in cells of their own.

    Args:
        row: Pieces of the row, from left to right.

    Returns:
        Cells.
    """
    cells = split_spaces(row[0].text)
    for before, piece in pairwise(row):
        parts = split_spaces(piece.text)
        if is_superscript(piece, before):
            cells[-1] += "^" + parts[0]
        elif is_apart(piece, before):
            cells += parts
        else:
            joint = " " if piece.left - before.right >= WORD_GAP else ""
            cells[-1] += joint + parts[0]
            cells += parts[1:]
    return cells


def is_superscript(piece: Piece, before: Piece) -> bool:
    """Whether a piece is a superscript of the one before: digits, smaller, higher and right after it.

    Args:
        piece: Piece to check.
        before: Piece just before it, on the same row.

    Returns:
        True if it is a superscript.
    """
    is_digits = piece.text.strip().isdigit() and before.text.rstrip().endswith("10")  # only powers of 10
    is_smaller = piece.size <= before.size * SUPERSCRIPT_SHRINK
    is_higher = before.baseline - piece.baseline >= SUPERSCRIPT_RISE
    is_next = -SUPERSCRIPT_NEAR <= piece.left - before.right <= SUPERSCRIPT_NEAR
    return is_digits and is_smaller and is_higher and is_next


def is_apart(piece: Piece, before: Piece) -> bool:
    """Whether a piece starts another cell: far from the one before, or two spaces between them.

    Args:
        piece: Piece to check.
        before: Piece just before it, on the same row.

    Returns:
        True if it starts another cell.
    """
    is_far = piece.left - before.right >= CELL_GAP
    has_spaces = re.search(f"{CELL_SPACES}$", before.text) or re.match(CELL_SPACES, piece.text)
    return is_far or bool(has_spaces)


def split_spaces(text: str) -> list[str]:
    """Text of a piece → its parts, where it has two spaces or more ("5.97  10" → "5.97", "10").

    Args:
        text: Text with something besides spaces.

    Returns:
        Parts, without the spaces around them.
    """
    return re.split(CELL_SPACES, text.strip())
