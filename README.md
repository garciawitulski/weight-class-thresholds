# Body Weight Responses to Moving Thresholds: Evidence from Weight-Class Reforms

Christian García-Witulski

[Table and figure index](harmonized/CORRESPONDENCE.md) · [Analysis scripts](harmonized/code) · [Results](harmonized/results) · [Main analysis in R](https://github.com/garciawitulski/weight-class-thresholds/tree/main#readme)

## Reproduce the paper and Online Appendix

Use Python 3.13, Git and the Liberation Sans fonts. From the root of the `harmonized-analysis` branch, run these commands in order.

```sh
python3 -m pip install -r requirements.txt
python3 thresholds_nhb/code/run_all.py
python3 harmonized/run_all.py
```

The first script downloads the study version of [OpenWeightlifting](https://github.com/euanwm/OpenWeightlifting), prepares the cohorts and fits the prediction models. The second puts the 2025 weigh-ins on a common basis and generates the [tables](harmonized/tables) and [figures](harmonized/figures). See the [step-by-step guide](harmonized/README.md) to run individual analyses.

The repository includes the [de-identified OpenPowerlifting extract](thresholds_nhb/data/raw/ipf_2006_2013.csv.gz), [reform dates](thresholds_nhb/docs/reform_dates.md) and [prediction protocol](thresholds_nhb/docs/prediction_protocol.md). Keep locally generated athlete records private.
