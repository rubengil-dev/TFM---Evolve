"""Rows of a PDF → age at the blood test, its date and sex, if the PDF has them.

- `read_patient`  : Rows → age, sex and date of the blood test; None for what it lacks.
- `find_age`      : Age written in the PDF ("Edad: 22 años").
- `find_date`     : First date after a label ("Fecha de nacimiento: 17/Jun/2003").
- `find_sex`      : Sex written in the PDF ("Sexo: Mujer"), or None if it is not clear.
- `to_date`       : Day, month and year as written → date.
- `years_between` : Whole years from one date to another.
"""

# Imports
import re
from datetime import date
from typing import NamedTuple

from bioage.app.pdf_reader.standardize_names import plain_words
from bioage.config.pdf_settings import AGE_LABEL, ANALYSIS_LABELS, BIRTH_LABEL, MONTHS, SEX_LABEL, SEX_VALUES

DATE = re.compile(r"\b(\d{1,2}) (?:de )?([a-z]+|\d{1,2}) (?:de )?(\d{4}|\d{2})\b")
LABEL_TO_DATE = 25  # most characters between a label and its date


class Patient(NamedTuple):
    """What the PDF says of the person: age at the blood test, sex and date of the blood test."""

    age: int | None
    sex: str | None
    analysis_date: date | None


def read_patient(rows: list[list[str]]) -> Patient:
    """Rows → age at the blood test (written, or from the birth date to the date of the test), sex and date.

    Without the age and without one of the two dates there is no age: today is not the day of the test.

    Args:
        rows: Rows of the PDF, each as its cells.

    Returns:
        What the PDF has; None for what it lacks.
    """
    lines = [" ".join(plain_words(" ".join(row))) for row in rows]
    analysis = next((found for label in ANALYSIS_LABELS if (found := find_date(lines, label))), None)
    birth = find_date(lines, BIRTH_LABEL, analysis)
    age = find_age(lines)
    if age is None and birth and analysis and birth <= analysis:
        age = years_between(birth, analysis)
    return Patient(age, find_sex(lines), analysis)


def find_age(lines: list[str]) -> int | None:
    """Age written in the PDF: the number before "años" after "edad", or else the number right after "edad".

    "edad 12 08 1966 60 anos" → 60; "edad 45" → 45; "edad 12 08 1966" → None (a date, not an age).

    Args:
        lines: Rows as plain words.

    Returns:
        Age, or None.
    """
    patterns = [
        rf"\b({AGE_LABEL})\b.{{0,40}}?\b(\d{{1,3}}) ?(anos|ano|a)\b",
        rf"\b({AGE_LABEL}) (\d{{1,3}})\b(?! \d)",
    ]
    for pattern in patterns:
        for line in lines:
            found = re.search(pattern, line)
            if found:
                return int(found.group(2))
    return None


def find_date(lines: list[str], label: str, analysis: date | None = None) -> date | None:
    """First date right after a label, in any row.

    Args:
        lines: Rows as plain words.
        label: Regular expression of the label.
        analysis: Date of the blood test, to place a birth year of two digits in its century.

    Returns:
        Date, or None.
    """
    for line in lines:
        for found_label in re.finditer(rf"\b({label})", line):
            found = DATE.search(line, found_label.end())
            if found and found.start() - found_label.end() <= LABEL_TO_DATE:
                written = to_date(*found.groups(), analysis)
                if written:
                    return written
    return None


def find_sex(lines: list[str]) -> str | None:
    """Sex written in the PDF, e.g. "sexo mujer"; None if it is missing or not clear ("M").

    Args:
        lines: Rows as plain words.

    Returns:
        "female", "male" or None.
    """
    for line in lines:
        found = re.search(rf"\b({SEX_LABEL}) ([a-z]+)\b", line)
        if found:
            return SEX_VALUES.get(found.group(2))
    return None


def to_date(day: str, month: str, year: str, analysis: date | None = None) -> date | None:
    """Day, month (number or Spanish name) and year as written → date.

    Args:
        day: E.g. "17".
        month: E.g. "06", "jun" or "junio".
        year: E.g. "2003" or "03".
        analysis: Date of the blood test: a year of two digits is the latest one not after it (else this century).

    Returns:
        Date, or None if it is not one.
    """
    month_number = int(month) if month.isdigit() else MONTHS.get(month[:3])
    full_year = int(year)
    if len(year) == 2:
        latest = (analysis or date.today()).year
        full_year += latest // 100 * 100
        if full_year > latest:
            full_year -= 100
    try:
        return date(full_year, month_number, int(day)) if month_number else None
    except ValueError:
        return None


def years_between(start: date, end: date) -> int:
    """Whole years from one date to another, as birthdays count them.

    Args:
        start: E.g. a birth date.
        end: E.g. the date of the blood test.

    Returns:
        Whole years.
    """
    return end.year - start.year - ((end.month, end.day) < (start.month, start.day))
