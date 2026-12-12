# Correspondence between the paper and the files of this repository

Paper: *Body Weight Responses to Moving Thresholds: Evidence from Weight-Class Reforms*, by Christian García-Witulski, with its Online Appendix (Appendix A, supplementary notes; Appendix B, Tables B.1 to B.73; Appendix C, Figs. C.1 to C.9). Paths are relative to the root of this branch. Every table is built from result files by the scripts listed in `harmonized/README.md`, and `harmonized/tables/sources.json` gives the result files behind each main table.

## Main text

| Item | Content | File |
|---|---|---|
| Table 1 | Summary statistics of the reform and comparison cohorts | `harmonized/tables/tab2_descriptives.tex` |
| Table 2 | Effect of the reforms on moving down to a new limit | `harmonized/tables/tab3_main.tex` |
| Table 3 | Class choice and body mass on both sides of a new limit | `harmonized/tables/tab5_choice.tex` |
| Table 4 | Competing again, the joint outcome and the effect among athletes who competed again | `harmonized/tables/tab4_selection.tex` |
| Table 5 | Identification, inference and measurement | `harmonized/tables/tab8_robustness.tex` |
| Table 6 | Incentives and heterogeneity of the response | `harmonized/tables/tab6_heterogeneity.tex` |
| Table 7 | Competitive performance after the reforms: reduced form, first stage and two-stage least squares | `harmonized/tables/tab7_performance.tex` |
| Figure 1 | Weight-class reforms as natural experiments | `harmonized/figures/Figure1.pdf` |
| Figure 2 | Athletes move toward new limits from both sides | `harmonized/figures/Figure2.pdf` |
| Figure 3 | Bunching moves from the removed limits to the new ones, and stays at limits whose reward did not change | `harmonized/figures/Figure3.pdf` |
| Figure 4 | The response replicates in the 2011 powerlifting reform | `harmonized/figures/Figure4.pdf` |
| Figure 5 | Out-of-sample validation of the predictions on the held-out 2026 reform | `harmonized/figures/Figure5.pdf` |
| Section 3.3 | Counts of performances, athletes and persons in weightlifting and powerlifting | `harmonized/results/h16_counts.json` (step `h16`) |

## Online Appendix

| Item | Content | File |
|---|---|---|
| Table B.1 | The weight-class reforms | `harmonized/tables/tab1_reforms.tex` |
| Table B.2 | Records remaining after each cleaning step and dates covered, by federation | `harmonized/work/h_main/tables/tex/s_cleaning.tex` |
| Table B.3 | Reform and comparison cohorts of 2018 and 2025 | `harmonized/work/h_main/tables/tex/s_cohorts.tex` |
| Table B.4 | Estimators of the effect on moving down, athletes within 3% over the new lower limit (percentage points) | `harmonized/work/h_main/tables/tex/s_estimators.tex` |
| Table B.5 | Effects by distance to the new limits, 2018 and 2025 | `harmonized/work/h_main/tables/tex/s_distance.tex` |
| Table B.6 | Effects on all outcomes, with correction for multiplicity | `harmonized/work/h_main/tables/tex/s_outcomes.tex` |
| Table B.7 | Effect on moving down by federation and reform (percentage points) | `harmonized/work/h_main/tables/tex/s_episodes.tex` |
| Table B.8 | Inference that treats each reform as one event: the reform year against years without a reform | `harmonized/work/h_main/tables/tex/s_design.tex` |
| Table B.9 | Three reference situations: a new limit, a line with no force and a limit in force (share moving down, %) | `harmonized/work/h_main/tables/tex/s_situations.tex` |
| Table B.10 | Baseline before the announcement, and persons competing in several federations | `harmonized/work/h_main/tables/tex/s_sensitivity.tex` |
| Table B.11 | The 2025 estimates under alternative assumptions on the weigh-in rules | `harmonized/tables/supplement/s_harmonization.tex` |
| Table B.12 | The men's 98 kg limit of early 2025: sensitivity of the 2025 estimates (percentage points) | `harmonized/work/h_main/tables/tex/s_limit98.tex` |
| Table B.13 | The change of the tie-break rule in 2017: comparison cohorts under each rule | `harmonized/tables/supplement/s_tiebreak.tex` |
| Table B.14 | Comparisons within the same calendar months: federations that had switched against federations that had not | `harmonized/tables/supplement/s_samemonths.tex` |
| Table B.15 | Overlap and balance of the cohorts in the main estimator | `harmonized/tables/supplement/s_overlap.tex` |
| Table B.16 | Inference with few reforms and federations | `harmonized/tables/supplement/s_inference.tex` |
| Table B.17 | Event study with athlete fixed effects: reform-by-period coefficients (percentage points) | `harmonized/work/h_main/tables/tex/s_eventstudy.tex` |
| Table B.18 | Event study with the reference period placed before the announcement (percentage points) | `harmonized/work/h_main/tables/tex/s_eventref.tex` |
| Table B.19 | Sensitivity of the event study to violations of parallel trends, reference before the announcement | `harmonized/tables/supplement/s_rr.tex` |
| Table B.20 | Limits announced but not in force: cohorts of federations that had not yet switched against their cohorts two years earlier (percentage points) | `harmonized/work/h_main/tables/tex/s_anticipation.tex` |
| Table B.21 | Years without a reform: share of athletes within 3% over the assigned limit who moved down (%) | `harmonized/work/h_main/tables/tex/s_placebo.tex` |
| Table B.22 | Men only: the 2025 limits other than 94 kg in years before and after the 2018 reform | `harmonized/work/h_main/tables/tex/s_menplacebo.tex` |
| Table B.23 | Selection into competing again: estimands with participation states and bounds | `harmonized/tables/supplement/s_selection.tex` |
| Table B.24 | Follow-up windows: return, joint outcome and the contrast among returners | `harmonized/tables/supplement/s_windows.tex` |
| Table B.25 | Losses and gains of body mass: effects among returners, on the whole cohort and bounds for always-returners | `harmonized/tables/supplement/s_distribution.tex` |
| Table B.26 | Responses to a limit below and to a limit above the baseline mass, by distance | `harmonized/work/h_main/tables/tex/s_asymmetry.tex` |
| Table B.27 | Effect on moving down by the two distances (percentage points) | `harmonized/work/h_main/tables/tex/s_surface.tex` |
| Table B.28 | Athletes bunched under a limit that the reform removed | `harmonized/work/h_main/tables/tex/s_removed.tex` |
| Table B.29 | Limits restored in 2025: response of athletes with and without a history under the set of limits in force until 2018 | `harmonized/work/h_main/tables/tex/s_history.tex` |
| Table B.30 | Speed and persistence of the response | `harmonized/work/h_main/tables/tex/s_speed.tex` |
| Table B.31 | Bunching at removed, created and kept limits against a counterfactual density | `harmonized/tables/supplement/s_bunchingformal.tex` |
| Table B.32 | Bunching estimates under alternative windows and counterfactual densities | `harmonized/tables/supplement/s_bunchingsens.tex` |
| Table B.33 | Bunching under old and new limits by quarter around the switch, all weigh-ins, 2018 and 2025 | `harmonized/work/h_main/tables/tex/s_bunching.tex` |
| Table B.34 | Bunching ratios under limits removed, created and kept: weightlifting in 2026 and powerlifting in 2011 | `harmonized/work/h_main/tables/tex/s_bunching2.tex` |
| Table B.35 | Prior position under the old limits and the effect on moving down, athletes within 3% over the new lower limit | `harmonized/work/h_main/tables/tex/s_prior.tex` |
| Table B.36 | Incentive intensity and the effect on moving down, athletes within 3% over the new lower limit | `harmonized/work/h_main/tables/tex/s_stakes.tex` |
| Table B.37 | Differences in the effect on moving down between groups of athletes, with correction for multiplicity (percentage points) | `harmonized/work/h_main/tables/tex/s_contrasts.tex` |
| Table B.38 | Development of the prediction models on the 2018 and 2025 reforms | `harmonized/work/h_main/tables/tex/s_development.tex` |
| Table B.39 | Cohorts of the 2026 reform | `harmonized/work/h_main/tables/tex/s_cohorts2026.tex` |
| Table B.40 | Flow of athletes in the validation of 2026 | `harmonized/work/h_main/tables/tex/s_flow2026.tex` |
| Table B.41 | Out-of-sample performance of every candidate model on the 2026 reform, all federations | `harmonized/work/h_main/tables/tex/s_metrics2026.tex` |
| Table B.42 | Primary target in 2026 by federation and by status of the lower limit (selected model) | `harmonized/work/h_main/tables/tex/s_scopes2026.tex` |
| Table B.43 | Primary outcome in 2026 by subgroup (selected model) | `harmonized/work/h_main/tables/tex/s_subgroups2026.tex` |
| Table B.44 | Brier skill of the selected model of each target against other models, 2026 | `harmonized/work/h_main/tables/tex/s_skill2026.tex` |
| Table B.45 | Simple benchmarks for the primary outcome in 2026 | `harmonized/work/h_main/tables/tex/s_benchmarks2026.tex` |
| Table B.46 | Observed and predicted rates in 2026, pooled and by federation | `harmonized/work/h_main/tables/tex/s_aggregates2026.tex` |
| Table B.47 | Primary target in 2026 by distance to the lower limit | `harmonized/work/h_main/tables/tex/s_distance2026.tex` |
| Table B.48 | Aggregate accuracy in 2026: mean absolute error of predicted rates across groups (percentage points) | `harmonized/work/h_main/tables/tex/s_mae2026.tex` |
| Table B.49 | How far predictions miss when a reform or a federation is unseen, and uncertainty by competition | `harmonized/work/h_main/tables/tex/s_devcal.tex` |
| Table B.50 | Confirmatory tests fixed in the protocol, 2026 | `harmonized/work/h_main/tables/tex/s_confirmatory.tex` |
| Table B.51 | The 2026 reform by size and direction of the change of the limit below: observed and predicted moves down | `harmonized/work/h_main/tables/tex/s_shift2026.tex` |
| Table B.52 | Prediction error in 2026 by size and direction of the change of the limit below | `harmonized/work/h_main/tables/tex/s_errshift2026.tex` |
| Table B.53 | Moves down in 2026 in excess of the no-response benchmark, by distance | `harmonized/work/h_main/tables/tex/s_excess2026.tex` |
| Table B.54 | The 2026 reform against the cohort built two years earlier, athletes whose lower limit is new (percentage points) | `harmonized/work/h_main/tables/tex/s_causal2026.tex` |
| Table B.55 | The held-out 2026 reform: training data, simple benchmarks and unseen athletes and federations | `harmonized/tables/supplement/s_prediction2.tex` |
| Table B.56 | Powerlifting, 2011 reform: effects by design, horizon and outcome | `harmonized/work/h_main/tables/tex/s_powerlifting.tex` |
| Table B.57 | Powerlifting, 2011 reform: effect on moving down by distance and by national federation (percentage points) | `harmonized/work/h_main/tables/tex/s_powerlifting2.tex` |
| Table B.58 | Weightlifting models applied to the powerlifting reform of 2011 without refitting | `harmonized/work/h_main/tables/tex/s_transport.tex` |
| Table B.59 | Use of the men's 98 kg class announced in December 2024 and first use of the 94 kg class that replaced it | `harmonized/work/h_main/tables/tex/s_audit98.tex` |
| Table B.60 | Weigh-ins recorded exactly at the limit of the class entered, over it and within 250 g under it, by period of the IWF weigh-in rules (2021 to 2026) | `harmonized/work/h_main/tables/tex/s_auditlimit.tex` |
| Table B.61 | Results files that record the class limit as body mass, and the main effects without the athletes who have a record from one of them | `harmonized/work/h_main/tables/tex/s_limitfiles.tex` |
| Table B.62 | Audits: the kept powerlifting limit, timing of the first competition, cleaning and linkage | `harmonized/tables/supplement/s_audits.tex` |
| Table B.63 | Effect on moving down by subgroup (percentage points) | `harmonized/work/h_main/tables/tex/s_het.tex` |
| Table B.64 | Tests of equality of the effect on moving down across subgroups | `harmonized/work/h_main/tables/tex/s_hettests.tex` |
| Table B.65 | Effects by age group on moving down, rapid loss of mass and crossing a new upper limit (percentage points) | `harmonized/work/h_main/tables/tex/s_hetage.tex` |
| Table B.66 | Effect on moving down by sex and by the position of the nearest old limit (percentage points) | `harmonized/work/h_main/tables/tex/s_hetsex.tex` |
| Table B.67 | Effects of the 2018 and 2025 reforms on performance, near and far from a new limit (pooled) | `harmonized/work/h_main/tables/tex/s_perf.tex` |
| Table B.68 | Effects on performance by reform, near and far from a new limit; the paper omits the row with the Sinclair total with the 250 g deduction added back | `harmonized/work/h_main/tables/tex/s_perfreform.tex` |
| Table B.69 | Effects on performance by distance above the new lower limit (pooled) | `harmonized/work/h_main/tables/tex/s_perfbands.tex` |
| Table B.70 | Effects on performance by sex and competitive level, athletes up to 3% above a new lower limit (pooled) | `harmonized/work/h_main/tables/tex/s_perfsub.tex` |
| Table B.71 | Tests of equality of the effects on performance across subgroups and distance groups | `harmonized/work/h_main/tables/tex/s_perftests.tex` |
| Table B.72 | Specifications of the effect on the change in the total and the Sinclair total (percent), athletes up to 3% above a new lower limit | `harmonized/work/h_main/tables/tex/s_perfladder.tex` |
| Table B.73 | Performance: reduced form, first stage and two-stage least squares | `harmonized/tables/supplement/s_iv.tex` |
| Fig. C.1 | Athletes leave removed limits and gather under new ones | `harmonized/figures/supplement/FigureS1.pdf` |
| Fig. C.2 | The response follows the reforms in time and across federations | `harmonized/figures/supplement/FigureS2.pdf` |
| Fig. C.3 | Weigh-ins recorded exactly at the limit of the class entered | `harmonized/figures/supplement/FigureS3.pdf` |
| Fig. C.4 | Event study for athletes far from the limit and for the difference between near and far athletes | `harmonized/figures/supplement/SupplementaryFigure4.pdf` |
| Fig. C.5 | Calibration of the predictions for the six outcomes in 2026 | `harmonized/figures/supplement/SupplementaryFigure5.pdf` |
| Fig. C.6 | Predicted and observed moves to the class below in 2026, by class and sex | `harmonized/figures/supplement/SupplementaryFigure6.pdf` |
| Fig. C.7 | Excess of weigh-ins under the limits in powerlifting around January 1, 2011 | `harmonized/figures/supplement/SupplementaryFigure7.pdf` |
| Fig. C.8 | Patterns expected from the model of choice of Appendix A.1 | `harmonized/figures/supplement/SupplementaryFigure8.pdf` |
| Fig. C.9 | Which athletes moved down, and performance near and far from a new limit | `harmonized/figures/supplement/SupplementaryFigure10.pdf` |

Appendix A.4 summarizes the prediction protocol, whose full text is `thresholds_nhb/docs/prediction_protocol.md`, and the predictions for 2026 without the name key are `thresholds_nhb/data/pred_2026_frozen_noname.csv`. The numbers quoted in the text come from the result files in `harmonized/results/`, `harmonized/work/h_main/tables/` and `thresholds_nhb/tables/`.
