"""Rows of a PDF → value of each biomarker of the model, with its unit and factor.

- `extract_values` : Rows → value of each biomarker the PDF has, or that its pair gives.
- `row_readings`   : Rows → every reading of each biomarker, in order, blood ones only outside other fluids.
- `is_mark`        : Whether a cell is only a mark ("‡"): the name of its value is in the row below (Quirón).
- `title_above`    : Rows above a "RESULTADO" row → the biomarker of its title ("(LC) GLUCOSA / SUERO").
- `split_name`     : Row whose first cell is a name and its value ("Glucosa 95 mg/dL") → name and cells after it.
- `cell_readings`  : Cells after the name → numbers with their unit.
- `split_number`   : Cell → sign, number and what follows ("<5.0 mg/L" → "<", "5.0", "mg/L"); not ranges or units.
- `unit_of`        : Unit of a number: in its cell, or in the next one.
- `unit_after`     : Cells after a number → its unit, skipping flags ("H", "*") and a range in cells of its own.
- `is_bare_number` : Whether a cell is only a number ("4.3").
- `is_unit`        : Whether a text looks like a unit.
- `known_unit`     : Unit as the table knows it: as written, or else without the flags or range after it.
- `first_value`    : Readings of a biomarker → the first one, unless it is only a limit ("<5").
- `white_cell`     : Readings of a white cell type → its count, from the count or from its % and the leukocytes.
- `is_count_of`    : Whether a count is the % of the leukocytes.
- `vitamin_d`      : The total, or D3 + D2, or D3.
- `urea`           : Urea, or urea from urea nitrogen.
- `derived`        : Value worked out by the parser, in the unit of the model.
- `to_number`      : Number as a lab writes it → number ("4,5" → 4.5; "7.130" → 7130 only if 7.13 is impossible).
"""

# Imports
import re
from typing import NamedTuple

from bioage.app.pdf_reader.convert_units import unit_factor
from bioage.app.pdf_reader.estimate_missing import estimate_missing
from bioage.app.pdf_reader.find_sections import fluid_rows
from bioage.app.pdf_reader.standardize_names import URINE_VARIABLES, match_name, normalize
from bioage.app.validation import is_possible
from bioage.config.biomarker_names import LAB_NAMES
from bioage.config.biomarker_units import LAB_UNITS, UREA_PER_UREA_NITROGEN
from bioage.config.pdf_settings import PERCENT_MATCH, RANGE_CELLS
from bioage.config.plausible_ranges import PLAUSIBLE_RANGES

WHITE_CELLS = ["neutrophils", "lymphocytes", "monocytes"]
FLAGS = {"*", "h", "l", "a", "b", "↑", "↓", "<", ">", "alto", "bajo"}  # "<", ">" alone: out of range (SERMAS)
FLAGS |= {"\x91", "\x92", "\x93", "\x94"}  # Echevarne arrows, read as control characters
RESULT_WORDS = ("resultado",)  # Echevarne: name in a title row, value in a "RESULTADO....." row under it
RESULT_LOOKBACK = 4  # most rows between that title and its "RESULTADO" row
NUMBER = re.compile(r"^\s*[*↑↓]?\s*([<>≤≥]?)\s*(\d+(?:[.,]\d+)*)\s*(.*)$")  # "* 7.5": out of range
RANGE = re.compile(r"^\s*[<>≤≥]?\s*\d[\d.,]*\s*-\s*\d")  # "3.5 - 7.2"
POWERS = {"10", "103", "106", "109", "1012"}  # "103/µl" is a unit
SIGNS = ("<", ">", "≤", "≥")
FLAG_WORDS = "|".join(sorted((flag for flag in FLAGS if flag.isalpha()), key=len, reverse=True))
TRAILING_MARK = re.compile(rf"\s*(?:\([^()]*\)|[*↑↓]|(?<!\S)(?:{FLAG_WORDS}))\s*$", re.IGNORECASE)  # "H", "(70-110)"
NUMBER_START = re.compile(r"(?<=\s)[*↑↓<>≤≥]?\d")  # where a value may start inside the cell of the name


class LabReading(NamedTuple):
    """A number of a row as the lab writes it: "<" or ">" if it is only a limit, its unit and whether it is a %."""

    sign: str
    text: str
    unit: str | None
    is_percent: bool


class LabValue(NamedTuple):
    """Value of a biomarker: number and unit as the lab writes them, and the factor to the model (None: unknown)."""

    variable: str
    text: str
    unit: str
    factor: float | None

    @property
    def number(self) -> float:
        """Number in the unit of the lab."""
        return to_number(self.text, self.variable, self.factor)


def extract_values(rows: list[list[str]]) -> dict[str, LabValue]:
    """Rows → value of each biomarker of the model the PDF has.

    Args:
        rows: Rows of the PDF, each as its cells.

    Returns:
        Biomarker of the model → its value; missing ones, and those given only as a limit, left out.
        A missing one is worked out from its pair if the PDF has it (estimate_missing), only from possible values:
        an impossible one goes to the user, and a pair with it would give a wrong value.
    """
    readings = row_readings(rows)
    found = {variable: first_value(variable, readings.get(variable, [])) for variable in LAB_UNITS}
    values = {variable: value for variable, value in found.items() if value}
    for cell in WHITE_CELLS:
        values[cell] = white_cell(cell, readings.get(cell, []), values.get("leukocytes"))
    values["vitamin_d"] = vitamin_d(values)
    values["urea"] = urea(values)
    in_model = {variable: value.number * value.factor for variable, value in values.items() if value and value.factor}
    known = {
        variable: value
        for variable, value in in_model.items()
        if variable not in PLAUSIBLE_RANGES or is_possible(variable, value)
    }
    for variable, value in estimate_missing(known).items():
        if not values.get(variable) or values[variable].factor is None:
            values[variable] = derived(variable, value)
    return {variable: value for variable, value in values.items() if variable in LAB_NAMES and value}


def row_readings(rows: list[list[str]]) -> dict[str, list[LabReading]]:
    """Rows → every reading of each biomarker, in order; blood ones only outside sections of other fluids.

    Args:
        rows: Rows of the PDF, each as its cells.

    Returns:
        Biomarker → its readings.
    """
    readings: dict[str, list[LabReading]] = {}
    labelled = fluid_rows(rows)
    for place, (row, in_fluid) in enumerate(labelled):
        variable = match_name(row[0])
        name, cells = row[0], row[1:]
        if not variable and (split := split_name(row)):
            variable, name, cells = split
        if normalize(row[0]) == RESULT_WORDS:
            variable, name = title_above([row for row, _ in labelled[:place]])
        elif is_mark(row[0]) and place + 1 < len(labelled) and len(below := labelled[place + 1][0]) == 1:
            variable, name = match_name(below[0]), below[0]  # Quirón: "‡ 92 mg/dl" over "Glucosa plasma"
        if variable and (variable in URINE_VARIABLES or not in_fluid):
            readings.setdefault(variable, []).extend(cell_readings(cells, "%" in name, variable))
    return readings


def is_mark(cell: str) -> bool:
    """Whether a cell is only a mark ("‡", "†"), without letters or digits: in its row the name is the row below.

    Args:
        cell: First cell of a row.

    Returns:
        True if it is a mark.
    """
    return bool(cell.strip()) and not any(char.isalnum() for char in cell)


def title_above(rows: list[list[str]]) -> tuple[str | None, str]:
    """Rows above a "RESULTADO" row → the biomarker of its title ("(LC) GLUCOSA / SUERO") and that title.

    Looks back up to RESULT_LOOKBACK rows, over one-cell rows (method, accreditation…), and stops at a row of
    several cells: a value, or a note of the test before, means this one has no title of the model.

    Args:
        rows: Rows before the "RESULTADO" row.

    Returns:
        Biomarker and title; (None, "") if there is none.
    """
    for row in reversed(rows[-RESULT_LOOKBACK:]):
        if len(row) > 1:
            break
        if variable := match_name(row[0]):
            return variable, row[0]
    return None, ""


def split_name(row: list[str]) -> tuple[str, str, list[str]] | None:
    """Row whose first cell holds the name and its value ("Glucosa 95 mg/dL") → variable, name and cells after it.

    Tried only when the first cell is not a name. It is cut before each number, longest name first
    ("Vitamina D 25 OH 30 ng/mL" → "Vitamina D 25 OH"), and a cut counts only if its value has a unit known
    for the variable, or is a %: a note ("Glucosa 70 a 110") is not taken for a value.

    Args:
        row: Cells of the row.

    Returns:
        Variable, name and cells from the value on; or None.
    """
    cell = row[0]
    for start in reversed([found.start() for found in NUMBER_START.finditer(cell)]):
        variable = match_name(cell[:start])
        if not variable or cell[:start].rstrip().endswith(SIGNS):  # "Vitamina D < 20": a limit, not a value
            continue
        name, cells = cell[:start], [cell[start:], *row[1:]]
        readings = cell_readings(cells, "%" in name, variable)
        unit = known_unit(variable, readings[0].unit or "") if readings else ""
        if readings and (readings[0].is_percent or unit_factor(variable, unit) is not None):
            return variable, name, cells
    return None


def cell_readings(cells: list[str], is_percent_row: bool, variable: str) -> list[LabReading]:
    """Cells after the name → each number with its unit, in the same cell or a later one.

    Args:
        cells: Cells of the row after the name.
        is_percent_row: Whether the name says it is a % ("Neutrófilos %").
        variable: Biomarker of the row.

    Returns:
        Readings, in order; reference ranges in brackets left out.
    """
    readings = []
    for place, cell in enumerate(cells):
        parts = split_number(cell)
        if not parts:
            continue
        sign, text, rest = parts
        unit = unit_of(rest, cells[place + 1 :], variable)
        readings.append(LabReading(sign, text, unit, unit == "%" or (unit is None and is_percent_row)))
    return readings


def split_number(cell: str) -> tuple[str, str, str] | None:
    """Cell → sign, number and what follows, if it starts with a number that is not a range or a unit.

    Not numbers: "3.5 - 7.2" (a range), "103/µl" and "10^3/µL" (units). A flag before the number is left out ("* 7.5").

    Args:
        cell: Text of a cell, e.g. "<5.0 mg/L".

    Returns:
        E.g. ("<", "5.0", "mg/L"), or None.
    """
    found = NUMBER.match(cell)
    if not found or RANGE.match(cell):
        return None
    is_power = found.group(2) in POWERS and found.group(3).startswith("/")
    if is_power or found.group(3).startswith("^"):
        return None
    return found.group(1), found.group(2), found.group(3).strip()


def unit_of(rest: str, following: list[str], variable: str) -> str | None:
    """Unit of a number: what follows it in its cell, or a later cell if nothing (or only a flag) follows it.

    Args:
        rest: Text after the number in its cell, e.g. "mg/dl", "H" or "(70 - 110)".
        following: Cells after it.
        variable: Biomarker of the row.

    Returns:
        Unit, or None.
    """
    if is_unit(rest):
        return rest
    return unit_after(following, variable) if not rest or rest.lower() in FLAGS else None


def unit_after(cells: list[str], variable: str) -> str | None:
    """Cells after a number → its unit: the next cell that is not a flag, if it looks like a unit.

    The range may come between the value and its unit, a number per cell ("5,5", "4.3", "5.6", "10^6/µl"):
    up to RANGE_CELLS numbers are skipped, and the unit after them counts only if it is known for the biomarker,
    so that the % of another column is not taken for the unit of a count ("3,1", "44,1", "%").

    Args:
        cells: Cells after the number.
        variable: Biomarker of the row.

    Returns:
        Unit, or None.
    """
    skipped = 0
    for cell in cells:
        if cell.lower() in FLAGS:
            continue
        if is_unit(cell):
            return cell if not skipped or unit_factor(variable, known_unit(variable, cell)) is not None else None
        if not is_bare_number(cell) or skipped == RANGE_CELLS:
            return None
        skipped += 1
    return None


def is_bare_number(cell: str) -> bool:
    """Whether a cell is only a number, as a limit of a range in a cell of its own ("4.3").

    Args:
        cell: Text of a cell.

    Returns:
        True if it is a number without sign or anything after it.
    """
    parts = split_number(cell)
    return parts is not None and not parts[0] and not parts[2]


def is_unit(text: str) -> bool:
    """Whether a text looks like a unit: has a letter or %, and is not a range, a flag or a number.

    Args:
        text: Text after a number.

    Returns:
        True if it looks like a unit.
    """
    is_other = not text or text.startswith(("(", "*")) or text.lower() in FLAGS or split_number(text) is not None
    return not is_other and any(char.isalpha() or char == "%" for char in text)


def first_value(variable: str, readings: list[LabReading]) -> LabValue | None:
    """Readings of a biomarker → its first value, unless it is only a limit ("<5", ">90": the lab gives no number).

    Args:
        variable: Biomarker.
        readings: Its readings, in order.

    Returns:
        Value, or None.
    """
    if not readings or readings[0].sign:
        return None
    first = readings[0]
    unit = known_unit(variable, first.unit or "")
    return LabValue(variable, first.text, unit, unit_factor(variable, unit))


def known_unit(variable: str, unit: str) -> str:
    """Unit as the table knows it: as the lab writes it, or else without the flags or range after it.

    Only tried when the unit as written is unknown, so a unit well written is never touched:
    "mg/dL H" → "mg/dL", but "g/L" stays "g/L".

    Args:
        variable: Biomarker.
        unit: Unit as the lab writes it.

    Returns:
        The unit without its marks if that one is known; else the unit as written.
    """
    if unit_factor(variable, unit) is not None:
        return unit
    cleaned = unit
    while (shorter := TRAILING_MARK.sub("", cleaned, count=1)) != cleaned:
        cleaned = shorter
    return cleaned if cleaned and unit_factor(variable, cleaned) is not None else unit


def white_cell(variable: str, readings: list[LabReading], leukocytes: LabValue | None) -> LabValue | None:
    """Readings of a white cell type → its count: the count if the PDF has it, else its % × leukocytes / 100.

    A count without a unit is accepted only if it is its % of the leukocytes (Boadilla writes neither unit),
    and one with a unit unknown for it gives way to its % ("3,6 G/L" and "60 %": 60 % of the leukocytes).
    Impossible leukocytes are not used: the count would be as wrong as them.

    Args:
        variable: Neutrophils, lymphocytes or monocytes.
        readings: Its readings, in order.
        leukocytes: Value of the leukocytes, if known.

    Returns:
        Count, or None.
    """
    readings = [reading for reading in readings if not reading.sign]
    total = leukocytes.number * leukocytes.factor if leukocytes and leukocytes.factor else None
    if total is not None and not is_possible("leukocytes", total):
        total = None  # % × a wrong total would be a wrong count, and the user never sees the leukocytes
    with_unit = [reading for reading in readings if reading.unit and not reading.is_percent]
    with_known_unit = [
        reading for reading in with_unit if unit_factor(variable, known_unit(variable, reading.unit)) is not None
    ]
    if with_known_unit:
        return first_value(variable, with_known_unit)
    percents = [reading for reading in readings if reading.is_percent]
    unknown = [reading for reading in readings if not reading.unit and not reading.is_percent]
    if total:
        pairs = [(count, percent) for count in unknown for percent in percents + unknown if percent is not count]
        matched = next((count for count, percent in pairs if is_count_of(count, percent, total)), None)
        if matched:
            return LabValue(variable, matched.text, LAB_UNITS[variable][0], 1)
        if percents:
            return derived(variable, to_number(percents[0].text) * total / 100)
    if unknown:
        return LabValue(variable, unknown[0].text, "", None)
    return first_value(variable, with_unit) if with_unit else None


def is_count_of(count: LabReading, percent: LabReading, leukocytes: float) -> bool:
    """Whether a count is a % of the leukocytes, give or take PERCENT_MATCH.

    Args:
        count: Reading that may be the count.
        percent: Reading that may be its %.
        leukocytes: Leukocytes, in the unit of the model.

    Returns:
        True if they match.
    """
    expected = to_number(percent.text) * leukocytes / 100
    return expected > 0 and abs(to_number(count.text) - expected) <= PERCENT_MATCH * expected


def vitamin_d(values: dict[str, LabValue]) -> LabValue | None:
    """The total vitamin D; if missing, D3 + D2 if both are known, or D3 alone.

    Args:
        values: Values found.

    Returns:
        Vitamin D, or None.
    """
    total, d3, d2 = (values.get(name) for name in ("vitamin_d", "vitamin_d3", "vitamin_d2"))
    if total or not d3 or d3.factor is None:
        return total
    in_model = d3.number * d3.factor
    if d2 and d2.factor is not None:
        in_model += d2.number * d2.factor
    return derived("vitamin_d", in_model)


def urea(values: dict[str, LabValue]) -> LabValue | None:
    """Urea; if missing, urea from urea nitrogen (BUN).

    Args:
        values: Values found.

    Returns:
        Urea, or None.
    """
    nitrogen = values.get("urea_nitrogen")
    if values.get("urea") or not nitrogen or nitrogen.factor is None:
        return values.get("urea")
    return derived("urea", nitrogen.number * nitrogen.factor * UREA_PER_UREA_NITROGEN)


def derived(variable: str, value: float) -> LabValue:
    """Value worked out by the parser → value in the unit of the model, with two decimals at most.

    Args:
        variable: Biomarker.
        value: Value in the unit of the model.

    Returns:
        Value with factor 1.
    """
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return LabValue(variable, text, LAB_UNITS[variable][0], 1)


def to_number(text: str, variable: str | None = None, factor: float | None = None) -> float:
    """Number as a lab writes it → number: comma or point as decimals, the last one if both.

    A single point before three digits ("7.130") is read as thousands only if, read as decimals,
    the value would be impossible and as thousands it would not.

    Args:
        text: E.g. "4,5", "1.008,95" or "7.130".
        variable: Biomarker, to judge "7.130".
        factor: Factor to the unit of the model, to judge "7.130".

    Returns:
        The number.
    """
    if "," in text and "." in text:
        decimal = "," if text.rfind(",") > text.rfind(".") else "."
        return float(text.replace("." if decimal == "," else ",", "").replace(",", "."))
    for mark in (",", "."):
        if text.count(mark) > 1:
            return float(text.replace(mark, ""))
    number = float(text.replace(",", "."))
    if re.fullmatch(r"\d{1,3}\.\d{3}", text) and variable in PLAUSIBLE_RANGES and factor:
        low, high = PLAUSIBLE_RANGES[variable][2]
        thousands = float(text.replace(".", ""))
        if not low <= number * factor <= high and low <= thousands * factor <= high:
            return thousands
    return number
