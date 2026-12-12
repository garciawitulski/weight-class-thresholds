# common.R: settings and functions shared by the R modules of the harmonized analysis. Run every module from harmonized/code.
# Derived data (athlete-level files, which carry linkage keys built from names) go to harmonized/cache/, which is never committed;
# result tables go to harmonized/results/.
suppressPackageStartupMessages(library(data.table))
invisible(Sys.setlocale("LC_COLLATE", "C")); setDTthreads(2)
HROOT <- normalizePath("..")
FCODE <- normalizePath(file.path(HROOT, "..", "thresholds_nhb", "code"))
FDATA <- normalizePath(file.path(HROOT, "..", "thresholds_nhb", "data"))
CACHE <- Sys.getenv("WCT_HCACHE", file.path(HROOT, "cache"))
RES <- file.path(HROOT, "results")
dir.create(CACHE, showWarnings = FALSE, recursive = TRUE); dir.create(RES, showWarnings = FALSE)

# estimators of the main analysis (cross-fitted AIPW with the NumPy random streams, regressions with clustered errors)
local({ old <- setwd(FCODE); on.exit(setwd(old)); source("core.R", local = globalenv()); source("regression.R", local = globalenv()) })
# derived athlete-level files are kept as .rds, which stores doubles exactly (a CSV written by fwrite keeps 15 digits)
write_cache <- function(x, f, dir = file.path(CACHE, "h_main")) { path <- file.path(dir, sub("\\.csv(\\.gz)?$", ".rds", f))
  dir.create(dirname(path), recursive = TRUE, showWarnings = FALSE); saveRDS(x, path, compress = FALSE) }
read_data <- function(f, dir = file.path(CACHE, "h_main")) {
  path <- file.path(dir, f); rds <- sub("\\.csv(\\.gz)?$", ".rds", path)
  if (file.exists(rds)) return(setDT(readRDS(rds)))
  if (!file.exists(path)) path <- file.path(FDATA, f)
  if (!file.exists(path)) stop("Missing input ", f)
  fread(path, na.strings = c("", "NA"), showProgress = FALSE)
}
save_table <- function(tab, name, dir = RES) {
  stopifnot(nrow(tab) > 0)
  fwrite(tab, file.path(dir, paste0(name, ".csv")))
  message(name, "  ", nrow(tab))
}

# ---------------------------------------------------------------- scales, reforms and windows (thresholds_nhb/code/00_config.py)
SCALES <- list(S98pre = list(M = c(56, 62, 69, 77, 85, 94, 105), F = c(48, 53, 58, 63, 69, 75)),
               S98 = list(M = c(56, 62, 69, 77, 85, 94, 105), F = c(48, 53, 58, 63, 69, 75, 90)),
               S18 = list(M = c(55, 61, 67, 73, 81, 89, 96, 102, 109), F = c(45, 49, 55, 59, 64, 71, 76, 81, 87)),
               S25 = list(M = c(60, 65, 71, 79, 88, 94, 110), F = c(48, 53, 58, 63, 69, 77, 86)),
               S26 = list(M = c(60, 65, 70, 75, 85, 95, 110), F = c(49, 53, 57, 61, 69, 77, 86)))
REFORMS <- list(R18 = list(old = "S98", new = "S18", announce = "2018-07-05", switch = c(US = "2018-08-01", IWF = "2018-11-01", AUS = "2018-09-01")),
                R25 = list(old = "S18", new = "S25", announce = "2024-12-20",
                           switch = c(US = "2025-06-01", IWF = "2025-06-01", AUS = "2025-01-01", UK = "2025-04-14", FFH = "2025-09-01")),
                R26 = list(old = "S25", new = "S26", announce = "2025-11-03",
                           switch = c(US = "2026-08-01", IWF = "2026-08-01", AUS = "2026-08-01", UK = "2026-08-01", CH = "2026-08-01", IRE = "2026-08-01")))
H_DAYS <- 120; BASE_DAYS <- 365; BLIND_FROM <- as.IDate("2026-08-01")
BINS <- c(0, 1, 2, 3, 4, 5, 6, 8, 100); BLAB <- c("0-1", "1-2", "2-3", "3-4", "4-5", "5-6", "6-8", "8+")
COV <- c("female", "lw0", "lw0_f", "lvl", "lvl2", "lvl_miss", "lnb", "masters", "junior")

# lower and upper limits of a scale around w: the largest limit strictly below w and the smallest limit at or above it
lim_lo <- function(w, sex, scale) { out <- rep(NA_real_, length(w)); for (s in c("M", "F")) { m <- sex == s; L <- SCALES[[scale]][[s]]
  k <- findInterval(w[m], L, left.open = TRUE); out[m] <- ifelse(k > 0, L[pmax(k, 1)], NA_real_) }; out }
lim_up <- function(w, sex, scale) { out <- rep(NA_real_, length(w)); for (s in c("M", "F")) { m <- sex == s; L <- SCALES[[scale]][[s]]
  k <- findInterval(w[m], L, left.open = TRUE); out[m] <- ifelse(k < length(L), L[pmin(k + 1, length(L))], NA_real_) }; out }
np_median <- function(x) { x <- sort(x); n <- length(x); if (n %% 2) x[(n + 1) / 2] else (x[n / 2] + x[n / 2 + 1]) / 2 }
sd0 <- function(x) if (length(x) > 1) sqrt(mean((x - mean(x))^2)) else NA_real_
cutbin <- function(x) as.character(cut(x, BINS, right = FALSE, labels = BLAB))

# ---------------------------------------------------------------- weigh-in rules (harmonized/code/common.py in the Python branch)
COSTUME_IWF <- "2023-07-26"
DED_MAIN <- c(IWF = "2025-03-17", UK = "2025-03-13", US = "2025-06-01", AUS = "2025-07-01")
FEDS_2023 <- c("US", "AUS", "UK", "FFH")
# Body mass without the competition costume: records under the 2023 rule lose the costume mass c; records under the 2025 rule are
# the scale reading less 250 g, that is body mass plus c - 0.25. censor: placement of records exactly at the limit under the 2023 rule.
harmonize <- function(p, c = 0.25, nat2023 = "2023-10-01", ded = DED_MAIN, censor = "low", iwf_only = FALSE, uk_ded = NULL) {
  if (!is.null(uk_ded)) ded["UK"] <- uk_ded
  out <- copy(p); bw <- as.numeric(out$bw); rule <- integer(nrow(out)); drop <- logical(nrow(out))
  for (f in unique(out$fed)) {
    m <- out$fed == f
    if (f == "IWF") c0 <- as.IDate(COSTUME_IWF) else if (iwf_only || !(f %in% FEDS_2023)) next else c0 <- as.IDate(nat2023)
    d0 <- if (!(iwf_only && f != "IWF") && f %in% names(ded)) as.IDate(ded[[f]]) else as.IDate("2100-01-01")
    r23 <- m & out$date >= c0 & out$date < d0; r25 <- m & out$date >= d0
    at <- r23 & !as.logical(out$lab_plus) & !is.na(out$lab_lim) & round(out$lab_lim - out$bw, 2) == 0
    rule[r23] <- 1L; rule[r25] <- 2L
    bw[r23] <- bw[r23] - c
    if (censor == "mid") bw[at] <- bw[at] + 0.125 else if (censor == "high") bw[at] <- bw[at] + 0.25 else if (censor == "drop") drop <- drop | at
    bw[r25] <- bw[r25] + 0.25 - c
  }
  newbw <- round(bw, 3); newrule <- rule
  out[, `:=`(bw_rec = p$bw, bw = newbw, rule = newrule)]
  if (censor == "drop") out[!drop] else out
}

# ---------------------------------------------------------------- episodes (thresholds_nhb/code/nhb_lib.py)
episode_windows <- function(perf, fed, S, old, new, mode, H = H_DAYS, base_end = NULL, base_days = BASE_DAYS) {
  S <- as.IDate(S); be <- if (is.null(base_end)) S else as.IDate(base_end)
  fd <- fed; d <- perf[perf$fed == fd]
  base <- d[date >= be - base_days & date < be]; post <- d[date >= S & date < S + H]
  if (mode %in% c("real", "control")) {
    o <- paste0("sh_", old); n <- paste0("sh_", new)
    base <- base[base[[o]] >= base[[n]]]
    post <- if (mode == "real") post[post[[n]] >= post[[o]]] else post[post[[o]] >= post[[n]]]
  }
  list(base = base, post = post)
}
build_cohort <- function(perf, fed, S, old, new, mode, tag = "", base_end = NULL, base_days = BASE_DAYS) {
  base <- episode_windows(perf, fed, S, old, new, mode, 1, base_end, base_days)$base
  if (!nrow(base)) return(data.table())
  setorder(base, pid, date)
  a <- base[, .(xid = xid[1], sex = sex[1], w0 = np_median(bw), n_base = uniqueN(date), w_last = last(bw), sd_base = sd0(100 * log(bw)),
                masters = as.numeric(any(div == "Masters", na.rm = TRUE)), junior = as.numeric(any(div == "Junior", na.rm = TRUE)),
                nat_base = as.numeric(any(meet_type %in% c("national", "international"))), last_base = max(date),
                tot0 = if (any(tot > 0, na.rm = TRUE)) as.numeric(max(tot[tot > 0], na.rm = TRUE)) else NA_real_), by = pid]
  sc_new <- new; sc_old <- old; md <- mode; fd <- fed
  a[, `:=`(fed = fd, episode = tag, mode = md, real = as.integer(md == "real"), switch = as.IDate(S), old = sc_old, new = sc_new)]
  a[, `:=`(L_lo = lim_lo(w0, sex, sc_new), L_up = lim_up(w0, sex, sc_new), old_lo = lim_lo(w0, sex, sc_old), old_up = lim_up(w0, sex, sc_old))]
  a[, `:=`(dL = 100 * (w0 - L_lo) / w0, dU = 100 * (L_up - w0) / w0, dL_kg = w0 - L_lo, dU_kg = L_up - w0)]
  a[, edge := fifelse(is.na(L_lo), "lightest class", fifelse(is.na(L_up), "open top class", "interior"))]
  a[, `:=`(width = 100 * (L_up - L_lo) / w0, kg_below_old = old_up - w0, kg_above_old = w0 - old_lo)]
  a[, bunched_old := as.numeric(!is.na(kg_below_old) & kg_below_old >= 0 & kg_below_old <= 1)]
  a[, `:=`(shift_lo = L_lo - old_lo, shift_up = L_up - old_up, same_lo = as.numeric(fcoalesce(L_lo == old_lo, FALSE)),
           same_up = as.numeric(fcoalesce(L_up == old_up, FALSE)), cls_old = fcoalesce(old_up, 999))]
  a[, lvl := frank(tot0, ties.method = "average", na.last = "keep") / sum(!is.na(tot0)) * 100, by = .(sex, cls_old)]
  a[, lvl_miss := as.numeric(is.na(lvl))][is.na(lvl), lvl := 50]
  a[, `:=`(lvl2 = (lvl - 50)^2 / 100, female = as.numeric(sex == "F"), lw0 = log(w0))]
  a[, `:=`(lw0_f = lw0 * female, lnb = log(n_base), bin = cutbin(dL))]
  add_incentive(a, new)
}
add_incentive <- function(a, new) {
  a[, `:=`(rank_cur = NA_real_, rank_low = NA_real_, rank_high = NA_real_)]
  for (sx in c("M", "F")) {
    m <- which(a$sex == sx); if (!length(m)) next
    L <- SCALES[[new]][[sx]]; k <- findInterval(a$w0[m], L, left.open = TRUE); tot <- a$tot0[m]
    pools <- lapply(0:length(L), function(c) sort(tot[!is.na(tot) & k == c]))
    pct <- function(c, t) { out <- rep(NA_real_, length(t)); ok <- c >= 0 & c <= length(L) & !is.na(t)
      for (i in which(ok)) { p <- pools[[c[i] + 1]]; if (length(p) >= 5) out[i] <- 100 * findInterval(t[i], p) / length(p) }; out }
    set(a, m, "rank_cur", pct(k, tot)); set(a, m, "rank_low", pct(k - 1, tot)); set(a, m, "rank_high", pct(k + 1, tot))
  }
  a[, `:=`(rank_gain_down = rank_low - rank_cur, rank_loss_up = rank_cur - rank_high)]
  a[, rank_miss := as.numeric(is.na(rank_gain_down))]
  for (v in c("rank_cur", "rank_gain_down", "rank_loss_up")) { z <- a[[v]]; z[is.na(z)] <- if (all(is.na(z))) 0 else median(z, na.rm = TRUE); set(a, j = paste0(v, "_f"), value = z) }
  a
}
OUTCOME_COLS <- c("n_post", "w1", "w1_first", "first_post", "sd_post", "returned", "down", "up_class", "dmass", "loss2", "gain2", "down_first",
                  "any_down", "share_below", "at_new_limit", "at_old_limit", "days_to_first")
add_outcomes <- function(a, perf, H = H_DAYS) {
  r0 <- a[1]
  post <- episode_windows(perf, r0$fed, r0$switch, r0$old, r0$new, r0$mode, H)$post
  post <- post[pid %in% a$pid]; setorder(post, pid, date)
  o <- post[, .(n_post = uniqueN(date), w1 = np_median(bw), w1_first = first(bw), first_post = min(date), sd_post = sd0(100 * log(bw))), by = pid]
  x <- o[a, on = "pid"]; setcolorder(x, c(names(a), setdiff(names(o), "pid")))
  x[is.na(n_post), n_post := 0]; x[, returned := as.numeric(n_post > 0)]
  r <- x$returned == 1
  le <- function(x, y) as.numeric(fcoalesce(x <= y, FALSE)); gt <- function(x, y) as.numeric(fcoalesce(x > y, FALSE))
  x[, `:=`(down = fifelse(r, le(w1, L_lo), NA_real_), up_class = fifelse(r, gt(w1, L_up), NA_real_), dmass = 100 * (w1 - w0) / w0)]
  x[, `:=`(loss2 = fifelse(r, le(dmass, -2), NA_real_), gain2 = fifelse(r, as.numeric(fcoalesce(dmass >= 2, FALSE)), NA_real_),
           down_first = fifelse(r, le(w1_first, L_lo), NA_real_))]
  pb <- post[x[, .(pid, L_lo)], on = "pid", nomatch = 0L][, .(any = max(le(bw, L_lo)), share = mean(le(bw, L_lo))), by = pid]
  x[pb, on = "pid", `:=`(any_down = i.any, share_below = i.share)]
  x[is.na(any_down), any_down := 0]
  if (!"share_below" %in% names(x)) x[, share_below := NA_real_]
  w1f <- fcoalesce(x$w1, 1)
  nu <- lim_up(w1f, x$sex, r0$new); ou <- lim_up(w1f, x$sex, r0$old)
  x[, at_new_limit := fifelse(r, as.numeric(fcoalesce(nu - w1 <= 1, FALSE)), NA_real_)]
  x[, at_old_limit := fifelse(r, as.numeric(fcoalesce(ou - w1 <= 1, FALSE)), NA_real_)]
  x[, days_to_first := as.integer(first_post - switch)]
  x
}
LONG_COLS <- c("returned", "down", "up_class", "dmass", "loss2", "gain2", "any_down", "n_post", "w1", "at_new_limit", "at_old_limit", "sd_post")
make_episode <- function(perf, e, base_end = NULL) {
  a <- build_cohort(perf, e$fed, e$switch, e$old, e$new, e$mode, e$id, base_end)
  if (!nrow(a)) return(a)
  if (e$outcomes == 1) {
    x <- add_outcomes(a, perf, e$H)
    if (isTRUE(e$long)) { b <- add_outcomes(a, perf, 540); for (c in LONG_COLS) set(x, j = paste0(c, "_18m"), value = b[[c]]) }
    a <- x
  }
  a
}
panel <- function(a, perf, days_before = 730, days_after = 540) {
  r0 <- a[1]; S <- r0$switch
  fd <- r0$fed; d <- perf[fed == fd & pid %in% a$pid & date >= S - days_before & date < S + days_after]
  o <- paste0("sh_", r0$old); n <- paste0("sh_", r0$new)
  if (r0$mode == "real") d <- rbind(d[date < S & d[[o]] >= d[[n]]], d[date >= S & d[[n]] >= d[[o]]]) else if (r0$mode == "control") d <- d[d[[o]] >= d[[n]]]
  p <- merge(d[, .(pid, date, bw, tot, meet_type)], a[, .(pid, L_lo, L_up, old_lo, old_up, w0, dL, dU, bin, edge)], by = "pid", sort = FALSE)
  p[, `:=`(days = as.integer(date - S))][, `:=`(q = floor(days / 91.3125), below = 100 * as.numeric(fcoalesce(bw <= L_lo, FALSE)))]
  p
}
# episode registry: the definitions of thresholds_nhb/code/02_episodes.py, kept in thresholds_nhb/data/episodes.csv; counts recomputed
registry <- function() {
  e <- fread(file.path(FDATA, "episodes.csv"))[, .(id, fed, switch = as.IDate(switch), old, new, mode, role, H, outcomes)]
  e[, long := (grepl("_R18$", id) & fed != "UK") | id %in% paste0(c("US", "IWF", "AUS"), rep(c("_P2014_S18", "_P2016_S18"), each = 3))]
  e[, panel := (grepl("_R18$|_R25$", id)) | role == "comparison (two years earlier)" | id %in% paste0(c("US", "IWF", "AUS"), "_P2014_S18")]
  e[, base_end := as.IDate(NA)]
  for (R in c("R18", "R25")) {
    ann <- as.IDate(REFORMS[[R]]$announce)
    sw <- if (R == "R18") c(REFORMS$R18$switch, UK = "2018-10-01") else REFORMS$R25$switch
    for (f in names(sw)) {
      S <- as.IDate(sw[[f]]); S2 <- as.IDate(sprintf("%d-%s", year(S) - 2, format(S, "%m-%d")))
      e[id == paste0(f, "_", R, "_preann"), base_end := ann]
      e[id == sprintf("%s_P%d_%s_preann", f, year(S) - 2, REFORMS[[R]]$new), base_end := S2 - as.integer(S - ann)]
    }
  }
  unique(e, by = "id")
}
# inverse-variance pooling across episodes: fixed effect, and random effects (DerSimonian-Laird) with the Hartung-Knapp interval
meta <- function(est, se) {
  k <- length(est); w <- 1 / se^2; fe <- weighted.mean(est, w); Q <- sum(w * (est - fe)^2)
  t2 <- if (k > 1) max(0, (Q - k + 1) / (sum(w) - sum(w^2) / sum(w))) else 0
  wr <- 1 / (se^2 + t2); re <- weighted.mean(est, wr); rs <- sqrt(1 / sum(wr))
  if (k > 1) rs <- max(rs, sqrt(sum(wr * (est - re)^2) / (k - 1) / sum(wr)))
  h <- rs * if (k > 1) qt(.975, k - 1) else 1.96
  list(fe = fe, fe_se = sqrt(1 / sum(w)), re = re, re_se = rs, re_lo = re - h, re_hi = re + h, tau = sqrt(t2),
       I2 = if (Q > 0) 100 * max(0, (Q - k + 1) / Q) else 0, Q = Q, k = k, p_re = 2 * pt(-abs(re / rs), if (k > 1) k - 1 else Inf))
}
# OLS with cluster-robust covariance (CR1), as cl_ols of nhb_lib.py: pseudo-inverse with NumPy's default tolerance
pinv <- function(a) inv(a, max(dim(a)) * .Machine$double.eps)
cl_ols <- function(y, X, cluster, w = NULL) {
  X <- as.matrix(X); storage.mode(X) <- "double"; y <- as.numeric(y); if (is.null(w)) w <- rep(1, length(y))
  Xw <- X * w; A <- pinv(crossprod(Xw, X)); b <- drop(A %*% crossprod(Xw, y)); u <- y - drop(X %*% b)
  g <- match(cluster, unique(cluster)); G <- max(g); S <- rowsum(Xw * u, g, reorder = FALSE)
  n <- nrow(X); k <- ncol(X); cc <- G / (G - 1) * (n - 1) / max(n - k, 1)
  V <- cc * A %*% crossprod(S) %*% A; dimnames(V) <- list(colnames(X), colnames(X)); names(b) <- colnames(X)
  list(b = b, V = V)
}
# within estimator: variables demeaned by the fixed effect, cluster-robust covariance
fe_ols <- function(y, X, fe, cluster) {
  g <- match(fe, unique(fe)); X <- as.matrix(X); storage.mode(X) <- "double"; n <- tabulate(g)
  dm <- function(a) a - (rowsum(a, g, reorder = FALSE) / n)[g, , drop = FALSE]
  cl_ols(drop(dm(matrix(as.numeric(y)))), dm(X), cluster)
}
PAIRS <- list(R18 = list(c("US_R18", "US_P2016_S18"), c("IWF_R18", "IWF_P2016_S18"), c("AUS_R18", "AUS_P2016_S18")),
              R25 = list(c("US_R25", "US_P2023_S25"), c("IWF_R25", "IWF_P2023_S25"), c("AUS_R25", "AUS_P2023_S25"), c("UK_R25", "UK_P2023_S25"), c("FFH_R25", "FFH_P2023_S25")))
load_ep <- function(id) read_data(paste0("ep/", id, ".csv.gz"))
# NumPy's linear quantile (method "linear"), with its interpolation formula, so that values at a cut point fall as in pandas.qcut
np_quantile <- function(x, q) { x <- sort(x[!is.na(x)]); n <- length(x)
  sapply(q, function(p) { v <- p * (n - 1); j <- floor(v); t <- v - j; a <- x[j + 1]; b <- x[min(j + 2, n)]
    if (t >= 0.5) b - (b - a) * (1 - t) else a + (b - a) * t }) }
qcut <- function(x, k, labels) as.character(cut(x, np_quantile(x, seq(0, 1, length.out = k + 1)), include.lowest = TRUE, labels = labels))

# ---------------------------------------------------------------- event study (thresholds_nhb/code/04_eventstudy.py)
P <- 120
load_panel <- function(id) {
  p <- read_data(paste0("panel/", id, ".csv.gz")); a <- load_ep(id)
  p <- merge(p, a[, .(pid, xid, fed)], by = "pid", sort = FALSE); p[, `:=`(episode = id, uid = paste0(id, "|", pid), e = floor(days / P))]
  p[edge == "interior"]
}
stack <- function(R, long = FALSE) {
  p <- rbindlist(lapply(PAIRS[[R]], function(x) rbind(load_panel(x[1])[, D := 1], load_panel(x[2])[, D := 0])))
  hi <- if (long) 540 else 120; p <- p[days >= -720 & days < hi]
  p[, grp := fifelse(dL < 3, "near", fifelse(dL >= 5, "far", "mid"))]
}
event_study <- function(p, groups = "near", ddd = FALSE, ref = -1) {
  p <- p[grp %in% groups]; periods <- sort(setdiff(unique(p$e), ref)); X <- list()
  for (f in sort(unique(p$fed))) for (g in groups) for (e in periods) X[[sprintf("t|%s|%s|%d", f, g, e)]] <- as.numeric(p$fed == f & p$grp == g & p$e == e)
  for (e in periods) X[[paste0("D|", e)]] <- p$D * (p$e == e)
  if (ddd) for (e in periods) X[[paste0("DN|", e)]] <- p$D * (p$e == e) * (p$grp == "near")
  X <- do.call(cbind, X); X <- X[, colSums(X) > 0, drop = FALSE]
  f <- fe_ols(p$below, X, p$uid, p$xid); key <- if (ddd) "DN|" else "D|"; cols <- paste0(key, periods)
  V <- f$V[cols, cols, drop = FALSE]; dimnames(V) <- list(periods, periods)
  list(b = setNames(f$b[cols], periods), V = V, n = nrow(p), na = uniqueN(p$xid))
}
FED_NAME <- c(US = "United States", IWF = "IWF international events", AUS = "Australia", UK = "United Kingdom", FFH = "France", CH = "Switzerland", IRE = "Ireland")
scale_in_force <- function(fed, date) { d <- as.IDate(date); g <- function(R, def) { s <- REFORMS[[R]]$switch; as.IDate(if (fed %in% names(s)) s[[fed]] else def) }
  if (d >= g("R26", "2026-08-01")) "S26" else if (d >= g("R25", "2025-06-01")) "S25" else if (d >= g("R18", "2018-11-01")) "S18" else if (d >= as.IDate("2017-01-01")) "S98" else "S98pre" }
# reform-year value against k years without a reform (thresholds_nhb/code/13_revision.py, design_ci)
design_ci <- function(rv, v) { k <- length(v); m <- mean(v); sdv <- sd(v); se <- sdv * sqrt(1 + 1 / k); t <- qt(.975, k - 1); e <- rv - m
  data.table(reform_year = rv, placebo_mean = m, placebo_sd = sdv, placebo_min = min(v), placebo_max = max(v), k = k, effect = e, se_design = se, lo = e - t * se, hi = e + t * se,
             p_t = 2 * pt(-abs(e / se), k - 1), p_rank = if (rv > max(v) || rv < min(v)) 1 / (k + 1) else NA_real_) }
SCALES$IPFold <- list(M = c(52, 56, 60, 67.5, 75, 82.5, 90, 100, 110, 125), F = c(44, 48, 52, 56, 60, 67.5, 75, 82.5, 90))
SCALES$IPFnew <- list(M = c(59, 66, 74, 83, 93, 105, 120), F = c(47, 52, 57, 63, 72, 84))
SCALES$IPFold_only <- lapply(c(M = "M", F = "F"), function(s) setdiff(SCALES$IPFold[[s]], SCALES$IPFnew[[s]]))
SCALES$IPFnew_only <- lapply(c(M = "M", F = "F"), function(s) setdiff(SCALES$IPFnew[[s]], SCALES$IPFold[[s]]))
load_pl <- function(id) read_data(paste0("pl/ep/", id, ".csv.gz"))
