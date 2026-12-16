# Analysis steps

[Reproduce the paper and Online Appendix](../README.md) · [Table and figure index](CORRESPONDENCE.md)

After the first run, you can repeat individual steps from the repository root. For example, the following commands re-estimate bunching and rebuild the tables and figures.

```sh
python3 harmonized/run_all.py h06
python3 harmonized/run_all.py tables figures
```

The [driver](run_all.py) uses the cohorts prepared by [the first script](../thresholds/code/run_all.py). The analysis standardizes the 2025 weigh-ins to body mass without the competition costume and excludes athletes near the unchanged 52 kg limit from the main powerlifting estimates.

| Step | Script | What it does | Writes |
|---|---|---|---|
| `ext` | [Extension scripts](../thresholds/code) | Build the lift records, subgroup estimates, performance measures and weigh-in checks. | `thresholds/data/lifts.csv.gz`, `tables/aud_*`, `het_*`, `prf_*`, `tables/tex/s_*` |
| `h01` | [h01_harmonize.py](code/h01_harmonize.py) | Put weigh-ins on a common basis and rebuild each cohort. | `work/h_main/data/`, `results/h01_check.json` |
| `h02` | [h02_rerun_frozen.py](code/h02_rerun_frozen.py) | Estimate the main effects, event studies, mechanisms and sensitivity checks. | `work/h_main/tables/` |
| `h07` | [h07_performance_audit.py](code/h07_performance_audit.py) | Estimate effects on performance and time to the first competition. | `results/h07_iv.csv`, `h07_timing.csv` |
| `h10` | [h10_powerlifting.py](code/h10_powerlifting.py) | Exclude the unchanged 52 kg limit in the women’s classes and estimate subgroup effects. | `work/h_main/data/pl/`, `work/h_main/tables/pl*`, `het_*`, `results/h10_pl_sample.json` |
| `h09` | [h09_supp_tables.py](code/h09_supp_tables.py) | Evaluate the 2026 predictions and generate supplementary tables. | `work/h_main/tables/`, `results/h09_validation_identical.json` |
| `h03` | [h03_harmonization_variants.py](code/h03_harmonization_variants.py) | 2025 estimates under costumes of 150 to 350 g, other adoption dates and other placements of records at the limit | `results/h03_harmonization_variants.csv` |
| `h04` | [h04_identification.py](code/h04_identification.py) | Tie-break rule, comparisons within the same calendar months, overlap, inference with few reforms | `results/h04_*.csv` |
| `h05` | [h05_selection.py](code/h05_selection.py) | Effects on competing again, joint outcome, Lee bounds, follow-up windows | `results/h05_*.csv` |
| `h06` | [h06_bunching.py](code/h06_bunching.py) | Bunching at removed, created and kept limits against a counterfactual density | `results/h06_*.csv` |
| `h07b` | [h07b_pl52.py](code/h07b_pl52.py) | Check how retaining the unchanged 52 kg limit affects the estimates. | `results/h07_powerlifting52.csv` |
| `h07c` | [h07c_pl_samemonths.py](code/h07c_pl_samemonths.py) | Powerlifting: adopting federations against USA Powerlifting in the same months | `results/h07c_pl_samemonths_diag.csv` |
| `h07d` | [h07d_cleaning.py](code/h07d_cleaning.py) | Cleaning and linkage of records | `results/h07_cleaning.csv` |
| `h08` | [h08_prediction.py](code/h08_prediction.py) | Check predictions against benchmarks, alternative training samples and held-out reforms. | `results/h08_*` |
| `h11` | [h11_limitfiles.py](code/h11_limitfiles.py) | Main effects without results files that record the class limit as body mass | `results/h11_limitfiles.csv` |
| `h12` | [h12_selection_distribution.py](code/h12_selection_distribution.py) | Effects on competing again and Lee bounds for losses, gains and changes of 2% or more of body mass | `results/h12_selection_distribution.csv` |
| `h13` | [h13_rr_preannouncement.py](code/h13_rr_preannouncement.py) | Relative-magnitudes bounds with the reference period before the announcement | `results/h13_rr_preannouncement.csv` |
| `h14` | [h14_samemonths_dependence.py](code/h14_samemonths_dependence.py) | Bootstrap standard errors of pooled same-month designs that share a federation | `results/h14_samemonths_dependence.csv` |
| `h15` | [h15_windows_2026announcement.py](code/h15_windows_2026announcement.py) | 2025 follow-up windows ended the day before the announcement of the 2026 limits | `results/h15_windows_2026announcement.csv` |
| `h16` | [h16_counts.py](code/h16_counts.py) | Counts of performances, athletes within federations and persons after linkage, in weightlifting and powerlifting | `results/h16_counts.json` |
| `tables` | [descriptives.py](code/descriptives.py), [tables_main.py](code/tables_main.py), [tables_supplement.py](code/tables_supplement.py) | Generate the descriptive statistics and LaTeX tables. | `tables/` |
| `figures` | [figure3.py](code/figure3.py), [figures.py](code/figures.py) (with [figure_lib.py](code/figure_lib.py)) | Draw the main and supplementary figures. | `figures/` |

## Files

- Use the [index](CORRESPONDENCE.md) to locate each [table](tables) or [figure](figures) by its number in the paper. The files `tab1_reforms.tex` and `tab7_performance.tex` correspond to Tables B.1 and B.67 in the Online Appendix.
- [Results](results) and [cohort estimates](work/h_main/tables) contain the inputs for the tables and figures. The [source list](tables/sources.json) links tables to estimates.
- Figures use Liberation Sans when available, then Arial or DejaVu Sans. For the original typography, install Liberation Sans before running the figure scripts.
- The [2026 prediction protocol](../thresholds/docs/prediction_protocol.md) describes the validation sample. Rerunning the model updates the timestamp in `freeze.json`. The [prediction record](../thresholds/logs/prediction_record_2026-12-11.json) lists the original timestamp and checksums. The [archived analysis](https://github.com/garciawitulski/weight-class-thresholds/tree/b4444b95fe77a2bdcccf0cb0191aba12d1133717) preserves the files as recorded.
- Files in `work/h_main/data/` contain athlete identifiers. Keep them private.
