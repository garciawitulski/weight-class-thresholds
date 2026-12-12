# h25_performance.R: competitive performance of athletes near and far from a new lower limit (thresholds_nhb/code/25_performance.py run on
# the harmonized records, as in harmonized/code/h07_performance_audit.py of the Python branch). Lifts and attempts come from the
# OpenWeightlifting results files (thresholds_nhb/code/import_wl.R); the Sinclair coefficient and the total over body mass^(2/3) use the
# harmonized body mass. Performance at baseline and follow-up is the median over an athlete's competitions in each window; percentage
# changes are winsorized at the 1st and 99th percentiles of each reform.
# Outputs: harmonized/results/prf_nearfar.csv (AIPW effects near and far from a new limit and their difference, median over five
# cross-fitting splits) and h07_iv.csv (reduced form, first stage and two-stage least squares, with the AIPW near-far contrasts).
source("common.R")
source(file.path(FCODE, "date_order.R"))
source(file.path(FCODE, "windows.R"))                     # windows(), sinclair() and the dates of the 250 g deduction (episodes: harmonized registry)
p <- read_data("perf.rds")
l <- fread(file.path(FCODE, "cache", "lifts.csv.gz"))     # written by import_wl.R, one row per row of the performance file
stopifnot(identical(p$pid, l$pid), identical(as.integer(p$date), as.integer(as.IDate(l$date))))
for (v in c("sn", "cj", "made", "att")) set(p, j = v, value = l[[v]])
rm(l)
p[, `:=`(sin = sinclair(tot, bw, sex), allo = ifelse(tot > 0, tot / bw^(2 / 3), NA_real_))]
p[, sinadj := sin]
for (f in names(deduct)) p[fed == f & date >= as.IDate(deduct[f]), sinadj := sinclair(tot, bw + .25, sex)]
agg <- function(d, post) {
  z <- d[, .(tot = median(as.numeric(tot[tot > 0]), na.rm = TRUE), sn = median(as.numeric(sn[sn > 0]), na.rm = TRUE),
             cj = median(as.numeric(cj[cj > 0]), na.rm = TRUE), sin = median(sin, na.rm = TRUE),
             sinadj = median(if (post) sinadj else sin, na.rm = TRUE), allo = median(allo, na.rm = TRUE),
             succ = sum(made, na.rm = TRUE) / sum(att, na.rm = TRUE), bomb = mean(tot <= 0, na.rm = TRUE),
             tot_first = as.numeric(if (post) tot[1] else tot[.N])), by = pid]
  z[!is.finite(succ), succ := NA_real_]
  z
}
vars <- c("tot", "sn", "cj", "sin", "sinadj", "allo", "tot_first", "succ", "bomb")
addperf <- function(ep) {
  w <- windows(p, episodes[id == ep], sorted = FALSE)
  cohort <- read_data(paste0("ep/", ep, ".csv.gz"))
  w <- lapply(w, function(d) { d <- d[pid %in% cohort$pid]; d[date_order(d$date)] })
  a <- cohort[edge == "interior" & returned == 1]
  b <- agg(w[[1]], FALSE)[a, on = "pid"]; z <- agg(w[[2]], TRUE)[a, on = "pid"]
  for (v in vars) { bv <- b[[v]]; zv <- z[[v]]
    set(a, j = paste0("d", v), value = if (v %in% c("succ", "bomb")) 100 * (zv - bv) else ifelse(bv > 0 & zv > 0, 100 * (zv / bv - 1), NA_real_)) }
  a
}
labels <- c(dtot = "total (%)", dsn = "best snatch (%)", dcj = "best clean and jerk (%)", dsin = "Sinclair total (%)",
            dsinadj = "Sinclair total, 250 g deduction added back (%)", dallo = "total over body mass^(2/3) (%)",
            dtot_first = "total, first competition after the switch against the last before (%)",
            dsucc = "successful attempts (percentage points)", dbomb = "competitions without a total (percentage points)", down = "moving down (percentage points)")
# reduced form, first stage and two-stage least squares on near and far returners: instrument reform cohort x near, controls near, a
# cohort effect for each federation, the covariates and federation effects; unweighted, standard errors clustered by person
ols_iv <- function(d, y) {
  d <- d[!is.na(d[[y]]) & !is.na(down)]; fs_ <- sort(unique(d$fed))
  C <- cbind(one = 1, near = d$near, sapply(setNames(fs_, paste0("D_", fs_)), function(f) d$D * (d$fed == f)), as.matrix(d[, c(xb, grep("^fed_", names(d), value = TRUE)), with = FALSE]))
  C <- C[, colnames(C) == "one" | apply(C, 2, sd) > 0, drop = FALSE]
  Z <- cbind(Dn = d$D * d$near, C); rf <- cl_ols(d[[y]], Z, d$xid); fs <- cl_ols(100 * d$down, Z, d$xid)
  W <- cbind(d$down, C); A <- pinv(crossprod(Z, W)); b <- drop(A %*% crossprod(Z, d[[y]])); u <- d[[y]] - drop(W %*% b)
  G <- rowsum(Z * u, match(d$xid, unique(d$xid)), reorder = FALSE); Vb <- A %*% crossprod(G) %*% t(A)
  data.table(rf = rf$b[1], rf_se = sqrt(rf$V[1, 1]), fs = fs$b[1], fs_se = sqrt(fs$V[1, 1]), F = (fs$b[1] / sqrt(fs$V[1, 1]))^2, iv = b[1], iv_se = sqrt(Vb[1, 1]),
             n = nrow(d), n_near = sum(d$near), n_far = sum(1 - d$near))
}
E <- list(); IV <- list()
for (R in c("R18", "R25")) {
  a <- pool(R, addperf)
  ys <- paste0("d", vars); if (R == "R18") ys <- setdiff(ys, "dsinadj")
  for (v in setdiff(ys, c("dsucc", "dbomb"))) { x <- a[[v]]; q <- np_quantile(x[!is.na(x)], c(.01, .99)); set(a, j = v, value = pmin(q[2], pmax(q[1], x))) }
  for (s in list(list("near", a[dL < 3]), list("far", a[dL >= 5])))
    E[[length(E) + 1]] <- att(s[[2]], c(ys, "down"), seeds = splits, pct = "down")[, .(reform = R, group = s[[1]], outcome, est, se)]
  nf <- a[dL < 3 | dL >= 5]
  for (y in c("dtot", "dsn", "dcj", "dsin", "dsucc", "dbomb", "dtot_first")) IV[[length(IV) + 1]] <- cbind(data.table(reform = R, outcome = y), ols_iv(nf, y))
}
E <- rbindlist(E)
nf <- dcast(E, reform + outcome ~ group, value.var = c("est", "se"))[, .(reform, outcome, near = est_near, near_se = se_near, far = est_far, far_se = se_far,
                                                                       diff = est_near - est_far, diff_se = sqrt(se_near^2 + se_far^2))]
pooled <- function(x, s) c(sum(x / s^2) / sum(1 / s^2), sqrt(1 / sum(1 / s^2)))
np_ <- nf[, if (.N == 2) as.list(c(pooled(near, near_se), pooled(far, far_se), pooled(diff, diff_se))), by = outcome]
setnames(np_, c("outcome", "near", "near_se", "far", "far_se", "diff", "diff_se"))
NF <- rbind(nf, np_[, reform := "pooled"], use.names = TRUE)[, label := labels[outcome]]
save_table(NF, "prf_nearfar")
IV <- rbindlist(IV)
pi_ <- IV[, { r <- list(); for (cc in c("rf", "fs", "iv")) { w <- 1 / get(paste0(cc, "_se"))^2; r[[cc]] <- sum(w * get(cc)) / sum(w); r[[paste0(cc, "_se")]] <- sqrt(1 / sum(w)) }
             r$F <- (r$fs / r$fs_se)^2; r$n <- sum(n); r }, by = outcome]
IV <- rbind(IV, pi_[, reform := "pooled"], fill = TRUE)
k <- NF[, .(reform, outcome, aipw_rf = diff, aipw_rf_se = diff_se)]; kd <- NF[outcome == "down", .(reform, aipw_fs = diff)]
IV <- merge(merge(IV, k, by = c("reform", "outcome"), all.x = TRUE, sort = FALSE), kd, by = "reform", all.x = TRUE, sort = FALSE)[, aipw_ratio := 100 * aipw_rf / aipw_fs]
save_table(IV, "h07_iv")
