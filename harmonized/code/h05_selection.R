# h05_selection.R: selection into competing again (harmonized/code/h05_selection.py, h12_selection_distribution.py and
# h15_windows_2026announcement.py of the Python branch). Among the whole near cohort the design identifies the effect on competing again
# and on the joint outcome; among returners, the contrast of the main analysis. Lee bounds, pooled and within cells. Follow-up windows of
# 60 to 240 days, and the 2025 windows ended before the announcement of the 2026 limits.
source("common.R")
perf <- read_data("perf.csv.gz")[date < BLIND_FROM]
fdum <- function(a) grep("^fed_", names(a), value = TRUE)
Xof <- function(a, n) c(xb, Filter(function(c) sd(n[[c]]) > 0, fdum(a)))
sets <- function() { out <- list(R18 = pool("R18"), R25 = pool("R25"))
  for (H in c(120, 365)) { a <- rbind(load_pl(sprintf("PL_IPF11_R2011_h%d", H))[, D := 1], load_pl(sprintf("PL_IPF11_P2009_h%d", H))[, D := 0], fill = TRUE)[edge == "interior"]
    out[[paste0("PL", H)]] <- a }
  out }
estimands <- function(a, R) {
  n <- a[dL < 3]; n[, joint := fifelse(returned == 1, down, 0)]; X <- Xof(a, n)
  rR <- att(n, "returned", X); rJ <- att(n, "joint", X); rY <- att(n[returned == 1], "down", X)
  p1 <- mean(n[D == 1, returned]); j1 <- mean(n[D == 1, joint])
  rbind(data.table(reform = R, estimand = "effect on competing again within the follow-up, P(R(1)=1) - P(R(0)=1)", est = rR$est, se = rR$se, y1 = 100 * p1, cf = rR$cf, n1 = rR$n1, n0 = rR$n0),
        data.table(reform = R, estimand = "effect on competing again at or below the new lower limit, P(R(1)Y(1)=1) - P(R(0)Y(0)=1)", est = rJ$est, se = rJ$se, y1 = 100 * j1, cf = rJ$cf, n1 = rJ$n1, n0 = rJ$n0),
        data.table(reform = R, estimand = "contrast among returners, E[Y | R=1] (main analysis)", est = rY$est, se = rY$se, y1 = rY$y1, cf = rY$cf, n1 = rY$n1, n0 = rY$n0),
        data.table(reform = R, estimand = "decomposition of the joint effect: return rate of the reform cohort times the contrast among returners", est = p1 * rY$est),
        data.table(reform = R, estimand = "decomposition of the joint effect: counterfactual share at or below among returners times the effect on returning",
                   est = if (rR$cf > 0) (rJ$cf / rR$cf) * rR$est else NA_real_), fill = TRUE)
}
lee <- function(n, y = "down", w_rule = "h05") { t <- n[D == 1]; c <- n[D == 0]; p1 <- mean(t$returned); p0 <- mean(c$returned)
  rt <- t[returned == 1]; rk <- c[returned == 1]; if (min(nrow(rt), nrow(rk)) == 0) return(NULL)
  y1 <- mean(rt[[y]]); y0 <- mean(rk[[y]])
  if (p1 >= p0) { q <- (p1 - p0) / p1; lo <- max(0, (y1 - q) / (1 - q)) - y0; hi <- min(1, y1 / (1 - q)) - y0; tr <- "reform"; w <- nrow(rt) * (1 - q) }
  else { q <- (p0 - p1) / p0; lo <- y1 - min(1, y0 / (1 - q)); hi <- y1 - max(0, (y0 - q) / (1 - q)); tr <- "comparison"; w <- nrow(rt) }
  if (w_rule == "h12") w <- nrow(t) * min(p1, p0)
  list(p1 = p1, p0 = p0, y1 = y1, y0 = y0, q = q, lo = lo, hi = hi, trimmed = tr, w = w, n1 = nrow(rt), n0 = nrow(rk)) }
cells <- function(n, by, y = "down", rule = "h05") { g <- split(n, by = by, sorted = TRUE); rows <- Filter(function(r) !is.null(r) && r$n1 >= 10 && r$n0 >= 10, lapply(g, lee, y = y, w_rule = rule))
  w <- sapply(rows, `[[`, "w"); list(lo = weighted.mean(sapply(rows, `[[`, "lo"), w), hi = weighted.mean(sapply(rows, `[[`, "hi"), w), diff = weighted.mean(sapply(rows, function(r) r$y1 - r$y0), w),
                                      q = weighted.mean(sapply(rows, `[[`, "q"), w), cells = length(rows), more = sum(sapply(rows, function(r) r$p1 >= r$p0))) }
E <- list(); L <- list(); S <- sets()
for (R in names(S)) { a <- S[[R]]; E[[R]] <- estimands(a, R)
  n <- a[dL < 3]; x <- lee(n)
  L[[length(L) + 1]] <- data.table(reform = R, version = "pooled, unadjusted", lo = 100 * x$lo, hi = 100 * x$hi, trimmed_share = 100 * x$q, trimmed = x$trimmed, diff = 100 * (x$y1 - x$y0),
                                   cells = 1L, cells_reform_returns_more = as.integer(x$p1 >= x$p0))
  n[, dbin := floor(pmin(pmax(dL, 0), 2.999))]
  for (cl in list(list("within federation", "fed"), list("within federation and 1-point distance band", c("fed", "dbin")), list("within federation, sex and distance band", c("fed", "sex", "dbin")))) {
    z <- cells(n, cl[[2]])
    L[[length(L) + 1]] <- data.table(reform = R, version = sprintf("cells %s, weighted by reform returners kept after trimming", cl[[1]]), lo = 100 * z$lo, hi = 100 * z$hi, diff = 100 * z$diff,
                                     trimmed_share = 100 * z$q, cells = z$cells, cells_reform_returns_more = z$more) } }
save_table(rbindlist(E, fill = TRUE), "h05_estimands"); save_table(rbindlist(L, fill = TRUE), "h05_lee")
# ---- follow-up windows
rebuild <- function(id, H, Dv) { b <- load_ep(id); keep <- setdiff(names(b), c(OUTCOME_COLS, grep("_18m$", names(b), value = TRUE)))
  x <- add_outcomes(b[, ..keep], perf, H); x[, D := Dv] }
assemble_pair <- function(parts) { a <- rbindlist(parts, fill = TRUE)[edge == "interior"]; for (f in sort(unique(a$fed))) set(a, j = paste0("fed_", f), value = as.numeric(a$fed == f))
  a[, (paste0("fed_", sort(unique(a$fed))[1])) := NULL]; a }
Wr <- list()
for (R in c("R18", "R25")) for (H in c(60, 90, 120, 180, 240)) {
  a <- assemble_pair(unlist(lapply(PAIRS[[R]], function(p) list(rebuild(p[1], H, 1), rebuild(p[2], H, 0))), recursive = FALSE))
  Wr[[length(Wr) + 1]] <- cbind(data.table(window_days = H), estimands(a, R)[1:3]) }
save_table(rbindlist(Wr, fill = TRUE), "h05_windows")
# ---- h12: loss, gain and change of 2% or more
SAMPLES <- list("near the new lower limit (<3%)" = function(a) a$dL < 3, "near the new upper limit (<3%)" = function(a) a$dU < 3, "all athletes with a new limit on both sides" = function(a) a$dL >= 0)
OUTL <- c(loss2 = "lost 2% or more", gain2 = "gained 2% or more", moved2 = "changed by 2% or more in either direction")
h12 <- rbindlist(lapply(c("R18", "R25"), function(R) { a <- S[[R]]
  rbindlist(lapply(names(SAMPLES), function(smp) { n <- a[SAMPLES[[smp]](a)]; X <- Xof(a, n)
    n[, moved2 := fifelse(returned == 1, as.numeric(loss2 == 1 | gain2 == 1), NA_real_)]
    if (startsWith(smp, "near the new upper")) n[, band := as.character(floor(pmin(pmax(dU, 0), 2.999)))] else if (startsWith(smp, "near the new lower")) n[, band := as.character(floor(pmin(pmax(dL, 0), 2.999)))] else n[, band := as.character(cut(dL, BINS, right = FALSE))]
    rS <- att(n, "returned", X)
    rbindlist(lapply(names(OUTL), function(y) { n[, (paste0("j_", y)) := fifelse(returned == 1, get(y), 0)]
      rJ <- att(n, paste0("j_", y), X); rT <- att(n[returned == 1], y, X); lp <- lee(n, y, "h12"); lc <- cells(n, c("fed", "sex", "band"), y, "h12")
      data.table(reform = R, sample = smp, outcome = OUTL[[y]], tau_S = rS$est, tau_S_se = rS$se, ret1 = 100 * mean(n[D == 1, returned]), ret_cf = rS$cf,
                 joint = rJ$est, joint_se = rJ$se, joint_y1 = rJ$y1, joint_cf = rJ$cf, theta = rT$est, theta_se = rT$se, theta_y1 = rT$y1, theta_cf = rT$cf, n1 = rT$n1, n0 = rT$n0,
                 N1 = sum(n$D == 1), N0 = sum(n$D == 0), lee_lo = 100 * lp$lo, lee_hi = 100 * lp$hi, trimmed = 100 * lp$q, lee_cells_lo = 100 * lc$lo, lee_cells_hi = 100 * lc$hi,
                 cells = lc$cells, cells_reform_returns_more = lc$more) })) })) }))
save_table(h12, "h12_selection_distribution")
# ---- h15: 2025 windows ended before the announcement of the 2026 limits (3 November 2025)
ANN26 <- as.IDate(REFORMS$R26$announce)
h15 <- rbindlist(lapply(c(60, 90, 120, 180, 240), function(H) rbindlist(lapply(c(FALSE, TRUE), function(censor) { days <- c()
  parts <- unlist(lapply(PAIRS$R25, function(p) { f <- sub("_.*", "", p[1]); S0 <- as.IDate(REFORMS$R25$switch[[f]]); Hf <- if (censor) min(H, as.integer(ANN26 - S0)) else H
    days[f] <<- Hf; list(rebuild(p[1], Hf, 1), rebuild(p[2], Hf, 0)) }), recursive = FALSE)
  a <- assemble_pair(parts); n <- a[dL < 3]; n[, joint := fifelse(returned == 1, down, 0)]; X <- Xof(a, n)
  rR <- att(n, "returned", X); rJ <- att(n, "joint", X); rY <- att(n[returned == 1], "down", X)
  data.table(window_days = H, ended_before_2026_announcement = censor, days_by_federation = paste(paste0(names(days), ":", days), collapse = " "),
             return_effect = rR$est, return_se = rR$se, joint = rJ$est, joint_se = rJ$se, theta = rY$est, theta_se = rY$se, n1 = rY$n1, n0 = rY$n0) }))))
save_table(h15, "h15_windows_2026announcement")
