"""Unit of a biomarker as a lab writes it → factor to the unit of the model.

- `unit_factor`    : Biomarker and lab unit → factor, or None if the unit is unknown for it.
- `normalize_unit` : Lab unit → unit as it is looked up ("10³/µL" → "10^3/ul").
"""

# Imports
import re
import unicodedata

from bioage.config.biomarker_units import LAB_UNITS, UNIT_REWRITES


def unit_factor(variable: str, unit: str) -> float | None:
    """Variable and lab unit → factor that takes its value to the unit of the model.

    Args:
        variable: Variable of the app or of the parser, e.g. "glucose".
        unit: Unit as the lab writes it, e.g. "mmol/L".

    Returns:
        Factor (value × factor = value in the unit of the model), or None if the unit is not known for it.
    """
    return LAB_UNITS[variable][1].get(normalize_unit(unit))


def normalize_unit(unit: str) -> str:
    """Lab unit → unit as it is looked up: lowercase, no accents or spaces, and the rewrites of the config.

    Args:
        unit: Unit as the lab writes it, e.g. "x10³ /µL".

    Returns:
        Unit as it is looked up, e.g. "10^3/ul".
    """
    unit = unicodedata.normalize("NFKD", unit.lower())  # also "³" → "3" and "µ" → "μ"
    unit = re.sub(r"\s+", "", "".join(char for char in unit if not unicodedata.combining(char)))
    for pattern, replacement in UNIT_REWRITES:
        unit = re.sub(pattern, replacement, unit)
    return unit
