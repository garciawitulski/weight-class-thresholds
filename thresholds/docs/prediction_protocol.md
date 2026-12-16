# Prediction protocol for the 2026 weightlifting reform

This reading copy uses the current file names. The [original protocol, code and records](https://github.com/garciawitulski/weight-class-thresholds/tree/b4444b95fe77a2bdcccf0cb0191aba12d1133717) preserve the versions used to make the predictions.

The predictions used OpenWeightlifting revision `46bff62fcb2ee25e3c6a8446d143feb723d50081` of 6 December 2026. The protocol was recorded before the follow-up outcomes were examined.

## 1. What is predicted

**Population.** Athletes of the United States, the International Weightlifting Federation (IWF), Australia, the United Kingdom, Switzerland and Ireland who weighed in at least once in the 365 days before 1 August 2026 at a competition run under the outgoing scale, whose median baseline mass has a limit of the 2026 scale below and above it (interior athletes), and who compete at least once under the 2026 scale within 120 days of 1 August 2026 (returners). Switzerland and Ireland contribute no training data and count as unseen federations.

**Targets** (each defined from the median mass at competitions under the new scale within 120 days):

| Target | Definition | Limit it is tied to |
|---|---|---|
| `down` (primary) | follow-up mass at or below the limit of the new scale under the baseline mass | lower |
| `loss2` | follow-up mass at least 2% below baseline | lower |
| `at_lo` | follow-up mass within 1 kg under the lower limit | lower |
| `up_class` | follow-up mass above the limit of the new scale over the baseline mass | upper |
| `gain2` | follow-up mass at least 2% above baseline | upper |
| `at_up` | follow-up mass within 1 kg under the upper limit | upper |

Derived quantities: the share within 1 kg under a limit of the new scale (`at_lo` + `at_up`) and the distribution of athletes across the classes of the new scale (from `down`, `up_class` and their complement).

Participation is not predicted. Whether an athlete returns within 120 days depends on the calendar of competitions, and the predictions are conditional on returning.

## 2. Training data

Returners of the reform cohorts of 2018 (United States, IWF, Australia, United Kingdom) and 2025 (the same four and France), in which every limit was new, and returners of cohorts built with the same rules in years with a stable scale (pseudo-switch on 1 August; 2014 to 2017 under the 1998 scale and 2019, 2022, 2023 and 2024 under the 2018 scale), in which no limit moved. Episode construction is identical in the three reforms: baseline of 365 days before the switch at competitions under the outgoing scale, follow-up of 120 days at competitions under the new scale.

No record dated on or after 1 August 2026 enters the training data, the features or the development of the models. The library (`methods.load_perf`) drops those records unless the flag `UNBLIND` is set, and only the validation script sets it.

## 3. Features (all from records before the switch)

Distance from the baseline mass to the lower and to the upper limit of the new scale (percentage of body mass and kg) and width of the class; whether each of the two limits is new, that is, absent from the outgoing scale; position in the outgoing scale (kg under and over its limits, bunched within 1 kg under an old limit, shift of the limit); sex; log of baseline mass; percentile of the best baseline total within sex and old class; absolute level (standardised residual of the log total on sex and log body mass, coefficients from the training rows); number of baseline competitions (log); masters and junior divisions; international cohort (IWF); places gained or lost by taking the same total to the adjacent class (percentile points, within cohort); indicators for a missing total and for a baseline mass outside the old limits.

**Structure imposed from the choice framework.** Each target is tied to one limit, and the model of that target uses only the status (new or unchanged) of that limit. In the 2018 and 2025 reforms both limits around every athlete were new and in stable years neither was, so the training data cannot separate the two flags; in 2026 many athletes have one limit that moved and one that did not. The side-specific structure settles in advance how the model treats those athletes.

## 4. Model classes and hyperparameters (fixed in `code/pred_lib.py`)

* **Base rate**: prevalence of the target in the reform cohorts of the training data.
* **No response**: the behavioural logit design trained on comparison cohorts (cohorts of 2016 and 2023 with the future limits assigned as lines with no force) and stable years. It states what would be observed if athletes ignored the new limits.
* **Distance only**: logistic regression on the status of the limit, bins of the distance to it and their interaction.
* **Behavioural logit**: L2-regularised logistic regression (C = 1, standardised inputs) with separate distance profiles for new and unchanged limits (linear, quadratic and within-1% terms, distance to the other limit) and, for new limits, interactions with prior bunching, level, international cohort, position in the old scale, stakes, shift, sex and masters.
* **Behavioural logit + federation**: the same with federation effects and federation-by-new-limit effects (zero for unseen federations).
* **Spline logit**: logistic regression (C = 0.3) on cubic B-splines (6 knots, linear extrapolation) of the two distances, kg under the old limit, absolute level and log mass, with spline-by-new-limit terms for the two distances.
* **Gradient boosting**: histogram gradient boosting, depth 3, learning rate 0.05, 300 trees, at least 40 observations per leaf, L2 penalty 1, seed 0.

## 5. Development and selection (2018 and 2025 only)

Leave-one-reform-out validation in both directions (train on 2018 and the stable years of its era, predict 2025; train on 2025 and its era, predict 2018) and leave-one-federation-out validation. Results are in `tables/p1_development.csv`.

**Selection rule.** For each target, the candidate (behavioural logit, behavioural logit + federation, spline logit, gradient boosting, ordered from simplest) with the lowest mean log-loss over the two leave-one-reform-out directions; a simpler candidate within 1% of the best is preferred. The rule was written into `06_predict_dev.py` before the development results were printed.

**Selected models.** `down`: spline logit. `loss2`: gradient boosting. `at_lo`: gradient boosting. `up_class`: behavioural logit. `gain2`: spline logit. `at_up`: gradient boosting. Every class is frozen and will be evaluated; the selected class of each target is the primary prediction.

Development record. The candidate set and the structure were revised once during development, before any 2026 outcome existed in the session: a first version carried the status flags of both limits in every model, the flags turned out to be collinear in the training data, and the side-specific structure and the federation variant were introduced. Mean leave-one-reform-out log-loss of `down` in the final development run: base rate 0.541, no response 0.572, distance only 0.440, behavioural logit 0.448, behavioural logit + federation 0.455, spline logit 0.437, gradient boosting 0.435.

## 6. Evaluation metrics (fixed)

For each target and model, among 2026 returners: Brier score, log-loss, area under the ROC curve, calibration in the large (observed minus predicted, percentage points), calibration slope and intercept (logistic recalibration), expected calibration error over deciles, and Brier skill scores against the base rate and against the no-response benchmark. Confidence intervals from 2,000 athlete-level bootstrap draws. Aggregate accuracy: mean absolute error between predicted and observed rates across distance bins, federations and class-by-sex cells; predicted and observed shares of the six targets; predicted and observed distribution across classes (total variation distance) against a static benchmark that leaves every athlete in the class of the baseline mass. Prediction intervals for aggregate rates combine 100 bootstrap refits of the selected model with binomial sampling; their coverage is reported.

Results will be given pooled, by federation, for the unseen federations (Switzerland and Ireland), and separately for athletes whose limit is new and whose limit is unchanged.

## 7. Confirmatory tests on 2026

1. **Skill.** The Brier score of the selected model for `down` is lower than that of the base rate and lower than that of the no-response benchmark (one-sided bootstrap test at 5% for each).
2. **Calibration.** Pooled calibration in the large within 5 percentage points and calibration slope between 0.7 and 1.3.
3. **New against unchanged limits (contrast within the same months and federations).** Among returners within 3% over their lower limit, the share at or below it is higher where that limit is new than where it is unchanged, with adjustment for the baseline covariates; the rate of the unchanged group is compared with the model's prediction to assess whether an unchanged limit was in fact untreated.
4. **Distance decay.** Among athletes whose lower limit is new, the rate of `down` falls with distance (logistic slope on distance below zero; rates by bin reported).
5. **Relocation of bunching.** Among returners, the share within 1 kg under limits that exist only in the 2026 scale rises from baseline to follow-up and the share under limits that exist only in the outgoing scale falls.

All other analyses of the 2026 data are exploratory and will be labelled as such.

## 8. Degree of independence of the validation

* The choice framework and its predictions were formulated after the 2018 and 2025 reforms had been analysed in earlier versions of this project. The 2026 reform is the only prospective test.
* Before this freeze, the only information from 1 August 2026 onwards that was examined consists of category labels and record counts: they were used to date each federation's switch and to classify every competition by the scale its labels fit. The cleaning rules (duplicates, records discordant with an athlete's trajectory, homonym keys) run mechanically over each athlete's full series, including records after the switch, and their output was not inspected by period.
* No body mass, class change or other outcome of the 2026 cohorts after the switch was calculated, tabulated or plotted before the predictions were fixed. Earlier analyses used data through 6 December 2026 and covered only the 2018 and 2025 reforms. Their logs show that the 2026 records were used only to date changes in the category labels.
* Follow-up after the 2026 switch is short (120 days; the IWF contributes one competition, the World Championships of October 2026). The validation is therefore a test of the early response.

## 9. Original checksums

The SHA-256 values below refer to the [archived files](https://github.com/garciawitulski/weight-class-thresholds/tree/b4444b95fe77a2bdcccf0cb0191aba12d1133717). The first column uses the current paths. Renaming folders and updating comments changed some script checksums. The validation script checks the prediction file against the checksum in `logs/freeze.json` and stops on a mismatch.

Frozen on 2026-12-11T13:41:09Z (UTC). Athletes with predictions: 12,571 (US 7,445, UK 1,732, AUS 1,441, IWF 1,315, IRE 333, CH 305). Training rows: 48,799 (10,178 from reform cohorts, 38,621 from stable years).

| File | SHA-256 |
|---|---|
| `data/pred_2026_frozen.csv` | `15dd52ba6917c6ce166ab009abd63f5302f27297ab15bd8d4c2e03072b24c075` |
| `code/pred_lib.py` | `6f328e0417f7bace9e486eedee7d669c91359189906ea070ce7b856450d70f76` |
| `code/methods.py` | `3ed2fa8965a80e006a690dc9c0266864556d6e97c5fe5fd30bda55d3e293019c` |
| `code/00_config.py` | `df447454b57078df8fe3be4f44f2451ab023fbcdb2dd6e3cc78353931feda36f` |
| `code/02_episodes.py` | `72ab8f0cef195584b38666e389e90f2be829b03a359eb444e7e69ef450839798` |
| `code/06_predict_dev.py` | `855d01a316cb71f4a235ed5f0c25f4305a49fdeec8616911ab167c97397ff2d0` |
| `code/07_freeze.py` | `2466a28dc232ebe5a22b1eac8d965bc4803f89c67d9b1f5baa144fada156e585` |
| `logs/model_selection.json` | `e620ecd35c28ee50664820f8b9ddc3b44195982045a06552b399fa4e54e775b3` |
| `tables/p1_development.csv` | `c578e47e8608c241f7bb82be7b0f2636fbde9eccbe8156d6277ad67bd5858a2e` |
| `data/perf.csv.gz` | `63bf5aaf348d67a9b9b0b47b59ea0d270845dc80d8dc5e278a9842ca5cd7fd35` |

The [prediction record](../logs/prediction_record_2026-12-11.json) includes the original checksum of the bootstrap arrays. The refits finished before any 2026 outcome was examined.


## 10. Amendment before unblinding (11 December 2026)

Written after the freeze and before any 2026 outcome was read. The baseline features show that the limits kept in 2026 (men 60 and 65 kg; women 53, 69 and 77 kg among interior athletes) lie in other classes than the limits that moved, so athletes with a new and with an unchanged lower limit barely overlap in body mass. Confirmatory test 3 keeps the adjusted contrast stated in section 7 as its primary version, and two variants are added and will be reported next to it: the unadjusted difference and the adjusted difference without the body-mass terms. The cohort comparison of 2026 against the cohort built two years earlier (exploratory) is restricted to federations with at least 100 returners in both cohorts. Nothing else changes.
