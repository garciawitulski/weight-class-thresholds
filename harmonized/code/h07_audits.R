# h07_audits.R: audits of the weigh-in records (thresholds_nhb/code/26_weighin_audit.py, parts 1, 2 and 4, on the recorded masses) and,
# on the harmonized records, the main effect without athletes whose records suggest a linkage or recording problem (harmonized/code/
# h07d_cleaning.py) or who have a record from a results file that gives the class limit as body mass (h11_limitfiles.py).
source("common.R")
perf_rec <- fread(file.path(FCODE, "cache", "perf.csv.gz"), na.strings = c("", "NA"))          # recorded masses, every date
# ---- (1) the men's 98 kg class announced in December 2024 and replaced by 94 kg
raw <- fread(file.path(FCODE, "cache", "owl_harmonized.csv.gz"), select = c("fed", "date", "category", "gender", "event"), colClasses = "character", na.strings = NULL)
raw[, date := as.IDate(date, format = "%Y-%m-%d")]; lab <- ifelse(raw$fed == "AUS", raw$gender, raw$category); lab[is.na(lab)] <- "nan"
w <- which(!is.na(raw$date) & raw$date >= as.IDate("2024-12-01") & raw$date < as.IDate("2026-08-01"))
l98 <- grepl("(?<![\\d.])98(?:\\.0)?\\s*(?:kg|KG|Kg)?\\s*$", lab[w], perl = TRUE) | grepl("(?i)(?<![\\d.+])98\\s*kg", lab[w], perl = TRUE)
l94 <- grepl("(?i)(?<![\\d.+])94(?:\\.0)?\\s*(?:kg)?(?![\\d.])", lab[w], perl = TRUE) & grepl("\\bm\\d|\\bm\\b|men|male", tolower(lab[w]), perl = TRUE)
ww <- raw[w]
A1 <- rbindlist(lapply(c("US", "IWF", "AUS", "UK", "FFH", "CH", "IRE"), function(f) { a <- ww[fed == f & l98]; b <- ww[fed == f & l94 & date >= as.IDate("2025-01-01")]
  data.table(fed = f, records_98 = nrow(a), first_98 = if (nrow(a)) as.character(min(a$date)) else "", last_98 = if (nrow(a)) as.character(max(a$date)) else "",
             first_94_in_2025 = if (nrow(b)) as.character(min(b$date)) else "") }))
save_table(A1, "aud_labels98")
# ---- (2a) results files that give the class limit as body mass; (2) weigh-ins at and over the limit of the class entered
e <- perf_rec[!as.logical(lab_plus) & !is.na(lab_lim)][, at := round(lab_lim - bw, 2) == 0]
EV <- e[, .(event = event[1], date = min(date), n = .N, at_share = mean(at)), keyby = .(fed, file)][, limit_file := n >= 15 & at_share >= 0.8]
save_table(EV[limit_file == TRUE][order(date)], "aud_limit_files")
perf_rec[EV[limit_file == TRUE], on = .(fed, file), limit_file := TRUE][is.na(limit_file), limit_file := FALSE]
p <- perf_rec[date >= as.IDate("2021-01-01") & !as.logical(lab_plus) & !is.na(lab_lim) & !limit_file][, gap := round(lab_lim - bw, 2)]
p[, quarter := paste0(year(date), "Q", quarter(date))]
q <- p[gap >= -0.3 & gap <= 2.0]
shares <- function(g) list(n = nrow(g), over_limit_pct = 100 * mean(g$gap < 0), at_limit_pct = 100 * mean(g$gap == 0), within_250g_pct = 100 * mean(g$gap > 0 & g$gap <= 0.25))
A2 <- q[, shares(.SD), keyby = .(fed, quarter)][n >= 80]; save_table(A2, "aud_limit_records")
q[, period := fifelse(date < as.IDate("2023-07-26"), "underwear, no deduction (to 25 Jul 2023)",
              fifelse(date < as.IDate("2025-03-17"), "costume, up to 250 g off if over (26 Jul 2023 to 16 Mar 2025)", "costume, 250 g off for every athlete (from 17 Mar 2025)"))]
save_table(q[, shares(.SD), keyby = .(fed, period)], "aud_limit_periods")
iwf <- A2[fed == "IWF"]; mq <- function(a, b) round(mean(iwf[quarter >= a & quarter <= b, at_limit_pct]), 1)
writeLines(jsonlite::toJSON(list(limit_files = sum(EV$limit_file), limit_file_records = sum(EV[limit_file == TRUE, n]), labelled_records = sum(EV$n),
                                 iwf_at_limit_2021Q2_2023Q2 = mq("2021Q2", "2023Q2"), iwf_at_limit_2023Q3_2024Q4 = mq("2023Q3", "2024Q4"), iwf_at_limit_2025Q3_2026Q4 = mq("2025Q3", "2026Q4")),
                            auto_unbox = TRUE, pretty = TRUE), file.path(RES, "weighin_audit.json"))
# ---- h07d: cleaning and linkage, on the harmonized records (median over five cross-fitting splits)
perf <- read_data("perf.csv.gz")[date < BLIND_FROM]; setorder(perf, pid, date)
perf[, `:=`(lw = log(bw), lwp = shift(log(bw)), dd = as.integer(date - shift(date))), by = pid]
strict <- unique(perf[!is.na(lwp) & abs(lw - lwp) > log(1.08) & dd <= 30, pid])
atlim <- unique(perf[!as.logical(lab_plus) & !is.na(lab_lim) & round(lab_lim - bw_rec, 2) == 0 & rule != 1, pid])
xs <- perf[, uniqueN(pid), by = xid][V1 > 1, xid]; multi <- unique(perf[xid %in% xs, pid])
fdum <- function(a) grep("^fed_", names(a), value = TRUE)
C <- list()
for (R in c("R18", "R25")) { a <- pool(R); n <- a[returned == 1 & dL < 3]
  for (z in list(list("all near returners (median over five splits)", rep(TRUE, nrow(n))), list("without athletes with two weigh-ins within 30 days differing by more than 8%", !n$pid %in% strict),
                 list("without athletes with a record exactly at the class limit (outside the 2023 rule)", !n$pid %in% atlim), list("without athletes linked to records in another federation", !n$pid %in% multi))) {
    d <- n[z[[2]]]; x <- att(d, "down", c(xb, Filter(function(c) sd(d[[c]]) > 0, fdum(a))), seeds = splits)
    C[[length(C) + 1]] <- data.table(reform = R, sample = z[[1]], est = x$est, se = x$se, n1 = x$n1, n0 = x$n0, dropped = sum(!z[[2]])) } }
build <- jsonlite::fromJSON(file.path(RES, "build.json")); flow <- fread(file.path(RES, "cleaning_flow.csv"))
C <- c(C, list(data.table(reform = "all", sample = "name keys", est = build$person_key$name_keys), data.table(reform = "all", sample = "persons after cross-federation linkage", est = build$person_key$persons),
               data.table(reform = "all", sample = "largest person cluster (name keys)", est = build$person_key$largest_cluster), data.table(reform = "all", sample = "name keys excluded as homonyms", est = build$homonym_keys)),
       lapply(unique(flow$step), function(s) data.table(reform = "all", sample = paste("cleaning:", s), est = sum(flow[step == s, n]), dropped = sum(flow[step == s, removed]))))
save_table(rbindlist(C, fill = TRUE), "h07_cleaning")
# ---- h11: results files that give the class limit as body mass, on the harmonized records
ph <- read_data("perf.csv.gz"); ph[EV[limit_file == TRUE], on = .(fed, file), limit_file := TRUE][is.na(limit_file), limit_file := FALSE]
flagged <- function(id) { a <- load_ep(id); r0 <- a[1]; w <- episode_windows(ph, r0$fed, r0$switch, r0$old, r0$new, r0$mode, H_DAYS)
  x <- rbind(w$base, w$post)[pid %in% a$pid]; unique(x[limit_file == TRUE, pid]) }
O <- list()
for (R in c("R18", "R25")) { a <- pool(R); ep <- unlist(PAIRS[[R]]); FL <- setNames(lapply(ep, flagged), ep)
  a[, eid := ifelse(D == 1, sapply(PAIRS[[R]], `[`, 1)[match(fed, sub("_.*", "", sapply(PAIRS[[R]], `[`, 1)))], sapply(PAIRS[[R]], `[`, 2)[match(fed, sub("_.*", "", sapply(PAIRS[[R]], `[`, 1)))])]
  a[, lf := mapply(function(e, k) k %in% FL[[e]], eid, pid)]; r <- a[returned == 1]
  for (z in list(list("all returners (median over five splits)", rep(TRUE, nrow(r))), list("without athletes with a record from such a file", !r$lf)))
    for (o in list(list("moving down, up to 3% above the new lower limit", r$dL < 3, "down", 100), list("mean change of mass (%), all athletes", r$dL > -1, "dmass", 1))) {
      d <- r[o[[2]] & z[[2]]]; x <- att(d, o[[3]], c(xb, Filter(function(c) sd(d[[c]]) > 0, fdum(d))), seeds = splits, pct = character(0))
      O[[length(O) + 1]] <- data.table(reform = R, sample = z[[1]], outcome = o[[1]], est = o[[4]] * x$est, se = o[[4]] * x$se, n1 = x$n1, n0 = x$n0,
                                       flagged_reform = sum(r[o[[2]] & D == 1, lf]), flagged_comparison = sum(r[o[[2]] & D == 0, lf])) } }
save_table(rbindlist(O), "h11_limitfiles")
