"""Logs of the app → metrics, alerts and drift: whether people get an age and whether the parser understands their PDFs.

- `request_lines` : Text of a log file → lines of the app's requests; anything else is skipped.
- `find_request`  : One line or value → the request it carries, also wrapped by the hosting, or None.
- `summarize`     : Request lines → metrics: volume, outcome of the reads, parser failures, levels, latency.
- `is_parser_failure` : Whether the parser failed a read: no biomarker found, or values left out by their unit.
- `missing_bins`  : Routine values missing of each read → count per bin.
- `psi`           : Population Stability Index between two counts per bin.
- `find_alerts`   : Metrics → alerts, only with enough requests to judge.
- `share`         : Part over whole, 0 if there is nothing.
- `percentile`    : A percentile of some numbers.

NOTE: The logs carry nothing of the user (see app/logs.py), so the drift is measured on what they do carry: how
many Routine values each PDF lacks.
"""

# Imports
import json
import math
from collections import Counter

from bioage.config.monitoring import CRASH_ALERT, DRIFT_ALERT, MIN_REQUESTS, MISSING_BINS, PARSER_ALERT, SMOOTHING


def request_lines(text: str) -> list[dict]:
    """Text of a log file → lines of the app's requests, in order; other lines are skipped.

    Args:
        text: The file: one line of JSON per record, or a JSON list (an export of the hosting).

    Returns:
        Lines of the requests.
    """
    stripped = text.lstrip()
    if stripped.startswith("["):
        try:
            records = json.loads(stripped)
        except json.JSONDecodeError:
            records = text.splitlines()
    else:
        records = text.splitlines()
    found = (find_request(record) for record in records)
    return [line for line in found if line is not None]


def find_request(record: object) -> dict | None:
    """One record → the line of a request it carries, as it is or inside a field of the hosting, or None.

    Args:
        record: A line of text, or a value of a JSON list.

    Returns:
        The line of the request, or None.
    """
    if isinstance(record, str):
        start = record.find("{")
        if start < 0:
            return None
        try:
            record = json.loads(record[start:])
        except json.JSONDecodeError:
            return None
    if not isinstance(record, dict):
        return None
    if record.get("message") == "request" and "endpoint" in record:
        return record
    for value in record.values():
        inside = find_request(value) if isinstance(value, str | dict) else None
        if inside is not None:
            return inside
    return None


def summarize(lines: list[dict]) -> dict:
    """Request lines → metrics.

    Args:
        lines: Lines of the requests.

    Returns:
        Volume per endpoint, share of crashes, outcome of the reads, share of reads the parser failed, Routine
        values missing per bin, level of each calculation and latency (p95, ms) per endpoint.
    """
    reads = [line for line in lines if line["endpoint"] == "read"]
    too_few = [line for line in reads if line.get("error") == "too_few"]
    outcomes = Counter(
        line.get("reason", line["error"]) if line.get("error") == "unreadable" else line.get("error") or "ok"
        for line in reads
    )
    latency = {}
    for endpoint in sorted({line["endpoint"] for line in lines}):
        times = [line["ms"] for line in lines if line["endpoint"] == endpoint and "ms" in line]
        latency[endpoint] = percentile(times, 95) if times else None
    return {
        "requests": dict(Counter(line["endpoint"] for line in lines)),
        "crash_share": share(sum(line.get("error") == "crash" for line in lines), len(lines)),
        "reads": len(reads),
        "read_outcomes": dict(outcomes),
        "parser_share": share(sum(is_parser_failure(line) for line in reads), len(reads)),
        "too_few_by_parser": sum(is_parser_failure(line) for line in too_few),
        "missing": missing_bins([line["missing"] for line in reads if "missing" in line]),
        "levels": dict(Counter(line["level"] for line in lines if line["endpoint"] == "calculate" and "level" in line)),
        "p95_ms": latency,
    }


def is_parser_failure(line: dict) -> bool:
    """Whether the parser failed a read: no biomarker in a PDF with text, or values left out by an unknown unit.

    Args:
        line: Line of a read.

    Returns:
        True if it failed.
    """
    return line.get("reason") == "not_lab" or line.get("unknown_unit", 0) > 0


def missing_bins(missing: list[int]) -> dict[str, int]:
    """Routine values missing of each read → how many reads in each bin.

    Args:
        missing: Values missing of each read.

    Returns:
        Bin → reads.
    """
    return {name: sum(low <= count <= high for count in missing) for name, (low, high) in MISSING_BINS.items()}


def psi(expected: dict[str, int], actual: dict[str, int]) -> float:
    """Population Stability Index: how far a distribution moved from the expected one (0: nothing).

    Args:
        expected: Count per bin of the baseline.
        actual: Count per bin now.

    Returns:
        The index: below 0.1 little change, above 0.25 a big one.
    """
    total_expected = sum(expected.values()) + SMOOTHING * len(expected)
    total_actual = sum(actual.get(name, 0) for name in expected) + SMOOTHING * len(expected)
    index = 0.0
    for name, count in expected.items():
        before = (count + SMOOTHING) / total_expected
        now = (actual.get(name, 0) + SMOOTHING) / total_actual
        index += (now - before) * math.log(now / before)
    return index


def find_alerts(metrics: dict, baseline: dict[str, int] | None) -> list[str]:
    """Metrics → alerts; with fewer requests than the least volume, none (a share of a few says nothing).

    Args:
        metrics: Output of `summarize`.
        baseline: Routine values missing per bin of the baseline, or None to skip the drift.

    Returns:
        One text per alert.
    """
    alerts = []
    if sum(metrics["requests"].values()) >= MIN_REQUESTS and metrics["crash_share"] > CRASH_ALERT:
        alerts.append(f"crashes: {metrics['crash_share']:.0%} of the requests (limit {CRASH_ALERT:.0%})")
    if metrics["reads"] >= MIN_REQUESTS and metrics["parser_share"] > PARSER_ALERT:
        alerts.append(f"parser: failed {metrics['parser_share']:.0%} of the reads (limit {PARSER_ALERT:.0%})")
    if baseline is not None and sum(metrics["missing"].values()) >= MIN_REQUESTS:
        drift = psi(baseline, metrics["missing"])
        if drift > DRIFT_ALERT:
            alerts.append(f"drift: Routine values missing, PSI {drift:.2f} (limit {DRIFT_ALERT})")
    return alerts


def share(part: int, whole: int) -> float:
    """Part over whole, 0 if there is nothing.

    Args:
        part: The part.
        whole: The whole.

    Returns:
        The share.
    """
    return part / whole if whole else 0.0


def percentile(numbers: list[float], percent: float) -> float:
    """A percentile of some numbers, by the nearest rank.

    Args:
        numbers: The numbers, at least one.
        percent: Which percentile (0-100).

    Returns:
        The value under which that percent of the numbers fall.
    """
    ordered = sorted(numbers)
    return ordered[max(0, math.ceil(percent / 100 * len(ordered)) - 1)]
