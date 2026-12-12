# h05_mechanisms.R: tests of the predictions of the choice framework on the harmonized records (thresholds_nhb/code/05_mechanisms.py):
# asymmetry (m1), path dependence at removed limits (m2), speed (m3), prior position and the two distances (m4), incentive intensity (m5),
# mean change against individual reorganization (m6) and bunching over time (m7).
source("common.R")
fdum <- function(a) grep("^fed_", names(a), value = TRUE)
eff <- function(d, y, X, scale = 100) { r <- att(d, y, X, pct = character(0))
  r[, .(est = scale * est, se = scale * se, y1 = scale * y1, cf = scale * cf, n1, n0, y0 = scale * y0, ess0)] }
qcut3 <- function(x, labels) qcut(x, 3, labels)
RET <- lapply(c(R18 = "R18", R25 = "R25"), function(R) {
  r <- pool(R)[returned == 1]
  r[, `:=`(near_lo = as.numeric((L_lo - w1) >= 0 & (L_lo - w1) <= 1), near_up = as.numeric((L_up - w1) >= 0 & (L_up - w1) <= 1), band0 = floor(kg_below_old))]
  r[, same_band := as.numeric(fcoalesce(floor(old_up - w1) == band0, FALSE))]
  r[, `:=`(moved2 = as.numeric(loss2 == 1 | gain2 == 1), changed_class = as.numeric(down == 1 | up_class == 1))]
  r })
DB <- c(0, 1, 2, 3, 4, 5, 6, 8, 100)

# ---- m1: asymmetry
m1 <- rbindlist(lapply(names(RET), function(R) { r <- RET[[R]]; X <- c(xb, fdum(r))
  rbindlist(lapply(list(list("limit below (requires losing mass)", "dL", "near_lo", -1, "loss2"), list("limit above (requires gaining mass)", "dU", "near_up", 1, "gain2")), function(s) {
    b <- as.character(cut(r[[s[[2]]]], DB, right = FALSE, labels = BLAB))
    rbindlist(lapply(BLAB, function(g) { d <- r[!is.na(b) & b == g]
      if (sum(d$D == 1) < 60 || sum(d$D == 0) < 60) return(NULL)
      a1 <- d[D == 1, dmass]; a0 <- d[D == 0, dmass]; sg <- s[[4]]
      rbind(cbind(data.table(reform = R, side = s[[1]], bin = g, outcome = "within 1 kg of the limit, admissible side"), eff(d, s[[3]], X)),
            data.table(reform = R, side = s[[1]], bin = g, outcome = "mean change of mass towards the limit (%)", est = sg * (mean(a1) - mean(a0)),
                       se = sqrt(var(a1) / length(a1) + var(a0) / length(a0)), y1 = sg * mean(a1), cf = sg * mean(a0), n1 = length(a1), n0 = length(a0), y0 = sg * mean(a0), ess0 = length(a0)),
            cbind(data.table(reform = R, side = s[[1]], bin = g, outcome = "change of 2% or more towards the limit"), eff(d, s[[5]], X))) })) })) }))
save_table(m1, "m1_asymmetry")
m1c <- rbindlist(lapply(names(RET), function(R) { r <- RET[[R]]; X <- c(xb, fdum(r)); lo <- r[dL >= 1 & dL < 4]; up <- r[dU >= 1 & dU < 4]
  rbindlist(list(list("change of 2% or more towards the limit", eff(lo, "loss2", X), eff(up, "gain2", X)),
                 list("within 1 kg of the limit, admissible side", eff(lo, "near_lo", X), eff(up, "near_up", X))) |> lapply(function(z) {
    dl <- z[[2]]$est - z[[3]]$est; se <- sqrt(z[[2]]$se^2 + z[[3]]$se^2)
    data.table(reform = R, outcome = z[[1]], below = z[[2]]$est, below_se = z[[2]]$se, above = z[[3]]$est, above_se = z[[3]]$se, difference = dl, se = se, p = 2 * pnorm(-abs(dl / se))) })) }))
save_table(m1c, "m1_asymmetry_contrast")

# ---- m2: path dependence at removed limits
persist <- function(d, R, group, outcome, y) { d <- copy(d); d[, `:=`(b0 = as.numeric(band0 == 0), one = 1)]
  f <- cl_ols(100 * d[[y]], as.matrix(d[, c("one", "b0", covars, fdum(d)), with = FALSE]), d$xid)
  data.table(reform = R, group = group, outcome = outcome, est = f$b[2], se = sqrt(f$V[2, 2]), n1 = sum(d$b0), n0 = sum(1 - d$b0)) }
m2 <- rbindlist(lapply(names(RET), function(R) { r <- RET[[R]]; X <- c(xb, fdum(r))
  G <- list("bunched under an old limit at baseline (within 1 kg)" = r[!is.na(band0) & band0 == 0], "1-2 kg under an old limit" = r[!is.na(band0) & band0 == 1],
            "2-4 kg under an old limit" = r[!is.na(band0) & band0 %in% c(2, 3)])
  rbind(rbindlist(lapply(names(G), function(g) rbind(cbind(data.table(reform = R, group = g, outcome = "follow-up mass in the same 1-kg band as baseline"), eff(G[[g]], "same_band", X)),
                                                    cbind(data.table(reform = R, group = g, outcome = "within 1 kg under a limit of the new scale"), eff(G[[g]], "at_new_limit", X)),
                                                    cbind(data.table(reform = R, group = g, outcome = "mean change of mass (%)"), eff(G[[g]], "dmass", X, 1))))),
        persist(r[D == 1 & band0 %in% 0:3], R, "reform cohort: bunched against 1-4 kg under the old limit", "follow-up mass in the same 1-kg band as baseline (excess persistence)", "same_band"),
        persist(r[D == 0 & band0 %in% 0:3], R, "comparison cohort: bunched against 1-4 kg under the old limit", "follow-up mass in the same 1-kg band as baseline (pull of a limit in force)", "same_band"), fill = TRUE) }))
a18 <- pool("R18"); r18 <- a18[returned_18m == 1]; r18[, band0 := floor(kg_below_old)][, same_band_18m := as.numeric(fcoalesce(floor(old_up - w1_18m) == band0, FALSE))]
m2 <- rbind(m2, persist(r18[D == 1 & band0 %in% 0:3], "R18", "reform cohort, 18 months: bunched against 1-4 kg under the old limit",
                        "follow-up mass in the same 1-kg band as baseline (excess persistence)", "same_band_18m"), fill = TRUE)
save_table(m2, "m2_path_dependence")

# ---- m3: speed
it <- function(R, item, e) cbind(data.table(reform = R, item = item), e)
m3 <- rbindlist(lapply(names(RET), function(R) { r <- RET[[R]]; X <- c(xb, fdum(r)); n <- r[dL < 3]
  rbind(it(R, "near group: at or below the new lower limit at the first competition", eff(n, "down_first", X)),
        it(R, "near group: median follow-up mass at or below the new lower limit", eff(n, "down", X)),
        it(R, "near group: days from the switch to the first competition", eff(n, "days_to_first", X, 1)),
        it(R, "far group: days from the switch to the first competition", eff(r[dL >= 5], "days_to_first", X, 1)),
        it(R, "near group with two or more competitions: share of them at or below the limit", eff(n[n_post >= 2], "share_below", X))) }))
X18 <- c(xb, fdum(a18)); n18 <- r18[dL < 3]; u18 <- r18[dU >= 3 & dU < 8]; u <- RET$R18[dU >= 3 & dU < 8]
m3 <- rbind(m3, it("R18", "near group, 18 months: at or below the new lower limit", eff(n18, "down_18m", X18)), it("R18", "near group, 18 months: gain of 2% or more", eff(n18, "gain2_18m", X18)),
            it("R18", "near group, 18 months: loss of 2% or more", eff(n18, "loss2_18m", X18)), it("R18", "3-8% under the new upper limit, 120 days: gain of 2% or more", eff(u, "gain2", X18)),
            it("R18", "3-8% under the new upper limit, 18 months: gain of 2% or more", eff(u18, "gain2_18m", X18)),
            it("R18", "3-8% under the new upper limit, 120 days: within 1 kg under a new limit", eff(u, "at_new_limit", X18)),
            it("R18", "3-8% under the new upper limit, 18 months: within 1 kg under a new limit", eff(u18, "at_new_limit_18m", X18)))
save_table(m3, "m3_speed")

# ---- m4: prior position and the two-dimensional surface
m4 <- rbindlist(lapply(names(RET), function(R) { r <- RET[[R]]; X <- c(xb, fdum(r)); n <- r[dL < 3]
  q <- qcut3(n$kg_above_old / (n$old_up - n$old_lo), c("bottom third of the old class", "middle third", "top third"))
  out <- list(cbind(data.table(reform = R, split = "prior position", level = "bunched under an old limit", outcome = "down"), eff(n[bunched_old == 1], "down", X)),
              cbind(data.table(reform = R, split = "prior position", level = "not bunched", outcome = "down"), eff(n[bunched_old == 0], "down", X)))
  for (g in c("bottom third of the old class", "middle third", "top third")) out[[length(out) + 1]] <- cbind(data.table(reform = R, split = "position within the old class", level = g, outcome = "down"), eff(n[!is.na(q) & q == g], "down", X))
  d <- copy(n)[, `:=`(one = 1, D_b = D * bunched_old, D_dL = D * dL, D_dU = D * dU)]
  f <- cl_ols(100 * d$down, as.matrix(d[, c("one", "D", "D_b", "D_dL", "D_dU", "bunched_old", X), with = FALSE]), d$xid)
  mk <- function(lv, j) data.table(reform = R, split = "single model", level = lv, outcome = "down", est = f$b[j], se = sqrt(f$V[j, j]), n1 = sum(d$D), n0 = sum(1 - d$D))
  rbind(rbindlist(out), mk("reform x bunched (additional effect, points)", 3), mk("reform x distance to the upper limit (points per 1%)", 5),
        mk("reform x distance to the lower limit (points per 1%)", 4), fill = TRUE) }))
save_table(m4, "m4_prior_position")
G2 <- list(c(0, 2), c(2, 4), c(4, 6), c(6, 100))
dfm <- function(d, y, scale) { a1 <- na.omit(d[D == 1][[y]]); a0 <- na.omit(d[D == 0][[y]])
  data.table(est = scale * (mean(a1) - mean(a0)), se = scale * sqrt(var(a1) / length(a1) + var(a0) / length(a0)), y1 = scale * mean(a1), cf = scale * mean(a0), n1 = length(a1), n0 = length(a0)) }
both <- rbind(RET$R18[, reform_id := "R18"], RET$R25[, reform_id := "R25"], fill = TRUE)
lab2 <- function(z) if (z[2] < 100) paste0(z[1], "-", z[2]) else paste0(z[1], "+")
m4s <- rbindlist(lapply(list(list("R18", RET$R18), list("R25", RET$R25), list("both", both)), function(z) { r <- z[[2]]
  rbindlist(lapply(G2, function(l) rbindlist(lapply(G2, function(u) { d <- r[dL >= l[1] & dL < l[2] & dU >= u[1] & dU < u[2]]
    if (sum(d$D == 1) < 60 || sum(d$D == 0) < 60) return(NULL)
    rbindlist(lapply(list(c("down", 100), c("dmass", 1), c("up_class", 100), c("at_new_limit", 100)), function(y)
      cbind(data.table(reform = z[[1]], dL = lab2(l), dU = lab2(u), outcome = y[1]), dfm(d, y[1], as.numeric(y[2]))))) })))) }))
save_table(m4s, "m4_surface")

# ---- m5: incentive intensity
OLY18 <- list(M = c(61, 67, 73, 81, 96, 109), F = c(49, 55, 59, 64, 76, 87))
m5 <- rbindlist(lapply(names(RET), function(R) { r <- RET[[R]]; fd <- fdum(r); n <- copy(r[dL < 3])
  n[, lvl_t := fifelse(lvl_miss == 1, "no valid total", as.character(cut(lvl, c(0, 33.34, 66.67, 100.01), right = FALSE, labels = c("lower third", "middle third", "upper third"))))]
  n[, gain_t := "not computed"]; ok <- n$rank_miss == 0
  n[ok, gain_t := qcut3(rank_gain_down, c("small gain of places", "medium", "large gain of places"))]
  n[, division := fifelse(masters == 1, "masters", fifelse(junior == 1, "junior", "open"))]
  SPL <- list(c("level (percentile of best total in old class)", "lvl_t"), c("places gained by moving to the lighter class", "gain_t"), c("division", "division"), c("sex", "sex"), c("federation", "fed"))
  if (R == "R18") { n[, olympic := fifelse(mapply(function(l, s) l %in% OLY18[[s]], L_lo, sex), "lighter class on the Tokyo programme", "lighter class not on the programme")]
    SPL[[length(SPL) + 1]] <- c("Olympic status of the lighter class", "olympic") }
  out <- list()
  for (s in SPL) for (g in sort(unique(n[[s[2]]]))) { d <- n[n[[s[2]]] == g]
    if (sum(d$D == 1) < 25 || sum(d$D == 0) < 25) next
    X <- c(xb, if (s[2] == "fed") character(0) else fd[sapply(fd, function(c) sd(d[[c]]) > 0)])
    out[[length(out) + 1]] <- cbind(data.table(reform = R, split = s[1], level = g), eff(d, "down", X)) }
  us <- n[fed == "US"][, meet := fifelse(nat_base == 1, "competed in a national meet", "local meets only")]
  for (g in sort(unique(us$meet))) out[[length(out) + 1]] <- cbind(data.table(reform = R, split = "type of meeting at baseline (United States)", level = g), eff(us[meet == g], "down", xb))
  d <- n[rank_miss == 0]; d[, `:=`(one = 1, D_gain = D * (rank_gain_down - mean(rank_gain_down)) / 10, D_lvl = D * (lvl - 50) / 10, g10 = rank_gain_down / 10)]
  f <- cl_ols(100 * d$down, as.matrix(d[, c("one", "D", "D_gain", "D_lvl", "g10", xb, fd), with = FALSE]), d$xid)
  rbind(rbindlist(out), data.table(reform = R, split = "single model", level = "reform x places gained (points per 10 percentile points)", est = f$b[3], se = sqrt(f$V[3, 3]), n1 = sum(d$D), n0 = sum(1 - d$D)),
        data.table(reform = R, split = "single model", level = "reform x level (points per 10 percentile points)", est = f$b[4], se = sqrt(f$V[4, 4]), n1 = sum(d$D), n0 = sum(1 - d$D)), fill = TRUE) }))
m5[, p := 2 * pnorm(-abs(est / se))]; save_table(m5, "m5_incentives")

# ---- m6: mean change against individual reorganization
m6 <- rbindlist(lapply(names(RET), function(R) { r <- RET[[R]]; X <- c(xb, fdum(r))
  out <- rbindlist(lapply(list(c("dmass", "mean change of mass (%)", 1), c("absd", "mean absolute change (%)", 1), c("moved2", "changed mass by 2% or more in either direction", 100),
                               c("loss2", "lost 2% or more", 100), c("gain2", "gained 2% or more", 100),
                               c("changed_class", "follow-up mass outside the class of the new scale that held the baseline mass", 100),
                               c("at_new_limit", "within 1 kg under a limit of the new scale", 100), c("at_old_limit", "within 1 kg under a limit of the old scale", 100)),
                          function(y) cbind(data.table(reform = R, outcome = y[2]), eff(r, y[1], X, as.numeric(y[3])))))
  s1 <- sd(r[D == 1, dmass]); s0 <- sd(r[D == 0, dmass])
  rbind(out, data.table(reform = R, outcome = "standard deviation of the change of mass (%), reform and comparison", y1 = s1, cf = s0, est = s1 - s0, n1 = sum(r$D == 1), n0 = sum(r$D == 0)), fill = TRUE) }))
save_table(m6, "m6_reorganisation")

# ---- m7: bunching over time (population level; records before the 2026 switch)
perf <- read_data("perf.csv.gz")[date < BLIND_FROM & div %in% c("Open", "Junior", "Masters")]
band_counts <- function(d, scale) { lo <- lim_lo(d$bw, d$sex, scale); up <- lim_up(d$bw, d$sex, scale); gu <- up - d$bw; gl <- d$bw - lo
  at <- fcoalesce(gu >= 0 & gu <= 1, FALSE); ref <- fcoalesce(gu > 1 & gu <= 3, FALSE) | fcoalesce(gl > 0 & gl <= 2, FALSE); c(sum(at), sum(ref) / 4) }
first <- perf[, .(first = min(date)), by = pid]
m7 <- rbindlist(lapply(list(c("R18", "S98", "S18"), c("R25", "S18", "S25")), function(z) { sw <- REFORMS[[z[1]]]$switch; if (z[1] == "R18") sw <- c(sw, UK = "2018-10-01")
  rbindlist(lapply(names(sw), function(f) { S <- as.IDate(sw[[f]]); d <- perf[fed == f][, q := floor(as.integer(date - S) / 91.3125)][q >= -8 & q <= 7]
    d[first, on = "pid", inc := i.first < S]
    rbindlist(lapply(sort(unique(d$q)), function(qq) { g <- d[q == qq]
      rbindlist(lapply(list(list("all", g), list("incumbents", g[inc == TRUE]), list("entrants", g[inc == FALSE])), function(w) { gg <- w[[2]]
        if (nrow(gg) < 100) return(NULL); o <- band_counts(gg, z[2]); nn <- band_counts(gg, z[3])
        data.table(reform = z[1], fed = f, quarter = qq, who = w[[1]], n = nrow(gg), share_old = 100 * o[1] / nrow(gg), share_new = 100 * nn[1] / nrow(gg),
                   excess_old = o[1] / max(o[2], 1), excess_new = nn[1] / max(nn[2], 1)) })) })) })) }))
save_table(m7, "m7_bunching_dynamics")
save_table(m7[who == "all", .(excess_old = weighted.mean(excess_old, n), excess_new = weighted.mean(excess_new, n), share_old = weighted.mean(share_old, n),
                              share_new = weighted.mean(share_new, n), n = sum(n)), keyby = .(reform, quarter)], "m7_bunching_pooled")
save_table(m7[who != "all", .(excess_old = weighted.mean(excess_old, n), excess_new = weighted.mean(excess_new, n), n = sum(n)), keyby = .(reform, who, quarter)], "m7_bunching_who")
