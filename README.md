# Body Weight Responses to Moving Thresholds: Evidence from Weight-Class Reforms

Christian García-Witulski

[Main analysis in R](https://github.com/garciawitulski/weight-class-thresholds/tree/main#readme) · [Table and figure index](harmonized/CORRESPONDENCE.md) · [Scripts](harmonized/code) · [Results](harmonized/results)

## Paper and Online Appendix

This branch includes the prediction models and the supplementary analyses. Use Python 3.13 and Git. From the repository root, run

```sh
python3 -m pip install -r requirements.txt
python3 thresholds_nhb/code/run_all.py
python3 harmonized/run_all.py
```

The first script downloads [OpenWeightlifting](https://github.com/euanwm/OpenWeightlifting), builds the cohorts and fits the models. The second adjusts the 2025 weigh-ins for changes in the weighing rules and produces the [tables](harmonized/tables) and [figures](harmonized/figures).

To redraw the figures from the saved estimates, install the packages above and run only

```sh
python3 harmonized/run_all.py figures
```

The [guide](harmonized/README.md) lists the individual steps. The repository includes the [de-identified OpenPowerlifting extract](thresholds_nhb/data/raw/ipf_2006_2013.csv.gz), [reform dates](thresholds_nhb/docs/reform_dates.md) and [prediction protocol](thresholds_nhb/docs/prediction_protocol.md). Keep locally generated athlete records private.
