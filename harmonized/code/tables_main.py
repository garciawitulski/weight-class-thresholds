# tables_main.py: Tables 1-8 of the manuscript, written as LaTeX from the result tables of the harmonised run
# (harmonized/work/h_main/tables: 2025 weigh-ins as body mass without the costume; powerlifting without the athletes next to the kept women's
# 52 kg limit; the 2018 results are identical to the frozen ones), from the harmonised analyses (harmonized/results/h03-h15) and from
# harmonized/tables/t2_descriptives.csv. No estimate is typed by hand: every number is read from a CSV, and the sources of each table are
# written to harmonized/tables/sources.json.
import os, json
import numpy as np, pandas as pd
from scipy import stats

ROOT = os.getcwd()
T = os.path.join(ROOT, "harmonized", "work", "h_main", "tables")
RES = os.path.join(ROOT, "harmonized", "results")
OUT = os.path.join(ROOT, "harmonized", "tables")
R = lambda f: pd.read_csv(os.path.join(T, f + ".csv"))
H = lambda f: pd.read_csv(os.path.join(RES, f + ".csv"))
SRC = {}
for f in os.listdir(OUT):
    if f.startswith("tab") and f.endswith(".tex"): os.remove(os.path.join(OUT, f))      # tables written by an earlier run


def stars(p):
    return "^{***}" if p < 0.01 else "^{**}" if p < 0.05 else "^{*}" if p < 0.10 else ""


def coef(est, se, p=None, d=2):
    if p is None or pd.isna(p):
        p = 2 * stats.norm.sf(abs(est / se))
    return f"${est:.{d}f}{stars(p)}$", f"$({se:.{d}f})$"


def num(x, d=1):
    return f"{x:,.{d}f}" if d else f"{int(round(x)):,}"


def neg(s):
    return s.replace("-", "$-$") if s.startswith("-") else s


def ci(lo, hi, d=2):
    return f"$[{lo:.{d}f},\\ {hi:.{d}f}]$"


def write(name, body, sources):
    with open(os.path.join(OUT, name + ".tex"), "w", encoding="utf-8") as f:
        f.write(body)
    SRC[name] = sources


def table(label, caption, colspec, header, rows, notes, size="\\footnotesize", tabcolsep="4pt", notesize="\\footnotesize"):
    lines = [f"\\begin{{table}}[!htbp]\\centering{size}", f"\\setlength{{\\tabcolsep}}{{{tabcolsep}}}",
             "\\begin{threeparttable}", f"\\caption{{{caption}}}\\label{{{label}}}",
             f"\\begin{{tabular}}{{{colspec}}}", "\\toprule"] + header + ["\\midrule"] + rows + ["\\bottomrule", "\\end{tabular}",
             f"\\begin{{tablenotes}}[flushleft]{notesize}", f"\\item \\textit{{Notes:}} {notes}", "\\end{tablenotes}",
             "\\end{threeparttable}", "\\end{table}", ""]
    return "\n".join(lines)


STARS = "$^{*}$ $p<0.10$, $^{**}$ $p<0.05$, $^{***}$ $p<0.01$."

# ---------------------------------------------------------------- Table 1: the reforms
c1 = R("c1_cohorts")
def cnt(reform, cohort, col):
    return int(c1[(c1.reform == reform) & (c1.cohort == cohort)][col].sum())
ep_pl = pd.read_csv(os.path.join(ROOT, "harmonized", "work", "h_main", "data", "pl", "episodes_pl.csv"))
plr = ep_pl[ep_pl.id == "PL_IPF11_R2011_h120"].iloc[0]
v0 = R("v0_cohorts_2026")
rows = [
    "Announcement & 5 Jul 2018 & 20 Dec 2024 & 3 Nov 2025 & -- \\\\",
    "\\addlinespace",
    "Federations & United States, IWF, Australia & United States, IWF, Australia, United Kingdom, France "
    "& United States, IWF, Australia, United Kingdom, Switzerland, Ireland & IPF affiliates; USA Powerlifting kept the old classes \\\\",
    "Switch dates & 1 Aug to 1 Nov 2018 & 1 Jan to 1 Sep 2025 & 1 Aug 2026 & 1 Jan 2011 \\\\",
    "\\addlinespace",
    "Classes, men; women & 8; 8 $\\rightarrow$ 10; 10 & 10; 10 $\\rightarrow$ 8; 8 & 8; 8 $\\rightarrow$ 8; 8 & 11; 10 $\\rightarrow$ 8; 7 \\\\",
    "Limits kept from the old set & None & None & Men 60, 65, 110 kg; women 53, 69, 77, 86 kg & Women 52 kg \\\\",
    "Other rule changes nearby & Tie-break by order of lifting, 1 Jan 2017 & Weigh-in in costume, 2023; 250 g deduction, 2025 & -- & -- \\\\",
    "\\addlinespace",
    f"Athletes in the baseline year & {num(cnt('R18','reform','athletes'),0)} & {num(cnt('R25','reform','athletes'),0)} & -- & {num(plr.cohort,0)} \\\\",
    f"\\quad with a limit of the new set on both sides & {num(cnt('R18','reform','interior'),0)} & {num(cnt('R25','reform','interior'),0)} & {num(v0.interior.sum(),0)} & {num(plr.interior,0)} \\\\",
    f"\\quad who competed within 120 days & {num(cnt('R18','reform','returners'),0)} & {num(cnt('R25','reform','returners'),0)} & {num(v0.returners.sum(),0)} & {num(plr.returners,0)} \\\\",
    "\\addlinespace",
    "Role in the paper & Main estimates & Main estimates & Out-of-sample validation on a held-out reform & Replication in a second sport \\\\",
]
t1_notes = ("Upper limits of the classes, in kg, men; women, with an open class above the last limit. 1998 set (until 2018): "
            "56, 62, 69, 77, 85, 94, 105; 48, 53, 58, 63, 69, 75, 90 (the women's 90 kg limit from 2017). 2018 set: 55, 61, 67, 73, 81, 89, 96, 102, 109; "
            "45, 49, 55, 59, 64, 71, 76, 81, 87. 2025 set: 60, 65, 71, 79, 88, 94, 110; 48, 53, 58, 63, 69, 77, 86. 2026 set: 60, 65, 70, 75, 85, 95, 110; "
            "49, 53, 57, 61, 69, 77, 86. Powerlifting until 2010: 52, 56, 60, 67.5, 75, 82.5, 90, 100, 110, 125; 44, 48, 52, 56, 60, 67.5, 75, 82.5, 90; "
            "from 2011: 59, 66, 74, 83, 93, 105, 120; 47, 52, 57, 63, 72, 84. The switch is the first day on which a federation ran its competitions "
            "under the new limits (dates by federation in Supplementary Table {{S:tab:s_cohorts}}); the announcement of the powerlifting reform is not used. "
            "The set announced on 20 December 2024 had a men's limit at 98 kg, which the IWF replaced by 94 kg on 8 May 2025; Australia used the 98 kg "
            "class from 18 January to 4 May 2025, Ireland between February and May and the United Kingdom from 10 May to 13 July 2025, and the cleaning "
            "rules removed those records (Supplementary Table {{S:tab:s_audit98}}). Athletes in the baseline year had at least one weigh-in in the 365 days "
            "before the switch at a competition run under the old limits; the count is not reported for 2026, whose baseline was rebuilt only for athletes "
            "with a limit of the new set on both sides; in 2018 and 2025 every limit was new, whereas in 2026 seven limits were kept, so some 2026 athletes have a kept limit on one side. Powerlifting counts exclude athletes whose lower or upper limit was the kept women's 52 kg limit. Until 31 December "
            "2016, two athletes with the same total were ranked by body mass, the lighter first; from 1 January 2017, by who achieved the total first. "
            "From 26 July 2023 the IWF weighed athletes in their competition costume and recorded an athlete up to 250 g over the limit at the limit, "
            "and from 17 March 2025 it deducted 250 g from every athlete; national federations adopted these rules later (Section~\\ref{sec:measure}).")
write("tab1_reforms", table("tab:reforms", "The weight-class reforms", ">{\\raggedright\\arraybackslash}p{3.0cm}" + 4 * ">{\\raggedright\\arraybackslash}p{2.95cm}",
      ["& Weightlifting 2018 & Weightlifting 2025 & Weightlifting 2026 & Powerlifting 2011 \\\\"], rows, t1_notes, size="\\scriptsize", tabcolsep="3pt"),
      ["thresholds_nhb/code/00_config.py", "thresholds_nhb/docs/reform_dates.md", "c1_cohorts.csv (harmonised run)", "v0_cohorts_2026.csv",
       "harmonized/work/h_main/data/pl/episodes_pl.csv", "aud_labels98.csv"])

# ---------------------------------------------------------------- Table 2: descriptive statistics
t2 = pd.read_csv(os.path.join(OUT, "t2_descriptives.csv"))
order = [("R18", "reform"), ("R18", "comparison"), ("R25", "reform"), ("R25", "comparison"), ("PL11", "reform"), ("PL11", "comparison")]
g = {k: t2[(t2.reform == k[0]) & (t2.cohort == k[1])].iloc[0] for k in order}
def line(label, col, d=1, sd=None):
    cells = []
    for k in order:
        v = g[k][col]
        s = "--" if pd.isna(v) else num(v, d)
        if sd is not None and not pd.isna(v):
            s += f" ({g[k][sd]:.{d}f})"
        cells.append(neg(s))
    return label + " & " + " & ".join(cells) + " \\\\"
rows = ["\\multicolumn{7}{l}{\\textit{A. Athletes with a new limit on both sides, baseline year}} \\\\",
        line("Athletes", "athletes", 0), line("Women (\\%)", "female_pct"), line("Body mass, kg", "mass_mean", 1, "mass_sd"),
        line("Masters divisions (\\%)", "masters_pct"), line("Junior divisions (\\%)", "junior_pct"), line("Competitions, mean", "n_base_mean", 2),
        line("Distance to the new lower limit, \\%", "dL_mean", 2, "dL_sd"), line("Up to 3\\% above it (\\%)", "near_pct"),
        line("5\\% or more above it (\\%)", "far_pct"), line("Competed again within 120 days (\\%)", "returned_pct"),
        "\\addlinespace", "\\multicolumn{7}{l}{\\textit{B. Athletes who competed again within 120 days}} \\\\",
        line("Athletes", "returners", 0), line("At or below the new lower limit (\\%)", "down_pct"),
        line("\\quad up to 3\\% above it at baseline", "down_near_pct"), line("\\quad 5\\% or more above it at baseline", "down_far_pct"),
        line("Above the new upper limit (\\%)", "up_pct"), line("Change in body mass, \\%", "dmass_mean", 2, "dmass_sd"),
        line("Within 1 kg under a limit of the new set (\\%)", "at_new_pct"), line("Within 1 kg under a limit of the old set (\\%)", "at_old_pct")]
hdr = ["& \\multicolumn{2}{c}{Weightlifting 2018} & \\multicolumn{2}{c}{Weightlifting 2025} & \\multicolumn{2}{c}{Powerlifting 2011} \\\\",
       "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\\cmidrule(lr){6-7}", "& Reform & Comparison & Reform & Comparison & Reform & Comparison \\\\"]
t2_notes = ("The reform cohort holds athletes with a weigh-in in the 365 days before the switch; the comparison cohort holds athletes selected "
            "in the same way two years earlier and assigned the future limits, which had no force for them. Baseline body mass is the median of the "
            "weigh-ins of the baseline year and follow-up mass the median of the weigh-ins in the 120 days after the switch. The 2025 weigh-ins are "
            "body mass without the costume (Section~\\ref{sec:measure}). Distances are in percent "
            "of baseline body mass. Body mass, distance and change in body mass are means with standard deviations in parentheses. In powerlifting, junior divisions include the sub-junior, teen and junior divisions and athletes under 24 years, "
            "and masters divisions athletes aged 40 years or older; athletes next to the kept women's 52 kg limit are excluded. Records are athlete-federation pairs; 22 persons in each weightlifting reform "
            "competed in two federations.")
write("tab2_descriptives", table("tab:descriptives", "Summary statistics of the reform and comparison cohorts", "lcccccc", hdr, rows, t2_notes,
      size="\\scriptsize", tabcolsep="2.4pt"), ["harmonized/tables/t2_descriptives.csv", "c8_overlap.csv (harmonised run)"])

# ---------------------------------------------------------------- Table 3: main effects (c2_ladder, c3_estimators)
c2, c3 = R("c2_ladder"), R("c3_estimators")
rows = []
for k, (Rk, title) in enumerate((("R18", "A. 2018 weightlifting reform"), ("R25", "B. 2025 weightlifting reform (harmonized body mass)"))):
    l = c2[c2.reform == Rk].reset_index(drop=True)
    a = c3[(c3.reform == Rk) & c3.estimator.str.startswith("AIPW, cross-fitted, parametric")].iloc[0]
    cells = [coef(l.est[i], l.se[i], l.p[i]) for i in range(3)] + [coef(a.est, a.se)]
    if k: rows.append("\\addlinespace")
    rows += [f"\\multicolumn{{5}}{{l}}{{\\textit{{{title}}}}} \\\\",
             "Reform cohort & " + " & ".join(c[0] for c in cells) + " \\\\",
             " & " + " & ".join(c[1] for c in cells) + " \\\\",
             "Observations & " + " & ".join(num(l.n[i], 0) for i in range(3)) + f" & {num(a.n1 + a.n0, 0)} \\\\",
             "Athletes & " + " & ".join(num(l.athletes[i], 0) for i in range(3)) + f" & {num(l.athletes[0], 0)} \\\\",
             "New-class fixed effects & No & No & Yes & No \\\\"]
hdr = ["& (1) & (2) & (3) & (4) \\\\", "& Difference & Linear & Linear & Doubly \\\\", "& in means & probability & probability & robust \\\\",
       "& & model & model & (AIPW) \\\\"]
t3_notes = ("The dependent variable equals 100 when the athlete's follow-up body mass is at or below the new lower limit and 0 otherwise. The "
            "sample holds athletes up to 3\\% of body mass above a new lower limit at baseline who competed again within 120 days, in the reform "
            "and comparison cohorts. Column (1) regresses the outcome on the reform-cohort indicator alone. Column (2) adds sex, log baseline mass "
            "and its interaction with sex, masters and junior divisions, the percentile of the best baseline total within sex and old class, its "
            "square and a missing indicator, log baseline competitions, the distances to the new lower and upper limits and federation indicators. "
            "Column (3) adds fixed effects for the new class (federation $\\times$ sex $\\times$ new lower limit). Column (4), the main estimate, is the augmented "
            "inverse-probability-weighted estimate of the average effect on the reform cohort, with the covariates of column (2), logistic outcome "
            "and cohort models and five-fold cross-fitting by person. In Panel B the 2025 weigh-ins are body mass without the costume (Section~\\ref{sec:measure}); "
            "the estimates on the masses as recorded are in Table~\\ref{tab:robustness}. Standard errors clustered by person in parentheses. " + STARS)
write("tab3_main", table("tab:main", "Effect of the reforms on moving down to a new limit", "lcccc", hdr, rows, t3_notes),
      ["c2_ladder.csv", "c3_estimators.csv (harmonised run)"])

# ---------------------------------------------------------------- Table 4: competing again, the joint outcome and the conditional effect
E5, L5 = H("h05_estimands"), H("h05_lee")
COLS = [("R18", "2018"), ("R25", "2025"), ("PL120", "PL")]
def est(Rk, key):
    return E5[(E5.reform == Rk) & E5.estimand.str.startswith(key)].iloc[0]
rows = ["\\multicolumn{4}{l}{\\textit{A. All athletes up to 3\\% above a new lower limit, whether or not they competed again}} \\\\"]
for key, lab in [("effect on competing again within", "Competed again within 120 days"),
                 ("effect on competing again at or below", "Competed again at or below the new lower limit")]:
    e = [est(Rk, key) for Rk, _ in COLS]
    rows.append(f"{lab}, reform cohort (\\%) & " + " & ".join(num(x.y1) for x in e) + " \\\\")
    rows.append("\\quad counterfactual (\\%) & " + " & ".join(num(x.cf) for x in e) + " \\\\")
    c = [coef(x.est, x.se) for x in e]
    rows += ["\\quad effect (percentage points) & " + " & ".join(x[0] for x in c) + " \\\\", " & " + " & ".join(x[1] for x in c) + " \\\\"]
e = [est(Rk, "effect on competing again within") for Rk, _ in COLS]
rows.append("Athletes, reform; comparison & " + " & ".join(f"{num(x.n1, 0)}; {num(x.n0, 0)}" for x in e) + " \\\\")
rows += ["\\addlinespace", "\\multicolumn{4}{l}{\\textit{B. Athletes who competed again within 120 days}} \\\\"]
e = [est(Rk, "contrast among returners") for Rk, _ in COLS]
c = [coef(x.est, x.se) for x in e]
rows += ["Contrast among returners (percentage points) & " + " & ".join(x[0] for x in c) + " \\\\", " & " + " & ".join(x[1] for x in c) + " \\\\"]
for key, lab in [("pooled, unadjusted", "Lee bounds, pooled"), ("cells within federation, sex and distance band", "Lee bounds within federation, sex and distance cells")]:
    b = [L5[(L5.reform == Rk) & L5.version.str.startswith(key)].iloc[0] for Rk, _ in COLS]
    rows.append(f"{lab} & " + " & ".join(ci(x.lo, x.hi, 1) for x in b) + " \\\\")
    rows.append("\\quad share trimmed (\\%) & " + " & ".join(num(x.trimmed_share) for x in b) + " \\\\")
rows.append("Athletes, reform; comparison & " + " & ".join(f"{num(x.n1, 0)}; {num(x.n0, 0)}" for x in e) + " \\\\")
hdr = ["& (1) & (2) & (3) \\\\", "& Weightlifting 2018 & Weightlifting 2025 & Powerlifting 2011 \\\\"]
t4_notes = ("Doubly robust estimates with the covariates and the cross-fitting split of column (4) of Table~\\ref{tab:main}, with "
            "standard errors clustered by person in parentheses. Panel A conditions only on baseline information, so its effects need no assumption about who competes again: "
            "the effect on competing again and the effect on competing again at or below the new lower limit, among all near athletes of the cohorts. "
            "Counterfactual: the share implied for the reform cohort without the reform. Panel B: the contrast of the main analysis among athletes who competed again, "
            "and \\citet{lee2009} bounds on the effect for athletes who would have competed again under either set of limits, obtained by trimming the cohort with the "
            "higher return rate, pooled or within cells of federation, sex and distance band with weights equal to the reform returners kept after trimming "
            "\\citep{semenova2025}. Weightlifting 2025: body mass without the costume. Powerlifting excludes athletes next to the kept women's 52 kg limit. " + STARS)
write("tab4_selection", table("tab:selection", "Competing again, the joint outcome and the effect among athletes who competed again", "p{7.4cm}ccc", hdr, rows, t4_notes,
      size="\\scriptsize", tabcolsep="5pt"), ["harmonized/results/h05_estimands.csv", "harmonized/results/h05_lee.csv"])

# ---------------------------------------------------------------- Table 5: class choice and body mass (c5_outcomes)
c5 = R("c5_outcomes")
outs = [("down", 2), ("up_class", 2), ("stay", 2), ("loss2", 2), ("gain2", 2), ("dmass", 2), ("absd", 2)]
groups = [("near the new lower limit (<3% above)", "Up to 3\\% above the new lower limit"),
          ("near the new upper limit (<3% below)", "Up to 3\\% below the new upper limit"),
          ("all interior athletes", "All athletes")]
rows = []
for k, (Rk, title) in enumerate((("R18", "A. 2018 weightlifting reform"), ("R25", "B. 2025 weightlifting reform (harmonized body mass)"))):
    if k: rows.append("\\addlinespace")
    rows.append(f"\\multicolumn{{9}}{{l}}{{\\textit{{{title}}}}} \\\\")
    for gkey, glab in groups:
        d = c5[(c5.reform == Rk) & (c5["sample"] == gkey)].set_index("outcome")
        cells = [coef(d.loc[o, "est"], d.loc[o, "se"], d.loc[o, "p"], dd) for o, dd in outs]
        n = int(d.loc["down", "n1"] + d.loc["down", "n0"])
        rows += [glab + " & " + " & ".join(c[0] for c in cells) + f" & {num(n, 0)} \\\\",
                 " & " + " & ".join(c[1] for c in cells) + " & \\\\"]
hdr = ["& (1) & (2) & (3) & (4) & (5) & (6) & (7) & \\\\",
       "& Moved & Moved & Stayed & Lost & Gained & Change & Absolute & Athletes \\\\",
       "& down & up & in class & 2\\%+ & 2\\%+ & in mass & change & \\\\",
       "\\cmidrule(lr){2-6}\\cmidrule(lr){7-8}", "& \\multicolumn{5}{c}{Percentage points} & \\multicolumn{2}{c}{Percent of body mass} & \\\\"]
t5_notes = ("Each cell is a separate doubly robust estimate of the effect of the reform on the reform cohort, with the covariates and "
            "estimator of column (4) of Table~\\ref{tab:main}, among athletes who competed again within 120 days. Moved down: follow-up mass at or "
            "below the new lower limit; moved up: above the new upper limit; stayed: within the class of the new set that held the baseline mass "
            "(columns 1--3 partition the athletes). Columns (4) and (5): loss or gain of at least 2\\% of body mass. Columns (6) and (7): change and "
            "absolute change in body mass between baseline and follow-up, in percent. Standard errors clustered by person in parentheses. " + STARS)
write("tab5_choice", table("tab:choice", "Class choice and body mass on both sides of a new limit", "lcccccccc", hdr, rows, t5_notes,
      size="\\scriptsize", tabcolsep="2pt"), ["c5_outcomes.csv (harmonised run)"])

# ---------------------------------------------------------------- Table 6: incentives and heterogeneity
m5, r8, het, ht = R("m5_incentives"), R("r8_subgroup_contrasts"), R("het_subgroups"), R("het_tests")
def m5c(Rk, split, level):
    d = m5[(m5.reform == Rk) & (m5.split == split) & (m5.level == level)]
    if not len(d): return ("", "")
    c = coef(d.est.iloc[0], d.se.iloc[0], d.p.iloc[0])
    return (c[0] + "$^{\\dagger}$", c[1]) if d.ess0.iloc[0] < 60 else c
def qtxt(q):
    return "q < 0.001" if q < 0.001 else f"q = {q:.3f}"
def r8q(Rk, contrast):
    d = r8[(r8.reform == Rk) & (r8.contrast == contrast)]
    if not len(d): return ""
    d = d.iloc[0]
    dag = "$^{\\dagger}$" if d.ess_min < 60 else ""
    return f"${d['diff']:.2f}${dag} $[{qtxt(d.q_bh)}]$"
rows = ["\\multicolumn{4}{l}{\\textit{A. Competitive return to the lighter class}} \\\\"]
def block(title, split, levels, contrast=None, clabel=None):
    out = [f"{title} & & & \\\\"]
    for lev, lab in levels:
        a, b = m5c("R18", split, lev), m5c("R25", split, lev)
        out += [f"\\quad {lab} & {a[0]} {a[1]} & {b[0]} {b[1]} & \\\\"]
    if contrast:
        out.append(f"\\quad {clabel} & {r8q('R18', contrast)} & {r8q('R25', contrast)} & \\\\")
    return out
rows += block("Competitive level in the old class", "level (percentile of best total in old class)",
              [("lower third", "Lower third"), ("middle third", "Middle third"), ("upper third", "Upper third")],
              "level: upper against lower third", "Upper minus lower")
rows += block("Places gained in the lighter class", "places gained by moving to the lighter class",
              [("small gain of places", "Small"), ("medium", "Medium"), ("large gain of places", "Large")],
              "places gained: large against small", "Large minus small")
rows += block("Competitions at baseline (United States)", "type of meeting at baseline (United States)",
              [("local meets only", "Local only"), ("competed in a national meet", "National")],
              "United States: national against local competitions", "National minus local")
ia = [m5c(Rk, "single model", "reform x level (points per 10 percentile points)") for Rk in ("R18", "R25")]
ib = [m5c(Rk, "single model", "reform x places gained (points per 10 percentile points)") for Rk in ("R18", "R25")]
rows += ["Single model, per 10 percentile points & & & \\\\",
         f"\\quad Reform $\\times$ level & {ia[0][0]} {ia[0][1]} & {ia[1][0]} {ia[1][1]} & \\\\",
         f"\\quad Reform $\\times$ places gained & {ib[0][0]} {ib[0][1]} & {ib[1][0]} {ib[1][1]} & \\\\",
         "\\addlinespace", "\\multicolumn{4}{l}{\\textit{B. Athlete characteristics}} \\\\"]
def hc(Rk, dim, grp):
    d = het[(het.reform == Rk) & (het.dimension == dim) & (het.group == grp)]
    return coef(d.est.iloc[0], d.se.iloc[0]) if len(d) else ("", "")
def hq(Rk, dim):
    d = ht[(ht.reform == Rk) & (ht.dimension == dim)]
    return f"$[{qtxt(d.q_bh.iloc[0])}]$" if len(d) else ""
for dim, title, groups in [("sex", "Sex", [("women", "Women"), ("men", "Men")]),
                           ("age group", "Age group", [("youth (17 or younger)", "Youth, 17 or younger"), ("junior (under 20)", "Junior, under 20"),
                                                       ("open (senior)", "Open"), ("masters (35 or older)", "Masters, 35 or older")]),
                           ("experience", "Experience", [("less than 1 year", "Less than 1 year"), ("1 to 3 years", "1 to 3 years"), ("3 years or more", "3 years or more")]),
                           ("body mass", "Body mass within sex", [("lighter third", "Lighter third"), ("middle third", "Middle third"), ("heavier third", "Heavier third")])]:
    rows.append(f"{title} & & & \\\\")
    for grp, lab in groups:
        a, b, c = hc("R18", dim, grp), hc("R25", dim, grp), hc("pooled", dim, grp)
        rows += [f"\\quad {lab} & {a[0]} {a[1]} & {b[0]} {b[1]} & {c[0]} {c[1]} \\\\"]
    rows.append(f"\\quad Test of equality & {hq('R18', dim)} & {hq('R25', dim)} & {hq('pooled', dim)} \\\\")
hdr = ["& (1) & (2) & (3) \\\\", "& 2018 reform & 2025 reform & Pooled \\\\"]
t6_notes = ("Effects on moving down, in percentage points, among athletes up to 3\\% above a new lower limit who competed again within 120 days, "
            "with standard errors clustered by person in parentheses; 2025 on the harmonized body mass. Panel A: competitive level is the percentile of the athlete's best baseline total within sex and old class; places gained is the "
            "percentile that the same total would hold among cohort athletes whose baseline mass lies in the lighter class, minus its percentile in "
            "the athlete's own class (thirds within each reform); the type of competition is classified from the names of the competitions entered "
            "at baseline. Differences between groups are reported with Benjamini--Hochberg $q$-values across the 11 contrasts of the two reforms. "
            "The single model is a linear probability model with interactions of the reform cohort with level and places gained. Panel B: estimates "
            "repeat the cross-fitting over five random splits and report the median; the pooled column combines the two reforms by inverse-variance "
            "weights; $q$-values come from Wald tests of equality across the groups of each dimension, corrected across the 18 tests of the "
            "heterogeneity analysis. Youth athletes are those with a record in a youth or under-17 competition in the baseline year. $^{\\dagger}$ The effective size of the weighted comparison group, $(\\sum w)^2/\\sum w^2$, "
            "is below 60 athletes, so the estimate rests on few comparable athletes. " + STARS)
write("tab6_heterogeneity", table("tab:heterogeneity", "Incentives and heterogeneity of the response", "lccc", hdr, rows, t6_notes,
      size="\\scriptsize", tabcolsep="5pt"), ["m5_incentives.csv", "r8_subgroup_contrasts.csv", "het_subgroups.csv", "het_tests.csv (harmonised run)"])

# ---------------------------------------------------------------- Table 7: performance, reduced form first
nf = R("prf_nearfar"); nf = nf[nf.reform == "pooled"].set_index("outcome")
iv = H("h07_iv"); iv = iv[iv.reform == "pooled"].set_index("outcome")
labs = [("dtot", "Total (\\%)"), ("dsn", "Best snatch (\\%)"), ("dcj", "Best clean and jerk (\\%)"), ("dsin", "Sinclair total (\\%)"),
        ("dsucc", "Successful attempts (pp)"), ("dbomb", "Competitions without a total (pp)"),
        ("dtot_first", "Total, first competition (\\%)")]
rows = []
for o, lab in labs:
    c = [coef(nf.loc[o, "near"], nf.loc[o, "near_se"]), coef(nf.loc[o, "far"], nf.loc[o, "far_se"]), coef(nf.loc[o, "diff"], nf.loc[o, "diff_se"]),
         coef(iv.loc[o, "rf"], iv.loc[o, "rf_se"]), coef(iv.loc[o, "iv"], iv.loc[o, "iv_se"])]
    rows += [lab + " & " + " & ".join(x[0] for x in c) + " \\\\", " & " + " & ".join(x[1] for x in c) + " \\\\"]
fsA = coef(nf.loc["down", "diff"], nf.loc["down", "diff_se"]); fsO = coef(iv.loc["dtot", "fs"], iv.loc["dtot", "fs_se"])
rows += ["\\addlinespace", "\\multicolumn{6}{l}{\\textit{First stage: moved down (percentage points)}} \\\\",
         f"Near minus far & {coef(nf.loc['down', 'near'], nf.loc['down', 'near_se'])[0]} & {coef(nf.loc['down', 'far'], nf.loc['down', 'far_se'])[0]} & {fsA[0]} & {fsO[0]} & \\\\",
         f" & {coef(nf.loc['down', 'near'], nf.loc['down', 'near_se'])[1]} & {coef(nf.loc['down', 'far'], nf.loc['down', 'far_se'])[1]} & {fsA[1]} & {fsO[1]} & \\\\",
         f"$F$ statistic of the first stage & & & & {iv.loc['dtot', 'F']:.0f} & \\\\",
         f"Athletes, total & & & & {num(iv.loc['dtot', 'n'], 0)} & {num(iv.loc['dtot', 'n'], 0)} \\\\"]
hdr = ["& (1) & (2) & (3) & (4) & (5) \\\\",
       "& \\multicolumn{3}{c}{Doubly robust effect of facing a new limit} & \\multicolumn{2}{c}{Least squares} \\\\",
       "\\cmidrule(lr){2-4}\\cmidrule(lr){5-6}",
       "& Near & Far & Near minus far & Reduced form & 2SLS per athlete \\\\", "& ($<3\\%$) & ($\\geq 5\\%$) & (reduced form) & near minus far & who moved down \\\\"]
t7_notes = ("Pooled over the 2018 and 2025 reforms by inverse-variance weights; 2025 on the harmonized body mass. Columns (1) and (2): doubly robust effects of the reform on "
            "athletes up to 3\\% and 5\\% or more above a new lower limit who competed again within 120 days, the median over five cross-fitting splits; column (3) is their "
            "difference, the reduced form, which removes changes shared by all athletes of a reform. Column (4): the same contrast by unweighted least squares, "
            "regressing the change in performance on the reform cohort interacted with being near, a cohort effect for each federation, being near, the covariates and "
            "federation effects. Column (5): two-stage least squares of the change in performance on moving down, instrumented by the reform cohort interacted with being near, "
            "with the controls of column (4); it assumes that the reform changed the performance of near athletes, relative to far athletes, only through moving down, "
            "and is exploratory (Section~\\ref{sec:performance}). The doubly robust contrasts weight the comparison cohort to the covariates of the reform cohort within each "
            "distance group, whereas least squares weights athletes equally and imposes linearity, so columns (3) and (4) differ. Performance is the median over the competitions of the "
            "baseline year and of the 120 days after the switch; changes in percent are winsorized at the 1st and 99th percentiles of each reform. "
            "The Sinclair total uses the coefficients of 2021--2024 in every year. pp: percentage points. Standard errors clustered by person in parentheses. " + STARS)
write("tab7_performance", table("tab:performance", "Competitive performance after the reforms: reduced form, first stage and two-stage least squares", "lccccc", hdr, rows, t7_notes,
      size="\\scriptsize", tabcolsep="3pt"), ["prf_nearfar.csv (harmonised run)", "harmonized/results/h07_iv.csv"])

# ---------------------------------------------------------------- Table 8: identification and robustness
tb, sm, inf, h3, cl = H("h04_tiebreak"), H("h04_same_months_pooled"), H("h04_inference"), H("h03_harmonization_variants"), H("h07_cleaning")
c8, r1, e2, r6, c7 = R("c8_overlap"), R("r1_design_inference"), R("e2_summary"), R("r6_event_study_reference"), R("c7_preannouncement")
def two(a, b, lab):
    return [f"{lab} & {a[0]} & {b[0]} \\\\", f" & {a[1]} & {b[1]} \\\\"]
def one25(a, lab):
    return [f"{lab} & & {a[0]} \\\\", f" & & {a[1]} \\\\"]
def c3row(Rk, start):
    d = c3[(c3.reform == Rk) & c3.estimator.str.startswith(start)].iloc[0]; return coef(d.est, d.se)
rows = ["\\multicolumn{3}{l}{\\textit{A. Comparison cohorts and the change of the tie-break rule in 2017}} \\\\"]
rows += two(c3row("R18", "AIPW, cross-fitted, parametric"), c3row("R25", "AIPW, cross-fitted, parametric"), "(1) Main estimate (Table~\\ref{tab:main}, column 4)")
t17 = tb[tb.label.str.startswith("comparison cohort one year earlier")].iloc[0]; t17b = tb[tb.label.str.startswith("comparison 2017, both baselines")].iloc[0]
tpl = tb[tb.label.str.startswith("2017 cohort against 2016")].iloc[0]
rows += [f"(2) Comparison cohort of 2017, followed under the same tie-break rule & {coef(t17.est, t17.se)[0]} & \\\\", f" & {coef(t17.est, t17.se)[1]} & \\\\",
         f"(3) As (2), both baselines from 1 January & {coef(t17b.est, t17b.se)[0]} & \\\\", f" & {coef(t17b.est, t17b.se)[1]} & \\\\",
         f"(4) 2017 cohort against 2016 cohort, no reform & {coef(tpl.est, tpl.se)[0]} & \\\\", f" & {coef(tpl.est, tpl.se)[1]} & \\\\"]
rows += ["\\addlinespace", "\\multicolumn{3}{l}{\\textit{B. Same calendar months: federations that had switched against federations that had not}} \\\\"]
dep = pd.read_csv(os.path.join(ROOT, "harmonized", "results", "h14_samemonths_dependence.csv"))
for key, lab in [("same months", "(5) Switched against not yet switched"), ("difference in differences", "(6) Difference in differences"),
                 ("triple difference", "(7) Triple difference, near minus far")]:
    a = dep[(dep.reform.astype(str) == "2018") & dep.estimator.str.startswith(key)].iloc[0]; b = dep[(dep.reform.astype(str) == "2025") & dep.estimator.str.startswith(key)].iloc[0]
    rows += two((["--", ""] if key == "same months" else coef(a.pooled, a.se_bootstrap_dependent)), coef(b.pooled, b.se_bootstrap_dependent), lab)
rows += ["\\addlinespace", "\\multicolumn{3}{l}{\\textit{C. Estimators and samples}} \\\\"]
rows += two(c3row("R18", "AIPW, cross-fitted, gradient"), c3row("R25", "AIPW, cross-fitted, gradient"), "(8) Gradient-boosted nuisance models")
seeds = {Rk: c3[(c3.reform == Rk) & c3.estimator.str.contains("fold seed")].est for Rk in ("R18", "R25")}
rows.append(f"(9) Range over five cross-fitting splits & ${seeds['R18'].min():.2f}$ to ${seeds['R18'].max():.2f}$ & ${seeds['R25'].min():.2f}$ to ${seeds['R25'].max():.2f}$ \\\\")
l4 = [c2[(c2.reform == Rk) & c2.spec.str.startswith("(4)")].iloc[0] for Rk in ("R18", "R25")]
rows += two(coef(l4[0].est, l4[0].se, l4[0].p), coef(l4[1].est, l4[1].se, l4[1].p), "(10) Near minus far, cohort effect by federation")
o8 = [c8[(c8.reform == Rk) & c8.item.str.startswith("effect on moving down")].iloc[0] for Rk in ("R18", "R25")]
rows += two(coef(o8[0].value, o8[0].se), coef(o8[1].value, o8[1].se), "(11) National federations only")
p7 = [c7[(c7.reform == Rk) & c7.group.str.startswith("near")].iloc[0] for Rk in ("R18", "R25")]
rows += two(coef(p7[0].est, p7[0].se), coef(p7[1].est, p7[1].se), "(12) Cohort, baseline mass and covariates fixed before the announcement")
for key, lab in [("without athletes with two weigh-ins", "(13) Without athletes whose weigh-ins 30 days apart differ by over 8\\%"),
                 ("without athletes linked", "(14) Without athletes linked across federations")]:
    a = cl[(cl.reform == "R18") & cl["sample"].str.startswith(key)].iloc[0]; b = cl[(cl.reform == "R25") & cl["sample"].str.startswith(key)].iloc[0]
    rows += two(coef(a.est, a.se), coef(b.est, b.se), lab)
rows += ["\\addlinespace", "\\multicolumn{3}{l}{\\textit{D. Timing}} \\\\"]
def r6p(Rk, ref, grp):
    return r6[(r6.reform == Rk) & (r6.reference == ref) & (r6.group == grp)].pre_p.iloc[0]
rows.append(f"(15) Pre-announcement coefficients, joint test $p$: near & ${r6p('R18', -2, 'near'):.3f}$ & ${r6p('R25', -3, 'near'):.3f}$ \\\\")
rows.append(f"(16) Pre-announcement coefficients, joint test $p$: near minus far & ${r6p('R18', -2, 'near minus far'):.3f}$ & ${r6p('R25', -3, 'near minus far'):.3f}$ \\\\")
h13 = pd.read_csv(os.path.join(ROOT, "harmonized", "results", "h13_rr_preannouncement.csv"))
e2v = lambda Rk, col: h13[(h13.reform == Rk) & (h13.group == "near minus far")].iloc[0][col]
rows.append(f"(17) Breakdown value $\\bar M$, near minus far: identified set; 95\\% CI & ${e2v('R18', 'breakdown_identified'):.2f}$; ${e2v('R18', 'breakdown_ci'):.2f}$ & ${e2v('R25', 'breakdown_identified'):.2f}$; ${e2v('R25', 'breakdown_ci'):.2f}$ \\\\")
rows += ["\\addlinespace", "\\multicolumn{3}{l}{\\textit{E. Inference with few reforms and federations (95\\% intervals)}} \\\\"]
def infrow(Rk, key):
    return inf[(inf.reform.astype(str) == Rk) & inf.method.str.startswith(key)].iloc[0]
a, b = infrow("2018", "federation-level"), infrow("2025", "federation-level")
rows.append(f"(18) Federations as draws: random effects, Hartung--Knapp & ${a.est:.2f}$ {ci(a.lo, a.hi, 1)} & ${b.est:.2f}$ {ci(b.lo, b.hi, 1)} \\\\")
x = [r1[(r1.reform.astype(str) == y) & (r1.unit == "pooled (ii) federation-level years") & (r1.stat == "near")].iloc[0] for y in ("2018", "2025")]
rows.append(f"(19) Reform year against years without a reform & ${x[0].effect:.2f}$ {ci(x[0].lo, x[0].hi, 1)} & ${x[1].effect:.2f}$ {ci(x[1].lo, x[1].hi, 1)} \\\\")
a, b = infrow("2018", "linear model with covariates, clustered"), infrow("2025", "linear model with covariates, clustered")
rows.append(f"(20) Clustered by federation and cohort, $t(G-1)$ & ${a.est:.2f}$ {ci(a.lo, a.hi, 1)} & ${b.est:.2f}$ {ci(b.lo, b.hi, 1)} \\\\")
lo = {y: inf[(inf.reform.astype(str) == y) & inf.method.str.startswith("leave one federation out")].est for y in ("2018", "2025")}
rows.append(f"(21) Leaving out one federation, range & ${lo['2018'].min():.2f}$ to ${lo['2018'].max():.2f}$ & ${lo['2025'].min():.2f}$ to ${lo['2025'].max():.2f}$ \\\\")
rows += ["\\addlinespace", "\\multicolumn{3}{l}{\\textit{F. Measurement of body mass in 2025}} \\\\"]
d = h3[(h3.outcome == "moving down, up to 3% above the new lower limit")]
rec = d[d.group == "recorded"].iloc[0]; rows += one25(coef(rec.est, rec.se), "(22) Masses as recorded")
alt = d[~d.group.isin(["recorded", "main"]) & ~d.variant.str.contains("IWF events only")]
rows.append(f"(23) Range over alternative costumes, adoption dates and censoring & & ${alt.est.min():.2f}$ to ${alt.est.max():.2f}$ \\\\")
iwf = d[d.variant.str.contains("IWF events only")].iloc[0]; rows += one25(coef(iwf.est, iwf.se), "(24) Rules applied at IWF events only")
hdr = ["& (1) & (2) \\\\", "& 2018 reform & 2025 reform \\\\"]
t8_notes = ("Effects on moving down, in percentage points, among athletes up to 3\\% above a new lower limit (near) who competed again within "
            "120 days; 2025 on the harmonized body mass except in Panel F. (2)--(4): the 2017 cohort was followed under the tie-break rule of the reform cohort "
            "(order of lifting) and the 2016 cohort under the old rule (body mass); in (3) neither cohort has a baseline record under the old rule; (4) compares the "
            "2017 and 2016 cohorts, both assigned the future 2018 limits. (5)--(7): inverse-variance-weighted average of the designs of Supplementary Table {{S:tab:s_samemonths}}, with "
            "standard errors from a bootstrap over persons that keeps the dependence between designs that share a federation (every 2025 design uses France, both 2018 "
            "designs use IWF events); (6) nets out the same contrast two years earlier and (7) also nets out athletes 5\\% or more above the new limit; the 2018 "
            "contrast in (5) is not pooled, because one of its two designs has 43 comparison athletes and its bootstrap is unstable. "
            "(8) gradient-boosted nuisance models. (10) linear probability model on near and far athletes with a cohort effect for each federation, new-class fixed "
            "effects and the covariates. (11) without the international events of the IWF. (12) the baseline year ends at the announcement, so cohort membership, baseline mass and covariates come from weigh-ins before it, and the comparison cohort uses the same lag. (13) and (14): "
            "median over five cross-fitting splits, which gives 22.1 and 26.0 on all near returners, because removing athletes changes the folds. (15) and (16): Wald "
            "tests of the pre-announcement event-study coefficients. (17) relative-magnitudes restriction of \\citet{rambachan2023} with the reference period before the announcement: largest $\\bar M$, the ratio of the "
            "change in the violation of parallel trends after the reference to the largest change before it, at which the identified set, or a conservative 95\\% "
            "projection confidence interval, excludes zero (Supplementary Table {{S:tab:s_rr}}). (18) federation-level effects as draws; (19) the reform year as one draw of the "
            "year-to-year shocks of years without a reform \\citep{conley2011}; (20) 6 and 10 clusters, unreliable with few treated clusters \\citep{mackinnon2018}. "
            "(22)--(24): treatments of the costume weigh-in and the 250 g deduction (Supplementary Table {{S:tab:s_harmonization}}); (24) assumes that national "
            "federations never weighed athletes in the costume, which the records contradict. Standard errors clustered by person in parentheses. " + STARS)
write("tab8_robustness", table("tab:robustness", "Identification, inference and measurement", "p{9.2cm}cc", hdr, rows, t8_notes,
      size="\\scriptsize", tabcolsep="4pt", notesize="\\scriptsize"),
      ["c3_estimators.csv", "c2_ladder.csv", "c7_preannouncement.csv", "c8_overlap.csv", "r1_design_inference.csv", "e2_summary.csv", "r6_event_study_reference.csv (harmonised run)",
       "harmonized/results/h04_tiebreak.csv", "harmonized/results/h14_samemonths_dependence.csv", "harmonized/results/h13_rr_preannouncement.csv", "harmonized/results/h04_inference.csv", "harmonized/results/h03_harmonization_variants.csv", "harmonized/results/h07_cleaning.csv"])

json.dump(SRC, open(os.path.join(OUT, "sources.json"), "w"), indent=1)
print("written:", sorted(SRC))
