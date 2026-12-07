"""Monitoring of the app from its logs: alerts and drift.

- Least volume to judge
- Alerts: share of reads the parser failed, share of requests where the code failed
- Drift: Routine values missing, in bins, against the baseline of real blood tests
"""

# Least volume: with fewer requests a share says nothing, so no alert is raised
MIN_REQUESTS = 20

# Alerts: share above which something is wrong
PARSER_ALERT = 0.20  # reads where the parser failed: no biomarker found (not_lab) or values left out by their unit
CRASH_ALERT  = 0.02  # requests where the code failed (5xx)

# Drift: PSI of the Routine values missing against the baseline; above 0.25 is a big change (rule of thumb)
DRIFT_ALERT  = 0.25
MISSING_BINS = {
    "0":   (0, 0),
    "1-2": (1, 2),
    "3-5": (3, 5),
    "6+":  (6, 99),
}
SMOOTHING    = 0.5   # added to the count of each bin: an empty bin would make the PSI infinite
