"""Commands of the project, one function each (see `[project.scripts]` in pyproject.toml).

- `train`   : `uv run bioage-train`, Bronze → Silver raw → Silver clean → Gold → model
- `predict` : `uv run bioage-predict <file>.json`, one line of JSON per person: the app's calculation without the web
- `answer`  : One person → their result, or why it cannot be calculated

NOTE: The entry point sits above everything, so it is the only module outside app/ allowed to import from it.
"""

# Imports
import argparse
import json
import logging
from pathlib import Path

from pydantic import ValidationError

from bioage.app.calculate import calculate
from bioage.app.predict import load_bundle
from bioage.app.schemas import AppError, Person
from bioage.config.model_levels import LEVEL_COLUMNS
from bioage.pipeline import (
    s1_download_bronze,
    s2_build_raw_silver,
    s3_build_clean_silver,
    s4_build_gold,
    s5_build_model,
)


def train() -> None:
    """Run every pipeline step in order."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    s1_download_bronze.run()
    s2_build_raw_silver.run()
    s3_build_clean_silver.run()
    s4_build_gold.run()
    s5_build_model.run()


def predict() -> None:
    """Print one line per person in the JSON file given (one person or a list): their result, or why not."""
    parser = argparse.ArgumentParser(description="Biological age of the people in a JSON file.")
    parser.add_argument("file", type=Path, help="JSON with one person or a list, as /api/calculate receives them")
    people = json.loads(parser.parse_args().file.read_text(encoding="utf-8"))
    bundles = {level: load_bundle(level) for level in LEVEL_COLUMNS}
    for raw in people if isinstance(people, list) else [people]:
        print(answer(raw, bundles))


def answer(raw: dict, bundles: dict[str, dict]) -> str:
    """One person → their result as one line of JSON, or the reason why it cannot be calculated.

    Args:
        raw: Data of the person, as written in the file.
        bundles: Bundle of each level.

    Returns:
        The result; {"invalid": fields} if the data do not match the schema; {"error": code} if the app cannot
        calculate. The same as the API answers.
    """
    try:
        return calculate(Person.model_validate(raw), bundles).model_dump_json()
    except ValidationError as error:
        return json.dumps({"invalid": [".".join(map(str, detail["loc"])) for detail in error.errors()]})
    except AppError as error:
        return json.dumps({"error": error.code})
