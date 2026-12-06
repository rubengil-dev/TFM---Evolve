"""Tests: App - bioage-predict command: result of the people in a JSON file, without the web.

- The example of docs/ gives the same result as the API
- A list gives one answer per person; a person the app cannot calculate → its code; wrong data → the fields
"""

# Imports
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from bioage.app.api import app
from bioage.app.cmd_predict import predict
from bioage.config.paths import ROOT

EXAMPLE = ROOT / "docs" / "example_person.json"


def run(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], path: Path) -> str:
    monkeypatch.setattr("sys.argv", ["bioage-predict", str(path)])
    predict()
    return capsys.readouterr().out


def test_example_same_as_api(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    printed = json.loads(run(monkeypatch, capsys, EXAMPLE))
    with TestClient(app) as client:
        assert printed == client.post("/api/calculate", json=json.loads(EXAMPLE.read_text())).json()


def test_list_answers_each_person(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    person = json.loads(EXAMPLE.read_text())
    people = [person, {**person, "age": 15}, {**person, "sex": "other", "weight": None}]
    path = tmp_path / "people.json"
    path.write_text(json.dumps(people))
    answers = [json.loads(line) for line in run(monkeypatch, capsys, path).splitlines()]
    assert "bio_age" in answers[0]
    assert answers[1] == {"error": "too_young"}
    assert answers[2] == {"invalid": ["sex", "weight"]}
