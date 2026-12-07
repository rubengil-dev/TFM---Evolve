# app/
What the app runs:

- `api.py`: Web server; receives the requests and hands them to the rest.
- `schemas.py`: What enters and leaves each endpoint, and its error.
- `calculate.py`: Picks the model and calculates the result.
- `correct.py`: Values the user corrected, in model units, and those still impossible.
- `validation.py`: Checks before calculating.
- `predict.py`: Loads a saved model and computes the biological age.
- `cmd_predict.py`: Only for the `bioage-predict` command: the result of the people in a JSON file, without the web.
- `utils.py`: Functions shared within the app.
- `logs.py`: One line of JSON per request, with nothing of the user.
- `monitor.py`: Logs → metrics, alerts and drift.
- `cmd_monitor.py`: Only for the `bioage-monitor` command: report of a log file, red if an alert fires.
- `pdf_reader/`: Reads a blood test in PDF: the values of the model, and age and sex if it has them.

Run it with `uv run uvicorn bioage.app.api:app --reload`; the endpoints can be tried at http://127.0.0.1:8000/docs.
