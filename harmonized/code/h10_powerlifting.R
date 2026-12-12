# h10_powerlifting.R: the 2011 reform of the IPF weight classes (thresholds_nhb/code/11_powerlifting.py), with the women's 52 kg limit,
# which the IPF kept, treated as a kept limit: athletes whose lower or upper limit is a limit of the old set are labelled "kept limit"
# and leave the causal estimates (harmonized/code/h10_powerlifting.py of the Python branch). Input: the de-identified extract
# thresholds_nhb/data/raw/ipf_2006_2013.csv.gz. Outputs: harmonized/cache/h_main/pl/, results pl1-pl3, pl5.
source("common.R")
r <- fread(file.path(FDATA, "raw", "ipf_2006_2013.csv.gz"), na.strings = c("", "NA"))
r <- r[Event == "SBD"][, `:=`(date = as.IDate(Date), bw = suppressWarnings(as.numeric(BodyweightKg)), tot = fcoalesce(suppressWarnings(as.numeric(TotalKg)), 0), sex = Sex)]
r <- r[sex %in% c("M", "F") & !is.na(date) & !is.na(bw) & bw >= 35 & bw <= 250]
lab <- as.character(r$WeightClassKg)
r[, `:=`(lab_plus = fcoalesce(endsWith(lab, "+"), FALSE), lab_lim = suppressWarnings(as.numeric(gsub("+", "", lab, fixed = TRUE))))]
dv <- tolower(fcoalesce(as.character(r$Division), "nan")); age <- suppressWarnings(as.numeric(r$Age))
r[, div := fifelse(grepl("master", dv) | fcoalesce(age >= 40, FALSE), "Masters", fifelse(grepl("jun|teen|youth|sub", dv) | fcoalesce(age < 24, FALSE), "Junior", "Open"))]
r[, fed := fifelse(Federation == "USAPL", "USAPL", "IPF11")]
r[, meet_type := fifelse(Federation %in% c("IPF", "EPF", "NAPF", "AsianPF", "OceaniaPF", "AfricanPF", "FESUPO", "NordicPF", "CommonwealthPF"), "international", "unclassified")]
r[, `:=`(pid = paste(fed, sex, lifter, sep = "|"), xid = paste(sex, lifter, sep = "|"), key = lifter, file = paste(Federation, Date, fcoalesce(as.character(MeetName), "nan"), sep = "|"), event = MeetName)]
r <- unique(r, by = c("pid", "date", "bw", "tot"))
for (sc in c("IPFold", "IPFnew")) {
  v <- logical(nrow(r)); for (s in c("M", "F")) { L <- SCALES[[sc]][[s]]; m <- r$sex == s; v[m] <- ifelse(r$lab_plus[m], r$lab_lim[m] == L[length(L)], r$lab_lim[m] %in% L) }
  set(r, j = paste0("v_", sc), value = fcoalesce(v, FALSE) & !is.na(r$lab_lim)) }
evt <- r[, .(n_lab = sum(!is.na(lab_lim)), n_old = sum(v_IPFold), n_new = sum(v_IPFnew)), by = file][, `:=`(sh_IPFold = n_old / pmax(n_lab, 1), sh_IPFnew = n_new / pmax(n_lab, 1))]
r[evt, on = "file", `:=`(sh_IPFold = i.sh_IPFold, sh_IPFnew = i.sh_IPFnew)]
r[, `:=`(valid_total = as.integer(tot > 0), natfed = Federation)]
perf <- r[, .(fed, pid, xid, key, sex, date, file, event, meet_type, div, lab_lim, lab_plus, bw, tot, valid_total, sh_IPFold, sh_IPFnew, natfed, Equipment)]
write_cache(perf, "pl/perf_pl.csv.gz")
nf <- perf[, .N, by = .(pid, natfed)][, .(natfed = natfed[which.max(N)]), by = pid]
regpl <- list()
make_pl <- function(id, f, S, mode, H) {
  a <- build_cohort(perf, f, S, "IPFold", "IPFnew", mode, id); a <- add_outcomes(a, perf, H)
  a[nf, on = "pid", natfed := i.natfed]
  intl <- perf[fed == f & meet_type == "international" & date < as.IDate(S) & date >= as.IDate(S) - 365, unique(pid)]
  a[, intl_base := as.numeric(pid %in% intl)]
  write_cache(a, paste0("pl/ep/", id, ".csv.gz"), file.path(CACHE, "frozen"))     # as in the original analysis (kept 52 kg limit counted as interior)
  kept <- mapply(function(l, u, s) (!is.na(l) && l %in% SCALES$IPFold[[s]]) || (!is.na(u) && u %in% SCALES$IPFold[[s]]), a$L_lo, a$L_up, a$sex) & a$edge == "interior"
  a[kept, edge := "kept limit"]
  write_cache(a, paste0("pl/ep/", id, ".csv.gz"))
  i <- a[edge == "interior"]
  regpl[[length(regpl) + 1]] <<- data.table(id = id, fed = f, switch = S, mode = mode, H = H, cohort = nrow(a), interior = nrow(i), returners = sum(i$returned), near = sum(i$dL < 3 & i$returned == 1))
}
for (H in c(120, 365)) { make_pl(paste0("PL_IPF11_R2011_h", H), "IPF11", "2011-01-01", "real", H); make_pl(paste0("PL_IPF11_P2009_h", H), "IPF11", "2009-01-01", "pseudo", H)
  make_pl(paste0("PL_USAPL_C2011_h", H), "USAPL", "2011-01-01", "control", H); make_pl(paste0("PL_USAPL_P2009_h", H), "USAPL", "2009-01-01", "pseudo", H)
  for (y in c(2008, 2010)) make_pl(sprintf("PL_IPF11_P%d_h%d", y, H), "IPF11", sprintf("%d-01-01", y), "pseudo", H) }
regpl <- rbindlist(regpl); fwrite(regpl, file.path(CACHE, "h_main", "pl", "episodes_pl.csv")); save_table(regpl, "h10_pl_episodes")
# ---- estimates
pair <- function(a, b, H) rbind(load_pl(sprintf("PL_%s_h%d", a, H))[, D := 1], load_pl(sprintf("PL_%s_h%d", b, H))[, D := 0], fill = TRUE)[edge == "interior" & returned == 1]
G3 <- list(c("near (<3%)", 0, 3), c("middle (3-5%)", 3, 5), c("far (5%+)", 5, Inf))
fit <- function(d, ys = "down") { r <- att(d, ys, xb); r[, .(outcome, est, se, y1, cf, n1, n0)] }
rows <- list(); bins <- list()
for (H in c(120, 365)) {
  a <- pair("IPF11_R2011", "IPF11_P2009", H)
  for (g in G3) rows[[length(rows) + 1]] <- fit(a[dL >= as.numeric(g[2]) & dL < as.numeric(g[3])], c("down", "at_new_limit", "at_old_limit", "loss2", "gain2", "dmass"))[, `:=`(design = "reform cohort against two years earlier", horizon = H, group = g[1])]
  for (b in BLAB) { d <- a[!is.na(bin) & bin == b]; if (sum(d$D == 1) >= 25 && sum(d$D == 0) >= 25) bins[[length(bins) + 1]] <- fit(d)[, `:=`(horizon = H, bin = b)] }
  c <- pair("IPF11_R2011", "USAPL_C2011", H)
  for (g in G3[c(1, 3)]) rows[[length(rows) + 1]] <- fit(c[dL >= as.numeric(g[2]) & dL < as.numeric(g[3])])[, `:=`(design = "same months: switched against USA Powerlifting (not yet switched)", horizon = H, group = g[1])]
  u <- pair("USAPL_C2011", "USAPL_P2009", H); rows[[length(rows) + 1]] <- fit(u[dL < 3])[, `:=`(design = "USA Powerlifting 2011 against 2009 (classes not adopted)", horizon = H, group = "near (<3%)")]
  pz <- pair("IPF11_P2010", "IPF11_P2008", H); rows[[length(rows) + 1]] <- fit(pz[dL < 3])[, `:=`(design = "placebo: 2010 against 2008", horizon = H, group = "near (<3%)")]
}
save_table(rbindlist(rows), "pl1_estimates"); save_table(rbindlist(bins)[, outcome := NULL], "pl2_distance")
a <- pair("IPF11_R2011", "IPF11_P2009", 365)[dL < 3]
pl3 <- rbindlist(lapply(sort(unique(a$natfed)), function(f) { d <- a[natfed == f]; if (sum(d$D == 1) >= 40 && sum(d$D == 0) >= 40) fit(d)[, .(federation = f, est, se, y1, cf, n1, n0)] }))
save_table(pl3, "pl3_federations")
# ---- bunching under old and new limits by quarter around 1 January 2011 (population level)
band_counts <- function(d, scale) { lo <- lim_lo(d$bw, d$sex, scale); up <- lim_up(d$bw, d$sex, scale); gu <- up - d$bw; gl <- d$bw - lo
  c(sum(fcoalesce(gu >= 0 & gu <= 1, FALSE)), (sum(fcoalesce(gu > 1 & gu <= 3, FALSE) | fcoalesce(gl > 0 & gl <= 2, FALSE))) / 4) }
S <- as.IDate("2011-01-01"); first <- perf[, .(first = min(date)), by = pid]
pl5 <- rbindlist(lapply(c("IPF11", "USAPL"), function(f) { d <- perf[fed == f][, q := floor(as.integer(date - S) / 91.3125)][q >= -8 & q <= 7]; d[first, on = "pid", inc := i.first < S]
  rbindlist(lapply(sort(unique(d$q)), function(qq) { g <- d[q == qq]
    rbindlist(lapply(list(list("all", g), list("incumbents", g[inc == TRUE]), list("entrants", g[inc == FALSE])), function(w) { gg <- w[[2]]; if (nrow(gg) < 100) return(NULL)
      o <- band_counts(gg, "IPFold_only"); nn <- band_counts(gg, "IPFnew_only")
      data.table(fed = f, quarter = qq, who = w[[1]], n = nrow(gg), share_old = 100 * o[1] / nrow(gg), share_new = 100 * nn[1] / nrow(gg), excess_old = o[1] / max(o[2], 1), excess_new = nn[1] / max(nn[2], 1)) })) })) }))
save_table(pl5, "pl5_bunching_dynamics")

# ---- h07b: the women's 52 kg limit in the original powerlifting estimates; h07c: same months against USA Powerlifting, original and revised
lpf <- function(id, folder) read_data(paste0("pl/ep/", id, ".csv.gz"), file.path(CACHE, folder))
A <- list()
for (H in c(120, 365)) { a <- rbind(lpf(sprintf("PL_IPF11_R2011_h%d", H), "frozen")[, D := 1], lpf(sprintf("PL_IPF11_P2009_h%d", H), "frozen")[, D := 0], fill = TRUE)[edge == "interior" & returned == 1]
  kept_any <- a$sex == "F" & (fcoalesce(a$L_lo == 52, FALSE) | fcoalesce(a$L_up == 52, FALSE)); n <- a[dL < 3]; kn <- kept_any[a$dL < 3]; klo <- n$sex == "F" & fcoalesce(n$L_lo == 52, FALSE)
  for (z in list(list("all near athletes (published estimate)", n), list("lower limit changed (excludes the kept 52 kg as lower limit)", n[!klo]),
                 list("neither limit is the kept 52 kg (main analysis)", n[!kn]), list("lower limit kept (women's 52 kg)", n[klo]))) { d <- z[[2]]
    if (sum(d$D == 1) < 20 || sum(d$D == 0) < 20) { A[[length(A) + 1]] <- data.table(horizon = H, sample = z[[1]], n1 = sum(d$D == 1), n0 = sum(d$D == 0), y1 = 100 * mean(d[D == 1, down]), y0 = 100 * mean(d[D == 0, down])); next }
    x <- att(d, "down", xb); A[[length(A) + 1]] <- data.table(horizon = H, sample = z[[1]], est = x$est, se = x$se, y1 = x$y1, cf = x$cf, n1 = x$n1, n0 = x$n0) }
  A[[length(A) + 1]] <- data.table(horizon = H, sample = "interior returners with the kept 52 kg as lower or upper limit", n1 = sum(kept_any & a$D == 1), n0 = sum(kept_any & a$D == 0)) }
save_table(rbindlist(A, fill = TRUE), "h07_powerlifting52")
Dg <- list()
for (fo in list(c("frozen", "frozen"), c("revised", "h_main"))) for (H in c(120, 365)) {
  c2 <- rbind(lpf(sprintf("PL_IPF11_R2011_h%d", H), fo[2])[, D := 1], lpf(sprintf("PL_USAPL_C2011_h%d", H), fo[2])[, D := 0], fill = TRUE)[edge == "interior" & returned == 1 & dL < 3]
  x <- att(c2, "down", xb)
  Dg[[length(Dg) + 1]] <- data.table(files = fo[1], H = H, n1 = sum(c2$D == 1), n0 = sum(c2$D == 0), y1 = 100 * mean(c2[D == 1, down]), y0 = 100 * mean(c2[D == 0, down]),
                                     diff_means = 100 * (mean(c2[D == 1, down]) - mean(c2[D == 0, down])), aipw = x$est, se = x$se, cf = x$cf,
                                     usapl_women_52 = sum(c2$D == 0 & c2$sex == "F" & (fcoalesce(c2$L_lo == 52, FALSE) | fcoalesce(c2$L_up == 52, FALSE)))) }
save_table(rbindlist(Dg), "h07c_pl_samemonths_diag")
