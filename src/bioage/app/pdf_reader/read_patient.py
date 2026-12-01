"""Rows of a PDF → age at the blood test, its date and sex, if the PDF has them.

- `read_patient`  : Rows → age, sex and date of the blood test; None for what it lacks.
- `find_age`      : Age written in the PDF ("Edad: 22 años").
- `find_date`     : First date after a label ("Fecha de nacimiento: 17/Jun/2003").
- `date_below`    : Date in the cell under a label of a header row ("Fecha toma de muestra" over "23/04/2025").
- `find_sex`      : Sex written in the PDF ("Sexo: Mujer"), or None if it is not clear; not from a note of both sexes.
- `to_date`       : Day, month and year as written → date.
- `years_between` : Whole years from one date to another.
"""

# Imports
import re
from datetime import date
from typing import NamedTuple

from bioage.app.pdf_reader.standardize_names import plain_words
from bioage.config.pdf_settings import AGE_LABEL, ANALYSIS_LABELS, BIRTH_LABEL, MONTHS, SEX_LABEL, SEX_VALUES

DATE = re.compile(r"\b(\d{1,2}) (?:de )?([a-z]+|\d{1,2}) (?:de )?(\d{4}|\d{2})\b")  # day, month, year
ISO_DATE = re.compile(r"\b(\d{4}) (\d{1,2}) (\d{1,2})\b")  # year, month, day ("2024-03-05")
RANGE_BEFORE = re.compile(r"\b\d{1,3} (?:a |y |o )?$")  # "18 a " right before a number
RANGE_AFTER = re.compile(r"^ (?:a |y |o )?\d")  # " a 65" right after a number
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
    analysis = next(
        (found for label in ANALYSIS_LABELS if (found := find_date(lines, label) or date_below(rows, label))), None
    )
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
            for found in re.finditer(pattern, line):
                if not is_range(line, found.start(2), found.end(2)):
                    return int(found.group(2))
    return None


def is_range(line: str, start: int, end: int) -> bool:
    """Whether a number is part of a range of ages: "18 a 65 anos", or "18 65 anos" ("18-65").

    A reference note ("según edad: 18 a 65 años") would otherwise give a false age.

    Args:
        line: Row as plain words.
        start: Where the number starts.
        end: Where the number ends.

    Returns:
        True if another number of 1 to 3 digits is right before or after it.
    """
    after = re.sub(r"^ ?(anos|ano|a)\b", "", line[end:])
    return bool(RANGE_BEFORE.search(line[:start]) or RANGE_AFTER.match(after))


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
            after = found_label.end()
            matches = [match for match in (DATE.search(line, after), ISO_DATE.search(line, after)) if match]
            found = min(matches, key=lambda match: match.start(), default=None)
            if found and found.start() - after <= LABEL_TO_DATE:
                day, month, year = found.groups() if found.re is DATE else reversed(found.groups())
                written = to_date(day, month, year, analysis)
                if written:
                    return written
    return None


def date_below(rows: list[list[str]], label: str) -> date | None:
    """Date in the cell right under a label, when a header row has the labels and the next row their dates.

    Args:
        rows: Rows of the PDF, each as its cells.
        label: Regular expression of the label.

    Returns:
        Date, or None.
    """
    for row, below in zip(rows, rows[1:], strict=False):
        if len(row) != len(below):
            continue
        for cell, under in zip(row, below, strict=True):
            if not re.search(rf"\b({label})", " ".join(plain_words(cell))):
                continue
            text = " ".join(plain_words(under))
            found = DATE.fullmatch(text) or ISO_DATE.fullmatch(text)
            if found:
                day, month, year = found.groups() if found.re is DATE else reversed(found.groups())
                if written := to_date(day, month, year):
                    return written
    return None


def find_sex(lines: list[str]) -> str | None:
    """Sex written in the PDF, e.g. "sexo mujer" or "sexo 12/02/2003 (22 años) hombre"; None if missing or unclear.

    A line that names both sexes is a note of reference values ("según sexo: Hombre 13-17 Mujer 12-15"): skipped.

    Args:
        lines: Rows as plain words.

    Returns:
        "female", "male" or None.
    """
    for line in lines:
        if len({SEX_VALUES[word] for word in line.split() if len(word) > 1 and word in SEX_VALUES}) > 1:
            continue  # a note of reference values, not the sex of the person
        for found in re.finditer(rf"\b({SEX_LABEL})(?: \d+| anos| ano)* ([a-z]+)\b", line):
            if found.group(2) in SEX_VALUES:
                return SEX_VALUES[found.group(2)]
            if found.group(2) == "m":  # "mujer" or "masculino"
                return None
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
