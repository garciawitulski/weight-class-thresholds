# Effects of weight-category reforms on athletes’ body mass and competitive performance: natural experiments in weightlifting and powerlifting

Christian García-Witulski  
Pontificia Universidad Católica Argentina

When a federation changes its weight categories, how much do athletes adjust their body mass, and what happens to their performance?

I studied four changes in weight limits using competition records from 100,407 weightlifters and 50,361 powerlifters. For the 2011 powerlifting reform and the 2018 and 2025 weightlifting reforms, I compared athletes competing just before each change with athletes who met the same criteria two years earlier. I then used the earlier weightlifting reforms to predict how athletes would respond to the new limits in 2026.

[Reform dates and weight limits](thresholds_nhb/docs/reform_dates.md) · [Prediction protocol](thresholds_nhb/docs/prediction_protocol.md) · [Tables](thresholds_nhb/tables) · [Figures](thresholds_nhb/figures)

## Reproducing the estimates

Run the commands below from the [code directory](thresholds_nhb/code). I used R 4.6.1 and the following packages.

```r
install.packages(c("data.table", "R.utils", "gmp", "jsonlite", "digest", "stringi"))
```

### Powerlifting

The [anonymized extract](thresholds_nhb/data/raw/ipf_2006_2013.csv.gz) comes from the 5 December 2026 release of OpenPowerlifting. It covers competitions held by IPF affiliates from January 2006 through June 2013. This command rebuilds the cohorts, estimates the effects and checks the three powerlifting tables.

```sh
Rscript run.R prepare_pl powerlifting verify
```

### Weightlifting

The analysis uses the [OpenWeightlifting competition records](https://github.com/euanwm/OpenWeightlifting). If you have the cleaned files, put `perf.csv.gz` and `lifts.csv.gz` in `cache/`. The second file contains the individual lifts and attempts used in the performance analysis.

To build the files from source, set `OWL_REPO` to a local checkout of the [study version](https://github.com/euanwm/OpenWeightlifting/tree/46bff62fcb2e) or `OWL_HARMONIZED` to the path of `owl_harmonized.csv.gz`. Then run `Rscript run.R import_wl`. The R importer checks record counts and athlete linkage. I have yet to verify the full import against the original archive. The age and experience analyses require the harmonized records, which include youth divisions.

```sh
Rscript run.R prepare_wl causal extra
Rscript run.R performance audit limit_files
Rscript run.R prepare_pl subgroups
Rscript run.R validation distribution
Rscript run.R verify
```

The scripts write estimates to `results/`. Keep the intermediate files in `cache/` private because they can contain identifying information.

## Replication notes

The R scripts cover the main estimates and part of the supplementary analysis. The [original analysis](https://github.com/garciawitulski/weight-class-thresholds/tree/b4444b95fe77) includes the event studies, mechanism analyses, simulations, gradient boosting, bootstrap intervals and figures. The [harmonized analysis](https://github.com/garciawitulski/weight-class-thresholds/tree/fc455ca65192), kept in the `harmonized-analysis` branch, adds the Python scripts of the lift, subgroup, performance and weigh-in extensions with their outputs. It repeats the analyses of the 2025 reform with weigh-ins measured as body mass without the competition costume and rebuilds the corresponding tables and figures.

`verify` compares the results with the archived tables. It writes a summary to `comparison.csv` and lists individual discrepancies in `differences.csv`. A table marked `pending` has not been checked. The archive predates the performance, weigh-in and subgroup extensions.

<details>
<summary>Numerical checks and 2026 predictions</summary>

All 60 main outcome estimates and the three powerlifting tables agreed within the comparison tolerance. With reconstructed weightlifting cohorts, a few episode and pooled statistics differed by less than 0.0000005. Two powerlifting age-group estimates differed by less than 0.00056 percentage points.

The [2026 predictions](thresholds_nhb/data/pred_2026_frozen_noname.csv) were fixed on 11 December 2026, before the follow-up outcomes were examined. The public file omits the name key. The `validation` module scores those predictions. To fit the six models implemented in R again, run `Rscript run.R refit`.

Using the original cohort files, the primary spline model reproduced all 12,571 probabilities to six decimal places. Across all 36 model and outcome combinations, 63 of 452,556 probabilities differed by one unit in the sixth decimal place. The strict comparison flags these differences and returns a nonzero exit status.

</details>
