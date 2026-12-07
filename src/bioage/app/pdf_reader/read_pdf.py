"""PDF → what the app needs from it: values in model units, those to check with the user, age and sex.

- `read_pdf`    : PDF → reading; refuses what is not a blood test, lacks too many values or is out of the ages.
- `is_blood_test` : Whether a PDF looks like a blood test: some biomarker or some title of a lab section.
- `sort_values` : Values found → possible ones in model units, and impossible ones to check with the user.
- `lab_text`    : Number of an impossible value as the user will see it ("4,5").
"""

# Imports
import re

from bioage.app.pdf_reader.extract_values import LabValue, extract_values
from bioage.app.pdf_reader.find_sections import section_of
from bioage.app.pdf_reader.pdf_to_table import pdf_to_table
from bioage.app.pdf_reader.read_patient import read_patient
from bioage.app.pdf_reader.standardize_names import match_name
from bioage.app.schemas import AppError, OddValue, Reading
from bioage.app.utils import extras_known, routine_missing
from bioage.app.validation import check_age, check_enough, is_possible
from bioage.config.pdf_settings import PDF_MARK, PDF_MARK_WITHIN


def read_pdf(pdf: bytes, max_missing: int) -> Reading:
    """PDF → values of the blood test, and age and sex if it has them.

    A value with an unknown unit is left out (as missing): converting it by guess could change the age silently.

    Args:
        pdf: Content of the file.
        max_missing: Most Routine values that can be missing, in the mode the user chose.

    Returns:
        What was read, with its counts for the logs (Routine missing, Extras, values with an unknown unit).

    Raises:
        AppError: If it is not a blood test in PDF (its reason, for the logs), lacks too many values (with the
            counts), or is out of the ages.
    """
    if PDF_MARK not in pdf[:PDF_MARK_WITHIN]:
        raise AppError("unreadable", log={"reason": "not_pdf"})
    rows = pdf_to_table(pdf)
    if not is_blood_test(rows):
        raise AppError("unreadable", log={"reason": "not_lab"})
    values = extract_values(rows)
    lab_values, odd = sort_values(values)
    known = set(lab_values) | {value.variable for value in odd}
    counts = {
        "missing": routine_missing(known),
        "extras": extras_known(known),
        "unknown_unit": sum(value.factor is None for value in values.values()),
    }
    patient = read_patient(rows)
    if patient.age is not None:
        check_age(patient.age)
    try:
        check_enough(known, max_missing)
    except AppError as error:
        error.log.update(counts)  # too_few: whether the parser left values out tells it from a short blood test
        raise
    reading = Reading(lab_values=lab_values, sex=patient.sex, age=patient.age, odd=odd)
    reading.counts.update(counts)
    return reading


def is_blood_test(rows: list[list[str]]) -> bool:
    """Whether a PDF looks like a blood test: a name of a biomarker (of any fluid) or a title of a lab section.

    A blood test without the values of the model still has them ("Hormonas", "TSH"…): it lacks data, it is readable.

    Args:
        rows: Rows of the PDF, each as its cells.

    Returns:
        True if it looks like a blood test.
    """
    return any(match_name(row[0]) or section_of(row) for row in rows)


def sort_values(values: dict[str, LabValue]) -> tuple[dict[str, float], list[OddValue]]:
    """Values found → possible ones in model units, and impossible ones as the lab writes them.

    Args:
        values: Values found, with their factor (None: unknown unit, left out).

    Returns:
        Possible values in model units, and impossible ones.
    """
    possible, odd = {}, []
    for variable, value in values.items():
        if value.factor is None:
            continue
        in_model = value.number * value.factor
        if is_possible(variable, in_model):
            possible[variable] = in_model
        else:
            odd.append(OddValue(variable=variable, text=lab_text(value), unit=value.unit))
    return possible, odd


def lab_text(value: LabValue) -> str:
    """Number of a value as the user will see and correct it: as the lab writes it, if it is a plain number.

    Args:
        value: Value found.

    Returns:
        E.g. "4,5"; "1008.95" if the lab wrote "1.008,95".
    """
    if re.fullmatch(r"\d+([.,]\d+)?", value.text):
        return value.text
    return f"{value.number:.6f}".rstrip("0").rstrip(".")
