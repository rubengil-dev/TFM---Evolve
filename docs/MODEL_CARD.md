# Model card: BioAge

## Summary
| | |
|---|---|
| **What it does** | Estimates a biological age from a blood test and, optionally, a few habits |
| **How** | A Cox model gives the risk of dying within 10 years; the biological age is the age at which a typical person of the same sex has that risk, as in PhenoAge (Levine et al., 2018) |
| **Data** | NHANES 1999-2018 (United States): 48,494 adults aged 18 to 79 and 5,425 deaths |
| **Best result** | Same-age C-index of 0.727 in test, against 0.596 with age and sex alone |

## Intended use
- People upload their own blood test in PDF and get an age.
- Only adults aged 18 to 79, the ages of the training data; outside that range the app does not calculate.
- **Not** medical advice, a diagnosis or the state of an organ, and it gives no recommendations.

## Model
- **Algorithm:** Cox proportional hazards (scikit-survival) inside a scikit-learn `Pipeline`.
- **Preprocessing:** clipping to percentiles 0.1 and 99.9, gaps filled with the median of sex and age group, log of skewed variables, scaling and one-hot categories.
- **Four levels**, one model each; the app uses the most complete one the user's data allow. The exact variables are in `src/bioage/config/model_levels.py`.

| Level | Inputs |
|---|---|
| `routine` | Routine blood test, age, sex and BMI |
| `extras` | Routine + tests often requested (e.g. GGT, albumin, vitamin D) |
| `questionnaire` | Routine + smoking, physical activity, hours sitting and hours of sleep |
| `full` | Everything |

- **Output:** biological age, its margin ± (wider when values are missing and in young people at low risk) and the years each group of values adds or takes away.
- **Files:** `src/bioage/models/<level>.joblib`, with the pipeline, its reference and margin, and the fingerprint of the data, the code commit and the library versions it was trained with.
- **Registry:** each level is a registered model in MLflow (`bioage-<level>`); version 1 is the baseline (age and sex), and the app uses the `champion` version. How a version is promoted is in the [README](../README.md#model-registry-and-promotion).

## Training data
- NHANES 1999-2018 with its public linked mortality up to 2019; adults aged 18 to 79, without pregnant women or people without a physical exam or any lab value.
- Lab method changes between cycles corrected with the official CDC equations; impossible values removed.
- No ethnicity or socioeconomic data. The final models are trained on everyone; the figures below come from models trained on train only.

## Evaluation
- **Method:** split 80/20 stratified by cycle and death, every decision taken with 5-fold cross-validation in train, and the test set (9,699 people, 1,086 deaths) looked at once in `notebooks/final_evaluation.ipynb`.
- **Main metric:** Uno's C-index at 10 years **within the same age group**, because age alone already ranks people well: it says what the blood test adds.

| Model | C-index | Same-age C-index (95 % CI) |
|---|---|---|
| Baseline (age and sex) | 0.815 | 0.596 (0.577 to 0.614) |
| `routine` | 0.840 | 0.680 (0.663 to 0.699) |
| `extras` | 0.852 | 0.711 (0.690 to 0.728) |
| `questionnaire` | 0.849 | 0.708 (0.690 to 0.724) |
| `full` | 0.858 | 0.727 (0.708 to 0.743) |

- **Results:** every level beats the previous one, `routine` ties with PhenoAge and the other three beat it. At most 0.012 lost in test against cross-validation, and the median biological age of each age and sex group stays within ±1.1 years of the real age.

## Monitoring and retraining
The outcome (death within 10 years) never reaches the app, so its accuracy cannot be watched in use. `bioage-monitor` watches the logs instead: reads the parser failed, crashes, and drift of how many values each blood test lacks against a baseline of real ones. It is retrained when NHANES publishes new cycles with mortality, and promoted only if it beats the champion. Details in the [README](../README.md#monitoring).

## Limitations
- **Young people at low risk:** few deaths, so the biological age can fall short by 4 to 9.5 years and the ranking is poorer at 18-29; the margin ± is wider there.
- **Population from the United States,** assumed equivalent to the Spanish one; there is no public Spanish data with mortality to check it.
- Some lab methods change between cycles without an official correction (RDW is left out for that reason).
- No survey weights: the figures describe the NHANES sample, not the US population.
- It measures mortality risk translated into age, not ageing itself.
