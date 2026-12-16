# Table 1. Summarize athletes with a new limit above and below their baseline mass.
# Use adjusted 2025 weigh-ins and exclude powerlifters next to the unchanged women's
# 52 kg limit. Save the cohort summaries to harmonized/results/t2_descriptives.csv.
source("common.R")
PAIRS_T <- c(PAIRS, list(PL11 = list(c("PL_IPF11_R2011_h120", "PL_IPF11_P2009_h120"))))
rd <- function(id) read_data(paste0(if (startsWith(id, "PL_")) "pl/ep/" else "ep/", id, ".csv.gz"))
pct <- function(d, c) if (c %in% names(d)) 100 * mean(d[[c]]) else NA_real_
describe <- function(a) {
  i <- a[edge == "interior"]; r <- i[returned == 1]; near <- r[dL < 3]; far <- r[dL >= 5]
  data.table(athletes = nrow(i), female_pct = pct(i, "female"), mass_mean = mean(i$w0), mass_sd = sd(i$w0),
             masters_pct = pct(i, "masters"), junior_pct = pct(i, "junior"), n_base_mean = mean(i$n_base),
             dL_mean = mean(i$dL), dL_sd = sd(i$dL), near_pct = 100 * mean(i$dL < 3), far_pct = 100 * mean(i$dL >= 5),
             returned_pct = 100 * mean(i$returned), returners = nrow(r), returners_near = nrow(near), returners_far = nrow(far),
             down_pct = pct(r, "down"), down_near_pct = pct(near, "down"), down_far_pct = pct(far, "down"), up_pct = pct(r, "up_class"),
             dmass_mean = mean(r$dmass), dmass_sd = sd(r$dmass), at_new_pct = pct(r, "at_new_limit"), at_old_pct = pct(r, "at_old_limit"))
}
rows <- list()
for (R in names(PAIRS_T)) for (k in 1:2)
  rows[[length(rows) + 1]] <- cbind(data.table(reform = R, cohort = c("reform", "comparison")[k]),
                                    describe(rbindlist(lapply(PAIRS_T[[R]], function(p) rd(p[k])), fill = TRUE)))
save_table(rbindlist(rows), "t2_descriptives")
