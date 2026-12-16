# Table and figure index

*Body Weight Responses to Moving Thresholds: Evidence from Weight-Class Reforms*

[Run the analysis](../README.md) · [Main text](#main-text) · [Online Appendix](#online-appendix)

## Main text

[Tables](code/tables_main.R) and [figures](code/figures_main.R) use the [saved estimates](results). The [source list](tables/sources.json) identifies the inputs for each table.

| Paper | Topic | Output | Analysis scripts |
|---|---|---|---|
| Table 1 | Reform and comparison cohorts | [tab2_descriptives.tex](tables/tab2_descriptives.tex) | [h17_descriptives](code/h17_descriptives.R) |
| Table 2 | Moving down to a new limit | [tab3_main.tex](tables/tab3_main.tex) | [h02_causal](code/h02_causal.R) |
| Table 3 | Weight-class choice and body mass on both sides of the limit | [tab5_choice.tex](tables/tab5_choice.tex) | [h02_causal](code/h02_causal.R) |
| Table 4 | Participation and outcomes among returning athletes | [tab4_selection.tex](tables/tab4_selection.tex) | [h05_selection](code/h05_selection.R), [h10_powerlifting](code/h10_powerlifting.R) |
| Table 5 | Identification, inference and measurement | [tab8_robustness.tex](tables/tab8_robustness.tex) | [h02_causal](code/h02_causal.R), [h03_variants](code/h03_variants.R), [h04_identification](code/h04_identification.R), [h04_eventstudy](code/h04_eventstudy.R), [h07_audits](code/h07_audits.R), [h13_revision](code/h13_revision.R), [h13_rr](code/h13_rr.R), [h14_dependence](code/h14_dependence.R) |
| Table 6 | Incentives and heterogeneity | [tab6_heterogeneity.tex](tables/tab6_heterogeneity.tex) | [h05_mechanisms](code/h05_mechanisms.R), [h13_revision](code/h13_revision.R), [h24_heterogeneity](code/h24_heterogeneity.R) |
| Figure 1 | Reform dates and event studies | [Figure1.pdf](figures/Figure1.pdf) | [h13_revision](code/h13_revision.R) |
| Figure 2 | Responses on either side of the new limits | [Figure2.pdf](figures/Figure2.pdf) | [h02_causal](code/h02_causal.R), [h05_mechanisms](code/h05_mechanisms.R), [h10_powerlifting](code/h10_powerlifting.R) |
| Figure 3 | Bunching at old and new limits | [Figure3.pdf](figures/Figure3.pdf) | [h06_bunching](code/h06_bunching.R) |
| Figure 4 | The 2011 powerlifting reform | [Figure4.pdf](figures/Figure4.pdf) | [h10_powerlifting](code/h10_powerlifting.R) |
| Figure 5 | Predictions for the 2026 reform | [Figure5.pdf](figures/Figure5.pdf) | [h08_validation](code/h08_validation.R) |
| Section 3.3 | Sample sizes and record linkage | [h16_counts.json](results/h16_counts.json) | [h00_build_log](code/h00_build_log.R) |

## Inputs

The R scripts use the following saved inputs. The [full analysis](https://github.com/garciawitulski/weight-class-thresholds/tree/harmonized-analysis#readme) includes the code to generate them.

- Table 5, row 8 uses the [gradient boosting estimates](reference/c3_estimators.csv).
- Figure 4, panels b and c use [predictions by distance](../thresholds_nhb/tables/pl4_by_distance.csv), [calibration](../thresholds_nhb/tables/pl4_calibration.csv) and [model transfer results](../thresholds_nhb/tables/pl4_transport.csv) for powerlifting.
- The 2026 analysis evaluates [predictions made before the outcomes were examined](../thresholds_nhb/data/pred_2026_frozen_noname.csv). Figure 5 uses [aggregate estimates](../thresholds_nhb/tables/v3_aggregates.csv) and [prediction scores](../thresholds_nhb/tables/v1_skill.csv). The [interval across reforms](reference/h08_reform_interval.csv) and [prediction metrics](reference/h08_metrics_down.csv) are also included.

The original R run used R 4.6.2. If you already have a local copy of the data, set `OWL_REPO` to the OpenWeightlifting checkout used in the study or `OWL_HARMONIZED` to its harmonized export. The [driver](code/run.R) runs each step in a separate R session. The [last step](code/verify.R) checks the estimates against the included reference files and writes a [summary](results/verification.csv).

## Online Appendix

[Run all appendix analyses](https://github.com/garciawitulski/weight-class-thresholds/tree/harmonized-analysis#readme). The links below open the files in the branch cited in the paper.

### Notes

| Note | Topic |
|---|---|
| A.1 | A framework for body-mass responses to threshold-based incentives |
| A.2 | [Reform dates, scales and sources](../thresholds_nhb/docs/reform_dates.md) |
| A.3 | Definitions used in the analyses of mechanisms |
| A.4 | [Prediction protocol for the 2026 reform](../thresholds_nhb/docs/prediction_protocol.md) |
| A.5 | Order of the prediction exercise, deviations and exploratory analyses |
| A.6 | Measurement of body mass and audits of the records |
| A.7 | Differences between athletes |
| A.8 | Performance |
| A.9 | Effects of interest, identification and estimators |
| A.10 | Additional results and sensitivity analyses |

### Tables

| Paper | Topic | File |
|---|---|---|
| Table B.1 | The weight-class reforms | [tab1_reforms.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/tables/tab1_reforms.tex) |
| Table B.2 | Records remaining after each cleaning step and dates covered, by federation | [s_cleaning.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_cleaning.tex) |
| Table B.3 | Reform and comparison cohorts of 2018 and 2025 | [s_cohorts.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_cohorts.tex) |
| Table B.4 | Estimators of the effect on moving down, athletes within 3% over the new lower limit (percentage points) | [s_estimators.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_estimators.tex) |
| Table B.5 | Effects by distance to the new limits, 2018 and 2025 | [s_distance.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_distance.tex) |
| Table B.6 | Effects on all outcomes, with correction for multiplicity | [s_outcomes.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_outcomes.tex) |
| Table B.7 | Effect on moving down by federation and reform (percentage points) | [s_episodes.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_episodes.tex) |
| Table B.8 | Inference that treats each reform as one event: the reform year against years without a reform | [s_design.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_design.tex) |
| Table B.9 | Three reference situations: a new limit, a line with no force and a limit in force (share moving down, %) | [s_situations.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_situations.tex) |
| Table B.10 | Baseline before the announcement, and persons competing in several federations | [s_sensitivity.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_sensitivity.tex) |
| Table B.11 | The 2025 estimates under alternative assumptions on the weigh-in rules | [s_harmonization.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/tables/supplement/s_harmonization.tex) |
| Table B.12 | The men's 98 kg limit of early 2025: sensitivity of the 2025 estimates (percentage points) | [s_limit98.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_limit98.tex) |
| Table B.13 | The change of the tie-break rule in 2017: comparison cohorts under each rule | [s_tiebreak.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/tables/supplement/s_tiebreak.tex) |
| Table B.14 | Comparisons within the same calendar months: federations that had switched against federations that had not | [s_samemonths.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/tables/supplement/s_samemonths.tex) |
| Table B.15 | Overlap and balance of the cohorts in the main estimator | [s_overlap.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/tables/supplement/s_overlap.tex) |
| Table B.16 | Inference with few reforms and federations | [s_inference.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/tables/supplement/s_inference.tex) |
| Table B.17 | Event study with athlete fixed effects: reform-by-period coefficients (percentage points) | [s_eventstudy.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_eventstudy.tex) |
| Table B.18 | Event study with the reference period placed before the announcement (percentage points) | [s_eventref.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_eventref.tex) |
| Table B.19 | Sensitivity of the event study to violations of parallel trends, reference before the announcement | [s_rr.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/tables/supplement/s_rr.tex) |
| Table B.20 | Limits announced but not in force: cohorts of federations that had not yet switched against their cohorts two years earlier (percentage points) | [s_anticipation.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_anticipation.tex) |
| Table B.21 | Years without a reform: share of athletes within 3% over the assigned limit who moved down (%) | [s_placebo.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_placebo.tex) |
| Table B.22 | Men only: the 2025 limits other than 94 kg in years before and after the 2018 reform | [s_menplacebo.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_menplacebo.tex) |
| Table B.23 | Selection into competing again: effects of interest with participation states and bounds | [s_selection.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/tables/supplement/s_selection.tex) |
| Table B.24 | Follow-up windows: return, joint outcome and the contrast among returners | [s_windows.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/tables/supplement/s_windows.tex) |
| Table B.25 | Losses and gains of body mass: contrasts among returners, effects on the whole cohort and bounds for always-returners | [s_distribution.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/tables/supplement/s_distribution.tex) |
| Table B.26 | Responses to a limit below and to a limit above the baseline mass, by distance | [s_asymmetry.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_asymmetry.tex) |
| Table B.27 | Effect on moving down by the two distances (percentage points) | [s_surface.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_surface.tex) |
| Table B.28 | Athletes bunched under a limit that the reform removed | [s_removed.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_removed.tex) |
| Table B.29 | Limits restored in 2025: response of athletes with and without a history under the set of limits in force until 2018 | [s_history.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_history.tex) |
| Table B.30 | Speed and persistence of the response | [s_speed.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_speed.tex) |
| Table B.31 | Bunching at removed, created and kept limits against a counterfactual density | [s_bunchingformal.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/tables/supplement/s_bunchingformal.tex) |
| Table B.32 | Bunching estimates under alternative windows and counterfactual densities | [s_bunchingsens.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/tables/supplement/s_bunchingsens.tex) |
| Table B.33 | Bunching under old and new limits by quarter around the switch, all weigh-ins, 2018 and 2025 | [s_bunching.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_bunching.tex) |
| Table B.34 | Bunching ratios under limits removed, created and kept: weightlifting in 2026 and powerlifting in 2011 | [s_bunching2.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_bunching2.tex) |
| Table B.35 | Prior position under the old limits and the effect on moving down, athletes within 3% over the new lower limit | [s_prior.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_prior.tex) |
| Table B.36 | Incentive intensity and the effect on moving down, athletes within 3% over the new lower limit | [s_stakes.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_stakes.tex) |
| Table B.37 | Differences in the effect on moving down between groups of athletes, with correction for multiplicity (percentage points) | [s_contrasts.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_contrasts.tex) |
| Table B.38 | Development of the prediction models on the 2018 and 2025 reforms | [s_development.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_development.tex) |
| Table B.39 | Cohorts of the 2026 reform | [s_cohorts2026.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_cohorts2026.tex) |
| Table B.40 | Flow of athletes in the validation of 2026 | [s_flow2026.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_flow2026.tex) |
| Table B.41 | Out-of-sample performance of every candidate model on the 2026 reform, all federations | [s_metrics2026.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_metrics2026.tex) |
| Table B.42 | Primary target in 2026 by federation and by status of the lower limit (selected model) | [s_scopes2026.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_scopes2026.tex) |
| Table B.43 | Primary outcome in 2026 by subgroup (selected model) | [s_subgroups2026.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_subgroups2026.tex) |
| Table B.44 | Brier skill of the selected model of each target against other models, 2026 | [s_skill2026.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_skill2026.tex) |
| Table B.45 | Simple benchmarks for the primary outcome in 2026 | [s_benchmarks2026.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_benchmarks2026.tex) |
| Table B.46 | Observed and predicted rates in 2026, pooled and by federation | [s_aggregates2026.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_aggregates2026.tex) |
| Table B.47 | Primary target in 2026 by distance to the lower limit | [s_distance2026.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_distance2026.tex) |
| Table B.48 | Aggregate accuracy in 2026: mean absolute error of predicted rates across groups (percentage points) | [s_mae2026.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_mae2026.tex) |
| Table B.49 | How far predictions miss when a reform or a federation is unseen, and uncertainty by competition | [s_devcal.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_devcal.tex) |
| Table B.50 | Confirmatory tests fixed in the protocol, 2026 | [s_confirmatory.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_confirmatory.tex) |
| Table B.51 | The 2026 reform by size and direction of the change of the limit below: observed and predicted moves down | [s_shift2026.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_shift2026.tex) |
| Table B.52 | Prediction error in 2026 by size and direction of the change of the limit below | [s_errshift2026.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_errshift2026.tex) |
| Table B.53 | Moves down in 2026 in excess of the no-response benchmark, by distance | [s_excess2026.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_excess2026.tex) |
| Table B.54 | The 2026 reform against the cohort built two years earlier, athletes whose lower limit is new (percentage points) | [s_causal2026.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_causal2026.tex) |
| Table B.55 | The held-out 2026 reform: training data, simple benchmarks and unseen athletes and federations | [s_prediction2.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/tables/supplement/s_prediction2.tex) |
| Table B.56 | Powerlifting, 2011 reform: effects by design, horizon and outcome | [s_powerlifting.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_powerlifting.tex) |
| Table B.57 | Powerlifting, 2011 reform: effect on moving down by distance and by national federation (percentage points) | [s_powerlifting2.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_powerlifting2.tex) |
| Table B.58 | Weightlifting models applied to the powerlifting reform of 2011 without refitting | [s_transport.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_transport.tex) |
| Table B.59 | Use of the men's 98 kg class announced in December 2024 and first use of the 94 kg class that replaced it | [s_audit98.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_audit98.tex) |
| Table B.60 | Weigh-ins recorded exactly at the limit of the class entered, over it and within 250 g under it, by period of the IWF weigh-in rules (2021 to 2026) | [s_auditlimit.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_auditlimit.tex) |
| Table B.61 | Results files that record the class limit as body mass, and the main effects without the athletes who have a record from one of them | [s_limitfiles.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_limitfiles.tex) |
| Table B.62 | Audits: the kept powerlifting limit, timing of the first competition, cleaning and linkage | [s_audits.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/tables/supplement/s_audits.tex) |
| Table B.63 | Effect on moving down by subgroup (percentage points) | [s_het.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_het.tex) |
| Table B.64 | Tests of equality of the effect on moving down across subgroups | [s_hettests.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_hettests.tex) |
| Table B.65 | Effects by age group on moving down, rapid loss of mass and crossing a new upper limit (percentage points) | [s_hetage.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_hetage.tex) |
| Table B.66 | Effect on moving down by sex and by the position of the nearest old limit (percentage points) | [s_hetsex.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_hetsex.tex) |
| Table B.67 | Competitive performance after the reforms, pooled over 2018 and 2025: reduced form, first stage and two-stage least squares | [tab7_performance.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/tables/tab7_performance.tex) |
| Table B.68 | Effects of the 2018 and 2025 reforms on performance, near and far from a new limit (pooled) | [s_perf.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_perf.tex) |
| Table B.69 | Effects on performance by reform, near and far from a new limit | [s_perfreform.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_perfreform.tex) |
| Table B.70 | Effects on performance by distance above the new lower limit (pooled) | [s_perfbands.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_perfbands.tex) |
| Table B.71 | Effects on performance by sex and competitive level, athletes up to 3% above a new lower limit (pooled) | [s_perfsub.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_perfsub.tex) |
| Table B.72 | Tests of equality of the effects on performance across subgroups and distance groups | [s_perftests.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_perftests.tex) |
| Table B.73 | Specifications of the effect on the change in the total and the Sinclair total (percent), athletes up to 3% above a new lower limit | [s_perfladder.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/work/h_main/tables/tex/s_perfladder.tex) |
| Table B.74 | Performance: reduced form, first stage and two-stage least squares | [s_iv.tex](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/tables/supplement/s_iv.tex) |

### Figures

| Paper | Topic | File |
|---|---|---|
| Fig. C.1 | Athletes leave removed limits and gather under new ones | [FigureS1.pdf](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/figures/supplement/FigureS1.pdf) |
| Fig. C.2 | The response follows the reforms in time and across federations | [FigureS2.pdf](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/figures/supplement/FigureS2.pdf) |
| Fig. C.3 | Weigh-ins recorded exactly at the limit of the class entered | [FigureS3.pdf](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/figures/supplement/FigureS3.pdf) |
| Fig. C.4 | Event study for athletes far from the limit and for the difference between near and far athletes | [SupplementaryFigure4.pdf](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/figures/supplement/SupplementaryFigure4.pdf) |
| Fig. C.5 | Calibration of the predictions for the six outcomes in 2026 | [SupplementaryFigure5.pdf](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/figures/supplement/SupplementaryFigure5.pdf) |
| Fig. C.6 | Predicted and observed moves to the class below in 2026, by class and sex | [SupplementaryFigure6.pdf](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/figures/supplement/SupplementaryFigure6.pdf) |
| Fig. C.7 | Excess of weigh-ins under the limits in powerlifting around January 1, 2011 | [SupplementaryFigure7.pdf](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/figures/supplement/SupplementaryFigure7.pdf) |
| Fig. C.8 | Patterns expected from the model of choice of Appendix A.1 | [SupplementaryFigure8.pdf](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/figures/supplement/SupplementaryFigure8.pdf) |
| Fig. C.9 | Which athletes moved down, and performance near and far from a new limit | [SupplementaryFigure10.pdf](https://github.com/garciawitulski/weight-class-thresholds/blob/harmonized-analysis/harmonized/figures/supplement/SupplementaryFigure10.pdf) |
