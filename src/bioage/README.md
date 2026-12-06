# bioage/

The project package: from the NHANES download to the biological age of a person.

- `main.py`: entry point of the pipeline, runs every step in order (`uv run bioage-train`); the prediction command is `app/cmd_predict.py` (`uv run bioage-predict`), apart because the app does not install the pipeline libraries.
- `config/`: paths, external sources and study tables. No logic.
- `pipeline/`: one file per step, numbered, each with its `run()`.
- `modeling/`: the steps of the model.
- `models/`: the trained model of each level, inside the package so that it travels with it.
- `app/`: what the app runs, starting with `predict.py`.
- `utils/`: functions shared across the project, one file per topic.
