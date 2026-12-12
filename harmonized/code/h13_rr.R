# h13_rr.R: sensitivity of the event study to violations of parallel trends (relative-magnitudes restriction of Rambachan and Roth 2023),
# with the reference period before the announcement of each reform (harmonized/code/h13_rr_preannouncement.py of the Python branch):
# identified set beta_0 -/+ k M max|D_j| and a conservative projection confidence limit from a sup-t band (200,000 draws, NumPy seed 11).
# Output: harmonized/results/h13_rr_preannouncement.csv
source("common.R"); source("rng.R")
rr <- function(b, V, ref, Ms = c(0.5, 1.0, 1.5, 2.0), draws = 200000, seed = 11) {
  per <- as.numeric(names(b)); pre <- sort(per[per < ref]); sq <- c(pre, ref); idx <- per
  A <- rbind(as.numeric(idx == 0)); for (j in seq_len(length(sq) - 1)) { row <- numeric(length(idx)); if (sq[j + 1] != ref) row[idx == sq[j + 1]] <- row[idx == sq[j + 1]] + 1
    row[idx == sq[j]] <- row[idx == sq[j]] - 1; A <- rbind(A, row) }
  v <- drop(A %*% b); S <- A %*% V %*% t(A); se <- sqrt(diag(S))
  Z <- sweep(np_mvnorm(np_rng(seed), rep(0, length(v)), S, draws), 2, se, "/"); cc <- quantile(apply(abs(Z), 1, max), 0.95, names = FALSE)
  k <- -ref; dmax <- max(abs(v[-1])); dmax_up <- max(abs(v[-1]) + cc * se[-1]); lo0 <- v[1] - cc * se[1]
  out <- data.table(post = v[1], post_se = se[1], k = k, max_pre_change = dmax, max_pre_change_upper = dmax_up, supt_c = cc,
                    breakdown_identified = if (v[1] > 0) v[1] / (k * dmax) else 0, breakdown_ci = if (lo0 > 0) lo0 / (k * dmax_up) else 0)
  for (M in Ms) { set(out, j = paste0("set_lo_M", M), value = v[1] - k * M * dmax); set(out, j = paste0("ci_lo_M", M), value = lo0 - k * M * dmax_up) }
  out }
e2 <- fread(file.path(RES, "e2_summary.csv")); rows <- list()
for (z in list(c("R18", -2), c("R25", -3))) { p <- stack(z[1]); ref <- as.numeric(z[2])
  for (lab in c("near", "near minus far")) { es <- if (lab == "near") event_study(p, "near", ref = ref) else event_study(p, c("near", "far"), TRUE, ref = ref)
    b <- es$b; V <- es$V; pre <- names(b)[as.numeric(names(b)) < ref]; W <- drop(t(b[pre]) %*% pinv(V[pre, pre]) %*% b[pre])
    rows[[length(rows) + 1]] <- cbind(data.table(reform = z[1], reference = ref, group = lab, pre_wald = W, pre_df = length(pre), pre_p = pchisq(W, length(pre), lower.tail = FALSE),
                                                 coefs = paste(sprintf("%s:%.2f(%.2f)", names(b), b, sqrt(diag(V))), collapse = " ")), rr(b, V, ref)) } }
O <- rbindlist(rows); O <- merge(O, e2[, .(reform, group, frozen_post_ref_minus1 = post, frozen_breakdown_ref_minus1 = breakdown_M)], by = c("reform", "group"), all.x = TRUE, sort = FALSE)
save_table(O, "h13_rr_preannouncement")
