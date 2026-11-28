"""Tests: Config - Consistency between config files, without data.

- Every Gold predictor used by a model or discarded with its reason; nothing discarded outside Gold
- Model variables with what the app needs to check them
- Plausible ranges in order (low below high, normal inside the limits) and only for Gold variables
- Log and squared terms only for model variables
- One algorithm and one saved model per level
- Result groups: every model variable but age and sex in one, habits = questionnaire
- Biomarker names: one entry per lab value; no name twice, in two variables or ruled out by its own words
- Biomarker units: one entry per name; the unit of the ranges with factor 1, written as looked up, factors > 0
"""

# Imports
import pytest

from bioage.app.pdf_reader.convert_units import normalize_unit
from bioage.app.pdf_reader.standardize_names import normalize
from bioage.config.app import BLOOD_GROUPS, HABIT_GROUPS, OTHER
from bioage.config.biomarker_names import LAB_NAMES, NOT_BLOOD, PARSER_NAMES
from bioage.config.biomarker_units import LAB_UNITS
from bioage.config.gold_columns import DERIVED_FEATURES, ID_COLUMNS, OUTCOME_COLUMNS, SELECTED_PREDICTORS
from bioage.config.model_levels import DISCARDED, EXTRAS, LEVEL_COLUMNS, LEVEL_MODELS, QUESTIONNAIRE, ROUTINE_LAB
from bioage.config.paths import TRAINED_MODELS
from bioage.config.plausible_ranges import PLAUSIBLE_RANGES
from bioage.config.study import CATEGORICAL_LEVELS, LOG_VARIABLES, SQUARED_VARIABLES

GOLD_PREDICTORS = SELECTED_PREDICTORS + DERIVED_FEATURES
MODEL_VARIABLES = set().union(*LEVEL_COLUMNS.values())
BIOMARKERS = {**LAB_NAMES, **PARSER_NAMES}
URINE_VALUES = {"urine_acr"}


def test_model_variables_in_gold() -> None:
    assert MODEL_VARIABLES - set(GOLD_PREDICTORS) == set()


def test_every_gold_predictor_used_or_discarded() -> None:
    assert set(GOLD_PREDICTORS) - MODEL_VARIABLES - set(DISCARDED) == set()


def test_no_variable_used_and_discarded() -> None:
    assert MODEL_VARIABLES & set(DISCARDED) == set()


def test_discarded_variables_in_gold() -> None:
    assert set(DISCARDED) - set(GOLD_PREDICTORS) == set()


def test_numeric_model_variables_have_plausible_range() -> None:
    numeric = MODEL_VARIABLES - set(CATEGORICAL_LEVELS) - {"age"}
    assert numeric - set(PLAUSIBLE_RANGES) == set()


def test_plausible_ranges_in_order() -> None:
    for variable, (_, normal, limits, _) in PLAUSIBLE_RANGES.items():
        low, high = limits
        assert low < high, variable
        if normal is not None:
            assert low <= normal[0] <= normal[1] <= high, variable


def test_plausible_ranges_only_for_gold_columns() -> None:
    assert set(PLAUSIBLE_RANGES) - set(ID_COLUMNS + OUTCOME_COLUMNS + GOLD_PREDICTORS) == set()


def test_log_and_squared_only_for_model_variables() -> None:
    assert set(LOG_VARIABLES + SQUARED_VARIABLES) - MODEL_VARIABLES == set()


def test_every_level_has_algorithm_and_saved_model() -> None:
    assert set(LEVEL_COLUMNS) == set(LEVEL_MODELS)
    assert all((TRAINED_MODELS / f"{level}.joblib").exists() for level in LEVEL_COLUMNS)


def test_every_variable_is_in_one_group() -> None:
    grouped = [column for members in [*BLOOD_GROUPS.values(), *HABIT_GROUPS.values()] for column in members]
    assert sorted(grouped) == sorted(set(LEVEL_COLUMNS["full"]) - {"age", "sex"})


def test_habit_groups_are_the_questionnaire() -> None:
    assert [column for members in HABIT_GROUPS.values() for column in members] == QUESTIONNAIRE


def test_other_is_a_blood_group() -> None:
    assert OTHER in BLOOD_GROUPS


# Biomarker names


def words_of(texts: list[str]) -> set[str]:
    return {word for text in texts for word in normalize(text)}


def test_one_name_entry_per_lab_value() -> None:
    assert set(LAB_NAMES) == set(ROUTINE_LAB) | set(EXTRAS)


def test_parser_names_are_not_model_variables() -> None:
    assert set(PARSER_NAMES) & set(LAB_NAMES) == set()


@pytest.mark.parametrize("variable", BIOMARKERS)
def test_no_name_twice_in_a_variable(variable: str) -> None:
    names = [normalize(name) for name in BIOMARKERS[variable][0]]
    assert len(names) == len(set(names))


def test_no_name_in_two_variables() -> None:
    owners: dict[tuple[str, ...], set[str]] = {}
    for variable, (names, _) in BIOMARKERS.items():
        for name in names:
            owners.setdefault(normalize(name), set()).add(variable)
    assert {name: found for name, found in owners.items() if len(found) > 1} == {}


@pytest.mark.parametrize("variable", BIOMARKERS)
def test_no_name_ruled_out_by_its_own_words(variable: str) -> None:
    names, not_if = BIOMARKERS[variable]
    assert [name for name in names if words_of([name]) & words_of(not_if)] == []


@pytest.mark.parametrize("variable", sorted(set(BIOMARKERS) - URINE_VALUES))
def test_blood_names_have_no_fluid_words(variable: str) -> None:
    assert [name for name in BIOMARKERS[variable][0] if words_of([name]) & words_of(NOT_BLOOD)] == []


# Biomarker units


def test_units_for_every_name_entry() -> None:
    assert set(LAB_UNITS) == set(BIOMARKERS)


@pytest.mark.parametrize("variable", sorted(set(LAB_UNITS) & set(PLAUSIBLE_RANGES)))
def test_model_unit_is_the_one_of_the_ranges(variable: str) -> None:
    assert LAB_UNITS[variable][0] == PLAUSIBLE_RANGES[variable][0]


@pytest.mark.parametrize("variable", LAB_UNITS)
def test_model_unit_has_factor_one(variable: str) -> None:
    model_unit, factors = LAB_UNITS[variable]
    assert factors.get(normalize_unit(model_unit)) == 1


@pytest.mark.parametrize("variable", LAB_UNITS)
def test_lab_units_written_as_looked_up(variable: str) -> None:
    assert [unit for unit in LAB_UNITS[variable][1] if normalize_unit(unit) != unit] == []


@pytest.mark.parametrize("variable", LAB_UNITS)
def test_factors_are_positive(variable: str) -> None:
    assert all(factor > 0 for factor in LAB_UNITS[variable][1].values())
