# h04_identification.R: identification checks on the harmonized records (harmonized/code/h04_identification.py of the Python branch):
# (A) the change of the tie-break rule in 2017, (B) comparisons within the same calendar months, (C) overlap of the cohorts and
# (D) inference with few reforms. Outputs: harmonized/results/h04_*.csv; the same-month designs go to the cache for h14_dependence.R.
source("common.R")
perf <- read_data("perf.csv.gz")[date < BLIND_FROM]
adddum <- function(a) { for (f in sort(unique(a$fed))) set(a, j = paste0("fed_", f), value = as.numeric(a$fed == f)); a }
fdum <- function(a) sprintf("fed_%s", sort(unique(a$fed))[-1])
make <- function(f, S, old, new, mode, H, base_days = 365, tag = "") add_outcomes(build_cohort(perf, f, S, old, new, mode, tag, base_days = base_days), perf, H)
near_est <- function(a, label, ...) { r <- a[edge == "interior" & returned == 1 & dL < 3]; X <- c(xb, Filter(function(c) sd(r[[c]]) > 0, fdum(a)))
  x <- att(r, "down", X); m <- att(r, "down", X, seeds = splits)
  cbind(data.table(label = label, est = x$est, se = x$se, est_med5 = m$est, se_med5 = m$se, y1 = x$y1, cf = x$cf, diff_means = 100 * (mean(r[D == 1, down]) - mean(r[D == 0, down])),
                   n1 = x$n1, n0 = x$n0, ess0 = x$ess0), as.data.table(list(...))) }
pairs_of <- function(c) lapply(c("US", "IWF", "AUS"), function(f) c(paste0(f, "_R18"), sprintf("%s_P%s_S18", f, c)))
stackp <- function(pairs) adddum(rbindlist(lapply(pairs, function(p) rbind(load_ep(p[1])[, D := 1], load_ep(p[2])[, D := 0], fill = TRUE)[, pair := p[1]]), fill = TRUE))
# ---- A: tie-break rule
A <- list(near_est(stackp(pairs_of("2016")), "main: comparison cohort two years earlier (2016; bodyweight tie-break in force)", comparison = "2016"),
          near_est(stackp(pairs_of("2017")), "comparison cohort one year earlier (2017; follow-up under the tie-break of the reform cohort)", comparison = "2017"))
for (f in c("US", "IWF", "AUS")) for (c in c("2016", "2017")) A[[length(A) + 1]] <- near_est(stackp(list(c(paste0(f, "_R18"), sprintf("%s_P%s_S18", f, c)))), sprintf("%s: comparison %s", f, c), comparison = c, fed = f)
parts <- list()
for (f in c("US", "IWF", "AUS")) { S <- as.IDate(REFORMS$R18$switch[[f]]); S17 <- as.IDate(sprintf("2017-%s", format(S, "%m-%d"))); bd <- as.integer(S - as.IDate(sprintf("%d-01-01", year(S))))
  parts[[length(parts) + 1]] <- make(f, S, "S98", "S18", "real", H_DAYS, bd, paste0(f, "_R18_b"))[, `:=`(D = 1, pair = f)]
  parts[[length(parts) + 1]] <- make(f, S17, "S98", "S18", "pseudo", H_DAYS, bd, paste0(f, "_P2017_b"))[, `:=`(D = 0, pair = f)] }
A[[length(A) + 1]] <- near_est(adddum(rbindlist(parts, fill = TRUE)), "comparison 2017, both baselines from 1 January (no record of the comparison cohort under the old tie-break)", comparison = "2017, baseline from 1 Jan")
A[[length(A) + 1]] <- near_est(adddum(rbindlist(lapply(c("US", "IWF", "AUS"), function(f) rbind(load_ep(sprintf("%s_P2017_S18", f))[, D := 1], load_ep(sprintf("%s_P2016_S18", f))[, D := 0], fill = TRUE)), fill = TRUE)),
                               "2017 cohort against 2016 cohort, both with the future 2018 limits (no reform)", comparison = "placebo: 2017 vs 2016")
save_table(rbindlist(A, fill = TRUE), "h04_tiebreak")
# ---- B: same calendar months
spec <- function(f, S, old, new, mode, H) list(f = f, S = S, old = old, new = new, mode = mode, H = H)
D18 <- list("United States (1 Aug 2018) against IWF events, 92 days" = list(spec("US", "2018-08-01", "S98", "S18", "real", 92), spec("IWF", "2018-08-01", "S98", "S18", "control", 92),
                                                                           spec("US", "2016-08-01", "S98pre", "S18", "pseudo", 92), spec("IWF", "2016-08-01", "S98pre", "S18", "pseudo", 92)),
            "Australia (1 Sep 2018) against IWF events, 61 days" = list(spec("AUS", "2018-09-01", "S98", "S18", "real", 61), spec("IWF", "2018-09-01", "S98", "S18", "control", 61),
                                                                       spec("AUS", "2016-09-01", "S98pre", "S18", "pseudo", 61), spec("IWF", "2016-09-01", "S98pre", "S18", "pseudo", 61)))
D25 <- list("Australia (switch 1 Jan 2025) against the United States and France" = list("AUS_R25", c("US_C20250101_S25", "FFH_C20250101_S25"), "AUS_P2023_S25", c("US_P20230101_S25_h120", "FFH_P20230101_S25_h120")),
            "United Kingdom (14 Apr 2025) against France" = list("UK_R25", "FFH_C20250414_S25", "UK_P2023_S25", "FFH_P20230414_S25_h120"),
            "United States and IWF (1 Jun 2025) against France, 92 days" = list(c("US_R25_h92", "IWF_R25_h92"), "FFH_C20250601_S25", c("US_P2023_S25_h92", "IWF_P2023_S25_h92"), "FFH_P20230601_S25_h92"))
tagv <- function(x, yr, sw) x[, `:=`(yr = yr, sw = sw)]
designs <- c(lapply(names(D18), function(nm) { s <- D18[[nm]]; mk <- function(z) make(z$f, z$S, z$old, z$new, z$mode, z$H, tag = sprintf("%s_%s_%s_%d", z$f, z$mode, z$S, z$H))
                 list(R = "2018", name = nm, a = rbind(tagv(mk(s[[1]]), 1, 1), tagv(mk(s[[2]]), 1, 0), tagv(mk(s[[3]]), 0, 1), tagv(mk(s[[4]]), 0, 0), fill = TRUE)) }),
             lapply(names(D25), function(nm) { s <- D25[[nm]]; ce <- function(ids, yr, sw) rbindlist(lapply(ids, function(i) tagv(load_ep(i), yr, sw)), fill = TRUE)
                 list(R = "2025", name = nm, a = rbind(ce(s[[1]], 1, 1), ce(s[[2]], 1, 0), ce(s[[3]], 0, 1), ce(s[[4]], 0, 0), fill = TRUE)) }))
source("h04_identification_lib.R")
EST <- c("same months: switched against not yet switched (near)", "difference in differences, net of the same federations and months two years earlier (near)",
         "triple difference: difference in differences, near minus far")
B <- rbindlist(lapply(designs, function(z) { a <- prep(z$a)
  nc <- data.table(n_11_near = sum(a$sw == 1 & a$yr == 1 & a$near == 1), n_10_near = sum(a$sw == 1 & a$yr == 0 & a$near == 1),
                   n_01_near = sum(a$sw == 0 & a$yr == 1 & a$near == 1), n_00_near = sum(a$sw == 0 & a$yr == 0 & a$near == 1))
  t3 <- three(a, TRUE)
  rbind(cbind(data.table(reform = z$R, design = z$name, estimator = EST[1], est = t3$r1$est, se = t3$r1$se, n1 = t3$r1$n1, n0 = t3$r1$n0), nc),
        cbind(data.table(reform = z$R, design = z$name, estimator = EST[2], est = t3$f2[1], se = t3$f2[2], n1 = t3$f2[3], n0 = t3$f2[4]), nc),
        cbind(data.table(reform = z$R, design = z$name, estimator = EST[3], est = t3$f3[1], se = t3$f3[2], n1 = t3$f3[3], n0 = t3$f3[4]), nc)) }))
save_table(B, "h04_same_months")
Bs <- B[!is.na(se)]
save_table(rbind(Bs[, meta(est, se), keyby = .(reform, estimator)], Bs[, meta(est, se), keyby = .(estimator)][, reform := "2018 and 2025"], use.names = TRUE), "h04_same_months_pooled")
saveRDS(lapply(designs, function(z) list(R = z$R, name = z$name, a = prep(z$a))), file.path(CACHE, "h_main", "h04_designs.rds"))
# ---- C: overlap
C <- list(); SMD <- list()
for (R in c("R18", "R25")) { a <- pool(R); n <- a[returned == 1 & dL < 3]; X <- c(xb, fdum(a))
  Xm <- as.matrix(n[, ..X]); storage.mode(Xm) <- "double"; Xm <- Xm[, apply(Xm, 2, sd) > 0, drop = FALSE]; T <- n$D
  cl <- match(n$xid, unique(n$xid)); fold <- perm(max(cl), 7)[cl] %% 5; e <- numeric(nrow(n))
  for (k in 0:4) { tr <- fold != k; e[!tr] <- logit(Xm[tr, , drop = FALSE], T[tr], Xm[!tr, , drop = FALSE]) }
  clipped <- e <= .01 | e >= .99; e <- pmin(.99, pmax(.01, e)); w <- e / (1 - e); w0 <- w[T == 0]
  C[[R]] <- data.table(reform = R, n1 = sum(T), n0 = sum(1 - T), e_min = min(e), e_p01 = np_quantile(e, .01), e_p99 = np_quantile(e, .99), e_max = max(e), share_clipped = 100 * mean(clipped),
                       share_e_above_09_comparison = 100 * mean(e[T == 0] > .9), ess0 = sum(w0)^2 / sum(w0^2), max_weight_share = 100 * max(w0) / sum(w0),
                       e_mean_reform = mean(e[T == 1]), e_mean_comparison = mean(e[T == 0]))
  for (c in X) { x1 <- n[[c]][T == 1]; x0 <- n[[c]][T == 0]; v <- function(z) mean((z - mean(z))^2); s <- sqrt((v(x1) + v(x0)) / 2); if (s == 0) s <- 1
    SMD[[length(SMD) + 1]] <- data.table(reform = R, covariate = c, smd_raw = (mean(x1) - mean(x0)) / s, smd_weighted = (mean(x1) - weighted.mean(x0, w0)) / s) } }
save_table(rbindlist(C), "h04_overlap"); save_table(rbindlist(SMD), "h04_balance")
# ---- D: inference with few reforms
c3 <- fread(file.path(RES, "c3_estimators.csv")); c4e <- fread(file.path(RES, "c4_episodes.csv")); c4m <- fread(file.path(RES, "c4_meta.csv")); r1 <- fread(file.path(RES, "r1_design_inference.csv"))
Dr <- list()
for (z in list(c("R18", "2018"), c("R25", "2025"))) { R <- z[1]; lab <- z[2]
  m <- c3[reform == R & estimator == "AIPW, cross-fitted, parametric nuisance models"][1]
  Dr[[length(Dr) + 1]] <- data.table(reform = lab, method = "influence function, clustered by person (main)", est = m$est, lo = m$est - 1.96 * m$se, hi = m$est + 1.96 * m$se, units = sprintf("%d+%d athletes", m$n1, m$n0))
  mm <- c4m[group == "near (<3%)" & scope == lab][1]; ee <- c4e[reform == R & group == "near (<3%)"]
  Dr[[length(Dr) + 1]] <- data.table(reform = lab, method = "federation-level estimates, random effects with Hartung-Knapp interval", est = mm$re, lo = mm$re_lo, hi = mm$re_hi,
                                     units = sprintf("%d federations", mm$k), tau = mm$tau, I2 = mm$I2, fed_min = min(ee$est), fed_max = max(ee$est))
  for (unit in c("pooled (i) common years", "pooled (ii) federation-level years")) { x <- r1[as.character(reform) == lab & r1$unit == unit & stat == "near"]
    if (nrow(x)) Dr[[length(Dr) + 1]] <- data.table(reform = lab, method = paste0("years without a reform as reference distribution, ", sub("pooled ", "", unit)), est = x$effect[1], lo = x$lo[1], hi = x$hi[1],
                                                    units = sprintf("%d placebo years", x$k[1]), p = x$p_t[1]) }
  pv <- r1[as.character(reform) == lab & stat == "near" & !startsWith(r1$unit, "pooled")]
  Dr[[length(Dr) + 1]] <- data.table(reform = lab, method = "rank of each federation's reform year among its years without a reform", est = NA_real_,
                                     units = paste(sprintf("%s: %s", pv$unit, ifelse(pv$reform_year > pv$placebo_max, sprintf("above all %d years, p=1/%d", pv$k, pv$k + 1), sprintf("inside the range of %d years", pv$k))), collapse = "; "))
  a <- pool(R); n <- a[returned == 1 & dL < 3][, `:=`(one = 1, cl = paste0(fed, "|", D))]; X <- c("one", "D", xb, fdum(a))
  f <- cl_ols(100 * n$down, as.matrix(n[, ..X]), n$cl); G <- uniqueN(n$cl); t <- qt(.975, G - 1)
  Dr[[length(Dr) + 1]] <- data.table(reform = lab, method = sprintf("linear model with covariates, clustered by federation and cohort (%d clusters, t with %d df)", G, G - 1),
                                     est = f$b[2], lo = f$b[2] - t * sqrt(f$V[2, 2]), hi = f$b[2] + t * sqrt(f$V[2, 2]), units = sprintf("%d clusters", G))
  for (fe in sort(unique(a$fed))) { a2 <- a[fed != fe]; for (c in grep("^fed_", names(a2), value = TRUE)) set(a2, j = c, value = NULL); a2 <- adddum(a2)
    n2 <- a2[returned == 1 & dL < 3]; x <- att(n2, "down", c(xb, Filter(function(c) sd(n2[[c]]) > 0, fdum(a2))))
    Dr[[length(Dr) + 1]] <- data.table(reform = lab, method = paste("leave one federation out: without", fe), est = x$est, lo = x$est - 1.96 * x$se, hi = x$est + 1.96 * x$se, units = sprintf("%d+%d", x$n1, x$n0)) } }
save_table(rbindlist(Dr, fill = TRUE), "h04_inference")
