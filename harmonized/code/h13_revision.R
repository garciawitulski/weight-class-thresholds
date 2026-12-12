# h13_revision.R: analyses added after the internal review (thresholds_nhb/code/13_revision.py), on the harmonized records: design-based
# inference (r1), three reference situations (r2), the men's 98 kg limit (r3), participation (r4), men's placebo years (r5), event study with
# the reference period before the announcement (r6), history test (r7) and subgroup contrasts (r8).
source("common.R")
perf <- read_data("perf.csv.gz")[date < BLIND_FROM]; reg <- registry(); OUT <- list()
year_stats <- function(a) { i <- a[edge == "interior"]; r <- i[returned == 1]; n <- r[dL < 3]; f <- r[dL >= 5]; u <- r[dU < 3]
  data.table(near = 100 * mean(n$down), far = 100 * mean(f$down), diff = 100 * (mean(n$down) - mean(f$down)), n_near = nrow(n), n_far = nrow(f), up_near = 100 * mean(u$up_class),
             n_up = nrow(u), dmass = mean(r$dmass), changed2 = 100 * mean(abs(r$dmass) >= 2), loss2 = 100 * mean(r$loss2), gain2 = 100 * mean(r$gain2), at_old = 100 * mean(r$at_old_limit),
             at_new = 100 * mean(r$at_new_limit), n = nrow(r), ret_near = 100 * mean(i[dL < 3, returned]), whole_near = 100 * mean(i[dL < 3, any_down]), n_whole = sum(i$dL < 3)) }
placebo_ids <- function(f, sc) reg[reg$fed == f & reg$new == sc & reg$mode == "pseudo" & grepl(sprintf("^%s_P[0-9]{4}_%s$", f, sc), reg$id), id]
# ---- r1: design-based inference
yrs <- rbindlist(lapply(list(c("S18", "R18"), c("S25", "R25")), function(x) rbindlist(lapply(PAIRS[[x[2]]], function(pr) { f <- sub("_.*", "", pr[1])
  rbind(cbind(data.table(scale = x[1], fed = f, year = as.integer(substr(REFORMS[[x[2]]]$switch[[f]], 1, 4)), kind = "reform"), year_stats(load_ep(pr[1]))),
        rbindlist(lapply(placebo_ids(f, x[1]), function(i) cbind(data.table(scale = x[1], fed = f, year = as.integer(substr(sub(".*_P", "", i), 1, 4)), kind = "no reform"), year_stats(load_ep(i)))))) }))))
setorder(yrs, scale, fed, year); save_table(yrs, "r1_years")
STATS <- c("near", "diff", "up_near", "whole_near", "dmass", "changed2", "loss2", "gain2", "at_old", "at_new"); WT <- c(up_near = "n_up", whole_near = "n_whole")
r1 <- rbindlist(lapply(list(c("S18", "2018"), c("S25", "2025")), function(x) { g <- yrs[scale == x[1]]; rf <- g[kind == "reform"]; pl <- g[kind == "no reform"]
  rbindlist(lapply(STATS, function(st) { wcol <- if (st %in% names(WT)) WT[[st]] else if (st %in% c("near", "diff")) "n_near" else "n"
    out <- lapply(rf$fed, function(f) { v <- pl[fed == f]; cbind(data.table(reform = x[2], unit = FED_NAME[[f]], stat = st, years = paste(sort(v$year), collapse = ", ")),
                                                                 design_ci(rf[fed == f][[st]], v[[st]]), data.table(df = nrow(v) - 1)) })
    for (nm in c("pooled", "pooled, national federations")) { fs <- if (nm == "pooled") rf$fed else setdiff(rf$fed, "IWF")
      w <- setNames(rf[match(fs, fed)][[wcol]], fs); w <- w / sum(w); rv <- sum(w * rf[match(fs, fed)][[st]])
      common <- sort(Reduce(intersect, lapply(fs, function(f) pl[fed == f, year])))
      ser <- sapply(common, function(y) sum(sapply(fs, function(f) w[[f]] * pl[fed == f & year == y][[st]][1])))
      a_ <- design_ci(rv, ser); per <- lapply(fs, function(f) design_ci(rf[fed == f][[st]], pl[fed == f][[st]])); names(per) <- fs
      eff <- sum(sapply(fs, function(f) w[[f]] * per[[f]]$effect)); se <- sqrt(sum(sapply(fs, function(f) (w[[f]] * per[[f]]$se_design)^2))); df <- min(sapply(per, `[[`, "k")) - 1; t <- qt(.975, df)
      out[[length(out) + 1]] <- cbind(data.table(reform = x[2], unit = paste(nm, "(i) common years"), stat = st, years = paste(common, collapse = ", ")), a_, data.table(df = a_$k - 1))
      out[[length(out) + 1]] <- data.table(reform = x[2], unit = paste(nm, "(ii) federation-level years"), stat = st, years = "all", reform_year = rv,
                                           placebo_mean = sum(sapply(fs, function(f) w[[f]] * per[[f]]$placebo_mean)), effect = eff, se_design = se, lo = eff - t * se, hi = eff + t * se,
                                           k = sum(sapply(per, `[[`, "k")), df = df, p_t = 2 * pt(-abs(eff / se), df)) }
    rbindlist(out, fill = TRUE) })) }), fill = TRUE)
save_table(r1, "r1_design_inference")
# ---- r2: a line with no force, a limit in force, a new limit
r2 <- rbindlist(lapply(list(c("R18", "S18"), c("R25", "S25")), function(x) { R <- x[1]; feds <- sapply(PAIRS[[R]], function(p) sub("_.*", "", p[1])); old <- REFORMS[[R]]$old
  ref <- rbindlist(lapply(PAIRS[[R]], function(p) load_ep(p[1])), fill = TRUE); cmp <- rbindlist(lapply(PAIRS[[R]], function(p) load_ep(p[2])), fill = TRUE)
  olds <- if (old == "S98") c("S98", "S98pre") else old
  stab <- rbindlist(lapply(reg[role == "stable scale" & new %in% olds & fed %in% feds, id], load_ep), fill = TRUE)
  out <- rbindlist(lapply(list(list("new limit (reform cohort)", ref), list("line with no force (cohort two years earlier)", cmp), list("limit in force (stable years under the outgoing limits)", stab)), function(z) {
    i <- z[[2]][edge == "interior" & returned == 1]
    rbindlist(lapply(list(list("0-1", i$dL < 1), list("1-2", i$dL >= 1 & i$dL < 2), list("2-3", i$dL >= 2 & i$dL < 3), list("within 3%", i$dL < 3), list("3-5", i$dL >= 3 & i$dL < 5), list("5+", i$dL >= 5)), function(m) {
      d <- i[m[[2]]]; p <- mean(d$down); data.table(reform = R, situation = z[[1]], distance = m[[1]], n = nrow(d), down = 100 * p, se = 100 * sqrt(p * (1 - p) / nrow(d)), episodes = uniqueN(z[[2]]$episode)) })) }))
  d <- rbind(ref[, D := 1], stab[, D := 0], fill = TRUE)[edge == "interior" & returned == 1 & dL < 3]
  for (f in feds) set(d, j = paste0("fed_", f), value = as.numeric(d$fed == f))
  OUT[[paste0("new_vs_inforce_", R)]] <<- as.list(att(d, "down", c(xb, paste0("fed_", sort(feds)[-1]))))
  s <- stab[edge == "interior" & returned == 1 & dL < 3]; OUT[[paste0("inforce_by_year_", R)]] <<- as.list(s[, .(v = round(100 * mean(down), 2)), keyby = .(y = year(switch))][, setNames(v, y)])
  out }))
save_table(r2, "r2_three_situations")
# ---- r3: the men's 98 kg limit, January to July 2025
raw <- fread(file.path(FCODE, "cache", "owl_harmonized.csv.gz"), select = c("date", "category", "gender", "fed", "bodyweight"), colClasses = "character", na.strings = NULL)
raw[, date := as.IDate(date, format = "%Y-%m-%d")]; lab <- ifelse(raw$fed == "AUS", raw$gender, raw$category); lab[is.na(lab)] <- "NA"; low <- tolower(lab)
raw[, sex := fcase(grepl("women|female|girl", low), "F", grepl("\\bmen|\\bmale|boy", low, perl = TRUE), "M", default = "")]
raw[, labn := suppressWarnings(as.numeric(stringi::stri_match_last_regex(lab, "(\\d+(?:\\.\\d+)?)\\D*$")[, 2]))]
x <- raw[sex == "M" & labn == 98 & date >= as.IDate("2025-01-01") & date < as.IDate("2026-08-01")]
OUT$label_98 <- lapply(split(x, by = "fed", sorted = TRUE), function(g) list(records = nrow(g), first = as.character(min(g$date)), last = as.character(max(g$date))))
x94 <- raw[sex == "M" & labn == 94 & date >= as.IDate("2025-01-01") & date < as.IDate("2026-08-01")]
OUT$label_94_first <- lapply(split(x94, by = "fed", sorted = TRUE), function(g) as.character(min(g$date)))
a <- pool("R25"); fd <- grep("^fed_", names(a), value = TRUE); ret <- a[returned == 1]
aff <- a$fed %in% c("AUS", "UK") & a$sex == "M" & a$w0 > 79
S3 <- list("all athletes (main estimate)" = ret$dL > -9, "excluding Australian and UK men above 79 kg" = !(ret$fed %in% c("AUS", "UK") & ret$sex == "M" & ret$w0 > 79),
           "excluding men above 79 kg in every federation" = !(ret$sex == "M" & ret$w0 > 79), "excluding Australia and the United Kingdom" = !(ret$fed %in% c("AUS", "UK")))
r3 <- rbindlist(lapply(names(S3), function(nm) rbindlist(lapply(list(c("down", "near the new lower limit (<3% above)", "dL"), c("up_class", "near the new upper limit (<3% below)", "dU")), function(y) {
  d <- ret[S3[[nm]]]; d <- d[d[[y[3]]] < 3]; X <- c(xb, fd[sapply(fd, function(c) sd(d[[c]]) > 0)])
  att(d, y[1], X)[, .(sample = nm, outcome = y[1], group = y[2], est, se, y1, cf, n1, n0, ess0)] }))))
for (f in c("AUS", "UK")) for (z in list(list("all athletes", ret$dL > -9), list("excluding men above 79 kg", !(ret$sex == "M" & ret$w0 > 79)))) {
  d <- ret[z[[2]] & ret$fed == f & ret$dL < 3]
  r3 <- rbind(r3, att(d, "down", xb)[, .(sample = sprintf("%s: %s", FED_NAME[[f]], z[[1]]), outcome = "down", group = "near the new lower limit (<3% above)", est, se, y1, cf, n1, n0, ess0)]) }
save_table(r3, "r3_limit98")
OUT$affected_2025 <- list(reform_returners_near = sum(a$D == 1 & a$returned == 1 & a$dL < 3), of_which_affected = sum(a$D == 1 & a$returned == 1 & a$dL < 3 & aff),
                          reform_interior = sum(a$D == 1), interior_affected = sum(a$D == 1 & aff))
tr <- rbindlist(lapply(c("AUS_R25", "UK_R25"), load_ep), fill = TRUE)[edge == "interior" & returned == 1]; OUT$training_rows_affected <- sum(tr$sex == "M" & tr$w0 > 79)
# ---- r4: participation
c6 <- fread(file.path(RES, "c6_participation.csv"))
r4 <- rbindlist(lapply(names(PAIRS), function(R) { g <- c6[reform == R & outcome == "returned within 120 days"]; nr <- g[sample == "near (<3%)"]; fr <- g[sample == "far (5%+)"]
  tot <- 0; only <- 0
  for (p in PAIRS[[R]]) { a <- load_ep(p[1])[edge == "interior"]; f <- a$fed[1]; S <- a$switch[1]
    z <- perf[fed == f & date >= S & date < S + H_DAYS & pid %in% a$pid]; anyc <- unique(z$pid); newc <- a[returned == 1, pid]
    tot <- tot + length(anyc); only <- only + length(setdiff(anyc, newc)) }
  rbind(data.table(reform = R, item = "differential return, near minus far, main estimator", value = nr$est - fr$est, se = sqrt(nr$se^2 + fr$se^2)),
        data.table(reform = R, item = "reform-cohort athletes with a record in the 120 days", value = tot), data.table(reform = R, item = "of whom only at competitions run under the outgoing limits", value = only), fill = TRUE) }))
save_table(r4, "r4_participation")
# ---- r5: placebo years before 2018 for the 2025 limits (men, limits other than 94 kg)
YEARS <- list(US = c(2013:2017, 2019, 2022:2024), IWF = c(2010:2017, 2019, 2022:2024))
men_stat <- function(a) { r <- a[edge == "interior" & returned == 1 & sex == "M" & fcoalesce(L_lo != 94, TRUE)]; n <- r[dL < 3]; f <- r[dL >= 5]
  data.table(near = 100 * mean(n$down), far = 100 * mean(f$down), diff = 100 * (mean(n$down) - mean(f$down)), n_near = nrow(n), n_far = nrow(f)) }
r5y <- rbindlist(lapply(names(YEARS), function(f) { S25 <- as.IDate(REFORMS$R25$switch[[f]])
  rbind(cbind(data.table(fed = f, year = 2025L, kind = "reform"), men_stat(load_ep(paste0(f, "_R25")))),
        rbindlist(lapply(YEARS[[f]], function(y) { S <- as.IDate(sprintf("%d-%s", y, format(S25, "%m-%d")))
          a <- build_cohort(perf, f, S, scale_in_force(f, S - 1), "S25", "pseudo", sprintf("%s_P%d_S25_men", f, y))
          if (nrow(a)) cbind(data.table(fed = f, year = y, kind = "no reform"), men_stat(add_outcomes(a, perf))) }))) }))
save_table(r5y, "r5_men_placebo_years")
r5 <- rbindlist(lapply(sort(unique(r5y$fed)), function(f) { g <- r5y[fed == f]; pl <- g[kind == "no reform" & n_near >= 30]; rf <- g[kind == "reform"][1]
  rbindlist(lapply(c("near", "diff"), function(st) rbind(cbind(data.table(fed = f, stat = st, set = "all placebo years"), design_ci(rf[[st]], pl[[st]])),
                                                       cbind(data.table(fed = f, stat = st, set = "placebo years before 2018 only"), design_ci(rf[[st]], pl[year < 2018][[st]]))))) }))
save_table(r5, "r5_men_placebo")
# ---- r6: event study with the reference period before the announcement; r6b: the 18-month series of 2018
r6 <- rbindlist(lapply(list(c("R18", -1), c("R18", -2), c("R25", -1), c("R25", -3)), function(z) { p <- stack(z[1]); ref <- as.numeric(z[2])
  rbindlist(lapply(c("near", "near minus far"), function(lab) { es <- if (lab == "near") event_study(p, "near", ref = ref) else event_study(p, c("near", "far"), TRUE, ref = ref)
    b <- es$b; V <- es$V; pre <- names(b)[as.numeric(names(b)) < ref]; W <- drop(t(b[pre]) %*% pinv(V[pre, pre]) %*% b[pre])
    data.table(reform = z[1], reference = ref, group = lab, period = as.numeric(names(b)), est = b, se = sqrt(diag(V)), pre_wald = W, pre_df = length(pre), pre_p = pchisq(W, length(pre), lower.tail = FALSE)) })) }))
save_table(r6, "r6_event_study_reference")
pL <- stack("R18", long = TRUE)
r6b <- rbindlist(lapply(c("near", "near minus far"), function(lab) { es <- if (lab == "near") event_study(pL, "near", ref = -2) else event_study(pL, c("near", "far"), TRUE, ref = -2)
  data.table(reform = "R18", reference = -2, horizon = "18 months", group = lab, period = as.numeric(names(es$b)), est = es$b, se = sqrt(diag(es$V))) }))
save_table(r6b, "r6b_event_study_long")
# ---- r7: history test at the limits restored in 2025
raw_did <- function(d, y) { t <- na.omit(d[D == 1][[y]]); c <- na.omit(d[D == 0][[y]]); if (length(t) < 20 || length(c) < 20) return(NULL)
  p1 <- mean(t); p0 <- mean(c); data.table(y1 = 100 * p1, y0 = 100 * p0, diff = 100 * (p1 - p0), se = 100 * sqrt(p1 * (1 - p1) / length(t) + p0 * (1 - p0) / length(c)), n1 = length(t), n0 = length(c)) }
A <- pool("R25")[returned == 1 & dL < 3]; pre18 <- perf[date < as.IDate("2018-08-01")]
A[, veteran := as.numeric(xid %in% unique(pre18$xid))]
occ <- merge(pre18[, .(xid, bw)], unique(A[, .(xid, L_lo)]), by = "xid", allow.cartesian = TRUE)[bw <= L_lo & bw > L_lo - 1]
A[, former := as.numeric(paste(xid, L_lo) %in% unique(paste(occ$xid, occ$L_lo)))]
A[, restored := as.numeric((sex == "F" & L_lo %in% c(48, 53, 58, 63, 69)) | (sex == "M" & L_lo == 94))]
clean <- !(A$fed %in% c("AUS", "UK") & A$sex == "M" & A$w0 > 79)
LIMS <- list(list("women, restored limits (48, 53, 58, 63, 69)", A$sex == "F" & A$restored == 1), list("women, limits that are new (77, 86)", A$sex == "F" & A$restored == 0),
             list("men, limits that are new (60, 65, 71, 79, 88)", A$sex == "M" & A$restored == 0 & clean),
             list("men, restored limit (94), federations that switched after 8 May 2025", A$sex == "M" & A$restored == 1 & A$fed %in% c("US", "IWF", "FFH")))
WHO <- list(list("first record after the 2018 switch", A$veteran == 0), list("competed before the 2018 switch", A$veteran == 1),
            list("of whom never within 1 kg under this limit before 2018", A$veteran == 1 & A$former == 0), list("of whom within 1 kg under this limit before 2018", A$veteran == 1 & A$former == 1))
rows <- list(); cell <- list()
for (l in LIMS) for (w in WHO) for (y in c("down", "at_new_limit")) { r_ <- raw_did(A[l[[2]] & w[[2]]], y)
  if (!is.null(r_)) { rows[[length(rows) + 1]] <- cbind(data.table(limits = l[[1]], athletes = w[[1]], outcome = y), r_); cell[[paste(l[[1]], w[[1]], y, sep = "|")]] <- r_ } }
dd <- function(k1, k0, label) for (y in c("down", "at_new_limit")) { a1 <- cell[[paste(k1[1], k1[2], y, sep = "|")]]; b1 <- cell[[paste(k0[1], k0[2], y, sep = "|")]]
  if (!is.null(a1) && !is.null(b1)) { d_ <- a1$diff - b1$diff; se <- sqrt(a1$se^2 + b1$se^2)
    rows[[length(rows) + 1]] <<- data.table(limits = "contrast", athletes = label, outcome = y, diff = d_, se = se, lo = d_ - 1.96 * se, hi = d_ + 1.96 * se, p = 2 * pnorm(-abs(d_ / se))) } }
Wl <- LIMS[[1]][[1]]; Ml <- LIMS[[3]][[1]]
dd(c(Wl, WHO[[2]][[1]]), c(Wl, WHO[[1]][[1]]), "women, restored limits: earlier minus later entrants")
dd(c(Ml, WHO[[2]][[1]]), c(Ml, WHO[[1]][[1]]), "men, new limits: earlier minus later entrants")
dd(c(Wl, WHO[[4]][[1]]), c(Wl, WHO[[3]][[1]]), "women, restored limits, earlier entrants: former occupants minus others")
save_table(rbindlist(rows, fill = TRUE), "r7_history_test")
# ---- r8: formal contrasts between subgroups
m5 <- fread(file.path(RES, "m5_incentives.csv")); rows <- list()
contrast <- function(R, split0, hi, lo, label) { g <- m5[reform == R & split == split0]; h <- g[level == hi]; l <- g[level == lo]
  if (nrow(h) && nrow(l)) { d <- h$est - l$est; se <- sqrt(h$se^2 + l$se^2)
    rows[[length(rows) + 1]] <<- data.table(reform = R, contrast = label, high = h$est, low = l$est, diff = d, se = se, lo = d - 1.96 * se, hi = d + 1.96 * se, p = 2 * pnorm(-abs(d / se)), ess_min = min(h$ess0, l$ess0)) } }
for (R in c("R18", "R25")) {
  contrast(R, "level (percentile of best total in old class)", "upper third", "lower third", "level: upper against lower third")
  contrast(R, "places gained by moving to the lighter class", "large gain of places", "small gain of places", "places gained: large against small")
  contrast(R, "type of meeting at baseline (United States)", "competed in a national meet", "local meets only", "United States: national against local competitions")
  contrast(R, "Olympic status of the lighter class", "lighter class on the Tokyo programme", "lighter class not on the programme", "lighter class on the Olympic programme against not")
  contrast(R, "sex", "M", "F", "men against women"); contrast(R, "division", "masters", "open", "masters against open division") }
r8 <- rbindlist(rows); r8[, q_bh := p.adjust(p, "BH")]; save_table(r8, "r8_subgroup_contrasts")
writeLines(jsonlite::toJSON(OUT, auto_unbox = TRUE, pretty = TRUE, digits = NA), file.path(RES, "revision.json"))
# r1_quoted: for each statistic, the wider of the two intervals that treat the reform year as one draw (common years or federation-level
# years), as quoted in the text (thresholds_nhb/code/16_tables.py)
r1 <- fread(file.path(RES, "r1_design_inference.csv"))
SL <- c("near", "diff", "whole_near", "up_near", "dmass", "changed2", "loss2", "gain2", "at_old", "at_new")
q <- list()
for (Rr in c(2018, 2025)) for (sc in list(list("all", "pooled (i) common years", "pooled (ii) federation-level years", SL),
                                         list("national", "pooled, national federations (i) common years", "pooled, national federations (ii) federation-level years", c("near", "diff", "whole_near"))))
  for (st in sc[[4]]) { a <- r1[reform == Rr & unit == sc[[2]] & stat == st]; b <- r1[reform == Rr & unit == sc[[3]] & stat == st]
    if (!nrow(a) || !nrow(b)) next; a <- a[1]; b <- b[1]; awide <- (a$hi - a$lo) > (b$hi - b$lo); w <- if (awide) a else b
    q[[length(q) + 1]] <- data.table(reform = Rr, scope = sc[[1]], stat = st, reform_year = w$reform_year, placebo_mean = w$placebo_mean, effect = w$effect, lo = w$lo, hi = w$hi,
                                     scheme = if (awide) "common years" else "federation years", df = as.integer(w$df)) }
save_table(rbindlist(q), "r1_quoted")
