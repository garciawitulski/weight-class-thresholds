# Body Weight Responses to Moving Thresholds: Evidence from Weight-Class Reforms

Christian García-Witulski

[Analysis scripts](harmonized/code) · [Table and figure index](harmonized/CORRESPONDENCE.md) · [Full analysis and Online Appendix](https://github.com/garciawitulski/weight-class-thresholds/tree/harmonized-analysis#readme)

## Main analysis in R

Install the packages in R.

```r
install.packages(c("data.table", "gmp", "R.utils", "jsonlite", "digest", "stringi", "dqrng"))
```

From the repository root, run

```sh
cd harmonized/code
Rscript run.R
```

The scripts produce [Tables 1–6](harmonized/tables), [Figures 1–5](harmonized/figures) and the [estimates](harmonized/results). The [input list](harmonized/CORRESPONDENCE.md#inputs) identifies the models that use saved estimates.

## Tables and figures from saved estimates

To skip data collection and estimation, run these commands from `harmonized/code`.

```sh
Rscript tables_main.R
Rscript figures_main.R
```

Figures use Cairo and Liberation Sans. Set `WCT_FONT` to use another installed font.

## Data

The first full run uses Git to download the study version of [OpenWeightlifting](https://github.com/euanwm/OpenWeightlifting). The [de-identified OpenPowerlifting extract](thresholds_nhb/data/raw/ipf_2006_2013.csv.gz) and [2026 predictions](thresholds_nhb/data/pred_2026_frozen_noname.csv) are included.

Keep `harmonized/cache` and `thresholds_nhb/code/cache` private. Both contain athlete identifiers.
