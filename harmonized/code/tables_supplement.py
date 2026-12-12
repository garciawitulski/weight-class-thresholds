# tables_supplement.py: supplementary tables of the harmonised analyses, written as LaTeX longtables from
# the result files of harmonized/results (h03 to h10). No number is typed by hand.
import os, json
import numpy as np, pandas as pd
ROOT = os.getcwd(); RES = os.path.join(ROOT, "harmonized", "results"); OUT = os.path.join(ROOT, "harmonized", "tables", "supplement")
os.makedirs(OUT, exist_ok=True)
rd = lambda f: pd.read_csv(os.path.join(RES, f))

def f1(x, d=1):
    if pd.isna(x): return ""
    if round(float(x), d) == 0: x = 0.0
    s = f"{x:,.{d}f}"; return s.replace("-", "$-$") if s.startswith("-") else s
def cap(s): s = str(s); return s[:1].upper() + s[1:]
def es(est, se, d=1): return "" if pd.isna(est) else (f"{f1(est, d)} ({f1(se, d)})" if not pd.isna(se) else f1(est, d))
def ci(lo, hi, d=1): return "" if pd.isna(lo) else f"[{f1(lo, d)}, {f1(hi, d)}]"
def n0(x): return "" if pd.isna(x) else f"{int(round(x)):,}"
def tex(s): return str(s).replace("%", "\\%").replace("&", "\\&").replace("<", "$<$").replace(">", "$>$").replace("_", "\\_")

def longtab(name, caption, colspec, header, rows, note, size="footnotesize", sep="4pt"):
    ncol = len(header)
    h = " & ".join(header) + " \\\\"
    body = [f"{{\\{size}", f"\\setlength{{\\tabcolsep}}{{{sep}}}", f"\\begin{{longtable}}{{{colspec}}}",
            f"\\caption{{{caption}}}\\label{{tab:{name}}}\\\\", "\\toprule", h, "\\midrule", "\\endfirsthead",
            f"\\multicolumn{{{ncol}}}{{l}}{{\\emph{{(continued)}}}}\\\\", "\\toprule", h, "\\midrule", "\\endhead", "\\bottomrule", "\\endfoot"]
    for r in rows:
        body.append(r if isinstance(r, str) else " & ".join(r) + " \\\\")
    body += ["\\end{longtable}", f"\\vspace{{-6pt}}\\noindent\\parbox{{\\linewidth}}{{\\scriptsize \\emph{{Note.}} {note}}}", "}", ""]
    open(os.path.join(OUT, name + ".tex"), "w", encoding="utf-8").write("\n".join(body))

def sect(title, ncol): return f"\\multicolumn{{{ncol}}}{{l}}{{\\emph{{{title}}}}}\\\\"

# ------------------------------------------------------------------ s_harmonization (h03)
h3 = rd("h03_harmonization_variants.csv")
OUTS = [("moving down, up to 3% above the new lower limit", "Moved down, within 3\\%"), ("moving down, within 1% above the new lower limit", "Moved down, within 1\\%"),
        ("over the new upper limit, up to 3% below it", "Moved up, within 3\\% below"), ("mean change of mass (%), all athletes", "Mean change of mass (\\%)"),
        ("returned within 120 days, up to 3% above (whole cohort)", "Competed again, within 3\\%")]
rows = []; grp_lab = {"recorded": "Masses as recorded", "main": "Main harmonized basis", "costume mass": "Costume mass", "adoption dates": "Dates of adoption of the rules",
                      "censoring": "Records at the class limit under the 2023 rule"}
last = None
for (g, v), d in h3.groupby(["group", "variant"], sort=False):
    if g != last: rows.append(sect(grp_lab[g], 6)); last = g
    d = d.set_index("outcome"); lab = v.replace("main: ", "").replace("%", "\\%")
    rows.append([cap(lab)] + [es(d.loc[o, "est"], d.loc[o, "se"], 2 if "mass" in o else 1) if o in d.index else "" for o, _ in OUTS])
note = ("Effects of the 2025 reform (percentage points; mean change in percent of body mass) estimated as in the main analysis (doubly robust, single cross-fitting split, "
        "standard errors clustered by person) after rebuilding the reform and comparison cohorts from weigh-ins put on the stated basis. Main basis: body mass without "
        "the costume, with a costume of 250 g (the IWF's deduction), the 2023 rule at IWF events from July 26, 2023 and at national events from October 1, 2023, the 2025 "
        "rule from March 17, 2025 at IWF events, March 13, 2025 in the United Kingdom, June 1, 2025 in the United States and July 1, 2025 in Australia (France shows no "
        "sign of it), and records at the limit under the 2023 rule placed at the lower end of their interval, the limit minus the costume. A record at the limit under "
        "the 2023 rule may come from a reading up to 250 g over it, so its body mass lies anywhere in an interval of 250 g; the true body mass of such records cannot be "
        "recovered. The variant in which national federations never weighed athletes in the costume contradicts the rise of records at the limit in their data from late 2023 (Supplementary Fig.~\\ref{fig:s_weighin}).")
longtab("s_harmonization", "The 2025 estimates under alternative assumptions on the weigh-in rules", "p{7.2cm}rrrrr",
        ["Basis of the weigh-in masses", "Down, $<$3\\%", "Down, $<$1\\%", "Up, $<$3\\% below", "Mean change", "Competed again"], rows, note)

# ------------------------------------------------------------------ s_tiebreak and s_samemonths (h04)
tb = rd("h04_tiebreak.csv")
rows = []
for _, r in tb.iterrows():
    rows.append([cap(tex(r.label)), es(r.est, r.se), f1(r.diff_means), f1(r.y1), f1(r.cf), n0(r.n1), n0(r.n0), n0(r.ess0)])
note = ("Effect of the 2018 reform on moving down among returners up to 3\\% above a new lower limit (percentage points), doubly robust with standard errors clustered "
        "by person. Until December 31, 2016 a tie in the total was broken in favor of the lighter athlete; from January 1, 2017 in favor of the athlete who achieved "
        "it first. The main comparison cohort (2016) was weighed and followed under the old rule, the reform cohort under the new one. The 2017 cohort was followed "
        "under the new rule, and with both baselines restricted to records from January 1 neither cohort has a record under the old rule; its follow-up ends before the "
        "2018 limits were announced. The last row compares the 2017 and 2016 cohorts with each other, both with the future 2018 limits and no reform. $\\bar y_1$: share "
        "of the reform cohort (first cohort of the last row); counterfactual: implied share without the reform; ESS: effective size of the weighted comparison cohort.")
longtab("s_tiebreak", "The change of the tie-break rule in 2017: comparison cohorts under each rule", "p{7.6cm}rrrrrrr",
        ["Comparison", "Effect (s.e.)", "Diff. in means", "$\\bar y_1$", "Counterfactual", "n reform", "n comparison", "ESS"], rows, note)

sm = rd("h04_same_months.csv"); sp = rd("h04_same_months_pooled.csv")
EST = [("same months: switched against not yet switched (near)", "Same months: switched against not yet switched"),
       ("difference in differences, net of the same federations and months two years earlier (near)", "Difference in differences, net of the same months two years earlier"),
       ("triple difference: difference in differences, near minus far", "Triple difference: difference in differences, near minus far")]
rows = []
for key, lab in EST:
    rows.append(sect(lab, 6))
    for _, r in sm[sm.estimator == key].iterrows():
        rows.append([tex(r.design), str(r.reform), es(r.est, r.se), n0(r.n1), n0(r.n0), f"{n0(r.n_11_near)} / {n0(r.n_01_near)}"])
    dep = rd("h14_samemonths_dependence.csv")
    for R in ["2018", "2025"]:
        p = dep[(dep.estimator == key) & (dep.reform.astype(str) == R)]
        if not len(p): continue
        p = p.iloc[0]; unstable = (R == "2018" and key.startswith("same months"))
        rows.append([f"Pooled, {R}: inverse-variance weights, bootstrap standard error over persons", "", (f"{f1(p.pooled)} (--)" if unstable else es(p.pooled, p.se_bootstrap_dependent)), "", "", f"{int(p.designs)} designs"])
note = ("Effects on moving down (percentage points). Same months: athletes of federations that had switched against athletes of federations still under the old "
        "limits, in the same calendar window, among returners up to 3\\% above a new lower limit (doubly robust). Difference in differences: the same contrast net "
        "of the contrast between the same federations in the same months two years earlier (least squares with the covariates and federation effects). Triple "
        "difference: the difference in differences for near athletes minus that for athletes 5\\% or more above the new limit. Standard errors clustered by person. "
        "Holding the calendar fixed removes shocks common to all federations in the reform months, including rule changes adopted at the same time; federations not yet "
        "switched knew the new limits, so any early adjustment of their athletes biases these contrasts toward zero. In 2018 the IWF was the only federation that "
        "switched months after the others, and its athletes under the old limits in those months are few. Last column: near athletes of the switched and not-yet-switched federations in the reform year. "
        "Pooled rows: the designs share athletes, since every 2025 design uses France as the federation not yet switched and both 2018 designs use IWF events, so the standard "
        "error of the inverse-variance-weighted average comes from 200 bootstrap draws of persons over the union of the designs, which keeps the dependence between them. "
        "The bootstrap of the 2018 same-month contrast is unstable, because one design has 43 comparison athletes, and no pooled standard error is reported for it. "
        "Random-effects intervals across designs are not reported, because designs that share their comparison federation are not independent replications.")
longtab("s_samemonths", "Comparisons within the same calendar months: federations that had switched against federations that had not", "p{6.6cm}lrrrr",
        ["Design", "Reform", "Effect (s.e.) or [95\\% CI]", "n treated", "n comparison", "n near"], rows, note)

# ------------------------------------------------------------------ s_overlap (h04)
ov = rd("h04_overlap.csv"); bl = rd("h04_balance.csv")
rows = [sect("Estimated probability of belonging to the reform cohort, near returners", 3)]
for c, lab in [("e_min", "Minimum"), ("e_p01", "1st percentile"), ("e_p99", "99th percentile"), ("e_max", "Maximum"), ("share_clipped", "Share at the bounds 0.01 or 0.99 (\\%)"),
               ("ess0", "Effective size of the weighted comparison cohort"), ("max_weight_share", "Largest weight, share of the comparison total (\\%)")]:
    v = ov.set_index("reform")[c]; d = 0 if c == "ess0" else (2 if c.startswith("e_") else 2)
    rows.append([lab, f1(v["R18"], d), f1(v["R25"], d)])
rows.append(sect("Standardized difference between cohorts (reform minus comparison)", 3))
COVL = {"female": "Woman", "lw0": "Log baseline mass", "lw0_f": "Log baseline mass $\\times$ woman", "lvl": "Percentile of best total", "lvl2": "Percentile squared",
        "lvl_miss": "No valid total", "lnb": "Log baseline competitions", "masters": "Masters division", "junior": "Junior division", "dL": "Distance to lower limit",
        "dU": "Distance to upper limit"}
for c in bl.covariate.unique():
    a = bl[(bl.covariate == c) & (bl.reform == "R18")]; b = bl[(bl.covariate == c) & (bl.reform == "R25")]
    lab = COVL.get(c, "Federation: " + c.replace("fed_", ""))
    rows.append([lab, (f"{f1(a.smd_raw.iloc[0], 2)} / {f1(a.smd_weighted.iloc[0], 2)}" if len(a) else ""), (f"{f1(b.smd_raw.iloc[0], 2)} / {f1(b.smd_weighted.iloc[0], 2)}" if len(b) else "")])
note = ("Near returners: athletes up to 3\\% above a new lower limit who competed again within 120 days. Probabilities are the cross-fitted logistic propensity scores of the "
        "main estimator (first split). Standardized differences: difference in means divided by the square root of the average of the two variances, before / after weighting "
        "the comparison cohort by $\\hat e/(1-\\hat e)$. 2025 masses on the harmonized basis.")
longtab("s_overlap", "Overlap and balance of the cohorts in the main estimator", "p{8.5cm}rr", ["", "2018 reform", "2025 reform"], rows, note)

# ------------------------------------------------------------------ s_inference (h04)
inf = rd("h04_inference.csv")
rows = []
for R in ["2018", "2025"]:
    rows.append(sect(f"{R} reform", 3))
    for _, r in inf[inf.reform.astype(str) == R].iterrows():
        if pd.isna(r.est):
            r1 = pd.read_csv(os.path.join(ROOT, "harmonized", "work", "h_main", "tables", "r1_design_inference.csv"))
            pv = r1[(r1.reform.astype(str) == R) & (r1.stat == "near") & ~r1.unit.str.startswith("pooled")]
            above = all(ry > mx for ry, mx in zip(pv.reform_year, pv.placebo_max))
            lst = ", ".join(f"{u.replace(' international events', '')} ({int(k)} years)" for u, k in zip(pv.unit, pv.k))
            txt = ("above every year without a reform in " if above else "not above every year without a reform in ") + lst
            rows.append([tex(r.method), "", tex(txt)]); continue
        rows.append([tex(r.method), f"{f1(r.est)} {ci(r.lo, r.hi)}", tex(r.units) + (f"; $\\tau$ = {f1(r.tau)}, $I^2$ = {f1(r.I2, 0)}\\%" if not pd.isna(r.get('tau', np.nan)) else "")])
note = ("Effect on moving down among near returners (percentage points) with 95\\% intervals under alternative views of the sampling process (Supplementary Note 9). "
        "Federation-level random effects treat each federation's reform as one draw of an effect that varies across federations ($\\tau$: between-federation standard "
        "deviation). Years without a reform treat the reform year as one draw of the year-to-year shocks of the near crossing rate (unadjusted). Cluster-robust inference "
        "with six or ten clusters, three or five of them treated, can be unreliable and is shown for transparency only. Leave-one-out rows drop one federation from both cohorts.")
longtab("s_inference", "Inference with few reforms and federations", "p{9.6cm}lp{4.2cm}", ["Method", "Estimate [95\\% interval]", "Units"], rows, note)
print("written:", sorted(os.listdir(OUT)))

# ------------------------------------------------------------------ s_selection (h05): estimands and Lee bounds
if os.path.exists(os.path.join(RES, "h05_estimands.csv")):
    E = rd("h05_estimands.csv"); L = rd("h05_lee.csv")
    RL = {"R18": "2018 weightlifting", "R25": "2025 weightlifting", "PL120": "2011 powerlifting, 120 days", "PL365": "2011 powerlifting, 365 days"}
    ELAB = [("effect on competing again", "Effect on competing again within the follow-up, $\\tau_S$"),
            ("effect on competing again at or below", "Effect on competing again at or below the new lower limit, $\\tau_{SY}$"),
            ("contrast among returners", "Contrast among returners (main analysis), $\\theta$"),
            ("decomposition of the joint effect: return rate", "\\quad of $\\tau_{SY}$: return rate of the reform cohort $\\times\\ \\theta$"),
            ("decomposition of the joint effect: counterfactual", "\\quad of $\\tau_{SY}$: counterfactual share among returners $\\times\\ \\tau_S$")]
    rows = []
    for R in ["R18", "R25", "PL120", "PL365"]:
        if R not in set(E.reform): continue
        rows.append(sect(RL[R], 5))
        for key, lab in ELAB:
            d = E[(E.reform == R) & E.estimand.str.startswith(key)]
            if len(d): r = d.iloc[0]; rows.append([lab, es(r.est, r.se), f1(r.get("y1")), f1(r.get("cf")), f"{n0(r.get('n1'))} / {n0(r.get('n0'))}" if not pd.isna(r.get("n1")) else ""])
        for _, r in L[L.reform == R].iterrows():
            rows.append([f"Lee bounds on $\\tau_{{AR}}$, {tex(r.version)}", ci(r.lo, r.hi), f"trimmed {f1(r.trimmed_share)}\\%", f"cells {int(r.cells)}", f"reform returns more in {int(r.cells_reform_returns_more)}"])
    note = ("Athletes up to 3\\% above a new lower limit, returners or not (Supplementary Note 9). $\\tau_S$ and $\\tau_{SY}$ are identified without assumptions on "
            "selection; $\\theta$ equals the effect on always-returners only if the reform does not change who competes again; Lee bounds trim the cohort with the "
            "higher return rate and assume monotonicity, pooled or within cells (the direction may differ across cells). Doubly robust estimates with the cross-fitting "
            "split of the main analysis, standard errors clustered by person; $\\bar y_1$: reform cohort; counterfactual: implied share without the reform. Percentage points. "
            "Weightlifting 2025 on the harmonized basis; powerlifting excludes athletes next to the kept women's 52 kg limit.")
    longtab("s_selection", "Selection into competing again: estimands with participation states and bounds", "p{8.4cm}rrrr",
            ["Estimand", "Estimate (s.e.) or bounds", "$\\bar y_1$", "Counterfactual", "n reform / comparison"], rows, note)
if os.path.exists(os.path.join(RES, "h05_windows.csv")):
    Wn = rd("h05_windows.csv"); rows = []
    for R in ["R18", "R25"]:
        rows.append(sect(RL[R], 5))
        for H, d in Wn[Wn.reform == R].groupby("window_days"):
            d = d.set_index(d.estimand.str[:30])
            g = lambda k: d[d.index.str.startswith(k)].iloc[0]
            a, b, c = g("effect on competing again with"), g("effect on competing again at o"), g("contrast among returners")
            rows.append([f"{int(H)} days", f"{f1(a.y1)}", es(a.est, a.se), es(b.est, b.se), es(c.est, c.se)])
    note = ("Athletes up to 3\\% above a new lower limit; the follow-up runs from the switch for the stated number of days, the baseline is unchanged. Return rate of the "
            "reform cohort in percent; effects in percentage points (doubly robust, cross-fitting split of the main analysis, standard errors clustered by person). 2025 on the harmonized basis.")
    if os.path.exists(os.path.join(RES, "h15_windows_2026announcement.csv")):
        W15 = rd("h15_windows_2026announcement.csv"); W15 = W15[W15.ended_before_2026_announcement == True]
        rows.append(sect("2025 reform, every follow-up ended on 2 November 2025, before the 2026 limits were announced", 5))
        for _, r in W15.iterrows():
            rows.append([f"{int(r.window_days)} days", "", es(r.return_effect, r.return_se), es(r.joint, r.joint_se), es(r.theta, r.theta_se)])
        note = note.replace("2025 on the harmonized basis.", "2025 on the harmonized basis. The IWF announced the 2026 limits on 3 November 2025, 63 days after France's switch, 155 days after "
                            "that of the United States and IWF events and 203 days after that of the United Kingdom; the last panel ends each 2025 follow-up, and that of its "
                            "comparison cohort, the day before the announcement (France 63 days; United States and IWF events up to 155; United Kingdom up to 203).")
    longtab("s_windows", "Follow-up windows: return, joint outcome and the contrast among returners", "lrrrr",
            ["Follow-up", "Return rate (\\%)", "Effect on returning", "Effect on returning at or below", "Contrast among returners"], rows, note)

# ------------------------------------------------------------------ s_bunchingformal (h06)
if os.path.exists(os.path.join(RES, "h06_bunching.csv")):
    Bt = rd("h06_bunching.csv"); S = rd("h06_bunching_sens.csv"); rows = []
    TL = {"removed": "removed", "new": "created", "retained": "kept"}
    for (nm, basis), d in Bt.groupby(["reform", "basis"], sort=False):
        rows.append(sect(f"{nm}" + (" (masses as recorded)" if (basis == "recorded" and nm.startswith("2025")) else (" (harmonized masses)" if basis == "harmonised" else "")), 6))
        for _, r in d.iterrows():
            rows.append([f"Limits {TL[r.limits]}, {tex(r.period)}", f1(r.b, 2), ci(r.lo, r.hi, 2), n0(r.n_limits), n0(r.n), ""])
    note = ("Excess mass under the limits as a share of the counterfactual count in the 1 kg under each limit, summed over the limits of each type: 0 means no bunching and 1 "
            "a density twice the counterfactual. The counterfactual is a cubic spline in body mass (knots every 4 kg) fitted to 0.5-kg bins outside the 1 kg under and over "
            "every limit of the outgoing and the incoming set, so that the excess under a limit is not measured against bands that hold the bunching of a nearby limit of the "
            "other set. 95\\% intervals from 300 Poisson bootstrap draws over athletes. Before: the four quarters before each federation's switch; after: the four quarters after it "
            "(120 days in 2026); incumbents had a record before the switch, entrants did not. USA Powerlifting kept the old classes in 2011, so its created limits had no force.")
    longtab("s_bunchingformal", "Bunching at removed, created and kept limits against a counterfactual density", "p{7.4cm}rrrrr",
            ["Limits and period", "Excess", "95\\% interval", "Limits", "Weigh-ins", ""], rows, note)
    rows = []
    for (nm, basis, typ), d in S.groupby(["reform", "basis", "limits"], sort=False):
        cells = []
        for (w, sp), e in d.groupby(["window_kg", "knot_spacing_kg"], sort=False):
            pre = e[e.period == "before"].b.iloc[0]; post = e[e.period == "after"].b.iloc[0]; cells.append(f"{f1(pre, 2)} / {f1(post, 2)}")
        rows.append([f"{nm}{' (harmonized)' if basis == 'harmonised' else ''}, limits {TL[typ]}"] + cells)
    note = "Excess before / after the switch under alternative windows under the limit and knot spacings of the counterfactual spline (main: 1 kg, 4 kg)."
    longtab("s_bunchingsens", "Bunching estimates under alternative windows and counterfactual densities", "p{6.4cm}rrrr",
            ["Reform and limits", "Window 0.5 kg", "Window 1.5 kg", "Knots 3 kg", "Knots 6 kg"], rows, note)

# ------------------------------------------------------------------ s_iv (h07)
if os.path.exists(os.path.join(RES, "h07_iv.csv")):
    P = rd("h07_iv.csv"); rows = []
    OL = {"dtot": "Total (\\%)", "dsn": "Best snatch (\\%)", "dcj": "Best clean and jerk (\\%)", "dsin": "Sinclair total (\\%)", "dsucc": "Successful attempts (pp)",
          "dbomb": "Competitions without a total (pp)", "dtot_first": "Total, first competition (\\%)"}
    for R in ["R18", "R25", "pooled"]:
        rows.append(sect({"R18": "2018 reform", "R25": "2025 reform", "pooled": "Pooled"}[R], 7))
        for o, lab in OL.items():
            d = P[(P.reform == R) & (P.outcome == o)]
            if not len(d): continue
            r = d.iloc[0]
            rows.append([lab, es(r.aipw_rf, r.aipw_rf_se, 2), es(r.rf, r.rf_se, 2), es(r.fs, r.fs_se, 1), f1(r.F, 0), es(r.iv, r.iv_se, 2), n0(r.n)])
    note = ("Athletes up to 3\\% (near) and 5\\% or more (far) above a new lower limit who competed again within 120 days. Reduced form: the near--far difference in the "
            "effect of the reform on performance, from the doubly robust estimates in each group (main text) and from least squares with the reform cohort interacted with "
            "being near, a cohort effect for each federation, the covariates and federation effects. First stage: the same least-squares regression with moving down "
            "(percentage points) as outcome, and $F$ the square of its $t$ statistic. 2SLS: the ratio of the least-squares reduced form and first stage, the change per athlete "
            "who moved down; it assumes that the reform affected near athletes, relative to far ones, only through moving down, which the reform's effect on gains of mass "
            "makes doubtful, so it is exploratory. Standard errors clustered by person; pooled by inverse-variance weights; 2025 on the harmonized basis.")
    longtab("s_iv", "Performance: reduced form, first stage and two-stage least squares", "p{4.4cm}rrrrrr",
            ["Outcome", "Reduced form, AIPW", "Reduced form, OLS", "First stage", "$F$", "2SLS", "n"], rows, note)

# ------------------------------------------------------------------ s_audits (h07, h10): 52 kg, timing, cleaning
if os.path.exists(os.path.join(RES, "h07_powerlifting52.csv")):
    A = rd("h07_powerlifting52.csv"); T = rd("h07_timing.csv"); C = rd("h07_cleaning.csv"); rows = [sect("Powerlifting 2011: athletes next to the kept women's 52 kg limit", 4)]
    for _, r in A.iterrows():
        rows.append([f"{cap(tex(r['sample']))}, {int(r.horizon)} days", es(r.get("est"), r.get("se")), f"{f1(r.get('y1'))} / {f1(r.get('cf', r.get('y0')))}", f"{n0(r.n1)} / {n0(r.n0)}"])
    rows.append(sect("Days from the switch (and from the announcement) to the first competition, near returners of the reform cohort", 4))
    for _, r in T.iterrows():
        rows.append([{"R18": "2018 weightlifting", "R25": "2025 weightlifting", "PL2011": "2011 powerlifting"}[r.reform],
                     f"{f1(r.days_switch_median, 0)} [{f1(r.days_switch_p25, 0)}, {f1(r.days_switch_p75, 0)}]",
                     (f"{f1(r.days_announce_median, 0)} [{f1(r.days_announce_p25, 0)}, {f1(r.days_announce_p75, 0)}]" if not pd.isna(r.get("days_announce_median")) else "--"), n0(r.athletes)])
    rows.append(sect("Records, linkage and the main effect", 4))
    for _, r in C.iterrows():
        if r.reform in ("R18", "R25"):
            rows.append([f"{'2018' if r.reform == 'R18' else '2025'}: {tex(r['sample'])}", es(r.est, r.se), f"Dropped {n0(r.dropped)}", f"{n0(r.n1)} / {n0(r.n0)}"])
        else:
            rows.append([cap(tex(r['sample'])), n0(r.est), (f"Removed {n0(r.dropped)}" if not pd.isna(r.dropped) else ""), ""])
    if os.path.exists(os.path.join(RES, "h11_limitfiles.csv")):
        L = rd("h11_limitfiles.csv")
        rows.append(sect("Results files that report the class limit as the body mass of every athlete", 4))
        for _, r in L.iterrows():
            mean = r.outcome.startswith("mean")
            rows.append([f"{'2018' if r.reform == 'R18' else '2025'}: {tex(r['sample'])}; {'mean change of mass (\\%)' if mean else 'moving down, near'}",
                         es(r.est, r.se, 2 if mean else 1), f"Flagged {n0(r.flagged_reform)} / {n0(r.flagged_comparison)}", f"{n0(r.n1)} / {n0(r.n0)}"])
    note = ("Top: effect on moving down among near returners of the 2011 powerlifting reform (percentage points; $\\bar y_1$ / counterfactual), with and without the athletes "
            "whose lower limit was the women's 52 kg limit, which the IPF kept. Middle: median and interquartile range of the days between the switch (or the announcement) and "
            "the first competition under the new limits. Bottom: the main effect after removing athletes with records that suggest a linkage or recording problem, and counts "
            "of the cleaning steps (records remaining and removed, all federations). The effects of the last two panels are medians over five cross-fitting splits, "
            "including the reference rows on all athletes, because removing athletes changes the folds and a single split can then give an unstable propensity fit; "
            "the main analysis uses the first split (22.1 and 25.9). Last panel: the main effect and the mean change of mass without athletes with a record "
            "from a results file that gives the class limit as the body mass of every athlete (flagged: athletes with such a record, reform / comparison cohort). "
            "2025 on the harmonized basis.")
    longtab("s_audits", "Audits: the kept powerlifting limit, timing of the first competition, cleaning and linkage", "p{8.6cm}rrr",
            ["Item", "Estimate (s.e.) or count", "Detail", "n reform / comparison"], rows, note)

# ------------------------------------------------------------------ s_prediction2 (h08)
if os.path.exists(os.path.join(RES, "h08_metrics_down.csv")):
    M = rd("h08_metrics_down.csv"); rows = []
    sel = M[M.model == "spline logit"]
    rows.append(sect("Selected model (spline logit), all returners, by training data", 8))
    for _, r in sel[sel.scope == "all returners"].iterrows():
        rows.append([cap(tex(r.training)), n0(r.n), f1(r.rate), f1(r.pred), f1(r.citl), f1(r.brier, 4), f1(r.auc, 3), f1(r.cal_slope, 2)])
    rows.append(sect("Frozen training data: models not shown in Supplementary Table \\ref{tab:s_benchmarks2026}, all returners", 8))
    fz = M[(M.training == "frozen code, frozen data") & (M.scope == "all returners") & M.model.isin(["behavioural logit", "behavioural logit + federation", "lookup by limit status and distance"])]
    for _, r in fz.iterrows():
        rows.append([cap(tex(r.model)), n0(r.n), f1(r.rate), f1(r.pred), f1(r.citl), f1(r.brier, 4), f1(r.auc, 3), f1(r.cal_slope, 2)])
    rows.append(sect("Frozen training data, selected model, by subgroup", 8))
    for _, r in sel[(sel.training == "frozen code, frozen data") & (sel.scope != "all returners")].iterrows():
        rows.append([cap(tex(r.scope)), n0(r.n), f1(r.rate), f1(r.pred), f1(r.citl), f1(r.brier, 4), f1(r.auc, 3), f1(r.cal_slope, 2)])
    note = ("Additional, exploratory analyses of the out-of-sample validation on the held-out 2026 reform; the frozen protocol, predictions and confirmatory tests are "
            "unchanged (Supplementary Notes 4 and 5). Moving down among returners within 120 days of August 1, 2026. Training data: frozen (records from August 1, 2026 "
            "withheld after cleaning); cleaned before the switch (the cleaning rules run only on records dated before August 1, 2026); harmonized 2025 (weigh-ins of the "
            "2025 reform and of the stable years 2023 and 2024 on the body-mass basis). Every model is refitted with the frozen code and hyperparameters. Lookup: training "
            "rate by status of the lower limit and distance band. Rate and prediction in percent; observed minus predicted in percentage points.")
    longtab("s_prediction2", "The held-out 2026 reform: training data, simple benchmarks and unseen athletes and federations", "p{6.2cm}rrrrrrr",
            ["Training data, model or subgroup", "n", "Observed", "Predicted", "Obs. $-$ pred.", "Brier", "AUC", "Slope"], rows, note)

# ------------------------------------------------------------------ s_rr (h13): event study with the reference before the announcement, relative magnitudes
if os.path.exists(os.path.join(RES, "h13_rr_preannouncement.csv")):
    Q = rd("h13_rr_preannouncement.csv"); rows = []
    for R in ["R18", "R25"]:
        rows.append(sect(RL[R] + f" (reference period {int(Q[Q.reform == R].reference.iloc[0])})", 3))
        g = lambda grp: Q[(Q.reform == R) & (Q.group == grp)].iloc[0]
        a_, b_ = g("near"), g("near minus far")
        rows.append(["First 120 days after the switch, relative to the reference", es(a_.post, a_.post_se), es(b_.post, b_.post_se)])
        rows.append(["Joint test of the pre-announcement coefficients, $p$", f1(a_.pre_p, 3), f1(b_.pre_p, 3)])
        rows.append(["Largest change between consecutive pre-announcement periods", f1(a_.max_pre_change, 2), f1(b_.max_pre_change, 2)])
        rows.append(["Periods from the reference to the first post-switch period, $k$", str(int(a_.k)), str(int(b_.k))])
        for M_ in [0.5, 1.0]:
            rows.append([f"Lower limit of the identified set, $\\bar M$ = {M_:g}", f1(a_[f"set_lo_M{M_}"]), f1(b_[f"set_lo_M{M_}"])])
            rows.append([f"Lower 95\\% confidence limit, $\\bar M$ = {M_:g}", f1(a_[f"ci_lo_M{M_}"]), f1(b_[f"ci_lo_M{M_}"])])
        rows.append(["Breakdown $\\bar M$: identified set; 95\\% confidence interval", f"{f1(a_.breakdown_identified, 2)}; {f1(a_.breakdown_ci, 2)}", f"{f1(b_.breakdown_identified, 2)}; {f1(b_.breakdown_ci, 2)}"])
    note = ("Event study of the share of weigh-ins at or below the new lower limit (percentage points) with athlete-by-cohort effects and federation-by-period effects, "
            "120-day periods from 24 months before to 4 months after the switch, and the reference period set to the last one that ends before the announcement; "
            "standard errors clustered by person. Near minus far: triple difference with athletes 5\\% or more above the new limit. Relative-magnitudes restriction of "
            "Rambachan and Roth (2023), under which every change in the violation of parallel trends after the reference period is at most $\\bar M$ times the largest change between "
            "consecutive periods before it (the last of them ending at the reference, normalized to zero), so the violation accumulated by the first post-switch period, "
            "$k$ periods after the reference, is at most $k\\bar M$ times that change; the periods between the announcement and the switch count as post-reference periods. "
            "Identified set: the estimate minus $k\\bar M$ times the estimated largest change. Confidence limit: projection from a simultaneous (sup-$t$) 95\\% band for the "
            "post-switch coefficient and the pre-announcement changes, which accounts for the sampling error of both and is conservative. Breakdown: the largest $\\bar M$ "
            "at which the lower limit stays above zero. 2025 on the harmonized basis.")
    longtab("s_rr", "Sensitivity of the event study to violations of parallel trends, reference before the announcement", "p{9.4cm}rr",
            ["", "Near", "Near minus far"], rows, note)

# ------------------------------------------------------------------ s_distribution (h12 and the reorganisation table): losses, gains and selection
if os.path.exists(os.path.join(RES, "h12_selection_distribution.csv")):
    Dd = rd("h12_selection_distribution.csv"); m6 = pd.read_csv(os.path.join(ROOT, "harmonized", "work", "h_main", "tables", "m6_reorganisation.csv")); rows = []
    SAMP = [("all athletes with a new limit on both sides", "A. All athletes with a new limit on both sides"),
            ("near the new lower limit (<3%)", "B. Athletes up to 3\\% above a new lower limit"),
            ("near the new upper limit (<3%)", "C. Athletes up to 3\\% below a new upper limit")]
    OUTL = {"lost 2% or more": "Lost 2\\% or more", "gained 2% or more": "Gained 2\\% or more", "changed by 2% or more in either direction": "Changed by 2\\% or more"}
    for smp, title in SAMP:
        rows.append(sect(title, 7))
        if smp.startswith("all"):
            M6L = [("mean change of mass (%)", "Mean change of mass (\\%)"), ("mean absolute change (%)", "Mean absolute change of mass (\\%)"),
                   ("standard deviation of the change of mass (%), reform and comparison", "Standard deviation of the change of mass (\\%)"),
                   ("follow-up mass outside the class of the new scale that held the baseline mass", "Follow-up mass outside the new class of the baseline mass"),
                   ("within 1 kg under a limit of the new scale", "Within 1 kg under a limit of the new set"),
                   ("within 1 kg under a limit of the old scale", "Within 1 kg under a limit of the old set")]
            for R in ["R18", "R25"]:
                rows.append([f"{RL[R]}: changes of mass and position among returners", "", "", "", "", "", ""])
                x = m6[m6.reform == R].set_index("outcome")
                for key, lab in M6L:
                    r = x.loc[key]; dd = 2 if ("change" in key and "2%" not in key) else 1
                    rows.append([f"\\quad {lab}", (f1(r.est, dd) if pd.isna(r.se) else es(r.est, r.se, dd)), f"{f1(r.y1, dd)} / {f1(r.cf, dd)}", "", "", "", f"{n0(r.n1)} / {n0(r.n0)}"])
        for R in ["R18", "R25"]:
            d = Dd[(Dd.reform == R) & (Dd["sample"] == smp)]
            if smp.startswith("near the new upper"): d = d[d.outcome != "changed by 2% or more in either direction"]
            tauS = d.iloc[0]
            rows.append([f"{RL[R]}: effect on competing again", es(tauS.tau_S, tauS.tau_S_se), "", "", "", "", ""])
            for _, r in d.iterrows():
                rows.append([f"\\quad {OUTL[r.outcome]}", es(r.theta, r.theta_se), f"{f1(r.theta_y1)} / {f1(r.theta_cf)}", es(r.joint, r.joint_se),
                             ci(r.lee_lo, r.lee_hi), ci(r.lee_cells_lo, r.lee_cells_hi), f"{n0(r.n1)} / {n0(r.n0)}"])
    note = ("Changes of body mass between the median weigh-in of the baseline year and that of the 120 days after the switch. Among returners: the contrast of the main "
            "analysis (doubly robust, cross-fitting split of the main analysis), with the share of the reform cohort and its counterfactual. Whole cohort: the effect on "
            "competing again with the stated change, counting athletes who did not compete again as 0, which needs no assumption about who competes again. Lee bounds: "
            "effect on athletes who would compete again under either set of limits, trimming the cohort with the higher return rate, pooled or within cells of "
            "federation, sex and distance band; within cells the bounds use the raw shares of each cell and are averaged with weights equal to the estimated number of "
            "always-returners of the reform cohort, so that they target the reform cohort, like the contrast among returners, but adjust only for the cell variables. "
            "Panel A, first rows: mean and mean absolute change of mass and position relative to the limits (doubly robust); for the standard deviation of the change, "
            "the first column is the reform cohort's minus the weighted comparison cohort's. "
            "Effects in percentage points, standard errors clustered by person. 2025 on the harmonized basis.")
    longtab("s_distribution", "Losses and gains of body mass: effects among returners, on the whole cohort and bounds for always-returners", "p{5.6cm}rrrrrr",
            ["", "Among returners", "Reform / counterfactual (\\%)", "Whole cohort", "Lee bounds, pooled", "Lee bounds, cells", "n returners"], rows, note, size="scriptsize", sep="3pt")
print("written:", sorted(os.listdir(OUT)))
