"""Tests: App - bioage-monitor command: report of a log file, red if an alert fires.

- The lines the app really writes are understood by the monitor (contract between logs and monitor)
- Without alerts it ends well; with one it exits 1 and says it
- The baseline in git has the bins of the config; written again from PDFs, unreadable ones are left out
"""

# Imports
import json
import logging
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from bioage.app.api import app
from bioage.app.cmd_monitor import monitor, write_baseline
from bioage.app.logs import JsonFormatter, logger
from bioage.app.monitor import request_lines, summarize
from bioage.config.monitoring import MIN_REQUESTS, MISSING_BINS
from bioage.config.paths import MONITORING_BASELINE
from made_up import LAB_VALUES, blood_test_pdf

PERSON = {"lab_values": LAB_VALUES, "age": 45, "sex": "male", "weight": 80, "height": 175}


def run(monkeypatch: pytest.MonkeyPatch, *arguments: str) -> None:
    monkeypatch.setattr("sys.argv", ["bioage-monitor", *arguments])
    monitor()


def test_lines_written_by_the_app_are_understood(tmp_path: Path) -> None:
    logs = tmp_path / "logs.jsonl"
    handler = logging.FileHandler(logs, encoding="utf-8")
    handler.setFormatter(JsonFormatter())
    with TestClient(app) as client:
        logger.addHandler(handler)
        client.post("/api/read?mode=quick", content=blood_test_pdf())
        client.post("/api/read?mode=quick", content=b"not a pdf")
        client.post("/api/calculate", json=PERSON)
        logger.removeHandler(handler)
    handler.close()
    metrics = summarize(request_lines(logs.read_text(encoding="utf-8")))
    assert metrics["read_outcomes"] == {"ok": 1, "not_pdf": 1}
    assert metrics["missing"]["0"] == 1 and metrics["levels"] == {"routine": 1}


def test_report_without_alerts(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    logs = tmp_path / "logs.jsonl"
    line = {"message": "request", "endpoint": "read", "error": None, "missing": 0, "unknown_unit": 0, "ms": 90}
    logs.write_text(json.dumps(line) + "\n", encoding="utf-8")
    run(monkeypatch, str(logs))
    assert "No alerts" in capsys.readouterr().out


def test_alert_exits_1(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    logs = tmp_path / "logs.jsonl"
    line = {"message": "request", "endpoint": "read", "error": "unreadable", "reason": "not_lab", "ms": 90}
    logs.write_text((json.dumps(line) + "\n") * MIN_REQUESTS, encoding="utf-8")
    with pytest.raises(SystemExit) as stop:
        run(monkeypatch, str(logs))
    assert stop.value.code == 1
    assert "ALERT parser" in capsys.readouterr().out


def test_baseline_in_git_has_the_bins_of_the_config() -> None:
    baseline = json.loads(MONITORING_BASELINE.read_text(encoding="utf-8"))
    assert list(baseline["missing"]) == list(MISSING_BINS)
    assert sum(baseline["missing"].values()) == baseline["pdfs"] > 0


def test_write_baseline_leaves_out_what_it_cannot_read(tmp_path: Path) -> None:
    (tmp_path / "a.pdf").write_bytes(blood_test_pdf())
    (tmp_path / "b.pdf").write_bytes(blood_test_pdf(dict(list(LAB_VALUES.items())[4:])))
    (tmp_path / "c.pdf").write_bytes(b"not a pdf")
    write_baseline(tmp_path, tmp_path / "baseline.json")
    baseline = json.loads((tmp_path / "baseline.json").read_text(encoding="utf-8"))
    assert baseline["pdfs"] == 2
    assert baseline["missing"] == {"0": 1, "1-2": 0, "3-5": 1, "6+": 0}
