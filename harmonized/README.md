# Harmonised analysis

This folder holds the code and the results of the analyses that complete the main analysis in `thresholds_nhb/`:

* the 2025 weigh-ins put on a common basis, body mass without the competition costume, to remove the change in how the International
  Weightlifting Federation recorded body mass during the window of the 2025 reform (from 26 July 2023 athletes were weighed in the
  costume, and from 17 March 2025 250 g was deducted from every athlete), and every analysis of the 2025 reform repeated on that basis;
* the powerlifting analysis without the athletes next to the women's 52 kg limit, which the 2011 reform kept;
* the supplementary analyses of the manuscript: alternative treatments of the weigh-in rules, identification checks (a comparison
  cohort under the same tie-break rule, comparisons within the same calendar months, years without a reform, inference with few
  reforms), effects on competing again and Lee bounds, bunching against a counterfactual density, relative-magnitudes bounds,
  bootstrap standard errors for designs that share a federation, follow-up windows ended before the announcement of the 2026 limits,
  performance, audits of the records, and exploratory checks of the frozen 2026 predictions;
* the tables and figures of the manuscript and of its supplement that these analyses produce.

The frozen project in `thresholds_nhb/` is only read. Its scripts run unchanged, with their output paths pointed to
`harmonized/work/h_main/` (`code/common.py`, functions `frozen_env` and `run_frozen`), and nothing is written under
`thresholds_nhb/` except by the frozen extension scripts of the step `ext` below, which rebuild files that are already distributed.
The frozen 2026 predictions and the prediction protocol are not modified.

## Running the code

From the root of the repository, after the main analysis:

```
python3 thresholds_nhb/code/run_all.py        # main analysis (writes thresholds_nhb/data, tables, logs and figures)
python3 harmonized/run_all.py                 # frozen extensions (step ext), then every harmonised step, tables and figures
python3 harmonized/run_all.py h12 h13         # selected steps
```

The step `ext` runs the frozen extension scripts `23_lifts.py`, `24_heterogeneity.py`, `25_performance.py`, `26_weighin_audit.py` and
`16c_tables_ext.py` of `thresholds_nhb/code/`, which compute lift-level outcomes, heterogeneity, performance, the audit of the weigh-in
records and their LaTeX tables on the frozen data. The figures need the Liberation Sans fonts (the glyph widths of Arial); pass another
folder of font files to `figures.py` if they are not in `/usr/share/fonts/truetype/liberation`. The software versions are those of the
main analysis (Python 3.13, pandas 3.0.5, NumPy 2.5.3, SciPy 1.18.1, statsmodels 0.15.0, scikit-learn 1.9.1, matplotlib 3.11.2).

## Steps

| Step | Script | What it does | Writes |
|---|---|---|---|
| ext | `thresholds_nhb/code/23_lifts.py` to `26_weighin_audit.py`, `16c_tables_ext.py` | Frozen extensions on the frozen data | `thresholds_nhb/data/lifts.csv.gz`, `tables/aud_*`, `het_*`, `prf_*`, `tables/tex/s_*` |
| h01 | `h01_harmonize.py` | Weigh-ins as body mass without the costume; every episode rebuilt with the frozen `02_episodes.py` | `work/h_main/data/`, `results/h01_check.json` |
| h02 | `h02_rerun_frozen.py` | Frozen `03_causal.py`, `04_eventstudy.py`, `05_mechanisms.py` and `13_revision.py` on the harmonised records | `work/h_main/tables/` |
| h07 | `h07_performance_audit.py` | Performance (frozen `25_performance.py`), reduced form, first stage and two-stage least squares; timing of the first competition | `results/h07_iv.csv`, `h07_timing.csv` |
| h10 | `h10_powerlifting.py` | Powerlifting without the athletes next to the kept 52 kg limit (frozen `11_powerlifting.py`), heterogeneity (frozen `24_heterogeneity.py`) | `work/h_main/data/pl/`, `work/h_main/tables/pl*`, `het_*`, `results/h10_pl_sample.json` |
| h09 | `h09_supp_tables.py` | 2026 validation and exploratory 2026 analyses (frozen `08_validate_2026.py`, `08d_posthoc_2026.py`); LaTeX tables (frozen `16_tables.py`, `16c_tables_ext.py`) | `work/h_main/tables/`, `results/h09_validation_identical.json` |
| h03 | `h03_harmonization_variants.py` | 2025 estimates under costumes of 150 to 350 g, other adoption dates and other placements of records at the limit | `results/h03_harmonization_variants.csv` |
| h04 | `h04_identification.py` | Tie-break rule, comparisons within the same calendar months, overlap, inference with few reforms | `results/h04_*.csv` |
| h05 | `h05_selection.py` | Effects on competing again, joint outcome, Lee bounds, follow-up windows | `results/h05_*.csv` |
| h06 | `h06_bunching.py` | Bunching at removed, created and kept limits against a counterfactual density | `results/h06_*.csv` |
| h07b | `h07b_pl52.py` | The kept women's 52 kg limit in the frozen powerlifting estimates | `results/h07_powerlifting52.csv` |
| h07c | `h07c_pl_samemonths.py` | Powerlifting: adopting federations against USA Powerlifting in the same months | `results/h07c_pl_samemonths_diag.csv` |
| h07d | `h07d_cleaning.py` | Cleaning and linkage of records | `results/h07_cleaning.csv` |
| h08 | `h08_prediction.py` | Exploratory checks of the frozen 2026 predictions: training data cleaned before the switch or harmonised, simple benchmarks, athletes and federations absent from training, error across held-out reforms | `results/h08_*` |
| h11 | `h11_limitfiles.py` | Main effects without results files that record the class limit as body mass | `results/h11_limitfiles.csv` |
| h12 | `h12_selection_distribution.py` | Effects on competing again and Lee bounds for losses, gains and changes of 2% or more of body mass | `results/h12_selection_distribution.csv` |
| h13 | `h13_rr_preannouncement.py` | Relative-magnitudes bounds with the reference period before the announcement | `results/h13_rr_preannouncement.csv` |
| h14 | `h14_samemonths_dependence.py` | Bootstrap standard errors of pooled same-month designs that share a federation | `results/h14_samemonths_dependence.csv` |
| h15 | `h15_windows_2026announcement.py` | 2025 follow-up windows ended the day before the announcement of the 2026 limits | `results/h15_windows_2026announcement.csv` |
| h16 | `h16_counts.py` | Counts of performances, athletes within federations and persons after linkage, in weightlifting and powerlifting | `results/h16_counts.json` |
| tables | `descriptives.py`, `tables_main.py`, `tables_supplement.py` | Summary statistics and the LaTeX tables, every number read from a result file | `tables/` |
| figures | `figure3.py`, `figures.py` (with `figure_lib.py`) | Figure 3 (bunching) and the other figures, drawn from the result tables of the harmonised run | `figures/` |

## Contents

| Folder | What it holds |
|---|---|
| `code/` | The scripts above. `common.py` holds the rule that puts weigh-ins on a common basis (`harmonize`) and the functions that run the frozen code with redirected paths. |
| `results/` | The result files of the harmonised analyses, as produced for the manuscript. |
| `work/h_main/tables/` | The result tables of the frozen scripts run on the harmonised records (CSV, and LaTeX tables in `tex/`). |
| `tables/` | Tables 1 to 8 of the manuscript (`tab*.tex`), the summary statistics (`t2_descriptives.csv`), the sources of each table (`sources.json`) and the supplementary tables of the harmonised analyses (`supplement/`). |
| `figures/` | Figures 1 to 5 of the manuscript and the supplementary figures (`supplement/`). |
| `CORRESPONDENCE.md` | The file behind each numbered table and figure of the paper and of its Online Appendix. |

The derived data of the harmonised run (`work/h_main/data/`) are not distributed, because the competition records in them carry
athletes' names; `h01_harmonize.py` and the later steps rebuild them from the public sources through the main analysis.
