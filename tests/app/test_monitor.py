"""Tests: App - Logs of the app → metrics, alerts and drift.

- Request lines are found as the app writes them, wrapped by the hosting, or in a JSON list; the rest is skipped
- Metrics: volume, crashes, outcome of the reads (unreadable by its reason), parser failures, missing, levels, p95
- A parser failure: no biomarker in a PDF with text, or values left out by their unit; a scan is not one
- PSI: 0 for the same distribution, large for a different one, finite with empty bins
- Alerts: crashes, parser and drift above their limits fire; below them, or with too few requests, nothing
"""

# Imports
import json

import pytest

from bioage.app.monitor import (
    find_alerts,
    find_request,
    is_parser_failure,
    missing_bins,
    percentile,
    psi,
    request_lines,
    summarize,
)
from bioage.config.monitoring import CRASH_ALERT, DRIFT_ALERT, MIN_REQUESTS, PARSER_ALERT

BASELINE = {"0": 7, "1-2": 4, "3-5": 5, "6+": 0}


def line(endpoint: str = "read", **fields: object) -> dict:
    return {"severity": "INFO", "message": "request", "endpoint": endpoint, "error": None, "ms": 100, **fields}


def reads(ok: int, failed: int) -> list[dict]:
    return [line(missing=0, unknown_unit=0)] * ok + [line(error="unreadable", reason="not_lab")] * failed


def test_request_lines_as_written_wrapped_or_in_a_list() -> None:
    written = json.dumps(line())
    wrapped = json.dumps({"level": "info", "message": written, "source": "lambda"})
    assert request_lines(f"{written}\nStarting server\n{wrapped}\n{{broken") == [line(), line()]
    assert request_lines(json.dumps([{"message": written}, {"message": "other"}])) == [line()]


def test_other_json_lines_are_not_requests() -> None:
    assert find_request('{"message": "Application startup complete"}') is None
    assert find_request(42) is None


def test_summarize() -> None:
    lines = [
        line(missing=0, unknown_unit=0),
        line(missing=4, unknown_unit=2),
        line(error="too_few", missing=9, unknown_unit=0),
        line(error="too_few", missing=7, unknown_unit=1),
        line(error="unreadable", reason="no_text"),
        line(error="unreadable", reason="not_lab", ms=300),
        line("calculate", level="routine"),
        line("calculate", error="crash"),
    ]
    metrics = summarize(lines)
    assert metrics["requests"] == {"read": 6, "calculate": 2}
    assert metrics["crash_share"] == 1 / 8
    assert metrics["read_outcomes"] == {"ok": 2, "too_few": 2, "no_text": 1, "not_lab": 1}
    assert metrics["parser_share"] == 3 / 6
    assert metrics["too_few_by_parser"] == 1
    assert metrics["missing"] == {"0": 1, "1-2": 0, "3-5": 1, "6+": 2}
    assert metrics["levels"] == {"routine": 1}
    assert metrics["p95_ms"] == {"calculate": 100, "read": 300}


@pytest.mark.parametrize(
    ("fields", "failed"),
    [
        ({"error": "unreadable", "reason": "not_lab"}, True),
        ({"missing": 0, "unknown_unit": 1}, True),
        ({"error": "unreadable", "reason": "no_text"}, False),
        ({"error": "too_few", "missing": 9, "unknown_unit": 0}, False),
    ],
)
def test_parser_failure(fields: dict, failed: bool) -> None:
    assert is_parser_failure(line(**fields)) is failed


def test_missing_bins() -> None:
    assert missing_bins([0, 1, 2, 3, 5, 6, 13]) == {"0": 1, "1-2": 2, "3-5": 2, "6+": 2}


def test_psi() -> None:
    assert psi(BASELINE, BASELINE) == pytest.approx(0)
    assert psi(BASELINE, {name: 2 * count for name, count in BASELINE.items()}) < 0.01
    assert psi(BASELINE, {"0": 0, "1-2": 0, "3-5": 0, "6+": 40}) > DRIFT_ALERT


def test_percentile() -> None:
    assert percentile(list(range(1, 101)), 95) == 95
    assert percentile([7], 95) == 7


def test_no_alerts_when_all_is_well() -> None:
    lines = [line(missing=missing, unknown_unit=0) for missing in [0] * 9 + [1] * 5 + [4] * 6]
    assert find_alerts(summarize(lines), BASELINE) == []


def test_parser_alert_fires_above_its_limit() -> None:
    failed = int(MIN_REQUESTS * PARSER_ALERT) + 1
    alerts = find_alerts(summarize(reads(MIN_REQUESTS - failed, failed)), None)
    assert len(alerts) == 1 and alerts[0].startswith("parser")
    assert find_alerts(summarize(reads(MIN_REQUESTS - failed + 1, failed - 1)), None) == []


def test_crash_alert_fires_above_its_limit() -> None:
    crashes = int(MIN_REQUESTS * CRASH_ALERT) + 1
    lines = [line("calculate")] * (MIN_REQUESTS - crashes) + [line("calculate", error="crash")] * crashes
    alerts = find_alerts(summarize(lines), None)
    assert len(alerts) == 1 and alerts[0].startswith("crashes")


def test_drift_alert_fires_when_pdfs_lack_many_more_values() -> None:
    lines = [line(missing=9, unknown_unit=0)] * MIN_REQUESTS
    alerts = find_alerts(summarize(lines), BASELINE)
    assert len(alerts) == 1 and alerts[0].startswith("drift")


def test_too_few_requests_never_alert() -> None:
    lines = [line("calculate", error="crash")] + reads(0, MIN_REQUESTS - 2)
    assert find_alerts(summarize(lines), BASELINE) == []
