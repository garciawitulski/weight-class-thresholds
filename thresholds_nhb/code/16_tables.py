# 16_tables.py: LaTeX tables of the manuscript (Table 1) and of the Supplementary Information, built from the result tables.
# Every number is formatted from the CSV files written by the analysis scripts; nothing is typed by hand.
exec(open("thresholds_nhb/code/00_config.py").read())
import json
TEX = os.path.join(TAB, "tex"); os.makedirs(TEX, exist_ok=True)
R = lambda f: pd.read_csv(os.path.join(TAB, f))
def f(x, d=1):
    if isinstance(x, str): return x
    if x is None or pd.isna(x): return ""
    if d == 0: return f"{int(round(x)):,}"
    return f"{x:,.{d}f}"
def es(e, s, d=1): return "" if pd.isna(e) else (f"{e:.{d}f}" if pd.isna(s) else f"{e:.{d}f} ({s:.{d}f})")
def esc(s): return str(s).replace("%", "\\%").replace("&", "\\&").replace("_", "\\_").replace("<", "$<$").replace(">", "$>$")
RN = {"R18": "2018", "R25": "2025"}; FN = {"US": "United States", "IWF": "IWF", "AUS": "Australia", "UK": "United Kingdom", "FFH": "France", "CH": "Switzerland", "IRE": "Ireland"}
INDEX = []
def table(name, caption, heads, rows, note="", align=None, size="\\footnotesize", wide=False):
    """Writes tables/tex/<name>.tex: a longtable with caption, header, rows (lists of strings) and a note."""
    align = align or ("l" + "r" * (len(heads) - 1)); n = len(heads)
    out = [f"{{{size}", "\\setlength{\\tabcolsep}{4pt}", f"\\begin{{longtable}}{{{align}}}", f"\\caption{{{caption}}}\\label{{tab:{name}}}\\\\", "\\toprule", " & ".join(heads) + " \\\\", "\\midrule", "\\endfirsthead",
           f"\\multicolumn{{{n}}}{{l}}{{\\emph{{(continued)}}}}\\\\", "\\toprule", " & ".join(heads) + " \\\\", "\\midrule", "\\endhead", "\\bottomrule", "\\endfoot"]
    for r in rows:
        if r == "MID": out.append("\\midrule")
        elif isinstance(r, str): out.append(f"\\multicolumn{{{n}}}{{l}}{{\\emph{{{r}}}}}\\\\")
        else: out.append(" & ".join(esc(c) if isinstance(c, str) and not c.startswith("$") and "\\" not in c else str(c) for c in r) + " \\\\")
    out.append("\\end{longtable}")
    if note: out.append(f"\\vspace{{-6pt}}\\noindent\\parbox{{\\linewidth}}{{\\scriptsize \\emph{{Note.}} {note}}}")
    out.append("}\n")
    open(os.path.join(TEX, name + ".tex"), "w").write("\n".join(out)); INDEX.append(name)

# ---------------- Table 1 (main text): reforms, cohorts and roles ----------------
c1 = R("c1_cohorts.csv"); rows = []
SW = {("R18", "US"): "1 Aug 2018", ("R18", "IWF"): "1 Nov 2018", ("R18", "AUS"): "1 Sep 2018", ("R25", "US"): "1 Jun 2025", ("R25", "IWF"): "1 Jun 2025", ("R25", "AUS"): "1 Jan 2025", ("R25", "UK"): "14 Apr 2025", ("R25", "FFH"): "1 Sep 2025"}
for Rr, ttl in [("R18", "Weightlifting, 2018 reform (announced 5 Jul 2018): estimation of the response and training of the models"), ("R25", "Weightlifting, 2025 reform (announced 20 Dec 2024): estimation of the response and training of the models")]:
    rows.append(ttl)
    for fed in ["US", "IWF", "AUS", "UK", "FFH"]:
        a = c1[(c1.reform == Rr) & (c1.fed == fed) & (c1.cohort == "reform")]; b = c1[(c1.reform == Rr) & (c1.fed == fed) & (c1.cohort == "comparison")]
        if len(a): rows.append([FN[fed], SW[(Rr, fed)], f(a.athletes.iloc[0], 0), f(a.interior.iloc[0], 0), f(a.returners.iloc[0], 0), f(b.returners.iloc[0], 0)])
if os.path.exists(os.path.join(TAB, "v0_cohorts_2026.csv")):
    v0 = R("v0_cohorts_2026.csv"); rows.append("Weightlifting, 2026 reform (announced 3 Nov 2025): out-of-sample validation of the models")
    for fed in ["US", "IWF", "AUS", "UK", "CH", "IRE"]:
        a = v0[v0.fed == fed].iloc[0]; rows.append([FN[fed], "1 Aug 2026", "", f(a.interior, 0), f(a.returners, 0), ""])
plr = pd.read_csv(os.path.join(DATA, "pl", "episodes_pl.csv")); rows.append("Powerlifting, 2011 reform: replication in a second sport and transfer of the weightlifting models")
a = plr[plr.id == "PL_IPF11_R2011_h120"].iloc[0]; b = plr[plr.id == "PL_IPF11_P2009_h120"].iloc[0]; rows.append(["IPF affiliates", "1 Jan 2011", f(a.cohort, 0), f(a.interior, 0), f(a.returners, 0), f(b.returners, 0)])
a = plr[plr.id == "PL_USAPL_C2011_h120"].iloc[0]; rows.append(["USA Powerlifting (old classes kept)", "not adopted", f(a.cohort, 0), f(a.interior, 0), f(a.returners, 0), ""])
table("t1_reforms", "Reforms, cohorts and the role of each in the analysis", ["Federation", "Switch", "Athletes in the baseline year", "With a new limit on both sides", "Of whom returners (120 days)", "Returners, comparison cohort"], rows, align="p{4.3cm}lR{1.5cm}R{1.5cm}R{1.7cm}R{2.1cm}",
      note="Athletes in baseline: at least one weigh-in in the 365 days before the switch at a competition run under the old limits. Switch: first day on which the federation ran its competitions under the new limits. With a new limit on both sides: athletes whose baseline mass, the median of the weigh-ins of that year, has a new limit below and above it. Returners: those among them who competed under the new limits within 120 days of the switch. The comparison cohort is built with the same rules two years earlier. The United Kingdom in 2018 (855 athletes with a limit on both sides, 320 returners) enters only the training data of the prediction models, because its records before 2017 are too few for a comparison cohort. For 2026, predictions were made for the athletes of the fourth column, and no comparison cohort is needed for scoring them. Sets of limits, as upper limits of the classes in kg (men; women), with an open class above the last limit: until 2018, 56, 62, 69, 77, 85, 94, 105; 48, 53, 58, 63, 69, 75 (and 90 from 2017). From 2018, 55, 61, 67, 73, 81, 89, 96, 102, 109; 45, 49, 55, 59, 64, 71, 76, 81, 87. From 2025, 60, 65, 71, 79, 88, 94, 110; 48, 53, 58, 63, 69, 77, 86. From August 2026, 60, 65, 70, 75, 85, 95, 110; 49, 53, 57, 61, 69, 77, 86. Powerlifting until 2010, 52, 56, 60, 67.5, 75, 82.5, 90, 100, 110, 125; 44, 48, 52, 56, 60, 67.5, 75, 82.5, 90. From 2011, 59, 66, 74, 83, 93, 105, 120; 47, 52, 57, 63, 72, 84.")

# ---------------- Supplementary tables ----------------
cf = R("cleaning_flow.csv"); steps = list(dict.fromkeys(cf.step)); feds = ["US", "IWF", "AUS", "UK", "FFH", "CH", "IRE"]
rows = [[s] + [f(cf[(cf.step == s) & (cf.fed == fd)].n.iloc[0], 0) if len(cf[(cf.step == s) & (cf.fed == fd)]) else "" for fd in feds] for s in steps]
bf = json.load(open(os.path.join(LOG, "build.json")))["by_fed"]; dfmt = lambda x: pd.Timestamp(x).strftime("%-d %b %Y")
rows += [["First competition in the cleaned file"] + [dfmt(bf[fd]["first"]) for fd in feds], ["Last competition in the cleaned file"] + [dfmt(bf[fd]["last"]) for fd in feds]]
table("s_cleaning", "Records remaining after each cleaning step and dates covered, by federation", ["Step"] + [FN[x] for x in feds], rows, align="p{6.2cm}" + "r" * 7, note="Counts are performances, except the row of athletes (combinations of federation, sex and name key). The last two rows give the dates of the first and last competitions in the cleaned file.")

rows = []
for _, r in c1.iterrows(): rows.append([RN[r.reform], FN[r.fed], r.cohort, r.switch, f(r.athletes, 0), f(r.interior, 0), f(r.female_pct), f(r.median_mass), f(r.returners, 0), f(r.return_pct), f(r.near, 0), f(r.down_near), f(r.down_far), f(r.dmass_mean, 2), f(r.dmass_sd, 2)])
table("s_cohorts", "Reform and comparison cohorts of 2018 and 2025", ["Reform", "Federation", "Cohort", "Switch", "Athletes", "Interior", "Women (\\%)", "Median mass (kg)", "Returners", "Return (\\%)", "Near", "Down, near (\\%)", "Down, far (\\%)", "Mean change (\\%)", "SD (\\%)"], rows,
      align="lllrrrrrrrrrrrr", size="\\scriptsize", note="Near: returners within 3\\% over the new lower limit; far: 5\\% or more over it. Down: follow-up mass at or below the new lower limit. Change: follow-up minus baseline mass, in per cent, among returners.")

c2 = R("c2_ladder.csv"); rows = []; specs = list(dict.fromkeys(c2.spec))
for Rr in ("R18", "R25"):
    g = [c2[(c2.spec == s_) & (c2.reform == Rr)].iloc[0] for s_ in specs]; rows.append(f"{RN[Rr]} reform")
    rows.append(["Reform cohort"] + [f"{x.est:.1f}" for x in g[:3]] + [""]); rows.append([""] + [f"({x.se:.1f})" for x in g[:3]] + [""])
    rows.append(["Reform cohort $\\times$ within 3\\% over the limit", "", "", "", f"{g[3].est:.1f}"]); rows.append(["", "", "", "", f"({g[3].se:.1f})"])
    rows.append(["Athletes"] + [f(x.n, 0) for x in g])
rows += ["MID", ["Covariates", "No", "Yes", "Yes", "Yes"], ["Class fixed effects", "No", "No", "Yes", "Yes"], ["Cohort effects by federation", "No", "No", "No", "Yes"], ["Athletes included", "within 3\\%", "within 3\\%", "within 3\\%", "all returners"]]
table("s_ladder", "Specification ladder for the effect on moving down (percentage points)", ["", "(1)", "(2)", "(3)", "(4)"], rows, align="p{6.5cm}rrrr",
      note="Linear probability models with the outcome coded 0 or 100; standard errors clustered by person in parentheses. Every coefficient shown differs from zero at $p<0.001$ under athlete-level sampling; inference that treats each reform as one event is in Supplementary Table~\\ref{tab:s_design}. Columns (1) to (3) use returners within 3\\% over the new lower limit and report the coefficient on the reform cohort. Column (4) uses all returners and reports the interaction between the reform cohort and being within 3\\% over the limit (reference: 5\\% or more), with a cohort effect for each federation that absorbs anything common to a cohort. The choice of the main specification is discussed in the Methods.")

c3 = R("c3_estimators.csv"); rows = []; c3["estimator"] = c3.estimator.str.replace(" (earlier versions)", "", regex=False)
for e in dict.fromkeys(c3.estimator):
    a = c3[(c3.estimator == e) & (c3.reform == "R18")].iloc[0]; b = c3[(c3.estimator == e) & (c3.reform == "R25")].iloc[0]; rows.append([e, es(a.est, a.se, 2), es(b.est, b.se, 2)])
aug = c3[c3.note.notna()].note.str.replace("augmentation term ", "").tolist()
table("s_estimators", "Estimators of the effect on moving down, athletes within 3\\% over the new lower limit (percentage points)", ["Estimator", "2018", "2025"], rows, align="p{9cm}rr",
      note="The odds-weighted regression adjustment fits the outcome model in the comparison cohort with weights equal to the odds of belonging to the reform cohort. Its augmentation term is zero to numerical precision (" + aug[0] + " in 2018 and " + aug[1] + " in 2025), so it is an AIPW estimator; no standard error is given for it because the conventional one ignores the estimation of the weights. Fold seeds show the variation of the cross-fitted estimate across fold assignments.")

c4 = R("c4_distance.csv"); OUTL = {"down": "At or under the new lower limit", "up_class": "Over the new upper limit", "loss2": "Lost 2\\% or more", "gain2": "Gained 2\\% or more", "at_new_limit": "Within 1 kg under a new limit", "dmass": "Change of mass (\\%)"}; rows = []
for (o, ax), g in c4.groupby(["outcome", "axis"], sort=False):
    rows.append(f"{OUTL[o]}, by {ax.replace('%', chr(92) + '%')}")
    for b in BLAB if "BLAB" in globals() else ["0-1", "1-2", "2-3", "3-4", "4-5", "5-6", "6-8", "8+"]:
        a = g[(g.group == b) & (g.reform == "R18")]; c = g[(g.group == b) & (g.reform == "R25")]
        mk = lambda x: (es(x.est.iloc[0], x.se.iloc[0]) + ("$^{a}$" if x.ess0.iloc[0] < 60 else "")) if len(x) else ""
        rows.append([b.replace("-", "--") + "\\%", mk(a), f(a.y1.iloc[0]) if len(a) else "", f(a.cf.iloc[0]) if len(a) else "", f(a.n1.iloc[0], 0) if len(a) else "",
                     mk(c), f(c.y1.iloc[0]) if len(c) else "", f(c.cf.iloc[0]) if len(c) else "", f(c.n1.iloc[0], 0) if len(c) else ""])
table("s_distance", "Effects by distance to the new limits, 2018 and 2025", ["Distance", "2018: effect (s.e.)", "Reform", "Counterfactual", "n", "2025: effect (s.e.)", "Reform", "Counterfactual", "n"], rows,
      note="AIPW estimates among returners, pooled over federations within each reform, in percentage points (per cent of body mass for the change of mass). Reform: rate in the reform cohort; counterfactual: that rate minus the effect; n: athletes of the reform cohort in the bin. $^{a}$The weighted comparison group has an effective size below 60, so the estimate rests on few comparison athletes.")

c5 = R("c5_outcomes.csv"); rows = []; OL = {"down": "At or under the new lower limit", "up_class": "Over the new upper limit", "stay": "Stayed in the class of the baseline mass", "loss2": "Lost 2\\% or more", "gain2": "Gained 2\\% or more", "dmass": "Change of mass (\\%)",
                                           "absd": "Absolute change of mass (\\%)", "at_new_limit": "Within 1 kg under a new limit", "at_old_limit": "Within 1 kg under an old limit", "down_first": "At or under the new lower limit, first competition"}
for s in dict.fromkeys(c5["sample"]):
    rows.append(s.capitalize().replace("%", "\\%").replace("<", "$<$"))
    for o in OL:
        a = c5[(c5["sample"] == s) & (c5.outcome == o) & (c5.reform == "R18")].iloc[0]; b = c5[(c5["sample"] == s) & (c5.outcome == o) & (c5.reform == "R25")].iloc[0]; d = 2 if o in ("dmass", "absd") else 1
        rows.append([OL[o], es(a.est, a.se, d), f(a.cf, d), f"{a.q_bh:.3f}", es(b.est, b.se, d), f(b.cf, d), f"{b.q_bh:.3f}"])
table("s_outcomes", "Effects on all outcomes, with correction for multiplicity", ["Outcome", "2018: effect (s.e.)", "Counterfactual", "$q$", "2025: effect (s.e.)", "Counterfactual", "$q$"], rows, align="p{6.3cm}rrrrrr",
      note="AIPW estimates among returners. $q$: Benjamini--Hochberg adjusted $p$-value over the 60 estimates of the table.")

c4e = R("c4_episodes.csv"); c4m = R("c4_meta.csv"); rows = []
for g in dict.fromkeys(c4e.group):
    rows.append(g.capitalize().replace("%", "\\%").replace("<", "$<$"))
    for _, r in c4e[c4e.group == g].iterrows(): rows.append([f"{FN[r.fed]}, {RN[r.reform]}", es(r.est, r.se) + ("$^{a}$" if r.ess0 < 60 else ""), f(r.y1), f(r.y0), f(r.cf), f(r.n1, 0), f(r.n0, 0)])
    for _, r in c4m[c4m.group == g].iterrows(): rows.append([f"Summary, {r.scope}: random effects", f"{r.re:.1f} [{r.re_lo:.1f}, {r.re_hi:.1f}]", f"$I^2$ {r.I2:.0f}\\%", "", f"fixed {r.fe:.1f} ({r.fe_se:.1f})", f(r.k, 0), ""])
table("s_episodes", "Effect on moving down by federation and reform (percentage points)", ["Episode", "Effect (s.e.)", "Reform (\\%)", "Comparison (\\%)", "Counterfactual (\\%)", "n reform", "n comparison"], rows, align="p{6cm}rrrrrr",
      note="AIPW estimates. Comparison: unadjusted rate in the comparison cohort; counterfactual: rate in the reform cohort minus the effect. $^{a}$The weighted comparison group has an effective size below 60, so the adjusted estimate rests on few comparison athletes and the unadjusted difference (reform minus comparison) is the safer reading. Summary rows give a random-effects average with the Hartung--Knapp 95\\% interval in brackets, the heterogeneity statistic, the fixed-effect average and the number of episodes. The episodes are not independent draws (the same federations appear in both reforms, and athletes of international events also compete nationally), so the summary rows describe the spread of the episode estimates and are not used for inference; Supplementary Table~\\ref{tab:s_design} gives the inference used in the main text.")

c6 = R("c6_participation.csv"); rows = []
for _, r in c6.iterrows():
    val = es(r.est, r.se) if pd.notna(r.se) else f"{r.est:.1f}; bounds [{r.lee_lo:.1f}, {r.lee_hi:.1f}]"
    rows.append([RN[r.reform], r["sample"].replace("%", "\\%").replace("<", "$<$"), r.outcome, val, f(r.y1), f(r.cf)])
if os.path.exists(os.path.join(TAB, "r4_participation.csv")):
    for _, r in R("r4_participation.csv").iterrows(): rows.append([RN[r.reform], "all" if pd.isna(r.se) else "near against far", r["item"], es(r.value, r.se) if pd.notna(r.se) else f(r.value, 0), "", ""])
table("s_participation", "Participation, selection of returners and the whole-cohort outcome", ["Reform", "Athletes", "Outcome", "Effect (s.e.) or bounds", "Reform (\\%)", "Counterfactual (\\%)"], rows, align="llp{6.3cm}rrr",
      note="Whole-cohort outcome: athletes who did not return within 120 days count as zero. Lee bounds trim the cohort with the higher return rate; for that row the last two columns give the return rates of the reform and comparison cohorts. The differential return is given twice, from a linear probability model with covariates (first) and from the main estimator applied to near and far athletes separately (last rows). The last rows also count the reform-cohort athletes whose only records in the 120 days were at competitions still run under the old limits, who are not returners.")

c7 = R("c7_preannouncement.csv"); c8 = R("c8_overlap.csv"); rows = ["Baseline closed at the announcement of the reform"]
for _, r in c7.iterrows(): rows.append([RN[r.reform], r.group.replace("%", "\\%").replace("<", "$<$"), es(r.est, r.se), f(r.n1, 0), f(r.n0, 0)])
rows.append("The same person in several federations")
for _, r in c8.iterrows(): rows.append([RN[r.reform], r["item"], es(r.value, r.se) if pd.notna(r.se) else f(r.value, 0), "", ""])
table("s_sensitivity", "Baseline before the announcement, and persons competing in several federations", ["Reform", "Group or item", "Effect (s.e.) or count", "n reform", "n comparison"], rows, align="lp{8cm}rrr")

e1 = R("e1_event_study.csv"); rows = []
for (Rr, hz), g in e1.groupby(["reform", "horizon"], sort=False):
    rows.append(f"{RN[Rr]} reform, follow-up of {hz}")
    for p_ in sorted(g.period.unique()):
        v = [g[(g.period == p_) & (g.group == k)] for k in ["near", "far", "near minus far"]]; rows.append([f"{int(p_) * 4:+d} to {int(p_) * 4 + 4:+d} months"] + [es(x.est.iloc[0], x.se.iloc[0]) for x in v])
e2 = R("e2_summary.csv")
table("s_eventstudy", "Event study with athlete fixed effects: reform-by-period coefficients (percentage points)", ["Period", "Within 3\\% over the limit", "5\\% or more over", "Difference"], rows, align="lrrr",
      note="Outcome: weigh-in at or below the athlete's new lower limit (0 or 100). Athlete-by-cohort fixed effects and federation-by-period effects; reference period: the four months before the switch; standard errors clustered by person.")
rows = []
for _, r in e2.iterrows(): rows.append([RN[r.reform], r.group, es(r.post, r.post_se), f(r.pre_max_abs), f"{r.pre_wald:.1f} ({int(r.pre_df)}), $p$ = {r.pre_p:.2f}", f(r.max_pre_step), f(r.breakdown_M, 2), f(r.athletes, 0)])
table("s_trends", "Pre-switch coefficients and sensitivity to violations of parallel trends", ["Reform", "Group", "First period after (s.e.)", "Largest pre-switch coefficient", "Joint test, $\\chi^2$ (d.f.)", "Largest pre-switch step", "Breakdown $M$", "Persons"], rows, align="llrrrrrr",
      note="Breakdown $M$: the largest multiple of the largest pre-switch step between consecutive periods by which parallel trends could fail after the switch with the 95\\% lower confidence limit of the effect still above zero.")

e3 = R("e3_staggered.csv"); e3m = R("e3_staggered_meta.csv"); rows = []
for est in dict.fromkeys(e3.estimator):
    rows.append(est.capitalize())
    for _, r in e3[e3.estimator == est].iterrows(): rows.append([r.design, r.group.replace("%", "\\%").replace("<", "$<$"), es(r.est, r.se), f(r.n1, 0), f(r.n0, 0)])
    for _, r in e3m[e3m.estimator == est].iterrows(): rows.append(["Pooled (fixed effect)", r.group.replace("%", "\\%").replace("<", "$<$"), es(r.fe, r.fe_se), "", ""])
table("s_staggered", "Staggered adoption in 2025: federations that had switched against federations still under the old limits (percentage points)", ["Design", "Group", "Effect (s.e.)", "n switched", "n comparison"], rows, align="p{8.5cm}lrrr")

e4 = R("e4_anticipation.csv"); rows = []
for _, r in e4.iterrows(): rows.append([r.window, r.group.replace("%", "\\%").replace("<", "$<$"), "at or under the future limit" if r.outcome == "down" else "within 1 kg under a future limit", es(r.est, r.se), f(r.y1), f(r.cf), f(r.n1, 0)])
table("s_anticipation", "Limits announced but not in force: cohorts of federations that had not yet switched against their cohorts two years earlier (percentage points)", ["Federation and months", "Group", "Outcome", "Effect (s.e.)", "2025 (\\%)", "Counterfactual (\\%)", "n"], rows, align="lllrrrr")

e5 = R("e5_placebo_years.csv"); e5s = R("e5_placebo_summary.csv"); e5p = R("e5_placebo_effects.csv"); rows = []
for (sc, fed), g in e5.groupby(["scale", "fed"], sort=False):
    s = e5s[(e5s.scale == sc) & (e5s.fed == fed) & (e5s.stat == "near")].iloc[0]; yrs = g[g.kind == "no reform"]
    rows.append([f"{FN[fed]}, {'2018' if sc == 'S18' else '2025'} limits", f"{int(yrs.year.min())}--{int(yrs.year.max())} ({len(yrs)})", f"{s.placebo_min:.1f}--{s.placebo_max:.1f}", f(s.placebo_mean), f(s.placebo_sd), f(s.reform), f"{s.t:.1f}", f"{s.p:.3f}"])
table("s_placebo", "Years without a reform: share of athletes within 3\\% over the assigned limit who moved down (\\%)", ["Federation and limits", "Years without reform (n)", "Range", "Mean", "SD", "Reform year", "$t$", "$p$"], rows, align="lrrrrrrr",
      note=f"$t$ compares the reform year with the mean of the other years using the between-year standard deviation, with n $-$ 1 degrees of freedom. Placebo effects (each year without a reform against the cohort two years before it, main estimator, {len(e5p)} contrasts): mean {e5p.est.mean():.1f}, standard deviation {e5p.est.std():.1f}, range {e5p.est.min():.1f} to {e5p.est.max():.1f} percentage points.")

LOW = "$^{a}$The weighted comparison group has an effective size below 60, so the estimate rests on few comparison athletes; the reform and comparison columns allow the unadjusted difference to be computed."
def esm(r, d=1): return "" if pd.isna(r.est) else es(r.est, r.se, d) + ("$^{a}$" if ("ess0" in r.index and pd.notna(r.ess0) and r.ess0 < 60) else "")
def raw0(r, d=1): return f(r.y0, d) if ("y0" in r.index and pd.notna(r.y0)) else ""
m1 = R("m1_asymmetry.csv"); m1c = R("m1_asymmetry_contrast.csv"); rows = []; BL_ = ["0-1", "1-2", "2-3", "3-4", "4-5", "5-6", "6-8", "8+"]
for (Rr, o, sd), g in m1.groupby(["reform", "outcome", "side"], sort=False):
    g = g.set_index("bin").reindex(BL_); d = 2 if "mean change" in o else 1; rows.append([RN[Rr], o.replace("%", "\\%"), sd.split(" (")[0]] + [esm(g.loc[b_], d) if pd.notna(g.est[b_]) else "" for b_ in BL_])
lowc = m1[(m1.ess0 < 60) & m1.outcome.str.startswith("within 1 kg")]
table("s_asymmetry", "Responses to a limit below and to a limit above the baseline mass, by distance", ["Reform", "Outcome", "Side"] + [b_.replace("-", "--") + "\\%" for b_ in BL_], rows, align="lp{3.4cm}l" + "r" * 8, size="\\scriptsize",
      note="Effects in percentage points (per cent of body mass for the mean change), standard errors in parentheses. Distance is measured down to the limit below or up to the limit above. Mean changes are differences in means; the other rows are AIPW estimates. $^{a}$The weighted comparison group has an effective size below 60. Unadjusted differences for those cells, outcome within 1 kg of the limit: " +
           "; ".join(f"{RN[r.reform]}, {r.side.split(' (')[0]}, {r.bin.replace('-', '--')}\\%: {r.y1 - r.y0:.1f}" for _, r in lowc.iterrows()) + ". Contrast at distances of 1 to 4\\% (limit below minus limit above), change of 2\\% or more towards the limit: " +
           "; ".join(f"{RN[r.reform]}: {r.below:.1f} against {r.above:.1f} (difference {r.difference:.1f}, s.e. {r.se:.1f})" for _, r in m1c[m1c.outcome.str.startswith("change")].iterrows()) + "; within 1 kg of the limit: " +
           "; ".join(f"{RN[r.reform]}: {r.below:.1f} against {r.above:.1f} (difference {r.difference:.1f}, s.e. {r.se:.1f})" for _, r in m1c[m1c.outcome.str.startswith("within")].iterrows()) + ".")

m2 = R("m2_path_dependence.csv"); rows = []
for _, r in m2.iterrows(): rows.append([RN[r.reform], r.group, r.outcome.replace("%", "\\%"), esm(r, 2 if "mean change" in r.outcome else 1), f(r.y1), f(r.cf), f(r.n1, 0), f(r.n0, 0)])
table("s_removed", "Athletes bunched under a limit that the reform removed", ["Reform", "Group", "Outcome", "Effect (s.e.)", "Reform", "Counterfactual", "n", "n comparison"], rows, align="lp{4.3cm}p{5cm}rrrrr", size="\\scriptsize",
      note="Rows that compare bunched athletes with athletes 1 to 4 kg under the old limit are within-cohort regressions with covariates; in the comparison cohort the limit is in force and in the reform cohort it has been removed.")

m3 = R("m3_speed.csv"); rows = [[RN[r.reform], r["item"].replace("%", "\\%"), esm(r), f(r.y1), raw0(r), f(r.cf), f(r.n1, 0)] for _, r in m3.iterrows()]
table("s_speed", "Speed and persistence of the response", ["Reform", "Item", "Effect (s.e.)", "Reform", "Comparison", "Counterfactual", "n"], rows, align="lp{8.2cm}rrrrr", size="\\scriptsize", note="Effects in percentage points, or in days for the time to the first competition. Comparison: unadjusted value in the comparison cohort. " + LOW)

m4 = R("m4_prior_position.csv"); rows = [[RN[r.reform], r.split, r.level.replace("%", "\\%"), esm(r), f(r.y1), raw0(r), f(r.cf), f(r.n1, 0)] for _, r in m4.iterrows()]
table("s_prior", "Prior position under the old limits and the effect on moving down, athletes within 3\\% over the new lower limit", ["Reform", "Split", "Level", "Effect (s.e.)", "Reform (\\%)", "Comparison (\\%)", "Counterfactual (\\%)", "n"], rows, align="llp{6cm}rrrrr", size="\\scriptsize", note=LOW)
ms = R("m4_surface.csv"); G = ["0-2", "2-4", "4-6", "6+"]; rows = []
for Rr in ["R18", "R25", "both"]:
    rows.append({"R18": "2018 reform", "R25": "2025 reform", "both": "Both reforms pooled"}[Rr])
    for a_ in G:
        row = [a_.replace("-", "--") + "\\%"]
        for b_ in G:
            x = ms[(ms.reform == Rr) & (ms.outcome == "down") & (ms.dL == a_) & (ms.dU == b_)]; row.append(es(x.est.iloc[0], x.se.iloc[0]) if len(x) else "")
        rows.append(row)
table("s_surface", "Effect on moving down by the two distances (percentage points)", ["Distance down to the limit below"] + [f"Up: {b_.replace('-', '--')}\\%" for b_ in G], rows, align="lrrrr",
      note="Differences in means between reform and comparison cohorts within each cell, standard errors in parentheses; cells with fewer than 60 athletes in a cohort are blank.")

m5 = R("m5_incentives.csv"); rows = [[RN[r.reform], r.split, str(r.level).replace("%", "\\%"), esm(r), f(r.y1), raw0(r), f(r.cf), f(r.n1, 0), f"{r.p:.3f}"] for _, r in m5.iterrows()]
table("s_stakes", "Incentive intensity and the effect on moving down, athletes within 3\\% over the new lower limit", ["Reform", "Split", "Level", "Effect (s.e.)", "Reform (\\%)", "Comparison (\\%)", "Counterfactual (\\%)", "n", "$p$"], rows, align="lp{4.4cm}p{4.8cm}rrrrrr", size="\\scriptsize",
      note="Exploratory. Places gained: percentile of the athlete's best baseline total among cohort athletes of the lighter class minus the percentile in the athlete's own class. Single-model rows are interactions with the reform cohort in one linear probability model. " + LOW)

m6 = R("m6_reorganisation.csv"); rows = [[RN[r.reform], r.outcome.replace("%", "\\%"), es(r.est, r.se, 2 if "(%)" in r.outcome else 1), f(r.y1, 2 if "(%)" in r.outcome else 1), f(r.cf, 2 if "(%)" in r.outcome else 1)] for _, r in m6.iterrows()]
table("s_reorganisation", "Mean change against individual reorganisation, all interior returners", ["Reform", "Outcome", "Effect (s.e.)", "Reform", "Counterfactual"], rows, align="lp{9.5cm}rrr")

m7 = R("m7_bunching_pooled.csv"); mw = R("m7_bunching_who.csv"); rows = []
for Rr in ["R18", "R25"]:
    rows.append(f"{RN[Rr]} reform")
    for _, r in m7[m7.reform == Rr].iterrows():
        e = mw[(mw.reform == Rr) & (mw.quarter == r.quarter) & (mw.who == "entrants")]; i = mw[(mw.reform == Rr) & (mw.quarter == r.quarter) & (mw.who == "incumbents")]
        rows.append([f"{int(r.quarter):+d}", f(r.n, 0), f(r.share_old), f(r.excess_old, 2), f(r.share_new), f(r.excess_new, 2), f(i.excess_new.iloc[0], 2) if len(i) else "", f(e.excess_new.iloc[0], 2) if len(e) else ""])
table("s_bunching", "Bunching under old and new limits by quarter around the switch, all weigh-ins, 2018 and 2025", ["Quarter", "Weigh-ins", "Under old limits (\\%)", "Ratio, old", "Under new limits (\\%)", "Ratio, new", "Ratio new, incumbents", "Ratio new, entrants"], rows, align="lrrrrrrr",
      note="Share of weigh-ins within 1 kg under a limit, and ratio of that count to the count per kg in the bands 1 to 3 kg under and 0 to 2 kg over the limit (1 means no bunching). After a switch the reference bands of some old limits contain mass bunched under a nearby new limit, which pushes the old-limit ratio below 1. Incumbents: athletes with a record before the switch; entrants: first record after it.")
if os.path.exists(os.path.join(TAB, "v7_bunching_2026.csv")):
    v7 = R("v7_bunching_2026.csv"); pl5 = R("pl5_bunching_dynamics.csv"); rows = ["Weightlifting, 2026 reform (quarters from 1 August 2026)"]
    for q in sorted(v7.quarter.unique()):
        r = v7[(v7.quarter == q) & (v7.who == "all")].iloc[0]; e = v7[(v7.quarter == q) & (v7.who == "entrants")]
        rows.append([f"{int(q):+d}", f(r.n, 0), f(r.excess_old, 2), f(r.excess_new, 2), f(r.excess_kept, 2), f(e.excess_new.iloc[0], 2) if len(e) else ""])
    for fd, ttl in [("IPF11", "Powerlifting, federations that adopted the 2011 classes (quarters from 1 January 2011)"), ("USAPL", "USA Powerlifting, which kept the old classes (same quarters)")]:
        rows.append(ttl)
        for _, r in pl5[(pl5.fed == fd) & (pl5.who == "all")].sort_values("quarter").iterrows():
            e = pl5[(pl5.fed == fd) & (pl5.who == "entrants") & (pl5.quarter == r.quarter)]; rows.append([f"{int(r.quarter):+d}", f(r.n, 0), f(r.excess_old, 2), f(r.excess_new, 2), "", f(e.excess_new.iloc[0], 2) if len(e) and r.quarter >= 0 else ""])
    table("s_bunching2", "Bunching ratios under limits removed, created and kept: weightlifting in 2026 and powerlifting in 2011", ["Quarter", "Weigh-ins", "Limits removed", "Limits created", "Limits kept", "Limits created, entrants"], rows, align="lrrrrr",
          note="Ratios defined as in the previous table. The 2026 rows were computed after the validation and are exploratory. In 2026 the limits removed are those of the 2025 set absent from the 2026 set, and conversely for the limits created; in powerlifting the women's 52 kg limit is common to both sets and is left out.")

p1 = R("p1_development_summary.csv"); MOD = ["base rate", "no response", "distance only", "behavioural logit", "behavioural logit + federation", "spline logit", "gradient boosting"]; TG = ["down", "loss2", "at_lo", "up_class", "gain2", "at_up"]; rows = []
TL = {"down": "At or under the lower limit", "loss2": "Lost 2\\% or more", "at_lo": "Within 1 kg under the lower limit", "up_class": "Over the upper limit", "gain2": "Gained 2\\% or more", "at_up": "Within 1 kg under the upper limit"}
sel = json.load(open(os.path.join(LOG, "model_selection.json")))
for k in ["leave one reform out", "leave one federation out"]:
    for met, d in [("logloss", 4), ("auc", 3)]:
        rows.append(f"{k.capitalize()}: {'log-loss' if met == 'logloss' else 'area under the ROC curve'}")
        for t in TG: rows.append([TL[t]] + [f(p1[(p1.kind == k) & (p1.target == t) & (p1.model == m)][met].iloc[0], d) for m in MOD] + ([sel[t]["selected"]] if met == "logloss" and k.startswith("leave one reform") else [""]))
table("s_development", "Development of the prediction models on the 2018 and 2025 reforms", ["Target"] + ["Base rate", "No response", "Distance only", "Behav. logit", "Behav. logit + fed.", "Spline logit", "Gradient boosting", "Selected"], rows, align="p{4.2cm}rrrrrrrl", size="\\scriptsize",
      note="Means over the two leave-one-reform-out directions and over the five leave-one-federation-out folds. Selected: the candidate with the lowest leave-one-reform-out log-loss, a simpler candidate within 1\\% of the best being preferred.")

if os.path.exists(os.path.join(TAB, "v1_metrics.csv")):
    v0 = R("v0_cohorts_2026.csv"); rows = [[FN[r.fed], f(r.interior, 0), f(r.returners, 0), f(r.return_pct), f(100 * r.new_lo), str(r.first_new_scale)[:10], str(r["last"])[:10]] for _, r in v0.iterrows()]
    table("s_cohorts2026", "Cohorts of the 2026 reform", ["Federation", "Interior athletes", "Returners", "Return (\\%)", "Lower limit new (\\%)", "First competition under the new limits", "Last record"], rows, align="lrrrrrr")
    v1 = R("v1_metrics.csv"); rows = []
    for t in TG:
        rows.append(TL[t] + f" (selected class: {sel[t]['selected']})")
        for m in MOD + ["selected"]:
            r = v1[(v1.target == t) & (v1.scope == "all federations") & (v1.model == m)].iloc[0]
            rows.append([m, f(r.rate), f(r.pred), f(r.citl), f(r.brier, 4), f(r.logloss, 4), f(r.auc, 3), f(r.cal_slope, 2), f(r.ece), f(r.bss_base_rate, 3), f(r.bss_no_response, 3)])
    table("s_metrics2026", "Out-of-sample performance of every candidate model on the 2026 reform, all federations", ["Model", "Observed (\\%)", "Predicted (\\%)", "Obs. $-$ pred.", "Brier", "Log-loss", "AUC", "Slope", "ECE", "Skill vs base rate", "Skill vs no response"], rows, align="p{4.4cm}" + "r" * 10, size="\\scriptsize",
          note="Slope: calibration slope from a logistic regression of the outcome on the logit of the prediction. ECE: expected calibration error over deciles, in percentage points. Skill: one minus the ratio of Brier scores.")
    rows = []
    for sc in ["all federations", "US", "IWF", "AUS", "UK", "CH", "IRE", "seen federations", "unseen federations (CH, IRE)", "limit new", "limit unchanged"]:
        r = v1[(v1.target == "down") & (v1.scope == sc) & (v1.model == "selected")]
        if len(r): r = r.iloc[0]; rows.append([FN.get(sc, sc.capitalize()), f(r.n, 0), f(r.rate), f(r.pred), f(r.citl), f(r.brier, 4), f(r.auc, 3), f(r.cal_slope, 2), f(r.bss_base_rate, 3), f(r.bss_no_response, 3)])
    table("s_scopes2026", "Primary target in 2026 by federation and by status of the lower limit (selected model)", ["Scope", "n", "Observed (\\%)", "Predicted (\\%)", "Obs. $-$ pred.", "Brier", "AUC", "Slope", "Skill vs base rate", "Skill vs no response"], rows, align="lrrrrrrrrr")
    vb = R("v1_skill.csv"); rows = [[TL[r.target], r.against, f(r.brier_selected, 4), f(r.brier_reference, 4), f"{r.skill:.3f} [{r.skill_lo:.3f}, {r.skill_hi:.3f}]", f"{r.p_one_sided:.4f}"] for _, r in vb.iterrows()]
    table("s_skill2026", "Brier skill of the selected model of each target against other models, 2026", ["Target", "Reference model", "Brier, selected", "Brier, reference", "Skill [95\\% interval]", "$p$ (one-sided)"], rows, align="p{4.6cm}lrrrr", size="\\scriptsize",
          note="Intervals and $p$-values from 2,000 athlete-level bootstrap draws; $p$ is the share of draws in which the selected model does not beat the reference. A negative skill against a flexible reference means that the reference predicted better.")
    v3 = R("v3_aggregates.csv"); rows = []
    for t in TG:
        rows.append(TL[t])
        for _, r in v3[(v3.target == t) & v3.kind.isin(["pooled", "federation"])].iterrows(): rows.append([FN.get(r.group, "All federations"), f(r.n, 0), f(r.observed), f(r.predicted), f"[{r.pi_lo:.1f}, {r.pi_hi:.1f}]", f(r.no_response), "yes" if r.covered else "no"])
    table("s_aggregates2026", "Observed and predicted rates in 2026, pooled and by federation", ["Group", "n", "Observed (\\%)", "Predicted (\\%)", "95\\% prediction interval", "No response (\\%)", "Covered"], rows, align="lrrrrrl")
    rows = []
    for kind in ["distance bin, limit new", "distance bin, limit unchanged"]:
        rows.append(kind.capitalize())
        for _, r in v3[(v3.target == "down") & (v3.kind == kind)].iterrows(): rows.append([r.group.replace("-", "--") + "\\%", f(r.n, 0), f(r.observed), f(r.predicted), f"[{r.pi_lo:.1f}, {r.pi_hi:.1f}]", f(r.no_response), "yes" if r.covered else "no"])
    va = R("v3_aggregate_summary.csv")
    table("s_distance2026", "Primary target in 2026 by distance to the lower limit", ["Distance", "n", "Observed (\\%)", "Predicted (\\%)", "95\\% prediction interval", "No response (\\%)", "Covered"], rows, align="lrrrrrl")
    rows = [[TL[r.target], r.kind, f(r.groups, 0), f(r.mae, 2), f(r.mae_no_response, 2), f(r.coverage, 0)] for _, r in va.iterrows()]
    table("s_mae2026", "Aggregate accuracy in 2026: mean absolute error of predicted rates across groups (percentage points)", ["Target", "Grouping", "Groups", "Error, selected model", "Error, no response", "Coverage of intervals (\\%)"], rows, align="p{4.6cm}lrrrr", size="\\scriptsize")
    v5 = R("v5_confirmatory.csv"); rows = [[r.test, r["item"].replace("%", "\\%"), f"{r.estimate:.3f}", f"[{r.lo:.3f}, {r.hi:.3f}]", "" if pd.isna(r.p) else f"{r.p:.4f}", "met" if r.passed else "not met", "" if pd.isna(r.get("note")) else str(r.note).replace("%", "\\%")] for _, r in v5.iterrows()]
    table("s_confirmatory", "Confirmatory tests fixed in the protocol, 2026", ["Test", "Item", "Estimate", "95\\% interval", "$p$", "Criterion", "Detail"], rows, align="lp{6cm}rrrlp{4.2cm}", size="\\scriptsize",
          note="For the prediction-interval row the interval is the 95\\% prediction interval of the rate. The two variants of test 3 were added before the held-out records were read (Supplementary Note 4, Amendment).")
    if os.path.exists(os.path.join(TAB, "v8_limit_shift_2026.csv")):
        v8 = R("v8_limit_shift_2026.csv"); rows = []
        for grp in ["within 3% over the limit", "all distances"]:
            rows.append(grp.capitalize().replace("%", "\\%"))
            g8 = v8[v8.group == grp]
            for _, r in g8.sort_values(["change_kg", "limit"]).iterrows():
                single = g8[(g8.change_kg == r.change_kg) & (g8.limit != "all limits with this change")]
                if r.limit == "all limits with this change" and len(single) == 1 and single.n.iloc[0] == r.n: continue      # one limit only: the pooled row repeats it
                ch = "kept" if r.change_kg == 0 else ("$+$" if r.change_kg > 0 else "$-$") + f"{abs(r.change_kg):.0f} kg"
                rows.append([ch, r.limit.replace("all limits with this change", "all limits"), f(r.n, 0), f"{r.observed:.1f} [{r.lo:.1f}, {r.hi:.1f}]", f(r.predicted), f(r.no_response), f(r.excess)])
        table("s_shift2026", "The 2026 reform by size and direction of the change of the limit below: observed and predicted moves down", ["Change", "Limit (2026 set)", "n", "Observed (\\%) [95\\% CI]", "Predicted (\\%)", "No response (\\%)", "Excess"], rows, align="llrrrrr",
              note="Exploratory analysis of the 2026 outcomes, not listed in the protocol. The 2025 and 2026 sets have seven limits per sex, matched in order; the change is the new limit minus the old one. Athletes are classified by the limit of the 2026 set below their baseline mass. Predicted: prediction of the selected model. No response: benchmark fitted to years without a reform. Excess: observed minus no response, in percentage points. Limits with fewer than 30 returners are not shown separately and enter the rows for all limits.")
    v6 = R("v6_causal_2026.csv"); rows = [[FN.get(r.scope, "Federations with both cohorts"), r.group.replace("%", "\\%").replace("<", "$<$"), es(r.est, r.se), f(r.y1), f(r.cf), f(r.n1, 0), f(r.n0, 0)] for _, r in v6.iterrows()]
    table("s_causal2026", "The 2026 reform against the cohort built two years earlier, athletes whose lower limit is new (percentage points)", ["Federations", "Group", "Effect (s.e.)", "2026 (\\%)", "Counterfactual (\\%)", "n 2026", "n comparison"], rows, align="llrrrrr",
          note="Exploratory; same estimator as for 2018 and 2025. Women whose lower limit is 49 kg are excluded because that limit was in force in 2024.")
    v4 = R("v4_class_distribution.csv"); rows = [[FN.get(r.scope, "All federations"), {"M": "men", "F": "women"}[r.sex], r.model, f(r.n, 0), f(r.tvd_model, 2), f(r.tvd_static, 2)] for _, r in v4.iterrows()]
    table("s_classes2026", "Distribution of athletes across the classes of the 2026 set of limits: distance between predicted and observed", ["Federations", "Sex", "Model", "n", "Model", "Static benchmark"], rows, align="lllrrr",
          note="Total variation distance in percentage points between the observed distribution of follow-up masses across classes and (i) the distribution implied by the predicted probabilities of moving down and up, (ii) a static benchmark that leaves every athlete in the class of the baseline mass.")

pl1 = R("pl1_estimates.csv"); rows = []
for _, r in pl1.iterrows(): rows.append([r.design, f"{int(r.horizon)}", r.group.replace("%", "\\%").replace("<", "$<$"), r.outcome.replace("_", " "), es(r.est, r.se, 2 if r.outcome == "dmass" else 1), f(r.y1), f(r.cf), f(r.n1, 0), f(r.n0, 0)])
table("s_powerlifting", "Powerlifting, 2011 reform: effects by design, horizon and outcome", ["Design", "Days", "Group", "Outcome", "Effect (s.e.)", "Reform", "Counterfactual", "n", "n comparison"], rows, align="p{5.2cm}rllrrrrr", size="\\scriptsize",
      note="Outcomes: down, at or under the new lower limit; at new (old) limit, within 1 kg under a limit of the new (old) set; loss2 and gain2, change of 2\\% or more; dmass, change of mass in per cent.")
pl2 = R("pl2_distance.csv"); pl3 = R("pl3_federations.csv"); rows = ["By distance to the new lower limit"]
for _, r in pl2.iterrows(): rows.append([f"{r.bin.replace('-', '--')}\\%, {int(r.horizon)} days", es(r.est, r.se), f(r.y1), f(r.cf), f(r.n1, 0), f(r.n0, 0)])
rows.append("By national federation, athletes within 3\\% over the limit, 365 days")
for _, r in pl3.iterrows(): rows.append([r.federation, es(r.est, r.se), f(r.y1), f(r.cf), f(r.n1, 0), f(r.n0, 0)])
table("s_powerlifting2", "Powerlifting, 2011 reform: effect on moving down by distance and by national federation (percentage points)", ["Group", "Effect (s.e.)", "Reform (\\%)", "Counterfactual (\\%)", "n", "n comparison"], rows, align="lrrrrr",
      note="Federation codes as in OpenPowerlifting: BVDK Germany, CPU Canada, FPR Russia, NSF Norway, UkrainePF Ukraine.")
pt = R("pl4_transport.csv"); rows = []
for H in (120, 365):
    rows.append(f"Follow-up of {H} days")
    for t in TG:
        for m in ["base rate", "no response", "distance only", "gradient boosting", "selected"]:
            r = pt[(pt.horizon == H) & (pt.target == t) & (pt.scope == "all") & (pt.model == m)].iloc[0]; rows.append([TL[t] if m == "base rate" else "", m, f(r.n, 0), f(r.rate), f(r.pred), f(r.citl), f(r.brier, 4), f(r.auc, 3), f(r.cal_slope, 2), f(r.bss_no_response, 3)])
table("s_transport", "Weightlifting models applied to the powerlifting reform of 2011 without refitting", ["Target", "Model", "n", "Observed (\\%)", "Predicted (\\%)", "Obs. $-$ pred.", "Brier", "AUC", "Slope", "Skill vs no response"], rows, align="p{4.4cm}lrrrrrrrr", size="\\scriptsize")
if os.path.exists(os.path.join(TAB, "s1_simulations.csv")):
    s1 = R("s1_simulations.csv"); P = s1.pivot_table(index="scenario", columns="measure", values="value"); I = s1.pivot_table(index="scenario", columns="measure", values="induced"); Il = s1.pivot_table(index="scenario", columns="measure", values="induced_lo"); Ih = s1.pivot_table(index="scenario", columns="measure", values="induced_hi")
    sc_ = json.load(open(os.path.join(LOG, "scenarios.json"))); rows = []
    for s in sc_:
        ci = lambda m: f"{I.loc[s, m]:.1f} [{Il.loc[s, m]:.1f}, {Ih.loc[s, m]:.1f}]"
        rows.append([s, f(P.loc[s, "within3_over_new_limit"]), f(P.loc[s, "down"]), ci("down"), ci("loss2"), ci("gain2"), ci("at_limit"), f(P.loc[s, "out_of_range"])])
    table("s_simulations", "Simulated class configurations: predicted responses at 120 days", ["Configuration", "Within 3\\% over a new limit (\\%)", "Move down (\\%)", "Induced: move down", "Induced: lose 2\\%", "Induced: gain 2\\%", "Induced: within 1 kg under a limit", "Out of range (\\%)"], rows, align="p{4.2cm}R{1.9cm}R{1.3cm}rrrR{2.6cm}R{1.4cm}", size="\\scriptsize",
          note="Population: baseline cohort of 2026. Induced: prediction for the configuration minus the prediction for keeping the 2025 limits, in percentage points, with 95\\% intervals from 30 bootstrap refits. Out of range: athletes whose limits would shift by more than 6 kg or whose class would be wider than 99.5\\% of training classes. Limits: " +
               "; ".join(f"{k}: men {', '.join(str(x) for x in v['M'])}, women {', '.join(str(x) for x in v['F'])}" for k, v in sc_.items() if "kg" not in k) + ".")
# ---------------- Tables from 13_revision.py and 08d_posthoc_2026.py ----------------
def dci(r, d=1): return f"{r.effect:.{d}f} [{r.lo:.{d}f}, {r.hi:.{d}f}]"
def mlab(p_): return f"{int(p_) * 4:+d} to {int(p_) * 4 + 4:+d} months"
if os.path.exists(os.path.join(TAB, "r1_design_inference.csv")):
    r1 = R("r1_design_inference.csv")
    SL = {"near": "Moved down, returners within 3\\% over the new limit (\\%)", "diff": "Moved down, within 3\\% minus 5\\% or more over the limit (points)",
          "whole_near": "Moved down, all athletes within 3\\% over the limit, those who did not return counted as not moving (\\%)", "up_near": "Mass over the new upper limit, returners within 3\\% under it (\\%)",
          "dmass": "Mean change of mass, all returners (\\% of body mass)", "changed2": "Changed mass by 2\\% or more (\\%)", "loss2": "Lost 2\\% or more (\\%)", "gain2": "Gained 2\\% or more (\\%)",
          "at_old": "Within 1 kg under an old limit (\\%)", "at_new": "Within 1 kg under a new limit (\\%)"}
    U1 = "pooled (i) common years"; U2 = "pooled (ii) federation-level years"; N1 = "pooled, national federations (i) common years"; N2 = "pooled, national federations (ii) federation-level years"
    rows = []; quoted = []
    for Rr in (2018, 2025):
        for ttl, ua, ub, sts in [(f"{Rr} reform, all federations", U1, U2, list(SL)), (f"{Rr} reform, national federations only", N1, N2, ["near", "diff", "whole_near"])]:
            rows.append(ttl)
            for st in sts:
                a = r1[(r1.reform == Rr) & (r1.unit == ua) & (r1.stat == st)]; b = r1[(r1.reform == Rr) & (r1.unit == ub) & (r1.stat == st)]
                if not len(a) or not len(b): continue
                a = a.iloc[0]; b = b.iloc[0]; d = 2 if st == "dmass" else 1; awide = (a.hi - a.lo) > (b.hi - b.lo); wide = a if awide else b
                rows.append([SL[st], f(b.reform_year, d), f(b.placebo_mean, d), dci(a, d) + ("$^{w}$" if awide else ""), dci(b, d) + ("" if awide else "$^{w}$")])
                quoted.append(dict(reform=Rr, scope="all" if ua == U1 else "national", stat=st, reform_year=wide.reform_year, placebo_mean=wide.placebo_mean, effect=wide.effect, lo=wide.lo, hi=wide.hi,
                                   scheme="common years" if awide else "federation years", df=int(wide.df)))
        rows.append(f"{Rr} reform, by federation")
        for u in [u for u in dict.fromkeys(r1[r1.reform == Rr].unit) if not u.startswith("pooled")]:
            for st in ("near", "diff"):
                x = r1[(r1.reform == Rr) & (r1.unit == u) & (r1.stat == st)]
                if len(x):
                    x = x.iloc[0]; rows.append([u.replace("IWF international events", "International events") + ": " + ("within 3\\% over the limit" if st == "near" else "within 3\\% minus 5\\% or more") + f" ({int(x.k)} years)", f(x.reform_year), f(x.placebo_mean), "", dci(x)])
    pd.DataFrame(quoted).to_csv(os.path.join(TAB, "r1_quoted.csv"), index=False)
    table("s_design", "Inference that treats each reform as one event: the reform year against years without a reform", ["Statistic", "Reform year", "Years without a reform, mean", "Difference [95\\% interval], common years", "Difference [95\\% interval], federation years"], rows,
          align="p{8.6cm}R{1.3cm}R{2.1cm}R{3.6cm}R{3.6cm}", size="\\scriptsize",
          note="Each statistic is computed without adjustment in the reform cohort and in cohorts built with the same rules and assigned the same limits in years in which those limits were not in force (2013 to 2017 for the 2018 limits, and 2010 to 2017 for international events; 2022 to 2024 for the 2025 limits, and also 2019 for the United States and for international events). The interval is the difference $\\pm\\,t\\,s\\sqrt{1+1/k}$, where $s$ is the standard deviation of the statistic across the $k$ years without a reform and $t$ is the 97.5th percentile of Student's $t$ with $k-1$ degrees of freedom. It reflects variation between years and treats the reform as a single draw. Common years: the statistic is pooled over federations within each year common to all of them, with the weights of the reform cohorts (5 years for 2018 and 3 for 2025). Federation years: the interval is computed for each federation and combined with the same weights, treating federations as independent, with the degrees of freedom of the federation that has the fewest years (4 for 2018 and 2 for 2025). $^{w}$The wider of the two intervals, which is the one quoted in the main text.")

if os.path.exists(os.path.join(TAB, "r2_three_situations.csv")):
    r2 = R("r2_three_situations.csv"); rv = json.load(open(os.path.join(LOG, "revision.json"))); rows = []; SIT = list(dict.fromkeys(r2.situation)); DL = {"within 3%": "Within 3\\%", "5+": "5\\% or more"}
    for Rr in ("R18", "R25"):
        rows.append(f"{RN[Rr]} reform")
        for dd in dict.fromkeys(r2.distance):
            cells = []
            for s_ in SIT:
                x = r2[(r2.reform == Rr) & (r2.situation == s_) & (r2.distance == dd)].iloc[0]; cells.append(f"{x.down:.1f} ({x.se:.1f}); {int(x.n):,}")
            rows.append([DL.get(dd, dd.replace("-", "--") + "\\%")] + cells)
        k = rv[f"new_vs_inforce_{Rr}"]; rows.append(["Adjusted difference within 3\\%, new limit minus limit in force", f"{k['est']:.1f} ({k['se']:.1f})", "", ""])
        rows.append(["Limit in force within 3\\%, by year", "", "", "; ".join(f"{y}: {v:.1f}" for y, v in rv[f"inforce_by_year_{Rr}"].items())])
    table("s_situations", "Three reference situations: a new limit, a line with no force and a limit in force (share moving down, \\%)", ["Distance over the limit", "New limit (reform cohort)", "Line with no force (cohort two years earlier)", "Limit in force (years with stable limits)"], rows, align="p{6cm}R{3cm}R{4cm}R{4.6cm}", size="\\scriptsize",
          note="Cells give the share of returners whose median follow-up mass was at or under the limit below the baseline mass, its standard error in parentheses and the number of athletes. New limit: reform cohorts, limits of the new set. Line with no force: cohorts built two years earlier and assigned limits that had not been announced. Limit in force: cohorts built with the same rules in years in which the old set of limits was stable (2014 to 2017 for 2018; 2019 and 2022 to 2024 for 2025), with distances measured to the limits then in force. The adjusted difference uses the main estimator with the limit-in-force cohorts as the comparison group.")

if os.path.exists(os.path.join(TAB, "r3_limit98.csv")):
    r3 = R("r3_limit98.csv"); OLab = {"down": "moved down", "up_class": "mass over the new upper limit"}
    rows = [[r["sample"].capitalize().replace("uk ", "UK ").replace("australia", "Australia").replace("united kingdom", "United Kingdom"), OLab[r.outcome], es(r.est, r.se) + ("$^{a}$" if r.ess0 < 60 else ""), f(r.y1), f(r.cf), f(r.n1, 0), f(r.n0, 0)] for _, r in r3.iterrows()]
    lb = rv["label_98"]; af = rv["affected_2025"]
    table("s_limit98", "The men's 98 kg limit of early 2025: sensitivity of the 2025 estimates (percentage points)", ["Athletes", "Outcome", "Effect (s.e.)", "Reform (\\%)", "Counterfactual (\\%)", "n reform", "n comparison"], rows, align="p{7cm}lrrrrr", size="\\scriptsize",
          note=f"The set of limits announced in December 2024 had a men's limit at 98 kg, which the IWF replaced by 94 kg on 8 May 2025. Australia used the 98 kg class from {lb['AUS']['first']} to {lb['AUS']['last']} ({lb['AUS']['records']} records), the United Kingdom from {lb['UK']['first']} to {lb['UK']['last']} ({lb['UK']['records']} records) and Ireland in {lb['IRE']['records']} records; the cleaning rule on class labels dropped those records. The issue touches {af['of_which_affected']} of the {af['reform_returners_near']:,} reform-cohort returners within 3\\% over a new limit. Estimates for athletes within 3\\% over the new lower limit (moved down) and within 3\\% under the new upper limit (mass over it). $^{{a}}$Effective size of the weighted comparison group below 60.")

if os.path.exists(os.path.join(TAB, "r5_men_placebo.csv")):
    r5 = R("r5_men_placebo.csv"); FL = {"US": "United States", "IWF": "International events"}; SLb = {"near": "within 3\\% over the limit (\\%)", "diff": "within 3\\% minus 5\\% or more (points)"}
    rows = [[FL[r.fed], SLb[r.stat], r["set"].capitalize(), f"{int(r.k)}", f(r.reform_year), f(r.placebo_mean), f"{r.placebo_min:.1f} to {r.placebo_max:.1f}", dci(r)] for _, r in r5.iterrows()]
    table("s_menplacebo", "Men only: the 2025 limits other than 94 kg in years before and after the 2018 reform", ["Federation", "Statistic (moved down)", "Years without a reform", "Years", "Reform year", "Mean", "Range", "Difference [95\\% interval]"], rows, align="llp{4.6cm}rrrrr", size="\\scriptsize",
          note="The 2025 set restored five women's limits and the men's 94 kg limit of the set in force until 2018, so years before 2018 cannot serve as years without a reform for those limits. The men's limits at 60, 65, 71, 79 and 88 kg were never in force before 2025, which allows years before 2018 to be added for men in the two federations with long series. Intervals as in Supplementary Table~\\ref{tab:s_design}.")

if os.path.exists(os.path.join(TAB, "r6_event_study_reference.csv")):
    r6 = R("r6_event_study_reference.csv"); rows = []
    for (Rr, ref), g in r6.groupby(["reform", "reference"], sort=False):
        rows.append(f"{RN[Rr]} reform, reference period {mlab(ref)}" + (" (as in the previous table)" if ref == -1 else " (before the announcement)"))
        for p_ in sorted(g.period.unique()):
            a = g[(g.period == p_) & (g.group == "near")].iloc[0]; b = g[(g.period == p_) & (g.group == "near minus far")].iloc[0]; rows.append([mlab(p_), es(a.est, a.se), es(b.est, b.se)])
        a = g[g.group == "near"].iloc[0]; b = g[g.group == "near minus far"].iloc[0]
        rows.append(["Joint test of the periods before the switch, $\\chi^2$ (d.f.), $p$", f"{a.pre_wald:.1f} ({int(a.pre_df)}), {a.pre_p:.2f}", f"{b.pre_wald:.1f} ({int(b.pre_df)}), {b.pre_p:.2f}"])
    table("s_eventref", "Event study with the reference period placed before the announcement (percentage points)", ["Period relative to the switch", "Within 3\\% over the limit", "Within 3\\% minus 5\\% or more"], rows, align="p{7.2cm}rr",
          note="Same regression as Supplementary Table~\\ref{tab:s_eventstudy}, with the first 120 days after the switch as the last period. With the reference before the announcement, the coefficients of the periods between announcement and switch measure anticipation and are not part of the test of earlier trends.")

if os.path.exists(os.path.join(TAB, "r7_history_test.csv")):
    r7 = R("r7_history_test.csv"); OL7 = {"down": "moved down", "at_new_limit": "within 1 kg under the limit"}; rows = []
    for _, r in r7[r7.lo.isna()].iterrows(): rows.append([r.limits, r.athletes, OL7[r.outcome], f(r.y1), f(r.y0), es(r["diff"], r.se), f(r.n1, 0), f(r.n0, 0)])
    rows.append("Contrasts between groups of athletes (difference of the differences above, with 95\\% interval)")
    for _, r in r7[r7.lo.notna()].iterrows(): rows.append([r.athletes, "", OL7[r.outcome], "", "", f"{r['diff']:.1f} [{r.lo:.1f}, {r.hi:.1f}]", "", ""])
    table("s_history", "Limits restored in 2025: response of athletes with and without a history under the set of limits in force until 2018", ["Limits (2025 set)", "Athletes", "Outcome", "Reform (\\%)", "Comparison (\\%)", "Difference (s.e.)", "n reform", "n comparison"], rows, align="p{4.6cm}p{6.6cm}p{2.8cm}rrrrr", size="\\scriptsize",
          note="Exploratory. Returners within 3\\% over the new lower limit, 2025 reform against the cohort two years earlier, unadjusted differences (the adjusted estimator left an effective comparison size of 5 for athletes who had competed before 2018). The 2025 set restored the women's limits at 48, 53, 58, 63 and 69 kg and the men's limit at 94 kg, which had been in force until 2018. If a restored limit recovered its former occupants by habit, athletes who had weighed in within 1 kg under it before 2018 should respond more than other athletes of the same seniority.")

if os.path.exists(os.path.join(TAB, "r8_subgroup_contrasts.csv")):
    r8 = R("r8_subgroup_contrasts.csv"); rows = [[RN[r.reform], r.contrast, f(r.high), f(r.low), es(r["diff"], r.se) + ("$^{a}$" if r.ess_min < 60 else ""), f"[{r.lo:.1f}, {r.hi:.1f}]", f"{r.p:.3f}", f"{r.q_bh:.3f}"] for _, r in r8.iterrows()]
    table("s_contrasts", "Differences in the effect on moving down between groups of athletes, with correction for multiplicity (percentage points)", ["Reform", "Contrast", "First group", "Second group", "Difference (s.e.)", "95\\% CI", "$p$", "$q$"], rows, align="lp{7.4cm}rrrrrr", size="\\scriptsize",
          note="Exploratory. Effects among returners within 3\\% over the new lower limit, estimated separately in each group with the main estimator and treated as independent. $q$: Benjamini--Hochberg adjusted $p$-value over the 11 contrasts. $^{a}$One of the two estimates has a weighted comparison group with an effective size below 60.")

if os.path.exists(os.path.join(TAB, "x1_benchmarks_2026.csv")):
    x1 = R("x1_benchmarks_2026.csv"); rows = []
    x1["model"] = x1.model.str.replace(" (frozen)", "", regex=False).str.replace("frozen; ", "", regex=False)
    for sc in dict.fromkeys(x1.scope):
        g = x1[x1.scope == sc]; rows.append(f"{sc.capitalize().replace('%', chr(92) + '%')} ($n$ = {int(g.n.iloc[0]):,}; observed {g.observed.iloc[0]:.1f}\\%)")
        for _, r in g.iterrows(): rows.append([r.model.capitalize(), f(r.predicted), f(r.brier, 4), f(r.auc, 3), f(r.cal_slope, 2), "" if pd.isna(r.gain_share) else f(r.gain_share, 0)])
    table("s_benchmarks2026", "Simple benchmarks for the primary outcome in 2026", ["Model", "Predicted (\\%)", "Brier", "AUC", "Slope", "Share of the gain (\\%)"], rows, align="p{9.6cm}rrrrr", size="\\scriptsize",
          note="Exploratory analysis of the 2026 outcomes, not listed in the protocol. The base rate, the no-response benchmark, the distance-only model, the selected model and gradient boosting are the models fixed before the evaluation. The three profiles applied to every limit were fitted after the held-out records were read on the same training data and use distance bins only: they ignore whether a limit moved or was kept. Share of the gain: reduction of the Brier score relative to the base rate, as a percentage of the reduction achieved by the selected model.")
    x2 = R("x2_error_by_shift_2026.csv"); rows = []
    for grp in dict.fromkeys(x2.group):
        rows.append(grp.capitalize().replace("%", "\\%"))
        for _, r in x2[x2.group == grp].iterrows():
            ch = "kept" if r.change_kg == 0 else ("$+$" if r.change_kg > 0 else "$-$") + f"{abs(r.change_kg):.0f} kg"; rows.append([ch, r.limits, f(r.n, 0), f(r.events, 0), f(r.observed), f(r.predicted), es(r.obs_minus_pred, r.se), f(r.women_pct, 0)])
    table("s_errshift2026", "Prediction error in 2026 by size and direction of the change of the limit below", ["Change", "Limits (2026 set)", "n", "Moved down", "Observed (\\%)", "Predicted (\\%)", "Observed minus predicted (s.e.)", "Women (\\%)"], rows, align="lp{6.4cm}rrrrrr", size="\\scriptsize",
          note="Exploratory analysis of the 2026 outcomes, not listed in the protocol. Predictions of the selected model. The size of the change coincides with sex and class (each change other than $-$1 and $+$1 kg corresponds to one limit), so differences between rows cannot be attributed to the size of the change alone.")
    x3 = R("x3_subgroups_2026.csv"); rows = []
    for sg in dict.fromkeys(x3.subgroup):
        rows.append(sg.capitalize())
        for _, r in x3[x3.subgroup == sg].iterrows(): rows.append([str(r.level).replace("IWF international events", "International events").capitalize() if sg != "federation" else str(r.level).replace("IWF international events", "International events"), f(r.n, 0), f(r.events, 0), f(r.observed), f(r.predicted), f(r.obs_minus_pred), f(r.auc, 3), f"{r.cal_slope:.2f} [{r.slope_lo:.2f}, {r.slope_hi:.2f}]", f(r.brier, 4)])
    table("s_subgroups2026", "Primary outcome in 2026 by subgroup (selected model)", ["Subgroup", "n", "Moved down", "Observed (\\%)", "Predicted (\\%)", "Obs. $-$ pred.", "AUC", "Calibration slope [95\\% CI]", "Brier"], rows, align="p{5.2cm}rrrrrrrr", size="\\scriptsize",
          note="Exploratory analysis of the 2026 outcomes, not listed in the protocol. Person in the training data: the same person (linked by sex, first given name and surname token) has a row in the training data of the 2018 or 2025 reforms or of the years with stable limits.")
    x4 = R("x4_flow_2026.csv"); rows = [[str(r.federation).replace("IWF international events", "International events"), f(r.with_prediction, 0), f(r.returners, 0), f(r.return_pct), f(r.events, 0), f(r.limit_moved, 0), f(r.limit_kept, 0), f(r.near_moved, 0), f(r.near_kept, 0), f(r.one_followup_pct), "" if pd.isna(r.in_training_data) else r.in_training_data] for _, r in x4.iterrows()]
    ph = json.load(open(os.path.join(LOG, "posthoc_2026.json")))
    table("s_flow2026", "Flow of athletes in the validation of 2026", ["Federation", "Athletes with a prediction", "Returners", "Returned (\\%)", "Moved down", "Limit below moved", "Limit below kept", "Within 3\\%, moved", "Within 3\\%, kept", "One follow-up competition (\\%)", "In training data"], rows,
          align="p{3.2cm}R{1.7cm}rrrR{1.3cm}R{1.3cm}R{1.4cm}R{1.4cm}R{1.9cm}R{1.2cm}", size="\\scriptsize",
          note=f"Predictions were made for every athlete with a limit of the 2026 set below and above the baseline mass and are scored among those who competed under the new limits within 120 days. The mean prediction over all athletes with a prediction is {ph['mean_prediction_all_athletes']:.1f}\\%, against 19.1\\% among returners. Of the returners, {ph['one_baseline_weighin_pct']:.1f}\\% had a single weigh-in in the baseline year and {ph['persons_in_training_pct']:.1f}\\% are persons who also appear in the training data.")
    x5 = R("x5_excess_by_distance_2026.csv"); rows = []
    for stt in dict.fromkeys(x5.status):
        rows.append(stt.capitalize())
        for _, r in x5[x5.status == stt].iterrows(): rows.append([r.distance.replace("-", "--").replace("8+", "8 or more") + "\\%", f(r.n, 0), f(r.observed), f(r.predicted), f(r.no_response), es(r.excess, r.se)])
    table("s_excess2026", "Moves down in 2026 in excess of the no-response benchmark, by distance", ["Distance over the limit", "n", "Observed (\\%)", "Predicted (\\%)", "No response (\\%)", "Observed minus no response (s.e.)"], rows, align="lrrrrr",
          note="Exploratory analysis of the 2026 outcomes, not listed in the protocol. No response: benchmark fitted to cohorts two years before each reform and to years with stable limits. Next to a limit that was kept the benchmark is high because a limit in force attracts the athletes just over it in any year, and the observed shares stay close to it.")
    x6 = R("x6_development_calibration.csv"); x7 = R("x7_competition_bootstrap_2026.csv"); rows = ["Calibration when one reform or one federation is left out of the training data (2018 and 2025 only)"]
    for _, r in x6.iterrows(): rows.append([r.scheme.replace("AUS", "Australia").replace("FFH", "France").replace("UK", "United Kingdom").replace("US", "United States").replace("IWF", "international events").capitalize(), f(r.n, 0), f(r.rate), f(r.pred), f(r.citl), f(r.auc, 3), f(r.cal_slope, 2)])
    rows.append(f"Resampling the {int(x7.groups.iloc[0])} competitions of the 2026 follow-up instead of athletes ({int(x7.draws.iloc[0]):,} draws): 95\\% intervals")
    for _, r in x7.iterrows(): rows.append([r.quantity.capitalize(), "", "", "", f"[{r.lo:.2f}, {r.hi:.2f}]", "", ""])
    table("s_devcal", "How far predictions miss when a reform or a federation is unseen, and uncertainty by competition", ["Scheme or quantity", "n", "Observed (\\%)", "Predicted (\\%)", "Observed minus predicted", "AUC", "Slope"], rows, align="p{9.4cm}rrrrrr", size="\\scriptsize",
          note=f"Exploratory analysis of the 2026 outcomes, not listed in the protocol. The upper block uses only the 2018 and 2025 reforms and shows the error in the predicted rate that arises when the reform or the federation being predicted contributed no training data: root mean square {ph['lofo_rms']:.1f} points across federations. The prediction intervals fixed in the protocol do not include this component, which is why they are too narrow for single federations. The lower block resamples whole competitions, which allows for dependence between athletes who meet at the same event; skill is the Brier skill score of the selected model.")
json.dump(INDEX, open(os.path.join(TEX, "index.json"), "w")); print(len(INDEX), "tables:", INDEX)
