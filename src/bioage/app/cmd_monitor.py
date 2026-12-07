"""Only for the `bioage-monitor` command: logs of the app → report, with an error exit if an alert fires.

Run it with `uv run bioage-monitor <logs file>` (logs exported from the hosting, or the output of Docker), and
`uv run bioage-monitor --write-baseline` to measure the baseline again from the real blood tests of private/.

- `monitor`        : Print the report of a log file; exit 1 if there is an alert.
- `report`         : Metrics and alerts → text to read.
- `write_baseline` : Real blood tests of private/ → Routine values missing per bin, saved as the baseline.

NOTE: It lives in app/ because the baseline reads PDFs with the app's reader, and nothing outside app/ imports it.
"""

# Imports
import argparse
import json
import sys
from pathlib import Path

from bioage.app.monitor import find_alerts, missing_bins, psi, request_lines, summarize
from bioage.app.pdf_reader.read_pdf import read_pdf
from bioage.app.schemas import AppError
from bioage.config.paths import MONITORING_BASELINE, REAL_PDFS

NO_LIMIT = 99  # every value can be missing: the baseline counts them, it does not refuse


def monitor() -> None:
    """Print the report of the log file given; exit 1 if an alert fires, so that a job turns red."""
    parser = argparse.ArgumentParser(description="Metrics, alerts and drift of the app from its logs.")
    parser.add_argument("logs", type=Path, nargs="?", help="Logs: one JSON line per record, or a JSON list")
    parser.add_argument("--baseline", type=Path, default=MONITORING_BASELINE, help="Baseline of the drift")
    parser.add_argument("--write-baseline", action="store_true", help="Measure the baseline from private/")
    arguments = parser.parse_args()
    if arguments.write_baseline:
        write_baseline(REAL_PDFS, arguments.baseline)
        print(f"Baseline written to {arguments.baseline}")
        return
    if arguments.logs is None:
        parser.error("give a logs file, or --write-baseline")
    metrics = summarize(request_lines(arguments.logs.read_text(encoding="utf-8")))
    baseline = json.loads(arguments.baseline.read_text(encoding="utf-8")) if arguments.baseline.exists() else None
    alerts = find_alerts(metrics, baseline["missing"] if baseline else None)
    print(report(metrics, alerts, baseline["missing"] if baseline else None))
    if alerts:
        sys.exit(1)


def report(metrics: dict, alerts: list[str], baseline: dict[str, int] | None) -> str:
    """Metrics and alerts → text to read.

    Args:
        metrics: Output of `summarize`.
        alerts: Output of `find_alerts`.
        baseline: Routine values missing per bin of the baseline, or None.

    Returns:
        The report.
    """
    drift = f"{psi(baseline, metrics['missing']):.2f}" if baseline else "no baseline"
    lines = [
        f"Requests:            {metrics['requests']}",
        f"Crashes:             {metrics['crash_share']:.1%}",
        f"Reads:               {metrics['reads']}, {metrics['read_outcomes']}",
        f"Parser failed:       {metrics['parser_share']:.1%} of the reads",
        f"too_few by parser:   {metrics['too_few_by_parser']}",
        f"Routine missing:     {metrics['missing']} (PSI against baseline: {drift})",
        f"Levels:              {metrics['levels']}",
        f"Latency p95 (ms):    {metrics['p95_ms']}",
    ]
    lines += [f"ALERT {alert}" for alert in alerts] or ["No alerts"]
    return "\n".join(lines)


def write_baseline(folder: Path, target: Path) -> None:
    """Real blood tests → Routine values missing per bin, saved as the baseline (counts only, nothing of anyone).

    Args:
        folder: Folder with the PDFs.
        target: JSON to write.
    """
    missing = []
    for pdf in sorted(folder.glob("*.pdf")):
        try:
            missing.append(read_pdf(pdf.read_bytes(), NO_LIMIT).counts["missing"])
        except AppError:
            continue  # not a blood test we read (on purpose in the tests): not part of the baseline
    baseline = {"source": "real blood tests of private/", "pdfs": len(missing), "missing": missing_bins(missing)}
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(baseline, indent=2) + "\n", encoding="utf-8")
