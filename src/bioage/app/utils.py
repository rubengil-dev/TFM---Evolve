"""Functions shared within the app.

- `bmi`            : Body mass index.
- `routine_missing`: Routine lab values missing.
- `extras_known`   : Extras known.
- `max_missing`    : Most Routine values that can be missing in a mode.
"""

# Imports
from bioage.app.schemas import Mode
from bioage.config.app import MODE_LEVELS
from bioage.config.model_levels import EXTRAS, ROUTINE_LAB


def bmi(weight: float, height: float) -> float:
    """Body mass index.

    Args:
        weight: Weight (kg).
        height: Height (cm).

    Returns:
        BMI (kg/m2).
    """
    return weight / (height / 100) ** 2


def routine_missing(variables: set[str]) -> int:
    """Routine lab values missing.

    Args:
        variables: Lab variables known.

    Returns:
        How many are missing.
    """
    return len(set(ROUTINE_LAB) - variables)


def extras_known(variables: set[str]) -> int:
    """Extras known.

    Args:
        variables: Lab variables known.

    Returns:
        How many there are.
    """
    return len(set(EXTRAS) & variables)


def max_missing(bundles: dict[str, dict], mode: Mode) -> int:
    """Most Routine values that can be missing in a mode, measured when its model was trained.

    Args:
        bundles: Bundle of each level.
        mode: Mode of the person.

    Returns:
        How many can be missing.
    """
    return len(bundles[MODE_LEVELS[mode]]["margin"]["routine_missing"]) - 1
