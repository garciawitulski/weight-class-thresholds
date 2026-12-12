# h08_validation.R: evaluation of the predictions for the 2026 reform that were fixed before any outcome dated from 1 August 2026 was
# examined (thresholds_nhb/data/pred_2026_frozen_noname.csv, whose hash is checked). The models are not refitted: thresholds_nhb/code/
# validation.R compares the fixed predictions with the outcomes observed in the 120 days after the 2026 switch. The 2026 cohort and its
# outcomes are built by thresholds_nhb/code/prepare_wl.R from the records as recorded; the harmonization of the 2025 masses does not
# change them. Outputs: harmonized/results/v0_cohorts_2026.csv, v1_metrics.csv, v2_calibration.csv
source("common.R")
old <- setwd(FCODE); dir.create("results", showWarnings = FALSE)
st <- system2(file.path(R.home("bin"), "Rscript"), c("--vanilla", "validation.R")); setwd(old)
if (st != 0) stop("thresholds_nhb/code/validation.R failed")
for (f in c("v0_cohorts_2026", "v1_metrics", "v2_calibration")) {
  stopifnot(file.copy(file.path(FCODE, "results", paste0(f, ".csv")), file.path(RES, paste0(f, ".csv")), overwrite = TRUE)); message(f) }
