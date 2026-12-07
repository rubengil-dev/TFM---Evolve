# monitoring/
What `bioage-monitor` compares the logs of the app with:

- `baseline.json` : Routine values missing per bin in the real blood tests of `private/`; counts only, nothing of anyone.

Write it again with `uv run bioage-monitor --write-baseline`, after adding real blood tests to `private/`.
