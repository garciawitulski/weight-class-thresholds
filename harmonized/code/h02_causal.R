# h02_causal.R: causal estimates for the 2018 and 2025 reforms on the harmonized records (thresholds_nhb/code/03_causal.py):
# cohorts (c1), specification ladder (c2), estimators (c3), response by distance and by federation (c4), outcomes (c5),
# participation and Lee bounds (c6), baseline closed at the announcement (c7) and persons in several federations (c8).
# The gradient-boosting estimator of c3 is not refitted: its row is read from the archived result (harmonized/reference).
source("common.R"); source("rng.R")
reforms <- c("R18", "R25")
ret_pool <- function(ref) pool(ref)[returned == 1]

# ---- c1: cohorts
cohorts <- function(ref) rbindlist(lapply(ids(ref), function(ep) {
  d <- read_data(paste0("ep/", ep, ".csv.gz")); n <- nrow(d); a <- d[edge == "interior"]; z <- a[returned == 1]
  a[, .(reform = ref, fed = fed[1], cohort = if (real[1] == 1) "reform" else "comparison", switch = switch[1], athletes = n, interior = .N,
        female_pct = 100 * mean(female), median_mass = median(w0), n_base_mean = mean(n_base), returners = nrow(z), return_pct = 100 * mean(returned),
        near = sum(z$dL < 3), far = sum(z$dL >= 5), down_near = 100 * z[dL < 3, mean(down)], down_far = 100 * z[dL >= 5, mean(down)],
        dmass_mean = mean(z$dmass), dmass_sd = sd(z$dmass))]
}))
save_table(rbindlist(lapply(reforms, cohorts)), "c1_cohorts")

# ---- c2: specification ladder; c6: participation; c7: baseline before the announcement; c8: persons in several federations
main <- function(ref) {
  a <- pool(ref); r <- a[returned == 1]; n <- r[near == 1]; y <- 100 * n$down
  ladder <- rbind(reg(y, cbind(n$D, 1), n$xid), reg(y, cbind(n$D, 1, mat(n)), n$xid), reg(y, cbind(n$D, mat(n, xb)), n$xid, paste(n$fed, n$sex, n$L_lo)),
                  diffreg(r, 100 * r$down))
  ladder[, `:=`(spec = c("(1) unadjusted", "(2) + controls", "(3) + class fixed effects", "(4) + cohort effects (near against far)"),
                reform = ref, outcome = "down", p = 2 * pnorm(-abs(est / se)))]
  b <- pool(ref, function(id) read_data(paste0("ep/", id, "_preann.csv.gz")))[returned == 1]
  b[, group := cut(dL, c(0, 3, 5, Inf), right = FALSE, labels = c("near (<3%)", "middle (3-5%)", "far (5%+)"))]
  pre <- b[, att(.SD, "down"), by = group][, outcome := NULL][, reform := ref]
  multi <- r[D == 1, uniqueN(fed), by = xid]
  ov <- data.table(item = c("returners in the reform cohorts (athlete-federation records)", "distinct persons", "persons in two or more federations"),
                   value = c(sum(r$D), nrow(multi), sum(multi$V1 > 1)))
  eff <- att(n[fed != "IWF"], "down")[, .(item = "effect on moving down, near group, national federations only", value = est, se, ess0, y1, cf, y0)]
  ov <- rbind(ov, eff, fill = TRUE)[, reform := ref]
  sets <- list("near (<3%)" = a[near == 1], "far (5%+)" = a[far == 1], all = a)
  part <- rbindlist(lapply(names(sets), function(s) att(sets[[s]], c("returned", "any_down"))[,
    `:=`(sample = s, outcome = c("returned within 120 days", "competed at or below the new lower limit (whole cohort)"))]))
  diff <- diffreg(a, 100 * a$returned)[, .(sample = "near against far", outcome = "returned within 120 days (differential)", est, se, n1 = sum(a$D), n0 = sum(1 - a$D))]
  p1 <- a[near == 1 & D == 1, mean(returned)]; p0 <- a[near == 1 & D == 0, mean(returned)]; y1 <- n[D == 1, mean(down)]; y0 <- n[D == 0, mean(down)]
  q <- abs(p1 - p0) / max(p1, p0)
  lo <- if (p1 >= p0) max(0, (y1 - q) / (1 - q)) - y0 else y1 - min(1, y0 / (1 - q))
  hi <- if (p1 >= p0) min(1, y1 / (1 - q)) - y0 else y1 - max(0, (y0 - q) / (1 - q))
  lee <- data.table(sample = "near (<3%)", outcome = "Lee bounds on the effect on moving down (unadjusted)", est = 100 * (y1 - y0), lee_lo = 100 * lo, lee_hi = 100 * hi,
                    trimmed_share = 100 * q, y1 = 100 * p1, cf = 100 * p0)
  list(ladder, rbind(part, diff, lee, fill = TRUE)[, reform := ref], pre, ov)
}
tabs <- lapply(reforms, main)
for (i in 1:4) save_table(rbindlist(lapply(tabs, `[[`, i)), c("c2_ladder", "c6_participation", "c7_preannouncement", "c8_overlap")[i])

# ---- c3: estimators for the near group
ipwra <- function(d, X) {
  Y <- 100 * d$down; T <- d$D; e <- pmin(.99, pmax(.01, logit(X, T, X))); w <- e / (1 - e); A <- cbind(1, X); c <- T == 0
  Aw <- A[c, , drop = FALSE] * w[c]; b <- inv(crossprod(Aw, A[c, , drop = FALSE])) %*% crossprod(Aw, Y[c]); m0 <- drop(A %*% b)
  list(est = mean(Y[T == 1] - m0[T == 1]), aug = sum(w[c] * (Y[c] - m0[c])) / sum(w[c]))
}
gb <- fread(file.path(HROOT, "reference", "c3_estimators.csv"))[grepl("gradient boosting", estimator)]
for (s in 100:104) use_seed(s)
c3 <- rbindlist(lapply(reforms, function(ref) {
  n <- pool(ref)[returned == 1 & near == 1]; y <- 100 * n$down; X <- mat(n); storage.mode(X) <- "double"; X <- X[, apply(X, 2, sd) > 0, drop = FALSE]
  ip <- ipwra(n, X); m <- att(n, "down")
  out <- list(data.table(reform = ref, estimator = "difference in means", est = mean(y[n$D == 1]) - mean(y[n$D == 0]),
                         se = sqrt(var(y[n$D == 1]) / sum(n$D == 1) + var(y[n$D == 0]) / sum(n$D == 0))),
              data.table(reform = ref, estimator = "odds-weighted regression adjustment (earlier versions)", est = ip$est, se = NA_real_,
                         note = sprintf("augmentation term %.2e", ip$aug)),
              m[, .(reform = ref, estimator = "AIPW, cross-fitted, parametric nuisance models", est, se, n1, n0, ess0)],
              gb[reform == ref, .(reform, estimator, est, se, n1, n0, ess0, source = "archived (not refitted)")])
  for (s in 0:4) out[[length(out) + 1]] <- att(n, "down", seeds = 100 + s)[, .(reform = ref, estimator = paste("AIPW parametric, fold seed", s), est, se)]
  rbindlist(out, fill = TRUE)
}), fill = TRUE)
save_table(c3, "c3_estimators")

# ---- c4: response by distance (pooled within reform), by federation, and pooled across federations; c5: outcomes
causal <- function(ref) {
  ret <- ret_pool(ref)
  sets <- list("near the new lower limit (<3% above)" = ret[dL < 3], "near the new upper limit (<3% below)" = ret[dU < 3], "all interior athletes" = ret)
  ys <- c("down", "up_class", "stay", "loss2", "gain2", "dmass", "absd", "at_new_limit", "at_old_limit", "down_first")
  rbindlist(lapply(names(sets), function(g) att(sets[[g]], ys)[, `:=`(reform = ref, sample = g)]))
}
c5 <- rbindlist(lapply(reforms, causal)); c5[, p := 2 * pnorm(-abs(est / se))][, q_bh := p.adjust(p, "BH")]
save_table(c5, "c5_outcomes")
c4e <- rbindlist(lapply(reforms, function(ref) {
  a <- ret_pool(ref); a[, group := cut(dL, c(0, 3, 5, Inf), right = FALSE, labels = c("near (<3%)", "middle (3-5%)", "far (5%+)"))]
  a[, if (min(sum(D), sum(1 - D)) >= 20) att(.SD, "down", xb), by = .(fed, group)][, reform := ref]
}))
save_table(c4e[, outcome := NULL], "c4_episodes")
save_table(rbind(c4e[, meta(est, se), by = group][, scope := "both reforms"],
                 c4e[, meta(est, se), by = .(group, scope = ifelse(reform == "R18", "2018", "2025"))], use.names = TRUE), "c4_meta")
distance <- function(a) {
  out <- list()
  for (v in c("dL", "dU")) {
    ys <- if (v == "dL") c("down", "loss2", "at_new_limit", "dmass") else c("up_class", "gain2", "at_new_limit")
    a[, group := cut(get(v), c(0:6, 8, 100), right = FALSE, labels = c(paste0(0:5, "-", 1:6), "6-8", "8+"))]
    out[[v]] <- a[!is.na(group), if (min(sum(D), sum(1 - D)) >= 25) att(.SD, ys), by = group][,
      axis := if (v == "dL") "distance above the new lower limit (%)" else "distance below the new upper limit (%)"]
  }
  rbindlist(out)
}
save_table(rbindlist(lapply(reforms, function(ref) distance(ret_pool(ref))[, reform := ref])), "c4_distance")
