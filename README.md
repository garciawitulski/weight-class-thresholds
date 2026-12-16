# Body Weight Responses to Moving Thresholds: Evidence from Weight-Class Reforms

Christian García-Witulski

[Analysis scripts](harmonized/code) · [Table and figure index](harmonized/CORRESPONDENCE.md) · [Full analysis and Online Appendix](https://github.com/garciawitulski/weight-class-thresholds/tree/harmonized-analysis#readme)

## Run the main analysis in R

Install the required packages in R.

```r
install.packages(c("data.table", "gmp", "R.utils", "jsonlite", "digest", "stringi", "dqrng"))
```

From the repository root, run these commands in a terminal.

```sh
cd harmonized/code
Rscript run.R
```

The first run requires Git and internet access to download the study version of [OpenWeightlifting](https://github.com/euanwm/OpenWeightlifting). The repository includes the [de-identified OpenPowerlifting extract](thresholds_nhb/data/raw/ipf_2006_2013.csv.gz) and the [2026 predictions](thresholds_nhb/data/pred_2026_frozen_noname.csv). Keep `harmonized/cache` and `thresholds_nhb/code/cache` private. They contain athlete identifiers.

The R scripts produce [Tables 1–6](harmonized/tables), [Figures 1–5](harmonized/figures) and [estimates](harmonized/results). They use [precomputed estimates](harmonized/CORRESPONDENCE.md#inputs) for some models.

## Rebuild the tables and figures from saved estimates

Run these two scripts from `harmonized/code` to skip data collection and estimation.

```sh
Rscript tables_main.R
Rscript figures_main.R
```

The figures use Cairo and Liberation Sans. Set `WCT_FONT` to use another installed font.
