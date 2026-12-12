# figures_main.R: Figures 1 to 5 of the main text, drawn with base R graphics from the result files of the R replication
# (harmonized/results). The panels, data, labels and colours are those of the figures of the Python branch (harmonized/code/figures.py,
# figure_lib.py and figure3.py); fonts, tick placement and spacing differ slightly. The transfer of the weightlifting models to powerlifting
# (Figure 4, panels b and c) and the prediction intervals and skill scores of the 2026 check (Figure 5, panels a, c and d) come from
# bootstrap refits of the prediction models, which this replication does not repeat: they are read from the archived results of the
# frozen run in thresholds_nhb/tables (pl4_by_distance, pl4_calibration, pl4_transport, v3_aggregates, v1_skill), which the
# harmonization does not change. Font: Liberation Sans (the glyph widths of Arial), or the family in the environment variable WCT_FONT.
# Outputs: harmonized/figures/Figure1.pdf to Figure5.pdf
source("common.R")
FIG <- file.path(HROOT, "figures"); dir.create(FIG, showWarnings = FALSE)
ARCH <- normalizePath(file.path(HROOT, "..", "thresholds_nhb", "tables"))
Rt <- function(f) fread(file.path(RES, paste0(f, ".csv"))); At <- function(f) fread(file.path(ARCH, paste0(f, ".csv")))
FONT <- Sys.getenv("WCT_FONT", "Liberation Sans")
# a UTF-8 character type, so that the en dashes and minus signs of the labels are drawn as such
if (!l10n_info()$`UTF-8`) for (loc in c("C.UTF-8", "en_US.UTF-8", "UTF-8")) if (nzchar(suppressWarnings(Sys.setlocale("LC_CTYPE", loc)))) break
C18 <- "#0072B2"; C25 <- "#D55E00"; C26 <- "#009E73"; CPL <- "#AA4499"; GREY <- "#7a7a7a"; LGREY <- "#c9c9c9"; INK <- "#222222"
LOSE <- "#7B4A12"; GAIN <- "#C9A66B"; RCOL <- c(R18 = C18, R25 = C25); RLAB <- c(R18 = "2018 reform", R25 = "2025 reform")
BL <- c("0-1", "1-2", "2-3", "3-4", "4-5", "5-6", "6-8", "8+"); BX <- 0:7; BTICK <- c("0–1", "1–2", "2–3", "3–4", "4–5", "5–6", "6–8", "8+")
PP <- "percentage points"; TICK <- 7 / 8; SMALL <- 7.5 / 8
LW <- function(pt) pt / 0.75                   # matplotlib line widths (points) in R units (1/96 inch)
MS <- function(pt) (pt + 1) / 3.6              # matplotlib marker diameters (points, plus the 1-point edge) as cex: at 8-point text, pch 16 at cex 1 is 3.6 points wide
alpha <- function(col, a) adjustcolor(col, alpha.f = a)

# ---------------------------------------------------------------- drawing helpers
open_fig <- function(name, w, h) {
  cairo_pdf(file.path(FIG, paste0(name, ".pdf")), width = w, height = h, family = FONT, pointsize = 8)
  par(fig = c(0, 1, 0, 1), mar = c(0, 0, 0, 0), xpd = NA, col = INK, col.axis = INK, fg = INK, lend = 1); plot.new()
}
axes_at <- function(rect, xlim, ylim) {
  par(fig = c(rect[1], rect[1] + rect[3], rect[2], rect[2] + rect[4]), mar = c(0, 0, 0, 0), new = TRUE)
  plot.new(); plot.window(xlim, ylim, xaxs = "i", yaxs = "i")
}
grid_rects <- function(nr, nc, left, right, top, bottom, hspace, wspace) {
  w <- (right - left) / (nc + (nc - 1) * wspace); h <- (top - bottom) / (nr + (nr - 1) * hspace)
  lapply(seq_len(nr), function(i) lapply(seq_len(nc), function(j) c(left + (j - 1) * w * (1 + wspace), top - i * h - (i - 1) * h * hspace, w, h)))
}
fx <- function(f) { u <- par("usr"); u[1] + f * (u[2] - u[1]) }
fy <- function(f) { u <- par("usr"); u[3] + f * (u[4] - u[3]) }
pt_y <- function(pt) { u <- par("usr"); pt / 72 / par("pin")[2] * (u[4] - u[3]) }
pt_x <- function(pt) { u <- par("usr"); pt / 72 / par("pin")[1] * (u[2] - u[1]) }
frame_open <- function() { u <- par("usr"); segments(u[1], u[3], u[2], u[3], lwd = LW(0.8)); segments(u[1], u[3], u[1], u[4], lwd = LW(0.8)) }
ticks <- function(side, at, labels = at, ...) axis(side, at = at, labels = labels, lwd = 0, lwd.ticks = LW(0.8), tcl = -0.3, mgp = c(0, 0.3, 0),
                                                 cex.axis = TICK, las = 1, gap.axis = -1, ...)
# axis titles: base is the line of the line of text nearest the axis; further lines of a title stack away from it
nl <- function(s) lengths(regmatches(s, gregexpr("\n", s)))
xlab <- function(s, base = 1.35) mtext(s, side = 1, line = base + nl(s), cex = 1)
ylab <- function(s, base = 1.9) mtext(s, side = 2, line = base + nl(s), cex = 1)
title_left <- function(s, x = 0, pad = 5) text(fx(x), par("usr")[4] + pt_y(pad), s, adj = c(0, 0), cex = 1)
letter <- function(l, dx = -0.18, dy = 1.02) text(fx(dx), fy(dy), l, adj = c(0, 0), font = 2, cex = 9 / 8)
eb <- function(x, y, se, col, pch = 16, lty = 1, off = 0, ms = 3.5, lw = 1.1) {
  x <- x + off; ok <- !is.na(y)
  if (!is.null(lty)) lines(x[ok], y[ok], col = col, lwd = LW(lw), lty = lty)
  segments(x[ok], (y - 1.96 * se)[ok], x[ok], (y + 1.96 * se)[ok], col = col, lwd = LW(0.9)); points(x[ok], y[ok], pch = pch, col = col, cex = MS(ms))
}
arrow_f <- function(x0, y0, x1, y1, col, lw, head = 6) {
  segments(x0, y0, x1 - sign(x1 - x0) * pt_x(head * 0.8), y1, col = col, lwd = LW(lw))
  polygon(c(x1, x1 - sign(x1 - x0) * pt_x(head), x1 - sign(x1 - x0) * pt_x(head)), c(y1, y1 + pt_y(head * 0.3), y1 - pt_y(head * 0.3)), col = col, border = NA)
}
legend_at <- function(x, y, ..., xjust = 0, yjust = 1, x.intersp = 0.6) legend(x, y, ..., bty = "n", cex = SMALL, xjust = xjust, yjust = yjust, seg.len = 1.8, x.intersp = x.intersp, y.intersp = 1.05)
lims <- function(v, pad = 0.05) { r <- range(v, na.rm = TRUE); r + c(-1, 1) * pad * diff(r) }
num0 <- function(x) sprintf("%.0f", x)

# ---------------------------------------------------------------- Figure 1: design of the study
fig1 <- function() {
  r6 <- Rt("r6_event_study_reference")
  open_fig("Figure1", 7.2, 4.68)
  axes_at(c(0.03, 0.61, 0.945, 0.31), c(53.3, 84.7), c(-0.95, 1.4))
  rect(67, -0.5, 73, 0, col = "#ededed", border = NA); text(70, -0.25, "new 73 kg class", col = GREY)
  arrow_f(58.6, 0, 84.6, 0, INK, 0.9, head = 6); text(84.6, 0.07, "body mass", adj = c(1, 0), col = GREY)
  for (L in c(62, 69, 77)) { segments(L, 0, L, 0.95, col = GREY, lty = "32", lwd = LW(1.0)); text(L, 1.0, paste(L, "kg"), adj = c(0.5, 0), col = GREY) }
  for (L in c(61, 67, 73, 81)) { segments(L, -0.5, L, 0, col = INK, lwd = LW(1.6)); text(L, -0.57, paste(L, "kg"), adj = c(0.5, 1), col = INK) }
  segments(53.5, 1.07, 54.6, 1.07, col = GREY, lty = "32", lwd = LW(1.0)); text(54.9, 1.07, "limits until 2018", adj = c(0, 0.5), col = GREY)
  segments(53.5, -0.64, 54.6, -0.64, col = INK, lwd = LW(1.6)); text(54.9, -0.64, "limits from 2018", adj = c(0, 0.5), col = INK)
  for (a in list(list(68.5, 67.0, LOSE, "A", "−1.5 kg", 1, -0.3), list(71.5, 73.0, GAIN, "B", "+1.5 kg", 0, 0.3))) {
    arrow_f(a[[1]], 0.36, a[[2]], 0.36, a[[3]], 1.6, head = 7); points(a[[1]], 0.36, pch = 21, bg = a[[3]], col = INK, cex = MS(5.5), lwd = LW(0.5))
    text(a[[1]], 0.53, a[[4]], adj = c(0.5, 0), font = 2); text(a[[2]] + a[[7]], 0.36, a[[5]], adj = c(a[[6]], 0.5)) }
  title_left("A reform moves the class limits"); letter("a", -0.022, 1.05)
  axes_at(c(0.03, 0.0694, 0.37, 0.4594), c(0, 1), c(0, 1))
  rows <- list(c("2011", "Powerlifting", "Cross-sport replication", CPL), c("2018", "Weightlifting", "Quasi-experimental analysis\nand model development", C18),
               c("2025", "Weightlifting", "Quasi-experimental analysis\nand model development", C25), c("2026", "Weightlifting", "Out-of-sample validation", C26))
  ys <- c(0.92, 0.66, 0.40, 0.14); segments(0.035, ys[4], 0.035, ys[1], col = LGREY, lwd = LW(1))
  for (i in 1:4) { points(0.035, ys[i], pch = 16, col = rows[[i]][4], cex = MS(6)); text(0.09, ys[i], paste0(rows[[i]][1], "  ", rows[[i]][2]), adj = c(0, 0.5), col = rows[[i]][4], font = 2)
    text(0.09, ys[i] - 0.065, rows[[i]][3], adj = c(0, 1), col = INK) }
  title_left("Reforms analyzed"); letter("b", -0.06, 1.035)
  axes_at(c(0.6, 0.1175, 0.375, 0.4006), c(-25, 5), c(-9, 40))
  rect(-8.6, -9, 0, 40, col = alpha(LGREY, 0.28), border = NA); text(-4.3, 39.0, "announced in\nthis window", col = GREY, adj = c(0.5, 1))
  abline(h = 0, col = LGREY, lwd = LW(0.7), xpd = FALSE); segments(0, -9, 0, 40, col = GREY, lwd = LW(0.7), lty = "22"); text(0.6, 3.2, "switch", col = GREY, adj = c(0, 0))
  for (z in list(c("R18", -2, -0.35), c("R25", -3, 0.35))) {
    d <- rbind(r6[reform == z[1] & reference == as.numeric(z[2]) & group == "near", .(period, est, se)], data.table(period = as.numeric(z[2]), est = 0, se = 0))[order(period)]
    eb(d$period * 4 + 2, d$est, d$se, RCOL[[z[1]]], off = as.numeric(z[3])) }
  frame_open(); ticks(1, c(-24, -20, -16, -12, -8, -4, 0, 4), c("−24", "−20", "−16", "−12", "−8", "−4", "0", "4")); ticks(2, c(0, 10, 20, 30, 40))
  xlab("Months from the switch"); ylab(paste0("Reform minus comparison cohort,\nweigh-ins at or under the\nnew limit (", PP, ")"), 1.5)
  legend_at(fx(0.02), fy(0.98), legend = RLAB, col = c(C18, C25), lwd = LW(1.1), pch = 16, pt.cex = MS(3.5))
  title_left("Small differences before the announcement,\na step at the switch"); letter("c", -0.33, 1.105)
  dev.off()
}

# ---------------------------------------------------------------- Figure 2: body-mass response to the 2018 and 2025 reforms
fig2 <- function() {
  c4 <- Rt("c4_distance"); m1 <- Rt("m1_asymmetry"); m4 <- Rt("m4_surface"); pl2 <- Rt("pl2_distance"); m6 <- Rt("m6_reorganisation")
  open_fig("Figure2", 7.2, 5.6); G <- grid_rects(2, 2, 0.095, 0.975, 0.94, 0.085, 0.52, 0.34)
  bybin <- function(d, key = "group") d[match(BL, d[[key]])]
  axes_at(G[[1]][[1]], c(-0.5, 7.5), c(-8, 53))
  abline(h = 0, col = LGREY, lwd = LW(0.7), xpd = FALSE)
  for (z in list(c("R18", -0.15), c("R25", 0))) { d <- bybin(c4[reform == z[1] & outcome == "down"]); eb(BX, d$est, d$se, RCOL[[z[1]]], off = as.numeric(z[2])) }
  d <- bybin(pl2[horizon == 120], "bin"); eb(BX, d$est, d$se, CPL, pch = 15, off = 0.15)
  frame_open(); ticks(1, BX, BTICK); ticks(2, c(0, 10, 20, 30, 40, 50)); xlab("Distance over the new limit below (% of body mass)"); ylab(paste0("Effect on moving down\n(", PP, ")"), 1.6)
  legend_at(fx(0.99), fy(0.99), legend = c("weightlifting 2018", "weightlifting 2025", "powerlifting 2011"), col = c(C18, C25, CPL), lwd = LW(1.1), pch = c(16, 16, 15), pt.cex = MS(3.5), xjust = 1)
  title_left("Athletes just over a new limit move down a class"); letter("a")
  axes_at(G[[1]][[2]], c(-0.5, 7.5), c(-12, 72)); o <- "within 1 kg of the limit, admissible side"
  abline(h = 0, col = LGREY, lwd = LW(0.7), xpd = FALSE)
  for (z in list(c("R18", -0.12), c("R25", 0.12))) for (s in list(list("limit below (requires losing mass)", 1, 16, -0.04), list("limit above (requires gaining mass)", "42", 17, 0.04))) {
    d <- bybin(m1[reform == z[1] & outcome == o & side == s[[1]]], "bin"); ok <- !is.na(d$ess0) & d$ess0 >= 60
    eb(BX[ok], d$est[ok], d$se[ok], RCOL[[z[1]]], pch = s[[3]], lty = s[[2]], off = as.numeric(z[2]) + s[[4]]) }
  frame_open(); ticks(1, BX, BTICK); ticks(2, seq(-10, 70, 10), c("−10", seq(0, 70, 10))); xlab("Distance to the new limit (% of body mass)")
  ylab(paste0("Effect on weighing in within\n1 kg under the limit\n(", PP, ")"), 2.0)
  legend_at(fx(0.99), fy(0.99), legend = c("2018", "2025", "athletes over the limit (must lose mass)", "athletes under the limit (must gain mass)"),
            col = c(C18, C25, GREY, GREY), lwd = LW(1.1), lty = c("solid", "solid", "solid", "42"), pch = c(16, 16, 16, 17), pt.cex = MS(3.5), xjust = 1)
  title_left("Ending just under a new limit, from either side"); letter("b", -0.27)
  axes_at(G[[2]][[1]], c(-0.5, 3.5), c(-0.5, 3.5)); Gb <- c("0-2", "2-4", "4-6", "6+"); d <- m4[reform == "both" & outcome == "down"]
  ramp <- colorRamp(c("#FFFFE5", "#FFF7BC", "#FEE391", "#FEC44F", "#FE9929", "#EC7014", "#CC4C02", "#993404", "#662506"))
  for (i in 1:4) for (j in 1:4) { v <- d[dL == Gb[i] & dU == Gb[j]]$est; v <- if (length(v)) v[1] else NA
    col <- if (is.na(v)) "#efefef" else rgb(ramp(min(max(v / 35, 0), 1)), maxColorValue = 255)
    rect(j - 1.5, i - 1.5, j - 0.5, i - 0.5, col = col, border = NA)
    text(j - 1, i - 1, if (is.na(v)) "too few" else num0(v), col = if (is.na(v)) GREY else if (v > 22) "white" else INK) }
  GT <- c("0–2", "2–4", "4–6", "6+"); axis(1, 0:3, GT, lwd = 0, tcl = 0, mgp = c(0, 0.3, 0), cex.axis = TICK); axis(2, 0:3, GT, lwd = 0, tcl = 0, mgp = c(0, 0.3, 0), cex.axis = TICK, las = 1)
  xlab("Distance under the limit above (% of body mass)"); ylab("Distance over the limit below\n(% of body mass)", 2.1)
  title_left(paste0("Effect on moving down by the two\ndistances (", PP, ")")); letter("c", -0.18, 1.1)
  axes_at(G[[2]][[2]], c(8, 44), c(-5.45, 2.6)); y <- 0; yt <- c(); yl <- c()
  for (key in c("lost 2% or more", "gained 2% or more")) {
    text(8.6, y + 0.62, key, adj = c(0, 0.5), font = 3)
    for (R in c("R18", "R25")) { r <- m6[reform == R & outcome == key][1]
      segments(r$y0, y, r$y1, y, col = RCOL[[R]], lwd = LW(1.4)); points(r$y0, y, pch = 21, bg = "white", col = RCOL[[R]], cex = MS(5)); points(r$y1, y, pch = 16, col = RCOL[[R]], cex = MS(5))
      text(r$y1 + 1.0, y, num0(r$y1), adj = c(0, 0.5), col = RCOL[[R]]); text(r$y0 - 1.0, y, num0(r$y0), adj = c(1, 0.5), col = RCOL[[R]])
      yt <- c(yt, y); yl <- c(yl, substr(RLAB[[R]], 1, 4)); y <- y - 1 }
    y <- y - 0.9 }
  frame_open(); ticks(1, seq(10, 40, 5)); axis(2, yt, yl, lwd = 0, tcl = 0, mgp = c(0, 0.3, 0), cex.axis = TICK, las = 1); xlab("Athletes (%)")
  legend_at(fx(0.99), fy(0.99), legend = c("comparison cohort (two years earlier)", "reform cohort"), pch = c(21, 16), pt.bg = "white", col = INK, pt.cex = MS(5), xjust = 1, x.intersp = 1.1)
  title_left("Athletes who changed mass by 2% or more"); letter("d", -0.16)
  dev.off()
}

# ---------------------------------------------------------------- Figure 3: bunching at removed, created and kept limits
fig3 <- function() {
  Q <- Rt("h06_bunching_quarters"); B <- Rt("h06_bunching"); COL <- c(new = "#1f78b4", removed = "#7f7f7f", retained = "#d95f02")
  open_fig("Figure3", 7.2, 5.0)
  for (p in list(list(c(0.085, 0.60, 0.39, 0.33), "2018 weightlifting", "recorded", "a", 7, "2018 reform"),
                 list(c(0.585, 0.60, 0.39, 0.33), "2025 weightlifting", "harmonised", "b", 3, "2025 reform (harmonized masses)"))) {
    dd <- Q[reform == p[[2]] & basis == p[[3]] & limits %in% c("removed", "new") & quarter >= -8 & quarter <= p[[5]]]
    axes_at(p[[1]], c(-8.6, p[[5]] + 0.6), lims(c(dd$lo, dd$hi, 0)))
    abline(h = 0, col = "#bbbbbb", lwd = LW(0.7), xpd = FALSE); u <- par("usr"); segments(-0.5, u[3], -0.5, u[4], col = "#555555", lwd = LW(0.6), lty = "32")
    for (z in list(c("removed", -0.12), c("new", 0.12))) { d <- dd[limits == z[1]][order(quarter)]
      segments(d$quarter + as.numeric(z[2]), d$lo, d$quarter + as.numeric(z[2]), d$hi, col = COL[[z[1]]], lwd = LW(0.8)); points(d$quarter + as.numeric(z[2]), d$b, pch = 16, col = COL[[z[1]]], cex = MS(2.8)) }
    frame_open(); ticks(1, seq(-8, p[[5]], 2), sub("^-", "−", seq(-8, p[[5]], 2))); yt <- pretty(par("usr")[3:4]); yt <- yt[yt >= par("usr")[3] & yt <= par("usr")[4]]
    ticks(2, yt, sub("^-", "−", format(yt, trim = TRUE))); xlab("Quarter from the switch"); title_left(p[[6]]); text(fx(-0.17), fy(1.07), p[[4]], adj = c(0, 0), font = 2, cex = 9 / 8)
    if (p[[4]] == "a") { ylab("Excess mass under the limits\n(share of the counterfactual)", 1.3)
      legend_at(fx(0.0), fy(1.0), legend = c("limits removed", "limits created"), pch = 16, col = COL[c("removed", "new")], pt.cex = MS(2.8)) }
  }
  rows <- list()
  for (gn in list(c("2026 weightlifting", "WL 2026"), c("2011 powerlifting (IPF affiliates)", "PL 2011"), c("2011 powerlifting, USA Powerlifting (old classes kept)", "USAPL 2011")))
    for (typ in if (gn[2] == "USAPL 2011") c("removed", "new") else c("removed", "new", "retained")) for (per in c("before", "after")) {
      d <- B[reform == gn[1] & basis == "recorded" & limits == typ & startsWith(period, per) & !grepl(",", period, fixed = TRUE)]
      if (nrow(d)) rows[[length(rows) + 1]] <- data.table(group = gn[2], limits = typ, period = per, b = d$b[1], lo = d$lo[1], hi = d$hi[1]) }
  R <- rbindlist(rows)
  LAB <- c("WL 2026|removed" = "Weightlifting 2026, limits removed", "WL 2026|new" = "Weightlifting 2026, limits created", "WL 2026|retained" = "Weightlifting 2026, limits kept",
           "PL 2011|removed" = "Powerlifting 2011, limits removed", "PL 2011|new" = "Powerlifting 2011, limits created", "PL 2011|retained" = "Powerlifting 2011, limit kept (women's 52 kg)",
           "USAPL 2011|removed" = "USA Powerlifting 2011, old limits (still in force)", "USAPL 2011|new" = "USA Powerlifting 2011, new limits (not adopted)")
  y <- 0; pos <- list()
  for (gname in c("WL 2026", "PL 2011", "USAPL 2011")) { for (typ in c("removed", "new", "retained")) if (nrow(R[group == gname & limits == typ])) { pos[[paste(gname, typ, sep = "|")]] <- y; y <- y - 1 }; y <- y - 0.5 }
  axes_at(c(0.31, 0.085, 0.665, 0.37), lims(c(R$lo, R$hi, 0)), c(y + 0.9, 0.6))
  u <- par("usr"); segments(0, u[3], 0, u[4], col = "#bbbbbb", lwd = LW(0.7))
  for (k in names(pos)) { gt <- strsplit(k, "|", fixed = TRUE)[[1]]; d <- R[group == gt[1] & limits == gt[2]]
    col <- if (gt[2] == "retained" || (gt[1] == "USAPL 2011" && gt[2] == "removed")) COL[["retained"]] else COL[[gt[2]]]
    for (z in list(c("before", 0.16, 21), c("after", -0.16, 15))) { e <- d[period == z[1]][1]; yy <- pos[[k]] + as.numeric(z[2])
      segments(e$lo, yy, e$hi, yy, col = col, lwd = LW(0.8)); points(e$b, yy, pch = as.numeric(z[3]), col = col, bg = "white", cex = MS(3.0)) } }
  frame_open(); xt <- pretty(u[1:2]); xt <- xt[xt >= u[1] & xt <= u[2]]; ticks(1, xt, sub("^-", "−", format(xt, nsmall = 1, trim = TRUE)))
  axis(2, unlist(pos), LAB[names(pos)], lwd = 0, lwd.ticks = LW(0.8), tcl = -0.3, mgp = c(0, 0.3, 0), cex.axis = TICK, las = 1)
  xlab("Excess mass under the limits (share of the counterfactual)"); title_left("Limits that a reform kept, or a federation did not adopt")
  text(fx(-0.43), fy(1.05), "c", adj = c(0, 0), font = 2, cex = 9 / 8)
  legend_at(fx(1), fy(1), legend = c("four quarters before the switch", "after the switch"), pch = c(21, 15), col = "#444444", pt.bg = "white", pt.cex = MS(3), xjust = 1)
  dev.off()
}

# ---------------------------------------------------------------- Figure 4: the 2011 powerlifting reform
fig4 <- function() {
  pl1 <- Rt("pl1_estimates"); pdd <- At("pl4_by_distance"); pc <- At("pl4_calibration"); pt <- At("pl4_transport")
  open_fig("Figure4", 7.2, 3.1)
  axes_at(c(0.215, 0.235, 0.155, 0.6), c(-15, 45), c(-3.5, 0.5))
  rows <- list(c("Reform cohort against\ntwo years earlier", "reform cohort against two years earlier", CPL), c("Adopters against USA\nPowerlifting, same months", "same months", CPL),
               c("USA Powerlifting,\nold classes kept", "USA Powerlifting", GREY), c("Year without a reform:\n2010 against 2008", "placebo", GREY))
  u <- par("usr"); segments(0, u[3], 0, u[4], col = LGREY, lwd = LW(0.8))
  for (i in 1:4) { r <- pl1[startsWith(design, rows[[i]][2]) & horizon == 120 & group == "near (<3%)" & outcome == "down"][1]
    segments(r$est - 1.96 * r$se, 1 - i, r$est + 1.96 * r$se, 1 - i, col = rows[[i]][3], lwd = LW(1.1)); points(r$est, 1 - i, pch = 15, col = rows[[i]][3], cex = MS(4)) }
  segments(u[1], u[3], u[2], u[3], lwd = LW(0.8)); ticks(1, c(0, 20, 40)); axis(2, c(0, -1, -2, -3), sapply(rows, `[`, 1), lwd = 0, tcl = 0, mgp = c(0, 0.3, 0), cex.axis = TICK, las = 1)
  xlab(paste0("Effect on moving down,\nathletes within 3% over the\nnew limit (", PP, ")"), 1.35); title_left("The 2011 reform in powerlifting", x = -1.05); letter("a", -1.17, 1.06)
  axes_at(c(0.46, 0.235, 0.26, 0.6), c(-0.4, 7.4), c(-2, 76)); d <- pdd[horizon == 120 & target == "down"][match(BL, bin)]; se <- sqrt(d$observed * (100 - d$observed) / d$n)
  lines(BX, d$predicted, col = CPL, lwd = LW(1.4)); lines(BX, d$no_response, col = GREY, lwd = LW(1.1), lty = "42"); eb(BX, d$observed, se, INK, lty = NULL, ms = 3.6)
  frame_open(); ticks(1, BX, BTICK); ticks(2, seq(0, 70, 10)); xlab("Distance over the new limit below\n(% of body mass)", 1.35); ylab("Athletes who moved down (%)", 1.6)
  legend_at(fx(0.99), fy(0.99), legend = c("weightlifting model", "no-response benchmark", "observed"), col = c(CPL, GREY, INK), lwd = LW(c(1.4, 1.1, 0.9)), lty = c("solid", "42", "solid"),
            pch = c(NA, NA, 16), pt.cex = MS(3.6), xjust = 1)
  title_left("Weightlifting model applied\nwithout refitting"); letter("b", -0.3, 1.16)
  axes_at(c(0.805, 0.235, 0.17, 0.6), c(-3, 72), c(-3, 72)); d <- pc[horizon == 120 & target == "down"]; se <- sqrt(d$obs * (1 - d$obs) / d$n)
  segments(0, 0, 70, 70, col = LGREY, lwd = LW(0.8)); eb(100 * d$pred, 100 * d$obs, 100 * se, CPL, lty = NULL, ms = 3.8)
  m <- pt[horizon == 120 & target == "down" & scope == "all" & model == "selected"][1]
  text(69, 0, sprintf("AUC %.2f\nslope %.2f", m$auc, m$cal_slope), adj = c(1, 0))
  frame_open(); ticks(1, c(0, 20, 40, 60)); ticks(2, c(0, 20, 40, 60)); xlab("Predicted probability, by\ntenth of athletes (%)", 1.35); ylab("Observed share (%)", 1.5)
  title_left("Predicted against\nobserved"); letter("c", -0.42, 1.16)
  dev.off()
}

# ---------------------------------------------------------------- Figure 5: check of the predictions on the 2026 reform
fig5 <- function() {
  v3 <- At("v3_aggregates"); v2 <- Rt("v2_calibration"); v1b <- At("v1_skill"); v1 <- Rt("v1_metrics")
  open_fig("Figure5", 7.2, 5.8); G <- grid_rects(2, 2, 0.09, 0.975, 0.94, 0.085, 0.5, 0.38)
  axes_at(G[[1]][[1]], c(-0.4, 7.4), c(-2, 92)); d0 <- v3[target == "down"]
  for (z in list(c("distance bin, limit new", C26, -0.08), c("distance bin, limit unchanged", INK, 0.08))) {
    d <- d0[kind == z[1]][match(BL, group)]; se <- sqrt(d$observed * (100 - d$observed) / d$n); x <- BX + as.numeric(z[3])
    polygon(c(x, rev(x)), c(d$pi_lo, rev(d$pi_hi)), col = alpha(z[2], 0.13), border = NA); lines(x, d$predicted, col = z[2], lwd = LW(1.3))
    lines(x, d$no_response, col = alpha(z[2], 0.75), lwd = LW(1.0), lty = "42"); eb(BX, d$observed, se, z[2], lty = NULL, off = as.numeric(z[3]), ms = 3.8) }
  frame_open(); ticks(1, BX, BTICK); ticks(2, seq(0, 80, 20)); xlab("Distance over the limit below (% of body mass)"); ylab("Athletes who moved down (%)", 1.6)
  legend_at(fx(0.99), fy(0.99), legend = c("observed, limit below moved", "observed, limit below kept", "prediction", "95% prediction interval", "no-response benchmark"),
            col = c(C26, INK, GREY, alpha(GREY, 0.25), GREY), lwd = c(0, 0, LW(1.3), 0, LW(1.0)), lty = c("blank", "blank", "solid", "blank", "42"),
            pch = c(16, 16, NA, 15, NA), pt.cex = c(MS(3.8), MS(3.8), NA, 2.2, NA), xjust = 1)
  title_left("2026: predicted and observed moves down"); letter("a")
  axes_at(G[[1]][[2]], c(-2, 80), c(-2, 80)); d <- v2[target == "down" & model == "selected"]; dn <- v2[target == "down" & model == "no response"]
  segments(0, 0, 80, 80, col = LGREY, lwd = LW(0.8)); text(50, 54.5, "perfect agreement", col = GREY, srt = 38, adj = c(0.5, 0))
  eb(100 * dn$pred, 100 * dn$obs, 100 * dn$se, GREY, pch = 15, lty = NULL, ms = 3.2); eb(100 * d$pred, 100 * d$obs, 100 * d$se, C26, lty = NULL, ms = 4)
  m <- v1[target == "down" & scope == "all federations" & model == "selected"][1]
  text(78, 2, sprintf("AUC %.2f\ncalibration slope %.2f\nobserved minus predicted %+.1f points", m$auc, m$cal_slope, m$citl), adj = c(1, 0))
  frame_open(); ticks(1, seq(0, 80, 10)); ticks(2, seq(0, 80, 10)); xlab("Mean predicted probability, by tenth of athletes (%)"); ylab("Observed share (%)", 1.6)
  legend_at(fx(0.01), fy(0.99), legend = c("no-response benchmark", "selected model"), col = c(GREY, C26), pch = c(15, 16), pt.cex = MS(c(3.2, 4)))
  title_left("Predicted probabilities against observed shares"); letter("b")
  d <- d0[kind == "federation"][match(c("US", "IWF", "AUS", "UK", "CH", "IRE"), group)]; x <- 0:5; se <- sqrt(d$observed * (100 - d$observed) / d$n)
  axes_at(G[[2]][[1]], c(-0.6, 5.6), c(0, max(60, max(d$pi_hi) + 32)))
  rect(x - 0.275, 0, x + 0.275, d$predicted, col = alpha(C26, 0.3), border = NA); segments(x, d$pi_lo, x, d$pi_hi, col = alpha(C26, 0.3), lwd = LW(5))
  eb(x, d$observed, se, INK, lty = NULL, ms = 4); segments(x - pt_x(7), d$no_response, x + pt_x(7), d$no_response, col = GREY, lwd = LW(1.6))
  frame_open(); ticks(2, seq(0, 60, 10))
  axis(1, x, paste0(c("United\nStates", "Inter-\nnational", "Australia\n", "United\nKingdom", "Switzer-\nland*", "Ireland*\n"), "\n", formatC(d$n, format = "d", big.mark = ",")),
       lwd = 0, lwd.ticks = LW(0.8), tcl = -0.3, mgp = c(0, 0.3, 0), cex.axis = TICK, padj = 1, gap.axis = -1)
  ylab("Athletes who moved down (%)", 1.6)
  legend_at(fx(0.01), fy(0.99), legend = c("95% prediction interval", "no-response benchmark", "prediction", "observed"), col = c(alpha(C26, 0.3), GREY, alpha(C26, 0.3), INK),
            pch = c(15, NA, 15, 16), lwd = c(0, LW(1.6), 0, 0), lty = c("blank", "solid", "blank", "blank"), pt.cex = c(2.2, NA, 2.2, MS(4)), ncol = 2)
  title_left("By federation (*no training data)"); letter("c")
  TL <- c(down = "moved down", loss2 = "lost 2% or more", at_lo = "just under limit below", up_class = "moved up", gain2 = "gained 2% or more", at_up = "just under limit above")
  axes_at(G[[2]][[2]], c(-3, 33), c(-3.9, 5.6)); y <- rev(seq_along(TL) - 1)
  u <- par("usr"); segments(0, u[3], 0, u[4], col = LGREY, lwd = LW(0.8))
  d <- v1b[against == "no response"][match(names(TL), target)]
  segments(100 * d$skill_lo, y + 0.22, 100 * d$skill_hi, y + 0.22, col = C26, lwd = LW(1.1)); points(100 * d$skill, y + 0.22, pch = 16, col = C26, cex = MS(4))
  db <- v1b[against == "base rate"][match(names(TL), target)]; points(100 * db$skill, y, pch = 18, col = GREY, cex = MS(3.2) * 1.3)
  dd <- v1b[against == "distance only"][match(names(TL), target)]; points(100 * dd$skill, y - 0.22, pch = 17, col = INK, cex = MS(3.6))
  frame_open(); ticks(1, seq(0, 30, 5)); axis(2, y, TL, lwd = 0, tcl = 0, mgp = c(0, 0.3, 0), cex.axis = TICK, las = 1)
  xlab("Squared error removed by the selected model (%)")
  legend_at(fx(0.99), fy(0.01), legend = c("base rate", "distance-only model", "no-response benchmark"), col = c(GREY, INK, C26), pch = c(18, 17, 16), pt.cex = MS(c(4.2, 3.6, 4)),
            title = "relative to", title.adj = 0, xjust = 1, yjust = 0)
  title_left("Skill for six outcomes"); letter("d", -0.42)
  dev.off()
}

which <- if (length(commandArgs(TRUE))) as.integer(commandArgs(TRUE)) else 1:5          # e.g. Rscript figures_main.R 1 2
for (k in which) list(fig1, fig2, fig3, fig4, fig5)[[k]]()
message("written: ", paste(sprintf("Figure%d.pdf", which), collapse = ", "))
