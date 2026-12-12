# h01_harmonize.R: weigh-in masses on a common basis (body mass without the costume) and every episode rebuilt on it.
# Main basis: costume of 250 g, the 2023 rule at IWF events from 26 July 2023 and at national events from 1 October 2023, the 2025 rule
# from the dates in DED_MAIN, records at the limit under the 2023 rule placed at the lower end of their interval.
# Input: thresholds_nhb/code/cache/perf.csv.gz (import_wl.R). Outputs: harmonized/cache/h_main/{perf.csv.gz, episodes.csv, ep/, panel/},
# harmonized/results/h01_check.json
source("common.R")
W0 <- file.path(CACHE, "h_main"); for (s in c("ep", "panel")) dir.create(file.path(W0, s), recursive = TRUE, showWarnings = FALSE)
perf <- fread(file.path(FCODE, "cache", "perf.csv.gz"), na.strings = c("", "NA"))
h <- harmonize(perf)
write_cache(h, "perf.csv.gz", W0)
chk <- list(records = nrow(h), shifted = sum(h$bw != h$bw_rec), by_rule = as.list(table(h$rule)),
            shifted_by_fed = as.list(h[, .(n = sum(bw != bw_rec)), by = fed][order(fed), setNames(n, fed)]),
            at_limit_2023_rule = h[rule == 1 & !as.logical(lab_plus) & round(lab_lim - bw_rec, 2) == 0, .N])
build_all <- function(perf, dir, reg = registry()) {
  pre <- perf[date < BLIND_FROM]
  out <- list()
  for (i in seq_len(nrow(reg))) {
    e <- reg[i]
    a <- make_episode(pre, e, if (is.na(e$base_end)) NULL else e$base_end)
    if (!nrow(a)) next
    write_cache(a, paste0("ep/", e$id, ".csv.gz"), dir)
    if (e$panel) write_cache(panel(a, pre), paste0("panel/", e$id, ".csv.gz"), dir)
    out[[i]] <- e[, .(id, fed, switch, old, new, mode, role, H, outcomes, cohort = nrow(a), interior = sum(a$edge == "interior"),
                      returners = if (e$outcomes == 1) sum(a$edge == "interior" & a$returned == 1) else -1L)]
  }
  r <- rbindlist(out); fwrite(r, file.path(dir, "episodes.csv")); r
}
if (sys.nframe() == 0L) {
  r <- build_all(h, W0)
  message("episodes: ", nrow(r))
  writeLines(jsonlite::toJSON(chk, auto_unbox = TRUE, pretty = TRUE), file.path(RES, "h01_check.json"))
}
