"""Name of a biomarker as a lab writes it → variable of the app.

- `match_name`   : Lab name → the one variable it matches, or None (none, or more than one).
- `split_sample` : Lab name → name and sample ("U-Glucosa" → "Glucosa", "orina").
- `name_options` : Lab name → texts to try: whole, outside brackets and inside each bracket.
- `variables_of` : Words → variables whose names they match, exact names first.
- `is_match`     : Whether lab words match a name by the start of each word.
- `ruled_out`    : Variables a name rules out: by their own words, and blood ones by fluid words.
- `normalize`    : Text → words as they are compared.
- `plain_words`  : Text → words in lowercase, without accents or punctuation.
"""

# Imports
import re
import unicodedata

from bioage.config.biomarker_names import (
    ALIASES,
    GREEK,
    LAB_NAMES,
    NOISE_WORDS,
    NOT_BLOOD,
    PARSER_NAMES,
    SAMPLE_PREFIXES,
    STOP_WORDS,
)

URINE_VARIABLES = {"urine_acr"}
DROPPED_WORDS = set(STOP_WORDS) | set(NOISE_WORDS)
SAMPLE_PREFIX = re.compile(rf"^\s*({'|'.join(SAMPLE_PREFIXES)})\s*-+\s*", re.IGNORECASE)
BRACKETS = re.compile(r"\(([^()]*)(?:\)|$)")  # also one left open: "Aspartato aminotransferasa (GOT"


def normalize(text: str) -> tuple[str, ...]:
    """Text → words as they are compared: plain words, without stop or noise words, short forms spelled out.

    Args:
        text: E.g. "Concentr. Hb corpuscular media".

    Returns:
        Words, e.g. ("concentr", "hemoglobina", "corpuscular", "media").
    """
    return tuple(ALIASES.get(word, word) for word in plain_words(text) if word not in DROPPED_WORDS)


def plain_words(text: str) -> list[str]:
    """Text → its words in lowercase, without accents or punctuation, Greek letters spelled out.

    Args:
        text: E.g. "γ-GT en suero".

    Returns:
        Words, e.g. ["gamma", "gt", "en", "suero"].
    """
    text = re.sub(r"[ºª]", "", text.lower())  # "nº": NFKD would make it "no"
    text = unicodedata.normalize("NFKD", text)
    for letter, word in GREEK.items():
        text = text.replace(letter, word)
    text = "".join(char for char in text if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9]+", " ", text).split()


# Names and words that rule a variable out, as they are compared
ALL_NAMES = {**LAB_NAMES, **PARSER_NAMES}
NAMES = {variable: [normalize(name) for name in names] for variable, (names, _) in ALL_NAMES.items()}
NOT_IF = {variable: {word for text in words for word in normalize(text)} for variable, (_, words) in ALL_NAMES.items()}
FLUID_WORDS = {word for text in NOT_BLOOD for word in normalize(text)}


def match_name(name: str) -> str | None:
    """Lab name → the one variable it matches, or None: better missing than wrong.

    Args:
        name: Name as the lab writes it, e.g. "ASAT (GOT) (A)".

    Returns:
        Variable of the app or of the parser, e.g. "ast".
    """
    name, sample = split_sample(name)
    options = [tuple(word for word in words if word not in FLUID_WORDS) for words in name_options(name)]
    found = set().union(*(variables_of(words) for words in options if words)) - ruled_out(normalize(f"{sample} {name}"))
    return found.pop() if len(found) == 1 else None


def split_sample(name: str) -> tuple[str, str]:
    """Lab name → the name without the sample written before it, and that sample as a word ("" if not urine).

    Args:
        name: Name as the lab writes it, e.g. "U-Glucosa".

    Returns:
        Name and sample, e.g. ("Glucosa", "orina").
    """
    prefix = SAMPLE_PREFIX.match(name)
    if not prefix:
        return name, ""
    return name[prefix.end() :], SAMPLE_PREFIXES[prefix.group(1).lower()]


def name_options(name: str) -> list[tuple[str, ...]]:
    """Lab name → texts to try, as words: whole first, then outside brackets, then inside each bracket.

    Args:
        name: Name as the lab writes it, without its sample.

    Returns:
        Words of each text, without the empty ones; the whole name always first.
    """
    texts = [name, BRACKETS.sub(" ", name), *BRACKETS.findall(name)]
    whole, *others = [normalize(text) for text in texts]
    return [whole, *[words for words in others if words]]


def variables_of(words: tuple[str, ...]) -> set[str]:
    """Words → variables whose names they match: exact names first; one word, only exact ("calc" ≠ "calcidiol").

    Args:
        words: Words of a lab name.

    Returns:
        Variables matched.
    """
    exact = {variable for variable, names in NAMES.items() if words in names}
    if exact or len(words) == 1:
        return exact
    return {variable for variable, names in NAMES.items() if any(is_match(words, name) for name in names)}


def is_match(words: tuple[str, ...], name: tuple[str, ...]) -> bool:
    """Whether lab words match a name of several words: same number, each the start of the word in the name.

    Args:
        words: Words of a lab name.
        name: Words of a name in the list.

    Returns:
        True if they match.
    """
    return len(words) == len(name) and all(full.startswith(short) for short, full in zip(words, name, strict=True))


def ruled_out(words: tuple[str, ...]) -> set[str]:
    """Variables a whole name rules out: those with a word of their "not if" list, blood ones by fluid words.

    Args:
        words: Words of the whole lab name.

    Returns:
        Variables that the name cannot be.
    """
    found = set(words)
    by_own_words = {variable for variable, not_if in NOT_IF.items() if found & not_if}
    by_fluid = set(NAMES) - URINE_VARIABLES if found & FLUID_WORDS else set()
    return by_own_words | by_fluid
