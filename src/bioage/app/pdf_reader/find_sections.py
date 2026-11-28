"""Rows of a PDF → whether each one is in a section of urine, stool or another fluid.

- `fluid_rows`       : Each row with whether it is under a title of another fluid.
- `section_of`       : Title row → "fluid", "blood", or None if it is not a known title.
"""

# Imports
from bioage.app.pdf_reader.standardize_names import plain_words
from bioage.config.biomarker_names import BLOOD_SECTIONS, NOT_BLOOD
from bioage.config.pdf_settings import MAX_TITLE_WORDS

FLUID_WORDS = {word for text in NOT_BLOOD for word in plain_words(text)}
BLOOD_WORDS = set(BLOOD_SECTIONS)


def fluid_rows(rows: list[list[str]]) -> list[tuple[list[str], bool]]:
    """Each row with whether it is in a section of another fluid: from its title to the next blood title.

    Args:
        rows: Rows of the PDF, each as its cells.

    Returns:
        Each row and whether it is in a section of urine, stool or another fluid.
    """
    in_fluid = False
    labelled = []
    for row in rows:
        section = section_of(row)
        if section:
            in_fluid = section == "fluid"
        labelled.append((row, in_fluid))
    return labelled


def section_of(row: list[str]) -> str | None:
    """Title row → the kind of section it opens: a single short cell without digits, with words of a section.

    Args:
        row: Cells of a row.

    Returns:
        "fluid" if a word is of another fluid (it wins: "Bioquímica de orina"), "blood" if of blood, else None.
    """
    if len(row) != 1 or any(char.isdigit() for char in row[0]):
        return None
    words = set(plain_words(row[0]))
    if len(words) > MAX_TITLE_WORDS:
        return None
    if words & FLUID_WORDS:
        return "fluid"
    return "blood" if words & BLOOD_WORDS else None
