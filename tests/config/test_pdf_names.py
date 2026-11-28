"""Tests: Config - Names a lab gives to each value, consistent among themselves.

- One entry per lab value of the model, no more, no less
- No name twice in a variable, nor in two variables (it would match none)
- No name has a word that rules its own variable out (it would never match)
- No name of a blood value has a word of urine, stool or other fluids
- Names and words written as the matcher compares them: lowercase and without punctuation
"""

# Imports
import re
import unicodedata

import pytest

from bioage.config.model_levels import EXTRAS, ROUTINE_LAB
from bioage.config.pdf_names import LAB_NAMES, NOT_BLOOD, PARSER_NAMES

ALL_NAMES = {**LAB_NAMES, **PARSER_NAMES}
URINE_VALUES = {"urine_acr"}


def plain(text: str) -> str:
    without_accents = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return without_accents.lower()


def words(text: str) -> set[str]:
    return set(plain(text).split())


def test_one_entry_per_lab_value() -> None:
    assert set(LAB_NAMES) == set(ROUTINE_LAB) | set(EXTRAS)


def test_parser_names_are_not_model_variables() -> None:
    assert set(PARSER_NAMES) & set(LAB_NAMES) == set()


@pytest.mark.parametrize("variable", ALL_NAMES)
def test_no_name_twice_in_a_variable(variable: str) -> None:
    names = [plain(name) for name in ALL_NAMES[variable][0]]
    assert len(names) == len(set(names))


def test_no_name_in_two_variables() -> None:
    owners: dict[str, set[str]] = {}
    for variable, (names, _) in ALL_NAMES.items():
        for name in names:
            owners.setdefault(plain(name), set()).add(variable)
    assert {name: found for name, found in owners.items() if len(found) > 1} == {}


@pytest.mark.parametrize("variable", ALL_NAMES)
def test_no_name_ruled_out_by_its_own_words(variable: str) -> None:
    names, not_if = ALL_NAMES[variable]
    ruled_out = set().union(*(words(word) for word in not_if)) if not_if else set()
    assert [name for name in names if words(name) & ruled_out] == []


@pytest.mark.parametrize("variable", sorted(set(ALL_NAMES) - URINE_VALUES))
def test_blood_names_have_no_fluid_words(variable: str) -> None:
    fluid = set().union(*(words(word) for word in NOT_BLOOD))
    assert [name for name in ALL_NAMES[variable][0] if words(name) & fluid] == []


@pytest.mark.parametrize("variable", ALL_NAMES)
def test_written_as_compared(variable: str) -> None:
    names, not_if = ALL_NAMES[variable]
    assert [text for text in names + not_if if text != text.lower() or re.search(r"[^\w ]", text)] == []
