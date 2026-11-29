"""Values of the model the PDF lacks → worked out from their pair with an exact formula, if the PDF has it.

- `estimate_missing` : Values found → the same, plus the missing ones its pairs give, if they are possible.
- `FORMULAS`         : For each value, the pairs that give it and how (all in the units of the model).

The formulas are exact, not fitted: they are how the lab itself computes the indices of the blood count,
or a subtraction (HDL = total − non-HDL). So a value worked out is as good as one written in the PDF.
"""

# Imports
from collections.abc import Callable

from bioage.app.validation import is_possible

Formula = tuple[str, tuple[str, ...], Callable[..., float]]

# fmt: off
FORMULAS: list[Formula] = [
    # value          from                              how
    ("hemoglobin",   ("mchc", "hematocrit"),          lambda mchc, hematocrit: mchc * hematocrit / 100),
    ("hemoglobin",   ("mch", "erythrocytes"),         lambda mch, erythrocytes: mch * erythrocytes / 10),
    ("erythrocytes", ("hematocrit", "mcv"),           lambda hematocrit, mcv: hematocrit * 10 / mcv),
    ("erythrocytes", ("hemoglobin", "mch"),           lambda hemoglobin, mch: hemoglobin * 10 / mch),
    ("mchc",         ("hemoglobin", "hematocrit"),    lambda hemoglobin, hematocrit: hemoglobin / hematocrit * 100),
    ("mchc",         ("mch", "mcv"),                  lambda mch, mcv: mch / mcv * 100),
    ("hdl",          ("total_cholesterol", "non_hdl"), lambda total, non_hdl: total - non_hdl),
    ("albumin",      ("total_protein", "globulin"),   lambda total, globulin: total - globulin),
]
# fmt: on


def estimate_missing(values: dict[str, float]) -> dict[str, float]:
    """Values found → the same, plus each missing value of the model that a pair of found values gives.

    The formulas are tried again until none adds anything: a value worked out can give another one
    (hemoglobin from MCHC and hematocrit, then erythrocytes from hemoglobin and MCH).
    A value worked out that is impossible is left out: it would come from a wrong pair, not from the person.

    Args:
        values: Values found, in the units of the model, support values included.

    Returns:
        The values, with the ones worked out.
    """
    values = dict(values)
    added = True
    while added:
        added = False
        for target, sources, formula in FORMULAS:
            if target in values or not all(values.get(source, 0) > 0 for source in sources):
                continue
            estimate = formula(*(values[source] for source in sources))
            if is_possible(target, estimate):
                values[target] = estimate
                added = True
    return values
