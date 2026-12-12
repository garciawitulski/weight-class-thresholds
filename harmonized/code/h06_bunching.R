# h06_bunching.R: bunching at removed, new and retained limits estimated against a counterfactual density (harmonized/code/h06_bunching.py
# of the Python branch). Weigh-ins of each sex are counted in 0.5-kg bins of body mass (bin k covers ((k-1)/2, k/2] kg). The counterfactual
# density is a cubic spline in mass (knots every 4 kg) fitted to the bins outside every limit's bunching window (L - w, L] and outside the
# 1 kg above every limit, for all limits of the outgoing and the incoming scale at once. Excess mass at a limit is the observed minus the
# fitted count in its window; for each type of limit and period, b = sum of excess / sum of fitted counts in the windows. Intervals from
# Poisson bootstrap draws over athletes (300 draws; 100 for the quarters and the sensitivity checks), one NumPy-compatible stream with
# seed 20261212 consumed in the order of the Python script, so the draws and the intervals are those of the Python run.
# Outputs: harmonized/results/h06_bunching.csv, h06_bunching_quarters.csv, h06_bunching_sens.csv, h06_contamination.csv
source("common.R")
source("rng.R")
library(splines)
ps <- np_poisson_stream(20261212); NB <- 300
# draws taken in chunks of a million: the stream is sequential, so the values are those of one call
pois <- function(n) { out <- integer(n); i <- 0
  while (i < n) { k <- min(1e6, n - i); out[i + seq_len(k)] <- ps$poisson1(k); i <- i + k }; out }
RANGE <- list(M = c(50, 125), F = c(42, 100))
keep_div <- c("Open", "Junior", "Masters")
ph <- read_data("perf.rds")[div %in% keep_div]                         # harmonized masses (all records, 2026 included)
pr <- copy(ph)[, bw := bw_rec]                                         # masses as recorded (same rows and order as the frozen file)
pl <- read_data("pl/perf_pl.rds")
first_wl <- pr[, .(first = min(date)), by = pid]; first_pl <- pl[, .(first = min(date)), by = pid]

limit_types <- function(old, new, sex) { o <- SCALES[[old]][[sex]]; n <- SCALES[[new]][[sex]]
  list(types = list(removed = sort(setdiff(o, n)), new = sort(setdiff(n, o)), retained = sort(intersect(o, n))), lims = sort(union(o, n))) }

# B-spline basis of sklearn's SplineTransformer(degree = 3, knots = arange(lo, hi + spacing, spacing)): the given knots extended by three
# knots on each side at the spacing of the first and last intervals
design <- function(sex, lims, w = 1, spacing = 4) {
  lo <- RANGE[[sex]][1]; hi <- RANGE[[sex]][2]; ks <- seq(ceiling(lo / 0.5) + 1, floor(hi / 0.5)); edge_hi <- ks / 2; edge_lo <- (ks - 1) / 2
  fit <- rep(TRUE, length(ks)); for (L in lims) fit <- fit & !((edge_hi > L - w + 1e-9) & (edge_lo < L + 1 - 1e-9))
  mid <- (edge_lo + edge_hi) / 2
  base <- lo + spacing * (seq_len(ceiling((hi + spacing - lo) / spacing)) - 1); nb_ <- length(base)
  dmin <- base[2] - base[1]; dmax <- base[nb_] - base[nb_ - 1]
  knots <- c(seq(base[1] - 3 * dmin, base[1] - dmin, length.out = 3), base, seq(base[nb_] + dmax, base[nb_] + 3 * dmax, length.out = 3))
  list(ks = ks, fit = fit, A = splineDesign(knots, mid, ord = 4), lo = lo, hi = hi, w = w)
}

estimate <- function(d, sl, w = 1, spacing = 4, nb = NB) {
  pid <- match(d$pid, unique(d$pid)); npid <- length(unique(d$pid))
  if (npid == 0) return(data.table(b = NA_real_, se = NA_real_, lo = NA_real_, hi = NA_real_, n_limits = 0L, n = 0L))
  Wt <- rbind(1, matrix(pois(nb * npid), nrow = nb, ncol = npid, byrow = TRUE))
  num <- numeric(nb + 1); den <- numeric(nb + 1); used <- 0L
  for (sex in names(sl)) {
    D <- design(sex, sl[[sex]]$lims, w, spacing); s <- d$sex == sex
    k <- ceiling(round(d$bw[s], 6) / 0.5); m <- k >= D$ks[1] & k <= D$ks[length(D$ks)]
    b <- k[m] - D$ks[1]; ath <- pid[s][m]; nbins <- length(D$ks)
    cnt <- matrix(tabulate((ath - 1) * nbins + b + 1, nbins = npid * nbins), nrow = nbins)     # bins x athletes
    C <- Wt %*% t(cnt)                                                                          # (nb + 1) x bins
    coef <- qr.coef(qr(D$A[D$fit, , drop = FALSE]), t(C[, D$fit, drop = FALSE])); CF <- t(D$A %*% coef)
    for (L in sl[[sex]]$targets) {
      if (!(D$lo + 3 <= L && L <= D$hi - 3)) next
      win <- (D$ks / 2 > L - w + 1e-9) & (D$ks / 2 <= L + 1e-9)
      num <- num + rowSums(C[, win, drop = FALSE] - CF[, win, drop = FALSE]); den <- den + rowSums(CF[, win, drop = FALSE]); used <- used + 1L
    }
  }
  if (used == 0 || den[1] <= 0) return(data.table(b = NA_real_, se = NA_real_, lo = NA_real_, hi = NA_real_, n_limits = 0L, n = nrow(d)))
  bs <- num / pmax(den, 1e-9)
  data.table(b = bs[1], se = sd(bs[-1]), lo = np_quantile(bs[-1], 0.025), hi = np_quantile(bs[-1], 0.975), n_limits = used, n = nrow(d))
}
quarter <- function(d, S) floor(as.numeric(d$date - S) / 91.3125)

REF <- list(
  list("2018 weightlifting", "recorded", pr, "S98", "S18", c(REFORMS$R18$switch, UK = "2018-10-01"), first_wl, 0:3),
  list("2025 weightlifting", "harmonised", ph, "S18", "S25", REFORMS$R25$switch, first_wl, 0:3),
  list("2025 weightlifting", "recorded", pr, "S18", "S25", REFORMS$R25$switch, first_wl, 0:3),
  list("2026 weightlifting", "recorded", pr, "S25", "S26", REFORMS$R26$switch, first_wl, 0L),
  list("2011 powerlifting (IPF affiliates)", "recorded", pl[fed == "IPF11"], "IPFold", "IPFnew", c(IPF11 = "2011-01-01"), first_pl, 0:3),
  list("2011 powerlifting, USA Powerlifting (old classes kept)", "recorded", pl[fed == "USAPL"], "IPFold", "IPFnew", c(USAPL = "2011-01-01"), first_pl, 0:3))

rows <- list(); qrows <- list(); sens <- list()
for (rf in REF) {
  name <- rf[[1]]; basis <- rf[[2]]; P_ <- rf[[3]]; old <- rf[[4]]; new <- rf[[5]]; sw <- rf[[6]]; first <- rf[[7]]; post_q <- rf[[8]]
  pre_p <- list(); post_p <- list(); byq <- list()
  qs <- if (length(post_q) > 1) -8:(max(post_q) + 4) else -8:0
  for (fd in names(sw)) {
    S <- as.IDate(sw[[fd]]); d <- P_[fed == fd]; d[first, on = "pid", fs := i.first]; d[, incumbent := fcoalesce(fs < S, FALSE)]; q <- quarter(d, S)
    pre_p[[fd]] <- d[q %in% -4:-1]; post_p[[fd]] <- d[q %in% post_q]
    for (qq in qs) byq[[as.character(qq)]] <- c(byq[[as.character(qq)]], list(d[q == qq]))
  }
  pre <- rbindlist(pre_p); post <- rbindlist(post_p)
  for (typ in c("removed", "new", "retained")) {
    sl <- list()
    for (sex in c("M", "F")) { lt <- limit_types(old, new, sex); if (length(lt$types[[typ]])) sl[[sex]] <- list(targets = lt$types[[typ]], lims = lt$lims) }
    if (!length(sl)) next
    aft <- if (length(post_q) > 1) "after (4 quarters)" else "after (120 days)"
    for (per in list(list("before (4 quarters)", pre), list(aft, post), list("after, incumbents", post[incumbent == TRUE]), list("after, entrants", post[incumbent == FALSE])))
      rows[[length(rows) + 1]] <- cbind(data.table(reform = name, basis = basis, limits = typ, period = per[[1]]), estimate(per[[2]], sl))
    for (ws in list(c(0.5, 4), c(1.5, 4), c(1, 3), c(1, 6))) for (per in list(list("before", pre), list("after", post)))
      sens[[length(sens) + 1]] <- cbind(data.table(reform = name, basis = basis, limits = typ, period = per[[1]], window_kg = ws[1], knot_spacing_kg = ws[2]),
                                        estimate(per[[2]], sl, w = ws[1], spacing = ws[2], nb = 100))
    for (qq in qs) { d <- rbindlist(byq[[as.character(qq)]])
      if (nrow(d) >= 500) qrows[[length(qrows) + 1]] <- cbind(data.table(reform = name, basis = basis, limits = typ, quarter = qq), estimate(d, sl, nb = 100)) }
  }
  message(name, " ", basis, " done")
}
save_table(rbindlist(rows), "h06_bunching"); save_table(rbindlist(qrows), "h06_bunching_quarters"); save_table(rbindlist(sens), "h06_bunching_sens")
# limits with a limit of the other scale within 3 kg (inside the bands of the descriptive excess ratio)
cont <- list()
for (x in list(c("2018", "S98", "S18"), c("2025", "S18", "S25"), c("2026", "S25", "S26"), c("2011 powerlifting", "IPFold", "IPFnew")))
  for (sex in c("M", "F")) { lt <- limit_types(x[2], x[3], sex)
    for (typ in names(lt$types)) for (L in lt$types[[typ]]) { near <- lt$lims[lt$lims != L & lt$lims - L >= -3 & lt$lims - L <= 3]
      cont[[length(cont) + 1]] <- data.table(reform = x[1], sex = sex, limit = L, type = typ, other_limits_within_3kg = paste(format(near, trim = TRUE, drop0trailing = TRUE), collapse = " "),
                                             contaminated = as.integer(length(near) > 0)) } }
save_table(rbindlist(cont), "h06_contamination")
