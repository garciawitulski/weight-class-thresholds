# h24_heterogeneity.R: differences between athletes in the response to new limits (thresholds_nhb/code/24_heterogeneity.py), on the harmonized
# records and the revised powerlifting files: subgroup estimates (median over five cross-fitting splits), Wald tests of equality, joint tests
# of interaction terms, and the Benjamini-Hochberg and Holm corrections over the family of tests.
# Outputs: harmonized/results/het_subgroups.csv, het_tests.csv, het_age_outcomes.csv, heterogeneity.json
source("common.R")
fdum <- function(a) sprintf("fed_%s", sort(unique(a$fed))[-1])
nzfd <- function(d) Filter(function(c) c %in% names(d) && sd(d[[c]]) > 0, fdum(d))
normalize <- function(x) { s <- stringi::stri_replace_all_regex(stringi::stri_trans_nfkd(x), "\\p{M}", ""); trimws(gsub("[^a-z0-9]+", " ", stringi::stri_trans_casefold(s))) }
raw <- fread(file.path(FCODE, "cache", "owl_harmonized.csv.gz"), select = c("fed", "date", "category", "lifter_name", "event", "gender"), colClasses = "character", na.strings = NULL)
raw[, date := as.IDate(date, format = "%Y-%m-%d")]; raw <- raw[!is.na(date)]
lab <- ifelse(raw$fed == "AUS", raw$gender, raw$category); lab[is.na(lab)] <- "nan"; low <- tolower(lab)
raw[, sex := fcase(grepl("women|female|girl", low), "F", grepl("\\bmen|\\bmale|boy", low), "M", default = "")]
ev <- fcoalesce(raw$event, "")
youth <- (raw$fed == "US" & grepl("Age Group", lab, fixed = TRUE)) | (raw$fed == "FFH" & grepl("^U1[0-7]\\b", lab, perl = TRUE)) |
  (raw$fed == "UK" & grepl("Youth|Under 1[3-7]|U1[3-7]|Development|Boy|Girl", lab)) | (raw$fed %in% c("CH", "IRE") & grepl("yth|u1[0-7]", low)) |
  grepl("youth|u17|u15|u13|u-17|u-15|school|kids|under 1[3-7]|children", ev, ignore.case = TRUE)
raw[, `:=`(youth = youth, pid = paste(fed, sex, normalize(lifter_name), sep = "|"))]
first_seen <- raw[, .(first = min(date)), by = pid]; youth_rows <- raw[youth == TRUE, .(pid, date)]
add_groups <- function(a) {
  yb <- merge(youth_rows, unique(a[, .(pid, switch)]), by = "pid", allow.cartesian = TRUE)[date < switch & date >= switch - BASE_DAYS]
  a[, youth_base := as.integer(paste(pid, switch) %in% paste(yb$pid, yb$switch))]
  a[, age_group := fifelse(youth_base == 1, "youth (17 or younger)", fifelse(junior == 1, "junior (under 20)", fifelse(masters == 1, "masters (35 or older)", "open (senior)")))]
  a[first_seen, on = "pid", fs := i.first]; a[, exp_years := as.numeric(switch - fs) / 365.25]
  a[, experience := as.character(cut(exp_years, c(-1, 1, 3, 200), right = FALSE, labels = c("less than 1 year", "1 to 3 years", "3 years or more")))]
  a[, level := fifelse(lvl_miss == 1, NA_character_, as.character(cut(lvl, c(0, 33.34, 66.67, 100.01), right = FALSE, labels = c("lower third", "middle third", "upper third"))))]
  a[, mass := { rk <- rank(w0, ties.method = "first"); c("lighter third", "middle third", "heavier third")[as.integer(cut(rk, np_quantile(rk, c(0, 1/3, 2/3, 1)), include.lowest = TRUE))] }, by = sex]
  a[, `:=`(sex_g = fifelse(sex == "F", "women", "men"), old_below_new = as.integer(fcoalesce(L_lo - old_lo >= 0 & L_lo - old_lo <= 1.5, FALSE)))]
  a }
DIMS <- list(c("sex", "sex_g"), c("age group", "age_group"), c("competitive level", "level"), c("experience", "experience"), c("body mass", "mass"))
eff <- function(d, y, X, scale = 100) { r <- att(d, y, X, seeds = splits, pct = character(0))
  data.table(est = scale * r$est, se = scale * r$se, n1 = r$n1, n0 = r$n0, y1 = scale * r$y1, cf = scale * r$cf) }
wald_equal <- function(est, se) { w <- 1 / se^2; m <- sum(w * est) / sum(w); q <- sum(w * (est - m)^2); k <- length(est); c(q, k - 1, pchisq(q, k - 1, lower.tail = FALSE)) }
lpm_interaction <- function(d, col, y = "down") {
  d <- d[!is.na(d[[col]]) & !is.na(d[[y]])]; lev <- sort(unique(d[[col]])); fd <- fdum(d)
  G <- sapply(lev[-1], function(l) as.numeric(d[[col]] == l)); G <- matrix(G, nrow(d)); colnames(G) <- lev[-1]
  DG <- G * d$D; colnames(DG) <- paste0("Dx", lev[-1])
  X <- cbind(one = 1, D = as.numeric(d$D), G, DG, as.matrix(d[, c(xb, fd), with = FALSE])); X <- X[, apply(X, 2, sd) > 0, drop = FALSE]; X <- cbind(X, one = 1)
  f <- cl_ols(100 * d[[y]], X, d$xid); idx <- which(colnames(X) %in% colnames(DG)); bb <- f$b[idx]; VV <- f$V[idx, idx, drop = FALSE]
  w <- drop(t(bb) %*% pinv(VV) %*% bb); c(w, length(idx), pchisq(w, length(idx), lower.tail = FALSE)) }
rows <- list(); tests <- list(); agerows <- list(); RET <- list()
for (R in c("R18", "R25")) { a <- add_groups(pool(R)); RET[[R]] <- a; r <- a[returned == 1]; n <- r[dL < 3]
  for (dm in DIMS) { col <- dm[2]; gl <- list(); nn <- n[!is.na(n[[col]])]
    for (g in sort(unique(nn[[col]]))) { d <- nn[nn[[col]] == g]; if (sum(d$D == 1) < 25 || sum(d$D == 0) < 25) next
      e <- eff(d, "down", c(xb, nzfd(d))); gl[[g]] <- e; rows[[length(rows) + 1]] <- cbind(data.table(reform = R, dimension = dm[1], group = g, outcome = "moving down"), e) }
    if (length(gl) >= 2) { q <- wald_equal(sapply(gl, `[[`, "est"), sapply(gl, `[[`, "se")); l <- lpm_interaction(n[n[[col]] %in% names(gl)], col)
      tests[[length(tests) + 1]] <- data.table(reform = R, dimension = dm[1], groups = length(gl), chi2 = q[1], df = q[2], p = q[3], chi2_lpm = l[1], p_lpm = l[3]) } }
  for (s in list(list("moving down", "down", r$dL < 3), list("over the new upper limit", "up_class", r$dU < 3), list("gain of 2% or more of body mass", "gain2", r$dU >= 3 & r$dU < 8),
                 list("loss of 2% or more of body mass", "loss2", r$dL < 3))) { rr <- r[s[[3]]]
    for (g in sort(unique(rr$age_group))) { d <- rr[age_group == g]; if (sum(d$D == 1) < 25 || sum(d$D == 0) < 25) next
      agerows[[length(agerows) + 1]] <- cbind(data.table(reform = R, outcome = s[[1]], age_group = g), eff(d, s[[2]], c(xb, nzfd(d)))) } } }
for (R in c("R18", "R25")) { n <- RET[[R]][returned == 1 & dL < 3]
  for (g in unique(n[order(sex_g, old_below_new), .(sex_g, old_below_new)])[, paste(sex_g, old_below_new)]) { z <- strsplit(g, " ")[[1]]; d <- n[sex_g == z[1] & old_below_new == as.integer(z[2])]
    if (sum(d$D == 1) < 25 || sum(d$D == 0) < 25) next
    rows[[length(rows) + 1]] <- cbind(data.table(reform = R, dimension = "sex, by position of the old limit", group = paste0(z[1], ", ", if (z[2] == "1") "old limit up to 1.5 kg below the new one" else "no old limit just below"),
                                                 outcome = "moving down"), eff(d, "down", c(xb, nzfd(d)))) } }
sub <- rbindlist(rows, fill = TRUE)
for (dm in DIMS) { s <- sub[dimension == dm[1]]; pooled <- list()
  for (g in sort(unique(s$group))) { x <- s[group == g]; if (!setequal(x$reform, c("R18", "R25"))) next
    w <- 1 / x$se^2; pooled[[g]] <- c(sum(w * x$est) / sum(w), sqrt(1 / sum(w)))
    rows[[length(rows) + 1]] <- data.table(reform = "pooled", dimension = dm[1], group = g, outcome = "moving down", est = pooled[[g]][1], se = pooled[[g]][2], n1 = sum(x$n1), n0 = sum(x$n0)) }
  if (length(pooled) >= 2) { q <- wald_equal(sapply(pooled, `[`, 1), sapply(pooled, `[`, 2)); tests[[length(tests) + 1]] <- data.table(reform = "pooled", dimension = dm[1], groups = length(pooled), chi2 = q[1], df = q[2], p = q[3]) } }
# ---- powerlifting: sex and age
ext <- fread(file.path(FDATA, "raw", "ipf_2006_2013.csv.gz"), na.strings = c("", "NA"))[Event == "SBD"]
ext[, `:=`(date = as.IDate(Date), age = suppressWarnings(as.numeric(Age)), pid = paste(fifelse(Federation == "USAPL", "USAPL", "IPF11"), Sex, lifter, sep = "|"))]
pa <- rbind(load_pl("PL_IPF11_R2011_h120")[, D := 1], load_pl("PL_IPF11_P2009_h120")[, D := 0], fill = TRUE)[edge == "interior" & returned == 1]
eb <- merge(ext[, .(pid, date, age)], unique(pa[, .(pid, switch)]), by = "pid", allow.cartesian = TRUE)[date < switch & date >= switch - BASE_DAYS]
age0 <- eb[, .(age0 = suppressWarnings(min(age, na.rm = TRUE))), by = .(pid, switch)][is.finite(age0)]
pa[age0, on = .(pid, switch), age0 := i.age0]
pa[, age_group := as.character(cut(age0, c(0, 18, 24, 40, 120), right = FALSE, labels = c("sub-junior (under 18)", "junior (18 to 23)", "open (24 to 39)", "masters (40 or older)")))]
pa[, sex_g := fifelse(sex == "F", "women", "men")]; pn <- pa[dL < 3]
for (dm in list(c("sex", "sex_g"), c("age group", "age_group"))) { col <- dm[2]; gl <- list(); nn <- pn[!is.na(pn[[col]])]
  for (g in sort(unique(nn[[col]]))) { d <- nn[nn[[col]] == g]; if (sum(d$D == 1) < 20 || sum(d$D == 0) < 20) next
    e <- eff(d, "down", xb); gl[[g]] <- e; rows[[length(rows) + 1]] <- cbind(data.table(reform = "PL2011", dimension = dm[1], group = g, outcome = "moving down"), e) }
  if (length(gl) >= 2) { q <- wald_equal(sapply(gl, `[[`, "est"), sapply(gl, `[[`, "se")); l <- lpm_interaction(pn[pn[[col]] %in% names(gl)], col)
    tests[[length(tests) + 1]] <- data.table(reform = "PL2011", dimension = dm[1], groups = length(gl), chi2 = q[1], df = q[2], p = q[3], chi2_lpm = l[1], p_lpm = l[3]) } }
for (s in list(list("moving down", "down", pa$dL < 3), list("over the new upper limit", "up_class", pa$dU < 3), list("loss of 2% or more of body mass", "loss2", pa$dL < 3))) { rr <- pa[s[[3]]]
  for (g in sort(unique(na.omit(rr$age_group)))) { d <- rr[!is.na(age_group) & age_group == g]; if (sum(d$D == 1) < 20 || sum(d$D == 0) < 20) next
    agerows[[length(agerows) + 1]] <- cbind(data.table(reform = "PL2011", outcome = s[[1]], age_group = g), eff(d, s[[2]], xb)) } }
# ---- sport: weightlifting (two reforms pooled) against powerlifting
wl <- lapply(c("R18", "R25"), function(R) { r <- RET[[R]][returned == 1 & dL < 3]; eff(r, "down", c(xb, fdum(r))) })
w <- sapply(wl, function(e) 1 / e$se^2); est_wl <- sum(w * sapply(wl, `[[`, "est")) / sum(w); se_wl <- sqrt(1 / sum(w)); e_pl <- eff(pn, "down", xb)
rows[[length(rows) + 1]] <- data.table(reform = "sport", dimension = "sport", group = "weightlifting (2018 and 2025 pooled)", outcome = "moving down", est = est_wl, se = se_wl)
rows[[length(rows) + 1]] <- data.table(reform = "sport", dimension = "sport", group = "powerlifting (2011)", outcome = "moving down", est = e_pl$est, se = e_pl$se, n1 = e_pl$n1, n0 = e_pl$n0)
q <- wald_equal(c(est_wl, e_pl$est), c(se_wl, e_pl$se)); tests[[length(tests) + 1]] <- data.table(reform = "sport", dimension = "sport", groups = 2, chi2 = q[1], df = q[2], p = q[3])
sub <- rbindlist(rows, fill = TRUE); te <- rbindlist(tests, fill = TRUE)
te[, q_bh := p.adjust(p, "BH")]; m <- nrow(te); o <- order(te$p); holm <- numeric(m); prev <- 0
for (rk in seq_along(o)) { i <- o[rk]; prev <- max(prev, min(1, (m - rk + 1) * te$p[i])); holm[i] <- prev }; te[, p_holm := holm]
save_table(sub, "het_subgroups"); save_table(te, "het_tests"); save_table(rbindlist(agerows), "het_age_outcomes")
writeLines(jsonlite::toJSON(list(youth_athletes_near = lapply(RET, function(a) sum(a$returned == 1 & a$dL < 3 & a$youth_base == 1)), tests = nrow(te), min_q_bh = min(te$q_bh)),
                            auto_unbox = TRUE, pretty = TRUE, digits = NA), file.path(RES, "heterogeneity.json"))
