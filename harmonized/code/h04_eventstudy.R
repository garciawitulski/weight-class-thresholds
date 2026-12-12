# h04_eventstudy.R: event study with athlete fixed effects and relative-magnitude bounds (e1, e2), staggered adoption in 2025 (e3),
# limits announced but not in force (e4) and years without a reform (e5), on the harmonized records (thresholds_nhb/code/04_eventstudy.py).
source("common.R"); source("rng.R")
rm_bounds <- function(b, V, post = 0, Ms = seq(0, 3, 0.25), draws = 20000, seed = 3) {
  per <- as.numeric(names(b)); pre <- names(b)[per < -1]; ord <- c(pre, as.character(post))
  Z <- np_mvnorm(np_rng(seed), b[ord], V[ord, ord], draws)
  dmax <- function(z) { s <- cbind(z[, seq_along(pre), drop = FALSE], 0); apply(abs(s[, -1, drop = FALSE] - s[, -ncol(s), drop = FALSE]), 1, max) }
  dm <- dmax(Z); dm_hat <- dmax(matrix(b[ord], 1)); last <- Z[, ncol(Z)]; k <- post + 1
  out <- rbindlist(lapply(Ms, function(M) data.table(M = M, set_lo = b[[as.character(post)]] - k * M * dm_hat, set_hi = b[[as.character(post)]] + k * M * dm_hat,
                                                      ci_lo = quantile(last - k * M * dm, .025, names = FALSE), ci_hi = quantile(last + k * M * dm, .975, names = FALSE))))
  grid <- seq(0, 50, by = 0.05); lo <- sapply(grid, function(M) quantile(last - k * M * dm, .025, names = FALSE))
  list(tab = out, dm = dm_hat, brk = if (any(lo > 0)) max(grid[lo > 0]) else 0)
}
rows <- list(); rmrows <- list(); summ <- list()
for (R in names(PAIRS)) for (long in if (R == "R18") c(FALSE, TRUE) else FALSE) {
  p <- stack(R, long)
  for (lab in c("near", "far", "near minus far")) {
    es <- if (lab == "near minus far") event_study(p, c("near", "far"), TRUE) else event_study(p, lab)
    b <- es$b; V <- es$V
    rows[[length(rows) + 1]] <- data.table(reform = R, horizon = if (long) "18 months" else "120 days", group = lab, period = as.numeric(names(b)), est = b,
                                           se = sqrt(diag(V)), weighins = es$n, athletes = es$na)
    if (!long) {
      pre <- names(b)[as.numeric(names(b)) < -1]; W <- drop(t(b[pre]) %*% pinv(V[pre, pre]) %*% b[pre]); rm <- rm_bounds(b, V)
      rmrows[[length(rmrows) + 1]] <- rm$tab[, `:=`(reform = R, group = lab)]
      summ[[length(summ) + 1]] <- data.table(reform = R, group = lab, post = b[["0"]], post_se = sqrt(V["0", "0"]),
                                             pre_max_abs = max(abs(b[pre])), pre_wald = W, pre_df = length(pre), pre_p = pchisq(W, length(pre), lower.tail = FALSE),
                                             max_pre_step = rm$dm, breakdown_M = rm$brk, weighins = es$n, athletes = es$na)
    }
  }
}
e1 <- rbindlist(rows); save_table(e1, "e1_event_study"); save_table(rbindlist(rmrows), "e2_rm_bounds")
save_table(rbindlist(summ), "e2_summary")
raw <- rbindlist(lapply(names(PAIRS), function(R) { p <- stack(R, long = (R == "R18"))
  p[grp %in% c("near", "far"), .(below = mean(below), n = .N), keyby = .(grp, D, e)][, reform := R] }))
save_table(raw, "e1_raw_shares")

# ---- e3: staggered adoption in 2025
cat_ep <- function(ids, yr25, sw) rbindlist(lapply(ids, function(i) load_ep(i)[, `:=`(yr25 = yr25, sw = sw)]), fill = TRUE)
DESIGNS <- list("Australia (switch 1 Jan 2025) against the United States and France" = list("AUS_R25", c("US_C20250101_S25", "FFH_C20250101_S25"), "AUS_P2023_S25", c("US_P20230101_S25_h120", "FFH_P20230101_S25_h120")),
                "United Kingdom (14 Apr 2025) against France" = list("UK_R25", "FFH_C20250414_S25", "UK_P2023_S25", "FFH_P20230414_S25_h120"),
                "United States and IWF (1 Jun 2025) against France, 92 days" = list(c("US_R25_h92", "IWF_R25_h92"), "FFH_C20250601_S25", c("US_P2023_S25_h92", "IWF_P2023_S25_h92"), "FFH_P20230601_S25_h92"))
e3 <- rbindlist(lapply(names(DESIGNS), function(nm) { s <- DESIGNS[[nm]]
  a <- rbind(cat_ep(s[[1]], 1, 1), cat_ep(s[[2]], 1, 0), cat_ep(s[[3]], 0, 1), cat_ep(s[[4]], 0, 0), fill = TRUE)[edge == "interior" & returned == 1]
  rbindlist(lapply(list(c("near (<3%)", "near"), c("far (5%+)", "far")), function(gg) {
    d <- if (gg[2] == "near") a[dL < 3] else a[dL >= 5]; d[, `:=`(both = yr25 * sw, one = 1, y = 100 * down)]
    feds <- sort(unique(d$fed)); for (f in feds) set(d, j = paste0("f_", f), value = as.numeric(d$fed == f)); fd <- paste0("f_", feds[-1])
    cur <- d[yr25 == 1][, D := sw]; r1 <- att(cur, "down", xb)
    f <- cl_ols(d$y, as.matrix(d[, c("one", "both", "yr25", fd, xb), with = FALSE]), d$xid)
    rbind(r1[, .(design = nm, group = gg[1], estimator = "same months: switched against not yet switched", est, se, n1, n0, y1, cf)],
          data.table(design = nm, group = gg[1], estimator = "net of the same federations and months two years earlier", est = f$b[2], se = sqrt(f$V[2, 2]),
                     n1 = sum(d$both == 1), n0 = sum(d$both == 0)), fill = TRUE) })) }))
save_table(e3, "e3_staggered")
save_table(e3[, meta(est, se), by = .(estimator, group)], "e3_staggered_meta")

# ---- e4: announced but not in force
ANT <- list("United States, Jan-Apr 2025" = c("US_C20250101_S25", "US_P20230101_S25_h120"), "France, Jan-Apr 2025" = c("FFH_C20250101_S25", "FFH_P20230101_S25_h120"),
            "France, Apr-Aug 2025" = c("FFH_C20250414_S25", "FFH_P20230414_S25_h120"), "France, Jun-Aug 2025" = c("FFH_C20250601_S25", "FFH_P20230601_S25_h92"))
e4 <- rbindlist(lapply(names(ANT), function(nm) { a <- rbind(load_ep(ANT[[nm]][1])[, D := 1], load_ep(ANT[[nm]][2])[, D := 0], fill = TRUE)[edge == "interior" & returned == 1]
  rbindlist(lapply(list(c("near (<3%)", "near"), c("far (5%+)", "far")), function(gg) { d <- if (gg[2] == "near") a[dL < 3] else a[dL >= 5]
    att(d, c("down", "at_new_limit"), xb)[, .(window = nm, group = gg[1], outcome, est, se, y1, cf, n1, n0)] })) }))
save_table(e4, "e4_anticipation")

# ---- e5: years without a reform
reg <- registry()
stat5 <- function(a) { r <- a[edge == "interior" & returned == 1]; n <- r[dL < 3]; f <- r[dL >= 5]
  data.table(near = 100 * mean(n$down), far = 100 * mean(f$down), diff = 100 * (mean(n$down) - mean(f$down)), n_near = nrow(n), n_far = nrow(f), at_new = 100 * mean(r$at_new_limit), n = nrow(r)) }
e5 <- rbindlist(lapply(list(c("S18", "R18"), c("S25", "R25")), function(x) rbindlist(lapply(PAIRS[[x[2]]], function(pr) {
  fed <- sub("_.*", "", pr[1]); yr <- as.integer(substr(REFORMS[[x[2]]]$switch[[fed]], 1, 4))
  ff <- fed; sc0 <- x[1]; ids <- reg[reg$fed == ff & reg$new == sc0 & reg$mode == "pseudo" & grepl(sprintf("^%s_P[0-9]{4}_%s$", ff, sc0), reg$id), id]
  rbind(cbind(data.table(scale = x[1], fed = fed, year = yr, kind = "reform"), stat5(load_ep(pr[1]))),
        rbindlist(lapply(ids, function(i) cbind(data.table(scale = x[1], fed = fed, year = as.integer(substr(sub(".*_P", "", i), 1, 4)), kind = "no reform"), stat5(load_ep(i)))))) }))))
setorder(e5, scale, fed, year); save_table(e5, "e5_placebo_years")
e5s <- rbindlist(lapply(split(e5, by = c("scale", "fed")), function(g) { pl <- g[kind == "no reform"]; rf <- g[kind == "reform"][1]; n <- nrow(pl)
  rbindlist(lapply(c("near", "diff", "at_new"), function(v) { sdv <- if (n > 1) sd(pl[[v]]) else NA_real_; t <- if (n > 1) (rf[[v]] - mean(pl[[v]])) / (sdv * sqrt(1 + 1 / n)) else NA_real_
    data.table(scale = g$scale[1], fed = g$fed[1], stat = v, reform = rf[[v]], placebo_mean = mean(pl[[v]]), placebo_sd = sdv, placebo_min = min(pl[[v]]), placebo_max = max(pl[[v]]),
               n_years = n, t = t, p = if (n > 1) 2 * pt(-abs(t), n - 1) else NA_real_, rank_p = if (rf[[v]] > max(pl[[v]])) 1 / (n + 1) else NA_real_) })) }))
save_table(e5s, "e5_placebo_summary")
e5p <- rbindlist(lapply(split(e5[kind == "no reform"], by = c("scale", "fed")), function(g) { yrs <- sort(g$year)
  rbindlist(lapply(yrs[(yrs - 2) %in% yrs], function(y) { sc <- g$scale[1]; fed <- g$fed[1]
    a <- rbind(load_ep(sprintf("%s_P%d_%s", fed, y, sc))[, D := 1], load_ep(sprintf("%s_P%d_%s", fed, y - 2, sc))[, D := 0], fill = TRUE)[edge == "interior" & returned == 1 & dL < 3]
    if (sum(a$D == 1) >= 25 && sum(a$D == 0) >= 25) att(a, "down", xb)[, .(scale = sc, fed, year = y, against = y - 2, est, se, n1, n0)] })) }))
save_table(e5p, "e5_placebo_effects")
