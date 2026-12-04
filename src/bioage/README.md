# bioage/

The project package: from the NHANES download to the biological age of a person.

- `main.py`: the commands, one function each: `train` runs every pipeline step in order (`uv run bioage-train`) and `predict` gives the result of the people in a JSON file (`uv run bioage-predict`).
- `config/`: paths, external sources and study tables. No logic.
- `pipeline/`: one file per step, numbered, each with its `run()`.
- `modeling/`: the steps of the model.
- `app/`: what the app runs, starting with `predict.py`.
- `utils/`: functions shared across the project, one file per topic.
