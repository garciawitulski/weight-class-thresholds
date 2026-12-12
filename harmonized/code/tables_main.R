# tables_main.R: Tables 1 to 6 of the main text, written as LaTeX from the result files of the R replication (harmonized/results).
# No estimate is typed by hand: every number is read from a CSV, and the sources of each table are written to harmonized/tables/sources.json.
# File names keep the numbering of the Python branch (harmonized/code/tables_main.py): tab2_descriptives (Table 1), tab3_main (Table 2),
# tab5_choice (Table 3), tab4_selection (Table 4), tab8_robustness (Table 5) and tab6_heterogeneity (Table 6). The layout, notes and
# rounding are those of the Python tables; two captions and one note describe the estimate among athletes who competed again as a
# contrast between cohorts, as the main text does.
source("common.R")
OUT <- file.path(HROOT, "tables"); dir.create(OUT, showWarnings = FALSE)
Rt <- function(f) fread(file.path(RES, paste0(f, ".csv")))
SRC <- list()
stars <- function(p) if (p < 0.01) "^{***}" else if (p < 0.05) "^{**}" else if (p < 0.10) "^{*}" else ""
coef <- function(est, se, p = NA, d = 2) { if (is.null(p) || is.na(p)) p <- 2 * pnorm(-abs(est / se))
  c(paste0("$", sprintf(paste0("%.", d, "f"), est), stars(p), "$"), paste0("$(", sprintf(paste0("%.", d, "f"), se), ")$")) }
num <- function(x, d = 1) if (d > 0) formatC(x, format = "f", digits = d, big.mark = ",") else formatC(round(x), format = "d", big.mark = ",")
neg <- function(s) if (startsWith(s, "-")) gsub("-", "$-$", s, fixed = TRUE) else s
ci <- function(lo, hi, d = 2) sprintf(paste0("$[%.", d, "f,\\ %.", d, "f]$"), lo, hi)
f2 <- function(x, d = 2) sprintf(paste0("%.", d, "f"), x)
write_tab <- function(name, body, sources) { writeLines(body, file.path(OUT, paste0(name, ".tex")), sep = ""); SRC[[name]] <<- sources }
table_tex <- function(label, caption, colspec, header, rows, notes, size = "\\footnotesize", tabcolsep = "4pt", notesize = "\\footnotesize")
  paste0(paste(c(paste0("\\begin{table}[!htbp]\\centering", size), paste0("\\setlength{\\tabcolsep}{", tabcolsep, "}"), "\\begin{threeparttable}",
                 paste0("\\caption{", caption, "}\\label{", label, "}"), paste0("\\begin{tabular}{", colspec, "}"), "\\toprule", header, "\\midrule", rows,
                 "\\bottomrule", "\\end{tabular}", paste0("\\begin{tablenotes}[flushleft]", notesize), paste0("\\item \\textit{Notes:} ", notes), "\\end{tablenotes}",
                 "\\end{threeparttable}", "\\end{table}", ""), collapse = "\n"))
STARS <- "$^{*}$ $p<0.10$, $^{**}$ $p<0.05$, $^{***}$ $p<0.01$."
sw <- function(x, s) startsWith(as.character(x), s)

# ---------------------------------------------------------------- Table 1: descriptive statistics (t2_descriptives)
t2 <- Rt("t2_descriptives")
ord <- list(c("R18", "reform"), c("R18", "comparison"), c("R25", "reform"), c("R25", "comparison"), c("PL11", "reform"), c("PL11", "comparison"))
g <- lapply(ord, function(k) t2[reform == k[1] & cohort == k[2]][1])
line <- function(label, col, d = 1, sd = NULL) {
  cells <- vapply(g, function(r) { v <- r[[col]]; s <- if (is.na(v)) "--" else num(v, d)
    if (!is.null(sd) && !is.na(v)) s <- paste0(s, " (", f2(r[[sd]], d), ")"); neg(s) }, "")
  paste0(label, " & ", paste(cells, collapse = " & "), " \\\\")
}
rows <- c("\\multicolumn{7}{l}{\\textit{A. Athletes with a new limit on both sides, baseline year}} \\\\",
          line("Athletes", "athletes", 0), line("Women (\\%)", "female_pct"), line("Body mass, kg", "mass_mean", 1, "mass_sd"),
          line("Masters divisions (\\%)", "masters_pct"), line("Junior divisions (\\%)", "junior_pct"), line("Competitions, mean", "n_base_mean", 2),
          line("Distance to the new lower limit, \\%", "dL_mean", 2, "dL_sd"), line("Up to 3\\% above it (\\%)", "near_pct"),
          line("5\\% or more above it (\\%)", "far_pct"), line("Competed again within 120 days (\\%)", "returned_pct"),
          "\\addlinespace", "\\multicolumn{7}{l}{\\textit{B. Athletes who competed again within 120 days}} \\\\",
          line("Athletes", "returners", 0), line("At or below the new lower limit (\\%)", "down_pct"),
          line("\\quad up to 3\\% above it at baseline", "down_near_pct"), line("\\quad 5\\% or more above it at baseline", "down_far_pct"),
          line("Above the new upper limit (\\%)", "up_pct"), line("Change in body mass, \\%", "dmass_mean", 2, "dmass_sd"),
          line("Within 1 kg under a limit of the new set (\\%)", "at_new_pct"), line("Within 1 kg under a limit of the old set (\\%)", "at_old_pct"))
hdr <- c("& \\multicolumn{2}{c}{Weightlifting 2018} & \\multicolumn{2}{c}{Weightlifting 2025} & \\multicolumn{2}{c}{Powerlifting 2011} \\\\",
         "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\\cmidrule(lr){6-7}", "& Reform & Comparison & Reform & Comparison & Reform & Comparison \\\\")
t2_notes <- paste0("The reform cohort holds athletes with a weigh-in in the 365 days before the switch; the comparison cohort holds athletes selected ",
  "in the same way two years earlier and assigned the future limits, which had no force for them. Baseline body mass is the median of the ",
  "weigh-ins of the baseline year and follow-up mass the median of the weigh-ins in the 120 days after the switch. The 2025 weigh-ins are ",
  "body mass without the costume (Section~\\ref{sec:measure}). Distances are in percent ",
  "of baseline body mass. Body mass, distance and change in body mass are means with standard deviations in parentheses. In powerlifting, junior divisions include the sub-junior, teen and junior divisions and athletes under 24 years, ",
  "and masters divisions athletes aged 40 years or older; athletes next to the kept women's 52 kg limit are excluded. Records are athlete-federation pairs; 22 persons in each weightlifting reform ",
  "competed in two federations.")
write_tab("tab2_descriptives", table_tex("tab:descriptives", "Summary statistics of the reform and comparison cohorts", "lcccccc", hdr, rows, t2_notes,
          size = "\\scriptsize", tabcolsep = "2.4pt"), c("harmonized/results/t2_descriptives.csv"))

# ---------------------------------------------------------------- Table 2: main effects (c2_ladder, c3_estimators)
c2 <- Rt("c2_ladder"); c3 <- Rt("c3_estimators")
rows <- character(0)
for (k in 1:2) { Rk <- c("R18", "R25")[k]; title <- c("A. 2018 weightlifting reform", "B. 2025 weightlifting reform (harmonized body mass)")[k]
  l <- c2[reform == Rk]; a <- c3[reform == Rk & sw(estimator, "AIPW, cross-fitted, parametric")][1]
  cells <- c(lapply(1:3, function(i) coef(l$est[i], l$se[i], l$p[i])), list(coef(a$est, a$se)))
  if (k > 1) rows <- c(rows, "\\addlinespace")
  rows <- c(rows, paste0("\\multicolumn{5}{l}{\\textit{", title, "}} \\\\"),
            paste0("Reform cohort & ", paste(sapply(cells, `[`, 1), collapse = " & "), " \\\\"),
            paste0(" & ", paste(sapply(cells, `[`, 2), collapse = " & "), " \\\\"),
            paste0("Observations & ", paste(sapply(1:3, function(i) num(l$n[i], 0)), collapse = " & "), " & ", num(a$n1 + a$n0, 0), " \\\\"),
            paste0("Athletes & ", paste(sapply(1:3, function(i) num(l$athletes[i], 0)), collapse = " & "), " & ", num(l$athletes[1], 0), " \\\\"),
            "New-class fixed effects & No & No & Yes & No \\\\") }
hdr <- c("& (1) & (2) & (3) & (4) \\\\", "& Difference & Linear & Linear & Doubly \\\\", "& in means & probability & probability & robust \\\\",
         "& & model & model & (AIPW) \\\\")
t3_notes <- paste0("The dependent variable equals 100 when the athlete's follow-up body mass is at or below the new lower limit and 0 otherwise. The ",
  "sample holds athletes up to 3\\% of body mass above a new lower limit at baseline who competed again within 120 days, in the reform ",
  "and comparison cohorts. Column (1) regresses the outcome on the reform-cohort indicator alone. Column (2) adds sex, log baseline mass ",
  "and its interaction with sex, masters and junior divisions, the percentile of the best baseline total within sex and old class, its ",
  "square and a missing indicator, log baseline competitions, the distances to the new lower and upper limits and federation indicators. ",
  "Column (3) adds fixed effects for the new class (federation $\\times$ sex $\\times$ new lower limit). Column (4), the main estimate, is the augmented ",
  "inverse-probability-weighted estimate of the average effect on the reform cohort, with the covariates of column (2), logistic outcome ",
  "and cohort models and five-fold cross-fitting by person. In Panel B the 2025 weigh-ins are body mass without the costume (Section~\\ref{sec:measure}); ",
  "the estimates on the masses as recorded are in Table~\\ref{tab:robustness}. Standard errors clustered by person in parentheses. ", STARS)
write_tab("tab3_main", table_tex("tab:main", "Effect of the reforms on moving down to a new limit", "lcccc", hdr, rows, t3_notes),
          c("harmonized/results/c2_ladder.csv", "harmonized/results/c3_estimators.csv"))

# ---------------------------------------------------------------- Table 4: competing again, the joint outcome and the contrast among returners
E5 <- Rt("h05_estimands"); L5 <- Rt("h05_lee"); COLS <- c("R18", "R25", "PL120")
est5 <- function(Rk, key) E5[reform == Rk & sw(estimand, key)][1]
rows <- "\\multicolumn{4}{l}{\\textit{A. All athletes up to 3\\% above a new lower limit, whether or not they competed again}} \\\\"
for (kl in list(c("effect on competing again within", "Competed again within 120 days"),
                c("effect on competing again at or below", "Competed again at or below the new lower limit"))) {
  e <- lapply(COLS, est5, key = kl[1])
  rows <- c(rows, paste0(kl[2], ", reform cohort (\\%) & ", paste(sapply(e, function(x) num(x$y1)), collapse = " & "), " \\\\"),
            paste0("\\quad counterfactual (\\%) & ", paste(sapply(e, function(x) num(x$cf)), collapse = " & "), " \\\\"))
  cc <- lapply(e, function(x) coef(x$est, x$se))
  rows <- c(rows, paste0("\\quad effect (percentage points) & ", paste(sapply(cc, `[`, 1), collapse = " & "), " \\\\"), paste0(" & ", paste(sapply(cc, `[`, 2), collapse = " & "), " \\\\"))
}
e <- lapply(COLS, est5, key = "effect on competing again within")
rows <- c(rows, paste0("Athletes, reform; comparison & ", paste(sapply(e, function(x) paste0(num(x$n1, 0), "; ", num(x$n0, 0))), collapse = " & "), " \\\\"),
          "\\addlinespace", "\\multicolumn{4}{l}{\\textit{B. Athletes who competed again within 120 days}} \\\\")
e <- lapply(COLS, est5, key = "contrast among returners"); cc <- lapply(e, function(x) coef(x$est, x$se))
rows <- c(rows, paste0("Contrast among returners (percentage points) & ", paste(sapply(cc, `[`, 1), collapse = " & "), " \\\\"), paste0(" & ", paste(sapply(cc, `[`, 2), collapse = " & "), " \\\\"))
for (kl in list(c("pooled, unadjusted", "Lee bounds, pooled"), c("cells within federation, sex and distance band", "Lee bounds within federation, sex and distance cells"))) {
  b <- lapply(COLS, function(Rk) L5[reform == Rk & sw(version, kl[1])][1])
  rows <- c(rows, paste0(kl[2], " & ", paste(sapply(b, function(x) ci(x$lo, x$hi, 1)), collapse = " & "), " \\\\"),
            paste0("\\quad share trimmed (\\%) & ", paste(sapply(b, function(x) num(x$trimmed_share)), collapse = " & "), " \\\\"))
}
rows <- c(rows, paste0("Athletes, reform; comparison & ", paste(sapply(e, function(x) paste0(num(x$n1, 0), "; ", num(x$n0, 0))), collapse = " & "), " \\\\"))
hdr <- c("& (1) & (2) & (3) \\\\", "& Weightlifting 2018 & Weightlifting 2025 & Powerlifting 2011 \\\\")
t4_notes <- paste0("Doubly robust estimates with the covariates and the cross-fitting split of column (4) of Table~\\ref{tab:main}, with ",
  "standard errors clustered by person in parentheses. Panel A conditions only on baseline information, so its effects need no assumption about who competes again: ",
  "the effect on competing again and the effect on competing again at or below the new lower limit, among all near athletes of the cohorts. ",
  "Counterfactual: the share implied for the reform cohort without the reform. Panel B: the contrast of the main analysis among athletes who competed again, ",
  "and \\citet{lee2009} bounds on the effect for athletes who would have competed again under either set of limits, obtained by trimming the cohort with the ",
  "higher return rate, pooled or within cells of federation, sex and distance band with weights equal to the reform returners kept after trimming ",
  "\\citep{semenova2025}. Weightlifting 2025: body mass without the costume. Powerlifting excludes athletes next to the kept women's 52 kg limit. ", STARS)
write_tab("tab4_selection", table_tex("tab:selection", "Competing again, the joint outcome and the contrast among athletes who competed again", "p{7.4cm}ccc", hdr, rows, t4_notes,
          size = "\\scriptsize", tabcolsep = "5pt"), c("harmonized/results/h05_estimands.csv", "harmonized/results/h05_lee.csv"))

# ---------------------------------------------------------------- Table 3: class choice and body mass (c5_outcomes)
c5 <- Rt("c5_outcomes")
outs <- c("down", "up_class", "stay", "loss2", "gain2", "dmass", "absd")
groups <- list(c("near the new lower limit (<3% above)", "Up to 3\\% above the new lower limit"),
               c("near the new upper limit (<3% below)", "Up to 3\\% below the new upper limit"), c("all interior athletes", "All athletes"))
rows <- character(0)
for (k in 1:2) { Rk <- c("R18", "R25")[k]; title <- c("A. 2018 weightlifting reform", "B. 2025 weightlifting reform (harmonized body mass)")[k]
  if (k > 1) rows <- c(rows, "\\addlinespace")
  rows <- c(rows, paste0("\\multicolumn{9}{l}{\\textit{", title, "}} \\\\"))
  for (gk in groups) { d <- c5[reform == Rk & sample == gk[1]]; dd <- function(o, c) d[outcome == o][[c]][1]
    cells <- lapply(outs, function(o) coef(dd(o, "est"), dd(o, "se"), dd(o, "p"), 2)); n <- as.integer(dd("down", "n1") + dd("down", "n0"))
    rows <- c(rows, paste0(gk[2], " & ", paste(sapply(cells, `[`, 1), collapse = " & "), " & ", num(n, 0), " \\\\"), paste0(" & ", paste(sapply(cells, `[`, 2), collapse = " & "), " & \\\\")) } }
hdr <- c("& (1) & (2) & (3) & (4) & (5) & (6) & (7) & \\\\", "& Moved & Moved & Stayed & Lost & Gained & Change & Absolute & Athletes \\\\",
         "& down & up & in class & 2\\%+ & 2\\%+ & in mass & change & \\\\", "\\cmidrule(lr){2-6}\\cmidrule(lr){7-8}",
         "& \\multicolumn{5}{c}{Percentage points} & \\multicolumn{2}{c}{Percent of body mass} & \\\\")
t5_notes <- paste0("Each cell is a separate doubly robust estimate of the contrast between the reform cohort and the comparison cohort among athletes ",
  "who competed again within 120 days, with the covariates and estimator of column (4) of Table~\\ref{tab:main}. Moved down: follow-up mass at or ",
  "below the new lower limit; moved up: above the new upper limit; stayed: within the class of the new set that held the baseline mass ",
  "(columns 1--3 partition the athletes). Columns (4) and (5): loss or gain of at least 2\\% of body mass. Columns (6) and (7): change and ",
  "absolute change in body mass between baseline and follow-up, in percent. Standard errors clustered by person in parentheses. ", STARS)
write_tab("tab5_choice", table_tex("tab:choice", "Class choice and body mass on both sides of a new limit", "lcccccccc", hdr, rows, t5_notes,
          size = "\\scriptsize", tabcolsep = "2pt"), c("harmonized/results/c5_outcomes.csv"))

# ---------------------------------------------------------------- Table 6: incentives and heterogeneity
m5 <- Rt("m5_incentives"); r8 <- Rt("r8_subgroup_contrasts"); het <- Rt("het_subgroups"); ht <- Rt("het_tests")
m5c <- function(Rk, split_, level_) { d <- m5[reform == Rk & split == split_ & level == level_]
  if (!nrow(d)) return(c("", "")); cc <- coef(d$est[1], d$se[1], d$p[1]); if (isTRUE(d$ess0[1] < 60)) cc[1] <- paste0(cc[1], "$^{\\dagger}$"); cc }
qtxt <- function(q) if (q < 0.001) "q < 0.001" else paste0("q = ", f2(q, 3))
r8q <- function(Rk, contrast_) { d <- r8[reform == Rk & contrast == contrast_]; if (!nrow(d)) return("")
  paste0("$", f2(d$diff[1]), "$", if (isTRUE(d$ess_min[1] < 60)) "$^{\\dagger}$" else "", " $[", qtxt(d$q_bh[1]), "]$") }
block <- function(title, split_, levels, contrast_ = NULL, clabel = NULL) {
  out <- paste0(title, " & & & \\\\")
  for (lv in levels) { a <- m5c("R18", split_, lv[1]); b <- m5c("R25", split_, lv[1]); out <- c(out, paste0("\\quad ", lv[2], " & ", a[1], " ", a[2], " & ", b[1], " ", b[2], " & \\\\")) }
  if (!is.null(contrast_)) out <- c(out, paste0("\\quad ", clabel, " & ", r8q("R18", contrast_), " & ", r8q("R25", contrast_), " & \\\\"))
  out }
rows <- c("\\multicolumn{4}{l}{\\textit{A. Competitive return to the lighter class}} \\\\",
  block("Competitive level in the old class", "level (percentile of best total in old class)",
        list(c("lower third", "Lower third"), c("middle third", "Middle third"), c("upper third", "Upper third")), "level: upper against lower third", "Upper minus lower"),
  block("Places gained in the lighter class", "places gained by moving to the lighter class",
        list(c("small gain of places", "Small"), c("medium", "Medium"), c("large gain of places", "Large")), "places gained: large against small", "Large minus small"),
  block("Competitions at baseline (United States)", "type of meeting at baseline (United States)",
        list(c("local meets only", "Local only"), c("competed in a national meet", "National")), "United States: national against local competitions", "National minus local"))
ia <- lapply(c("R18", "R25"), m5c, split_ = "single model", level_ = "reform x level (points per 10 percentile points)")
ib <- lapply(c("R18", "R25"), m5c, split_ = "single model", level_ = "reform x places gained (points per 10 percentile points)")
rows <- c(rows, "Single model, per 10 percentile points & & & \\\\",
          paste0("\\quad Reform $\\times$ level & ", ia[[1]][1], " ", ia[[1]][2], " & ", ia[[2]][1], " ", ia[[2]][2], " & \\\\"),
          paste0("\\quad Reform $\\times$ places gained & ", ib[[1]][1], " ", ib[[1]][2], " & ", ib[[2]][1], " ", ib[[2]][2], " & \\\\"),
          "\\addlinespace", "\\multicolumn{4}{l}{\\textit{B. Athlete characteristics}} \\\\")
hc <- function(Rk, dim, grp) { d <- het[reform == Rk & dimension == dim & group == grp]; if (nrow(d)) coef(d$est[1], d$se[1]) else c("", "") }
hq <- function(Rk, dim) { d <- ht[reform == Rk & dimension == dim]; if (nrow(d)) paste0("$[", qtxt(d$q_bh[1]), "]$") else "" }
for (dm in list(list("sex", "Sex", list(c("women", "Women"), c("men", "Men"))),
                list("age group", "Age group", list(c("youth (17 or younger)", "Youth, 17 or younger"), c("junior (under 20)", "Junior, under 20"),
                                                    c("open (senior)", "Open"), c("masters (35 or older)", "Masters, 35 or older"))),
                list("experience", "Experience", list(c("less than 1 year", "Less than 1 year"), c("1 to 3 years", "1 to 3 years"), c("3 years or more", "3 years or more"))),
                list("body mass", "Body mass within sex", list(c("lighter third", "Lighter third"), c("middle third", "Middle third"), c("heavier third", "Heavier third"))))) {
  rows <- c(rows, paste0(dm[[2]], " & & & \\\\"))
  for (gl in dm[[3]]) { a <- hc("R18", dm[[1]], gl[1]); b <- hc("R25", dm[[1]], gl[1]); cc <- hc("pooled", dm[[1]], gl[1])
    rows <- c(rows, paste0("\\quad ", gl[2], " & ", a[1], " ", a[2], " & ", b[1], " ", b[2], " & ", cc[1], " ", cc[2], " \\\\")) }
  rows <- c(rows, paste0("\\quad Test of equality & ", hq("R18", dm[[1]]), " & ", hq("R25", dm[[1]]), " & ", hq("pooled", dm[[1]]), " \\\\"))
}
hdr <- c("& (1) & (2) & (3) \\\\", "& 2018 reform & 2025 reform & Pooled \\\\")
t6_notes <- paste0("Effects on moving down, in percentage points, among athletes up to 3\\% above a new lower limit who competed again within 120 days, ",
  "with standard errors clustered by person in parentheses; 2025 on the harmonized body mass. Panel A: competitive level is the percentile of the athlete's best baseline total within sex and old class; places gained is the ",
  "percentile that the same total would hold among cohort athletes whose baseline mass lies in the lighter class, minus its percentile in ",
  "the athlete's own class (thirds within each reform); the type of competition is classified from the names of the competitions entered ",
  "at baseline. Differences between groups are reported with Benjamini--Hochberg $q$-values across the 11 contrasts of the two reforms. ",
  "The single model is a linear probability model with interactions of the reform cohort with level and places gained. Panel B: estimates ",
  "repeat the cross-fitting over five random splits and report the median; the pooled column combines the two reforms by inverse-variance ",
  "weights; $q$-values come from Wald tests of equality across the groups of each dimension, corrected across the 18 tests of the ",
  "heterogeneity analysis. Youth athletes are those with a record in a youth or under-17 competition in the baseline year. $^{\\dagger}$ The effective size of the weighted comparison group, $(\\sum w)^2/\\sum w^2$, ",
  "is below 60 athletes, so the estimate rests on few comparable athletes. ", STARS)
write_tab("tab6_heterogeneity", table_tex("tab:heterogeneity", "Incentives and heterogeneity of the response", "lccc", hdr, rows, t6_notes,
          size = "\\scriptsize", tabcolsep = "5pt"), c("harmonized/results/m5_incentives.csv", "harmonized/results/r8_subgroup_contrasts.csv",
                                                        "harmonized/results/het_subgroups.csv", "harmonized/results/het_tests.csv"))

# ---------------------------------------------------------------- Table 5: identification and robustness
tb <- Rt("h04_tiebreak"); inf <- Rt("h04_inference"); h3 <- Rt("h03_harmonization_variants"); cl <- Rt("h07_cleaning"); dep <- Rt("h14_samemonths_dependence")
c8 <- Rt("c8_overlap"); r1 <- Rt("r1_design_inference"); r6 <- Rt("r6_event_study_reference"); c7 <- Rt("c7_preannouncement"); h13 <- Rt("h13_rr_preannouncement")
two <- function(a, b, lab) c(paste0(lab, " & ", a[1], " & ", b[1], " \\\\"), paste0(" & ", a[2], " & ", b[2], " \\\\"))
one25 <- function(a, lab) c(paste0(lab, " & & ", a[1], " \\\\"), paste0(" & & ", a[2], " \\\\"))
c3row <- function(Rk, start) { d <- c3[reform == Rk & sw(estimator, start)][1]; coef(d$est, d$se) }
rows <- c("\\multicolumn{3}{l}{\\textit{A. Comparison cohorts and the change of the tie-break rule in 2017}} \\\\",
          two(c3row("R18", "AIPW, cross-fitted, parametric"), c3row("R25", "AIPW, cross-fitted, parametric"), "(1) Main estimate (Table~\\ref{tab:main}, column 4)"))
t17 <- tb[sw(label, "comparison cohort one year earlier")][1]; t17b <- tb[sw(label, "comparison 2017, both baselines")][1]; tpl <- tb[sw(label, "2017 cohort against 2016")][1]
rows <- c(rows, paste0("(2) Comparison cohort of 2017, followed under the same tie-break rule & ", coef(t17$est, t17$se)[1], " & \\\\"), paste0(" & ", coef(t17$est, t17$se)[2], " & \\\\"),
          paste0("(3) As (2), both baselines from 1 January & ", coef(t17b$est, t17b$se)[1], " & \\\\"), paste0(" & ", coef(t17b$est, t17b$se)[2], " & \\\\"),
          paste0("(4) 2017 cohort against 2016 cohort, no reform & ", coef(tpl$est, tpl$se)[1], " & \\\\"), paste0(" & ", coef(tpl$est, tpl$se)[2], " & \\\\"),
          "\\addlinespace", "\\multicolumn{3}{l}{\\textit{B. Same calendar months: federations that had switched against federations that had not}} \\\\")
for (kl in list(c("same months", "(5) Switched against not yet switched"), c("difference in differences", "(6) Difference in differences"),
                c("triple difference", "(7) Triple difference, near minus far"))) {
  a <- dep[as.character(reform) == "2018" & sw(estimator, kl[1])][1]; b <- dep[as.character(reform) == "2025" & sw(estimator, kl[1])][1]
  rows <- c(rows, two(if (kl[1] == "same months") c("--", "") else coef(a$pooled, a$se_bootstrap_dependent), coef(b$pooled, b$se_bootstrap_dependent), kl[2])) }
rows <- c(rows, "\\addlinespace", "\\multicolumn{3}{l}{\\textit{C. Estimators and samples}} \\\\",
          two(c3row("R18", "AIPW, cross-fitted, gradient"), c3row("R25", "AIPW, cross-fitted, gradient"), "(8) Gradient-boosted nuisance models"))
sd_ <- lapply(c(R18 = "R18", R25 = "R25"), function(Rk) c3[reform == Rk & grepl("fold seed", estimator, fixed = TRUE)]$est)
rows <- c(rows, paste0("(9) Range over five cross-fitting splits & $", f2(min(sd_$R18)), "$ to $", f2(max(sd_$R18)), "$ & $", f2(min(sd_$R25)), "$ to $", f2(max(sd_$R25)), "$ \\\\"))
l4 <- lapply(c("R18", "R25"), function(Rk) c2[reform == Rk & sw(spec, "(4)")][1])
rows <- c(rows, two(coef(l4[[1]]$est, l4[[1]]$se, l4[[1]]$p), coef(l4[[2]]$est, l4[[2]]$se, l4[[2]]$p), "(10) Near minus far, cohort effect by federation"))
o8 <- lapply(c("R18", "R25"), function(Rk) c8[reform == Rk & sw(item, "effect on moving down")][1])
rows <- c(rows, two(coef(o8[[1]]$value, o8[[1]]$se), coef(o8[[2]]$value, o8[[2]]$se), "(11) National federations only"))
p7 <- lapply(c("R18", "R25"), function(Rk) c7[reform == Rk & sw(group, "near")][1])
rows <- c(rows, two(coef(p7[[1]]$est, p7[[1]]$se), coef(p7[[2]]$est, p7[[2]]$se), "(12) Cohort, baseline mass and covariates fixed before the announcement"))
for (kl in list(c("without athletes with two weigh-ins", "(13) Without athletes whose weigh-ins 30 days apart differ by over 8\\%"),
                c("without athletes linked", "(14) Without athletes linked across federations"))) {
  a <- cl[reform == "R18" & sw(sample, kl[1])][1]; b <- cl[reform == "R25" & sw(sample, kl[1])][1]
  rows <- c(rows, two(coef(a$est, a$se), coef(b$est, b$se), kl[2])) }
r6p <- function(Rk, ref, grp) r6[reform == Rk & reference == ref & group == grp]$pre_p[1]
e2v <- function(Rk, col) h13[reform == Rk & group == "near minus far"][[col]][1]
rows <- c(rows, "\\addlinespace", "\\multicolumn{3}{l}{\\textit{D. Timing}} \\\\",
          paste0("(15) Pre-announcement coefficients, joint test $p$: near & $", f2(r6p("R18", -2, "near"), 3), "$ & $", f2(r6p("R25", -3, "near"), 3), "$ \\\\"),
          paste0("(16) Pre-announcement coefficients, joint test $p$: near minus far & $", f2(r6p("R18", -2, "near minus far"), 3), "$ & $", f2(r6p("R25", -3, "near minus far"), 3), "$ \\\\"),
          paste0("(17) Breakdown value $\\bar M$, near minus far: identified set; 95\\% CI & $", f2(e2v("R18", "breakdown_identified")), "$; $", f2(e2v("R18", "breakdown_ci")),
                 "$ & $", f2(e2v("R25", "breakdown_identified")), "$; $", f2(e2v("R25", "breakdown_ci")), "$ \\\\"),
          "\\addlinespace", "\\multicolumn{3}{l}{\\textit{E. Inference with few reforms and federations (95\\% intervals)}} \\\\")
infrow <- function(Rk, key) inf[as.character(reform) == Rk & sw(method, key)][1]
a <- infrow("2018", "federation-level"); b <- infrow("2025", "federation-level")
rows <- c(rows, paste0("(18) Federations as draws: random effects, Hartung--Knapp & $", f2(a$est), "$ ", ci(a$lo, a$hi, 1), " & $", f2(b$est), "$ ", ci(b$lo, b$hi, 1), " \\\\"))
x <- lapply(c("2018", "2025"), function(y) r1[as.character(reform) == y & unit == "pooled (ii) federation-level years" & stat == "near"][1])
rows <- c(rows, paste0("(19) Reform year against years without a reform & $", f2(x[[1]]$effect), "$ ", ci(x[[1]]$lo, x[[1]]$hi, 1), " & $", f2(x[[2]]$effect), "$ ", ci(x[[2]]$lo, x[[2]]$hi, 1), " \\\\"))
a <- infrow("2018", "linear model with covariates, clustered"); b <- infrow("2025", "linear model with covariates, clustered")
rows <- c(rows, paste0("(20) Clustered by federation and cohort, $t(G-1)$ & $", f2(a$est), "$ ", ci(a$lo, a$hi, 1), " & $", f2(b$est), "$ ", ci(b$lo, b$hi, 1), " \\\\"))
lo_ <- lapply(c(y18 = "2018", y25 = "2025"), function(y) inf[as.character(reform) == y & sw(method, "leave one federation out")]$est)
rows <- c(rows, paste0("(21) Leaving out one federation, range & $", f2(min(lo_$y18)), "$ to $", f2(max(lo_$y18)), "$ & $", f2(min(lo_$y25)), "$ to $", f2(max(lo_$y25)), "$ \\\\"),
          "\\addlinespace", "\\multicolumn{3}{l}{\\textit{F. Measurement of body mass in 2025}} \\\\")
d <- h3[outcome == "moving down, up to 3% above the new lower limit"]
rec <- d[group == "recorded"][1]; rows <- c(rows, one25(coef(rec$est, rec$se), "(22) Masses as recorded"))
alt <- d[!(group %in% c("recorded", "main")) & !grepl("IWF events only", variant, fixed = TRUE)]
rows <- c(rows, paste0("(23) Range over alternative costumes, adoption dates and censoring & & $", f2(min(alt$est)), "$ to $", f2(max(alt$est)), "$ \\\\"))
iwf <- d[grepl("IWF events only", variant, fixed = TRUE)][1]; rows <- c(rows, one25(coef(iwf$est, iwf$se), "(24) Rules applied at IWF events only"))
hdr <- c("& (1) & (2) \\\\", "& 2018 reform & 2025 reform \\\\")
t8_notes <- paste0("Effects on moving down, in percentage points, among athletes up to 3\\% above a new lower limit (near) who competed again within ",
  "120 days; 2025 on the harmonized body mass except in Panel F. (2)--(4): the 2017 cohort was followed under the tie-break rule of the reform cohort ",
  "(order of lifting) and the 2016 cohort under the old rule (body mass); in (3) neither cohort has a baseline record under the old rule; (4) compares the ",
  "2017 and 2016 cohorts, both assigned the future 2018 limits. (5)--(7): inverse-variance-weighted average of the designs of Supplementary Table {{S:tab:s_samemonths}}, with ",
  "standard errors from a bootstrap over persons that keeps the dependence between designs that share a federation (every 2025 design uses France, both 2018 ",
  "designs use IWF events); (6) nets out the same contrast two years earlier and (7) also nets out athletes 5\\% or more above the new limit; the 2018 ",
  "contrast in (5) is not pooled, because one of its two designs has 43 comparison athletes and its bootstrap is unstable. ",
  "(8) gradient-boosted nuisance models. (10) linear probability model on near and far athletes with a cohort effect for each federation, new-class fixed ",
  "effects and the covariates. (11) without the international events of the IWF. (12) the baseline year ends at the announcement, so cohort membership, baseline mass and covariates come from weigh-ins before it, and the comparison cohort uses the same lag. (13) and (14): ",
  "median over five cross-fitting splits, which gives 22.1 and 26.0 on all near returners, because removing athletes changes the folds. (15) and (16): Wald ",
  "tests of the pre-announcement event-study coefficients. (17) relative-magnitudes restriction of \\citet{rambachan2023} with the reference period before the announcement: largest $\\bar M$, the ratio of the ",
  "change in the violation of parallel trends after the reference to the largest change before it, at which the identified set, or a conservative 95\\% ",
  "projection confidence interval, excludes zero (Supplementary Table {{S:tab:s_rr}}). (18) federation-level effects as draws; (19) the reform year as one draw of the ",
  "year-to-year shocks of years without a reform \\citep{conley2011}; (20) 6 and 10 clusters, unreliable with few treated clusters \\citep{mackinnon2018}. ",
  "(22)--(24): treatments of the costume weigh-in and the 250 g deduction (Supplementary Table {{S:tab:s_harmonization}}); (24) assumes that national ",
  "federations never weighed athletes in the costume, which the records contradict. Standard errors clustered by person in parentheses. ", STARS)
write_tab("tab8_robustness", table_tex("tab:robustness", "Identification, inference and measurement", "p{9.2cm}cc", hdr, rows, t8_notes,
          size = "\\scriptsize", tabcolsep = "4pt", notesize = "\\scriptsize"),
          c("harmonized/results/c3_estimators.csv", "harmonized/results/c2_ladder.csv", "harmonized/results/c7_preannouncement.csv", "harmonized/results/c8_overlap.csv",
            "harmonized/results/r1_design_inference.csv", "harmonized/results/r6_event_study_reference.csv", "harmonized/results/h04_tiebreak.csv",
            "harmonized/results/h14_samemonths_dependence.csv", "harmonized/results/h13_rr_preannouncement.csv", "harmonized/results/h04_inference.csv",
            "harmonized/results/h03_harmonization_variants.csv", "harmonized/results/h07_cleaning.csv"))
writeLines(jsonlite::toJSON(SRC, pretty = TRUE), file.path(OUT, "sources.json"))
message("written: ", paste(sort(names(SRC)), collapse = ", "))
