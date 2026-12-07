# models/

The trained model of each level (fitted pipeline, the biological age reference and its gold columns), one `.joblib` per level: `routine`, `extras`, `questionnaire` and `full`.
Each is the bundle of the `champion` version of its level in MLflow, copied here by `bioage-promote`; training alone does not change them.

Load them with `bioage.app.predict.load_bundle`, never with `joblib` directly: it fails if the installed versions differ from the saved ones.

NOTE: They are in git because the app needs them and its server cannot rebuild them without downloading NHANES.
They live inside the package so that they travel with it when it is installed (PyPI, Docker).
