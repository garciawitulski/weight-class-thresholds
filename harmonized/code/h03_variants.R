# h03_variants.R: the 2025 estimates under alternative assumptions on the weigh-in rules (costume mass, dates at which national federations
# adopted the 2023 and 2025 rules, records at the class limit under the 2023 rule), with the cohorts rebuilt from the adjusted records
# (harmonized/code/h03_harmonization_variants.py of the Python branch). Output: harmonized/results/h03_harmonization_variants.csv
source("common.R")
perf0 <- fread(file.path(FCODE, "cache", "perf.csv.gz"), na.strings = c("", "NA"))[date < BLIND_FROM]
reg <- registry()
rebuild <- function(p) {
  a <- rbindlist(lapply(PAIRS$R25, function(pr) rbindlist(lapply(1:2, function(j) { e <- reg[id == pr[j]]
    x <- add_outcomes(build_cohort(p, e$fed, e$switch, e$old, e$new, e$mode, e$id), p, H_DAYS); x[, D := 2 - j] }), fill = TRUE)[edge == "interior"][, pair := pr[1]]), fill = TRUE)
  for (f in sort(unique(a$fed))[-1]) set(a, j = paste0("fed_", f), value = as.numeric(a$fed == f)); a }
estimates <- function(a, label, group) {
  r <- a[returned == 1]; fd <- grep("^fed_", names(a), value = TRUE)
  rows <- lapply(list(list("moving down, up to 3% above the new lower limit", r$dL < 3, "down", 100), list("moving down, within 1% above the new lower limit", r$dL < 1, "down", 100),
                      list("over the new upper limit, up to 3% below it", r$dU < 3, "up_class", 100), list("mean change of mass (%), all athletes", r$dL > -1, "dmass", 1)), function(z) {
    d <- r[z[[2]]]; xc <- c(xb, fd[sapply(fd, function(c) sd(d[[c]]) > 0)]); x1 <- att(d, z[[3]], xc, pct = character(0)); xm <- att(d, z[[3]], xc, seeds = splits, pct = character(0)); sc <- z[[4]]
    data.table(group = group, variant = label, outcome = z[[1]], est = sc * x1$est, se = sc * x1$se, est_med5 = sc * xm$est, se_med5 = sc * xm$se, y1 = sc * x1$y1, cf = sc * x1$cf, n1 = x1$n1, n0 = x1$n0) })
  x2 <- att(a[dL < 3], "returned", c(xb, fd))
  rbind(rbindlist(rows), data.table(group = group, variant = label, outcome = "returned within 120 days, up to 3% above (whole cohort)", est = x2$est, se = x2$se, n1 = x2$n1, n0 = x2$n0), fill = TRUE) }
V <- list(list("as recorded", "recorded", NULL), list("main: costume 250 g, national adoption 1 Oct 2023, censored records at the lower end", "main", list()),
          list("costume 150 g", "costume mass", list(c = 0.15)), list("costume 200 g", "costume mass", list(c = 0.20)), list("costume 300 g", "costume mass", list(c = 0.30)),
          list("costume 350 g", "costume mass", list(c = 0.35)), list("national adoption of the 2023 rule on 26 Jul 2023 (IWF date)", "adoption dates", list(nat2023 = "2023-07-26")),
          list("national adoption of the 2023 rule on 1 Jan 2024", "adoption dates", list(nat2023 = "2024-01-01")),
          list("United Kingdom: 2025 rule from 1 Jul 2025 (at-limit records)", "adoption dates", list(uk_ded = "2025-07-01")),
          list("national federations never weighed athletes in the costume (IWF events only)", "adoption dates", list(iwf_only = TRUE)),
          list("records at the limit under the 2023 rule: midpoint of their interval", "censoring", list(censor = "mid")),
          list("records at the limit under the 2023 rule: upper end of their interval", "censoring", list(censor = "high")),
          list("records at the limit under the 2023 rule removed", "censoring", list(censor = "drop")))
out <- rbindlist(lapply(V, function(v) { p <- if (is.null(v[[3]])) perf0 else do.call(harmonize, c(list(perf0), v[[3]])); estimates(rebuild(p), v[[1]], v[[2]]) }), fill = TRUE)
save_table(out, "h03_harmonization_variants")
