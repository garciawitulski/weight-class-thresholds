# Body Weight Responses to Moving Thresholds: Evidence from Weight-Class Reforms

Christian García-Witulski  
Facultad de Ciencias Económicas, Pontificia Universidad Católica Argentina  
Facultad de Emprendimiento, Negocios y Economía, Universidad Espíritu Santo

Weight classes reward an athlete for weighing in just under the upper limit of a class, so a reform that moves the limits gives some athletes a reason to lose mass and others a reason to gain it. The paper studies the reforms that replaced every limit in Olympic weightlifting in 2018 and 2025 and all but one in powerlifting in 2011. It compares athletes active before each reform with athletes selected in the same way two years earlier, for whom the future limits carried no reward, using public weigh-in records of 97,323 weightlifters and 49,737 powerlifters. Among athletes up to 3% of body mass above a new limit who competed again within 120 days, the reforms raised the probability of weighing in at or below it by 22.1 and 25.9 percentage points in weightlifting and by 30.0 in powerlifting, while the estimated effect on mean body mass was close to zero. Models estimated on the earlier reforms predicted the response to the 2026 reform out of sample.

[Correspondence between the paper and the files](harmonized/CORRESPONDENCE.md) · [Tables](harmonized/tables) · [Figures](harmonized/figures) · [Results](harmonized/results) · [Reform dates and weight limits](thresholds_nhb/docs/reform_dates.md) · [Prediction protocol](thresholds_nhb/docs/prediction_protocol.md)

## Reproducing the paper

The R code in [`harmonized/code`](harmonized/code) reproduces every number, table and figure of the main text from the public data. I used R 4.6.2 with the packages below; the figures use the Liberation Sans font (the glyph widths of Arial), or the family named in the environment variable `WCT_FONT`.

```r
install.packages(c("data.table", "gmp", "R.utils", "jsonlite", "digest", "stringi", "dqrng"))
```

Run the whole analysis from `harmonized/code`:

```sh
cd harmonized/code
Rscript run.R
```

`run.R` runs each step in a fresh R session, in this order.

1. `import`: builds the cleaned weightlifting records with [`thresholds_nhb/code/import_wl.R`](thresholds_nhb/code/import_wl.R) from the [OpenWeightlifting](https://github.com/euanwm/OpenWeightlifting) records at revision [`46bff62fcb2e`](https://github.com/euanwm/OpenWeightlifting/tree/46bff62fcb2e). It clones that revision into `thresholds_nhb/code/cache/OpenWeightlifting` unless `OWL_REPO` points to a local checkout of it or `OWL_HARMONIZED` to its harmonized export. It then builds the 2026 cohort with [`thresholds_nhb/code/prepare_wl.R`](thresholds_nhb/code/prepare_wl.R).
2. `h10_powerlifting`: the powerlifting cohorts and estimates, from the [anonymized extract](thresholds_nhb/data/raw/ipf_2006_2013.csv.gz) of the 5 December 2026 release of OpenPowerlifting (competitions of IPF affiliates from January 2006 through June 2013).
3. `h01_harmonize` to `h17_descriptives`: the 2025 weigh-ins put on the basis of body mass without the competition costume, every cohort rebuilt on that basis, and the analyses behind the main text (`h02_causal` main estimates, `h04_*` identification and event studies, `h05_*` mechanisms and selection, `h06_bunching` bunching against a counterfactual density, `h13_*` inference and sensitivity, `h14_dependence` dependence between designs, `h24_heterogeneity`, `h25_performance` and the audits).
4. `h08_validation`: scores the predictions for 2026 that were fixed before any outcome dated from 1 August 2026 was examined ([`thresholds_nhb/data/pred_2026_frozen_noname.csv`](thresholds_nhb/data/pred_2026_frozen_noname.csv), whose hash is checked), with [`thresholds_nhb/code/validation.R`](thresholds_nhb/code/validation.R). The models are not refitted.
5. `tables_main` and `figures_main`: Tables 1 to 6 as LaTeX in [`harmonized/tables`](harmonized/tables) and Figures 1 to 5 as PDF in [`harmonized/figures`](harmonized/figures), with every number read from the result files in [`harmonized/results`](harmonized/results).
6. `verify`: compares the results with those of the Python run of the same analysis (below).

A single step can be rerun by name, for example `Rscript run.R h06_bunching figures_main`. The whole run took about 20 minutes on a machine with two cores and 8 GB of memory, about half of it in the bunching bootstrap. The first run takes about 7 minutes more to build the cleaned records, besides the time needed to clone OpenWeightlifting.

The bootstrap and cross-fitting draws reproduce in R the random-number generators of NumPy that the Python run used (the PCG64 generator seeded through SeedSequence, its bounded integers, its ziggurat normal and its Poisson draws), so the intervals and splits are those of the Python run. Three inputs come from archived results instead of being recomputed, because they rest on bootstrap refits of the prediction models or on gradient-boosted nuisance models: the transfer of the weightlifting models to powerlifting and the bootstrap intervals and skill scores of the 2026 check ([`thresholds_nhb/tables`](thresholds_nhb/tables): `pl4_*.csv`, `v3_aggregates.csv`, `v1_skill.csv`), the gradient-boosted estimates in row (8) of Table 5 ([`harmonized/reference/c3_estimators.csv`](harmonized/reference/c3_estimators.csv)), and the interval for the aggregate share of 2026 that adds the error observed across earlier reforms ([`harmonized/reference/h08_reform_interval.csv`](harmonized/reference/h08_reform_interval.csv)).

The intermediate files in `harmonized/cache` and `thresholds_nhb/code/cache` contain name keys and are excluded from the repository. Keep them private.

## Verification against the Python run

The Online Appendix was produced by the Python code of the [harmonized analysis](https://github.com/garciawitulski/weight-class-thresholds/tree/1343ef5d3b0e3821141f4c1245c444624e34b689), kept unchanged in the `harmonized-analysis` branch. [`harmonized/code/verify.R`](harmonized/code/verify.R) compares the 85 result files of the R code with copies of the corresponding Python results in [`harmonized/reference/python`](harmonized/reference/python) and writes [`harmonized/results/verification.csv`](harmonized/results/verification.csv). All 85 files agree within an absolute tolerance of 0.000005, with these documented exceptions:

- the bunching bootstrap standard errors and intervals differ by less than 0.00001;
- one bootstrap standard error of the 2018 same-month comparison, which the paper does not pool or report, is 25.1775 in R and 25.1774 in Python;
- two age-group cells of 141 and 159 athletes in an appendix table differ by up to 0.033 percentage points, because the logistic nuisance models stop at slightly different points near separation;
- the R file of inference with few federations adds four rows that the archived Python file lacks; the common rows agree.

The six main tables written by the R code are identical to those of the Python run except that two captions and one note describe the estimate among athletes who competed again as a contrast between the reform and comparison cohorts. Every one of the 139 headline numbers of the main text that the number audit recomputes agrees with the R results after rounding. The figures show the same estimates as those of the Python run; fonts, tick placement and spacing differ slightly.

## R scripts of the frozen analysis

[`thresholds_nhb/code`](thresholds_nhb/code) holds an earlier R reimplementation of the frozen analysis, on the weigh-ins as recorded, with its own driver. Run it from that folder.

```sh
Rscript run.R prepare_pl powerlifting verify
Rscript run.R import_wl prepare_wl causal extra
Rscript run.R performance audit limit_files
Rscript run.R prepare_pl subgroups
Rscript run.R validation distribution
Rscript run.R verify
```

It writes estimates to `thresholds_nhb/code/results/` and compares them with the archived tables in [`thresholds_nhb/tables`](thresholds_nhb/tables), writing a summary to `comparison.csv` and individual discrepancies to `differences.csv`. All 60 main outcome estimates and the three powerlifting tables agreed within the comparison tolerance. With reconstructed weightlifting cohorts, a few episode and pooled statistics differed by less than 0.0000005, and two powerlifting age-group estimates differed by less than 0.00056 percentage points. `Rscript run.R refit` fits the six prediction models implemented in R again; using the original cohort files, the primary spline model reproduced all 12,571 probabilities for 2026 to six decimal places, and across all 36 model and outcome combinations 63 of 452,556 probabilities differed by one unit in the sixth decimal place. The [original analysis](https://github.com/garciawitulski/weight-class-thresholds/tree/b4444b95fe77) holds the Python code of the frozen run.
