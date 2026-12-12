# Weight-class thresholds: replication package

Code and data for a study of how athletes adjust their body mass when the weight-class limits of their sport move, by Christian García-Witulski (Facultad de Ciencias Económicas, Pontificia Universidad Católica Argentina). This branch holds the original analysis in Python, the scripts of its extensions and the harmonised analysis; the `main` branch holds a partial reimplementation in R.

The study follows athletes through the reforms that replaced the weight-class limits of Olympic weightlifting in 2018 and 2025 and moved some of them in August 2026, measures how athletes responded when the limits around them moved, tests whether models trained on the first two reforms predict the response to the third, and repeats the analysis for the 2011 reform of powerlifting classes. Every number, table and figure is rebuilt from two public repositories of competition results.

## Contents

| Folder | What it holds |
|---|---|
| `thresholds_nhb/code/` | Scripts, numbered in the order in which they run (`run_all.py` runs them all). |
| `thresholds_nhb/data/` | Files that cannot be rebuilt from the public sources or that document the frozen predictions: the frozen 2026 predictions without the name key (`pred_2026_frozen_noname.csv`), the list of reform episodes (`episodes.csv`, `pl/episodes_pl.csv`) and the OpenPowerlifting extract (`raw/ipf_2006_2013.csv.gz`). |
| `thresholds_nhb/tables/` | Result tables as CSV files and as LaTeX tables (`tex/`). |
| `thresholds_nhb/figures/` | Main and supplementary figures (PNG and PDF). |
| `thresholds_nhb/logs/` | Freeze record of the predictions, model selection, blinding check, reproducibility audit and other run records. |
| `thresholds_nhb/docs/` | The prediction protocol as frozen (`prediction_protocol.md`) and the dates, sets of limits and sources of each reform (`reform_dates.md`). |
| `harmonized/` | The harmonised analysis: the 2025 weigh-ins put on a common basis (body mass without the competition costume), the analyses of the 2025 reform repeated on that basis, the powerlifting analysis without the athletes next to the kept women's 52 kg limit, the supplementary analyses, and the tables and figures of the manuscript and its supplement. See `harmonized/README.md`. |

## Data sources

* **OpenWeightlifting** (https://github.com/euanwm/OpenWeightlifting). `01_build.py` clones the repository and checks out commit `46bff62fcb2ee25e3c6a8446d143feb723d50081` (6 December 2026) into `../.cache/`, outside this repository. It needs `git` and a network connection.
* **OpenPowerlifting** (https://www.openpowerlifting.org). The analysis used the bulk file of 5 December 2026, which is replaced at each update and cannot be downloaded again. The repository therefore carries the extract used: results of federations affiliated to the International Powerlifting Federation dated from 1 January 2006 to 30 June 2013. In this extract each athlete's name is replaced by an anonymous key (`L000001`, `L000002`, ... in the alphabetical order of the names), which plays the role of the name in the analysis; rerunning the analysis with the keys reproduces the tables obtained with the names. `10_get_powerlifting.py` puts the extract in place, or rebuilds one from a current bulk file, which may differ from the version used.

## Running the code

Run from the root of this repository, the folder that contains `thresholds_nhb/`:

```
python3 thresholds_nhb/code/run_all.py              # all steps, in order
python3 thresholds_nhb/code/run_all.py 03 04 16     # selected steps, by the number that opens each script name
```

The frozen extension scripts `23_lifts.py`, `24_heterogeneity.py`, `25_performance.py`, `26_weighin_audit.py` and `16c_tables_ext.py` (with the helper `ext_lib.py`) compute lift-level outcomes, heterogeneity, performance, the audit of the weigh-in records and their LaTeX tables; their outputs are the `aud_`, `het_` and `prf_` tables, the corresponding tables in `tables/tex/` and the logs `lifts.json`, `heterogeneity.json`, `performance.json`, `weighin_audit.json` and `tables_ext_index.json`. `run_all.py` does not list them; `harmonized/run_all.py` runs them (its step `ext`) before the harmonised analysis:

```
python3 harmonized/run_all.py                    # frozen extensions, harmonised analysis, tables and figures
```

Each step runs in its own Python process. The results were produced with Python 3.13, pandas 3.0.5, NumPy 2.5.3, SciPy 1.18.1, statsmodels 0.15.0, scikit-learn 1.9.1, matplotlib 3.11.2 and Pillow, which `requirements.txt` lists for `pip install -r requirements.txt`. `harmonized/CORRESPONDENCE.md` gives the file behind each numbered table and figure of the paper and of its Online Appendix. The bootstrap refits of `07b_freeze_boot.py` take the longest.

## Reproducibility check

A complete rerun of the analysis steps 01 to 12 and 16 from the public data, in a separate folder and together with two checks of the manuscript text that are not part of this package (steps 20 and 21), reproduced byte for byte all 57 comparable result tables of the main analyses. The 58th table, `v8_limit_shift_2026.csv`, was not produced by that rerun, and the figure steps were not rerun. The rerun also rebuilt the frozen 2026 prediction file with the recorded SHA-256 hash. `thresholds_nhb/logs/reproducibility_audit.json` records the comparison of every output. The ported scripts of `harmonized/` were checked by running the table and figure steps and several analysis steps (h07c, h12, h13, h15) on the outputs of the harmonised run: their result files and LaTeX tables are identical to the distributed ones.

## Blinding and the frozen predictions

* The function that loads the cleaned weightlifting records withholds every record dated on or after 1 August 2026 unless the variable `UNBLIND` is set, and only `08_validate_2026.py` and `08b_dynamics_2026.py` set it.
* The predictions for 12,571 athletes were frozen on 11 December 2026 at 13:41:09 UTC. The frozen file (`data/pred_2026_frozen.csv`, SHA-256 `15dd52ba6917c6ce166ab009abd63f5302f27297ab15bd8d4c2e03072b24c075`) keys athletes by federation, sex and name, so it is not distributed here; `07_freeze.py` rebuilds it from the public data, and `08_validate_2026.py` stops if its hash differs. The copy in this repository has the name key removed. The original file is available to editors and reviewers on request.
* `docs/prediction_protocol.md` is the protocol file as it stood when the 2026 outcomes were examined (SHA-256 `5d33ae20d98b3e023a3189a30f2212ba3726c2affc013e607b97fa23d00c77c7`). The code files whose hashes it lists in section 9 are unchanged in this repository.
* A rerun of `07_freeze.py` rewrites `logs/freeze.json` with a new time stamp; the original record is `logs/freeze_original_2026-12-11T134109Z.json`.

## Privacy

The analysis links competition records by name and sex within the public sources in order to follow each athlete's competition mass over time. No file in this repository contains athletes' names, and all results are reported in aggregate.
