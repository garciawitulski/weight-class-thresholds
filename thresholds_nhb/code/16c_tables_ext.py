# 16c_tables_ext.py: supplementary tables of the analyses added in the sports-science version (heterogeneity, performance and the
# audit of the 2025 rules), written in the format of 16_tables.py to tables/tex/. Reads the CSV outputs of 24_heterogeneity.py,
# 25_performance.py and 26_weighin_audit.py.
# Usage inside a cell, from the results/ folder:  exec(open("thresholds_nhb/code/16c_tables_ext.py").read())
exec(open("thresholds_nhb/code/00_config.py").read())
TEX = os.path.join(TAB, "tex"); os.makedirs(TEX, exist_ok=True); INDEX = []
def f(x, d=1):
    if pd.isna(x): return ""
    return f"{x:,.{d}f}" if abs(x) >= 1000 else f"{x:.{d}f}"
def es(e, s, d=1): return "" if pd.isna(e) else (f"{e:.{d}f}" if pd.isna(s) else f"{e:.{d}f} ({s:.{d}f})")
def ci(e, s, d=1): return "" if pd.isna(e) else f"{e:.{d}f} [{e - 1.96 * s:.{d}f}, {e + 1.96 * s:.{d}f}]"
def pv(p): return "" if pd.isna(p) else ("<0.001" if p < 0.001 else f"{p:.3f}")
def esc(s): return str(s).replace("%", "\\%").replace("&", "\\&").replace("_", "\\_").replace("<", "$<$").replace(">", "$>$")
def table(name, caption, heads, rows, note="", align=None, size="\\footnotesize"):
    align = align or ("l" + "r" * (len(heads) - 1)); n = len(heads)
    out = [f"{{{size}", "\\setlength{\\tabcolsep}{4pt}", f"\\begin{{longtable}}{{{align}}}", f"\\caption{{{caption}}}\\label{{tab:{name}}}\\\\", "\\toprule", " & ".join(heads) + " \\\\", "\\midrule", "\\endfirsthead",
           f"\\multicolumn{{{n}}}{{l}}{{\\emph{{(continued)}}}}\\\\", "\\toprule", " & ".join(heads) + " \\\\", "\\midrule", "\\endhead", "\\bottomrule", "\\endfoot"]
    for r in rows:
        if r == "MID": out.append("\\midrule")
        elif isinstance(r, str): out.append(f"\\multicolumn{{{n}}}{{l}}{{\\emph{{{esc(r)}}}}}\\\\")
        else: out.append(" & ".join(esc(c) if isinstance(c, str) and not c.startswith("$") and "\\" not in c else str(c) for c in r) + " \\\\")
    out.append("\\end{longtable}")
    if note: out.append(f"\\vspace{{-6pt}}\\noindent\\parbox{{\\linewidth}}{{\\scriptsize \\emph{{Note.}} {note}}}")
    out.append("}\n")
    open(os.path.join(TEX, name + ".tex"), "w").write("\n".join(out)); INDEX.append(name)
R = lambda x: pd.read_csv(os.path.join(TAB, x))

# ---------------- audit of the 2025 rules ----------------
a1 = R("aud_labels98.csv"); FN2 = {"US": "United States", "IWF": "IWF events", "AUS": "Australia", "UK": "United Kingdom", "FFH": "France", "CH": "Switzerland", "IRE": "Ireland"}
dfm = lambda x: "" if pd.isna(x) or x == "" else pd.Timestamp(x).strftime("%-d %b %Y")
rows = [[FN2[r.fed], f(r.records_98, 0) if r.records_98 else "0", dfm(r.first_98), dfm(r.last_98), dfm(r.first_94_in_2025)] for r in a1.itertuples()]
table("s_audit98", "Use of the men's 98 kg class announced in December 2024 and first use of the 94 kg class that replaced it", ["Federation", "Records with a 98 kg label", "First", "Last", "First 94 kg record in 2025"], rows,
      note="Records of the harmonised OpenWeightlifting file between December 2024 and July 2026, all divisions (the four 98 kg records of the United Kingdom in May and June 2025 after 10 May include four youth records of the +98 kg class). The IWF announced on 20 December 2024 a set of limits with a men's limit at 98 kg, from 1 June 2025, kept it in the annex of 17 March 2025 to its rules and replaced it by 94 kg on 8 May 2025; USA Weightlifting's amendments of 28 March 2025 also listed 98 kg. The cleaning rule on class labels dropped the 98 kg records; Supplementary Table~\\ref{tab:s_limit98} gives the sensitivity of the 2025 estimates.")
a2 = R("aud_limit_periods.csv"); PER = ["underwear, no deduction (to 25 Jul 2023)", "costume, up to 250 g off if over (26 Jul 2023 to 16 Mar 2025)", "costume, 250 g off for every athlete (from 17 Mar 2025)"]
rows = []
for fed in ["IWF", "US", "AUS", "UK", "FFH"]:
    for per in PER:
        x = a2[(a2.fed == fed) & (a2.period == per)]
        if len(x): r = x.iloc[0]; rows.append([FN2[fed], per, f(r.n, 0), f(r.at_limit_pct), f(r.over_limit_pct), f(r.within_250g_pct)])
    rows.append("MID")
table("s_auditlimit", "Weigh-ins recorded exactly at the limit of the class entered, over it and within 250 g under it, by period of the IWF weigh-in rules (2021 to 2026)", ["Federation", "Period of the IWF rules", "Weigh-ins", "At the limit (\\%)", "Over the limit (\\%)", "Up to 250 g under (\\%)"],
      rows[:-1], align="lp{6.6cm}rrrr",
      note="Weigh-ins of the senior, junior and masters classes recorded within 0.3 kg over and 2 kg under the limit of the class entered, from January 2021, without the results files that record the class limit as body mass (Supplementary Table~\\ref{tab:s_limitfiles}). Periods follow the dates of the IWF rules; national federations adopted them at their own dates, which the quarterly shares in Fig.~7c show. From 26 July 2023 athletes were weighed in the competition costume and an athlete over the limit could have up to 250 g deducted, so that the weight was recorded at the limit (clarification of the chairman of the IWF Technical Committee, published by the Australian Weightlifting Federation on 28 July 2023); from 17 March 2025 the rules deduct 250 g from every athlete.")
a3 = R("aud_weighin_2025.csv"); OUTN = ["moving down, up to 3% above the new lower limit", "moving down, within 1% above the new lower limit", "over the new upper limit, up to 3% below it", "mean change of mass (%), all athletes"]
rows = []
for v in a3.variant.unique():
    x = a3[a3.variant == v]; rows.append([v] + [es(x[x.outcome == o].est.iloc[0], x[x.outcome == o].se.iloc[0], 2 if o.startswith("mean change") else 1) if (x.outcome == o).any() else "" for o in OUTN])
table("s_weighin2025", "Sensitivity of the 2025 estimates to the change in the weigh-in procedure", ["Weigh-in basis", "Moved down, within 3\\% (points)", "Moved down, within 1\\% (points)", "Over the upper limit, within 3\\% (points)", "Change of mass (\\%)"], rows,
      align="p{8.6cm}R{3.0cm}R{3.0cm}R{3.4cm}R{2.4cm}",
      note="Effects (standard errors) of the 2025 reform, reform cohort against the cohort built two years earlier, among returners (AIPW, single split as in the main analysis; the range of each estimate over five splits was 0.2 points or less for moving down within 3\\%). From 26 July 2023 athletes were weighed in the competition costume, and an athlete up to 250 g over the limit was recorded at the limit; from 17 March 2025 the rules deduct 250 g from every athlete. Both rules therefore admit a costume mass up to the limit plus 250 g, but a weigh-in under the first records body mass plus the costume and one under the second records body mass, if the costume weighs 250 g. The reform cohort's baseline year fell mostly under the 2023 rule and its follow-up mostly under the 2025 rule, whereas the comparison cohort was weighed in underwear at baseline. (b) adds 250 g back to the reform cohort's follow-up weigh-ins under the 2025 rule (United States from 1 June 2025, IWF events from 17 March 2025, United Kingdom from 13 March 2025). (c) and (d) subtract 250 g from every weigh-in under the 2023 rule, in both cohorts and both windows, and rebuild baseline masses, the limits around them, the distances and the outcomes from the adjusted records, with national federations adopting the 2023 rule on 1 October 2023 in (c) and on 26 July 2023 in (d); Australia and France are treated as applying the 2023 rule throughout their 2025 windows. Rebuilding the cohorts from the unadjusted records reproduces (a) exactly. The 2018 reform (both cohorts weighed in underwear) and the 2026 reform (both windows under the 2025 rule) are not affected.")
LF = R("aud_limit_files.csv"); LS = R("aud_limit_files_sens.csv"); AUDLOG = json.load(open(os.path.join(LOG, "weighin_audit.json")))
rows = []
for Rr in ["R18", "R25"]:
    rows.append({"R18": "2018 reform", "R25": "2025 reform"}[Rr])
    for r in LS[LS.reform == Rr].itertuples(): rows.append([r.sample, r.outcome, es(r.est, r.se, 2), f(r.n1, 0), f(r.n0, 0), f(r.flagged_reform, 0), f(r.flagged_comparison, 0)])
table("s_limitfiles", "Results files that record the class limit as body mass, and the main effects without the athletes who have a record from one of them", ["Sample", "Outcome", "Effect (s.e.)", "n reform", "n comparison", "Flagged, reform", "Flagged, comparison"], rows,
      align="p{4.2cm}p{4.6cm}rrrrr",
      note=f"A results file was flagged when 80\\% or more of at least 15 weigh-ins in limited classes equal the limit of the class entered: {len(LF)} files with {int(LF.n.sum()):,} of the {AUDLOG['labelled_records']:,} such weigh-ins in the cleaned data, dated from {pd.to_datetime(LF.date).dt.year.min()} to {pd.to_datetime(LF.date).dt.year.max()}, from {', '.join(FN2[x] for x in sorted(LF.fed.unique(), key=list(FN2).index))}. They are left out of Supplementary Table~\\ref{{tab:s_auditlimit}} and Fig.~7c. Effects as in the main analysis, with the estimator repeated over five cross-fitting splits (median), because a single split was unstable in one of the reduced samples. Flagged: athletes in the sample with a weigh-in from a flagged file in either window.")

# ---------------- heterogeneity ----------------
H = R("het_subgroups.csv"); T = R("het_tests.csv"); A = R("het_age_outcomes.csv")
DIM = [("sex", "Sex", ["women", "men"]), ("age group", "Age group", ["youth (17 or younger)", "junior (under 20)", "open (senior)", "masters (35 or older)"]),
       ("competitive level", "Competitive level (best baseline total within sex and class)", ["lower third", "middle third", "upper third"]),
       ("experience", "Experience (time since the first record)", ["less than 1 year", "1 to 3 years", "3 years or more"]), ("body mass", "Body mass (thirds within sex)", ["lighter third", "middle third", "heavier third"])]
rows = []
for dim, title, groups in DIM:
    rows.append(title)
    for g in groups:
        x = {r: H[(H.reform == r) & (H.dimension == dim) & (H.group == g)] for r in ["R18", "R25", "pooled"]}
        cell = lambda r: es(x[r].est.iloc[0], x[r].se.iloc[0]) if len(x[r]) else ""
        rows.append([g, cell("R18"), cell("R25"), ci(x["pooled"].est.iloc[0], x["pooled"].se.iloc[0]) if len(x["pooled"]) else "",
                     f(x["pooled"].n1.iloc[0], 0) if len(x["pooled"]) else "", f(x["pooled"].n0.iloc[0], 0) if len(x["pooled"]) else ""])
rows.append("Powerlifting, 2011 reform")
for dim, groups in [("sex", ["women", "men"]), ("age group", ["sub-junior (under 18)", "junior (18 to 23)", "open (24 to 39)", "masters (40 or older)"])]:
    for g in groups:
        x = H[(H.reform == "PL2011") & (H.dimension == dim) & (H.group == g)]
        if len(x): r = x.iloc[0]; rows.append([g, "", "", ci(r.est, r.se), f(r.n1, 0), f(r.n0, 0)])
rows.append("Sport")
for g in ["weightlifting (2018 and 2025 pooled)", "powerlifting (2011)"]:
    r = H[(H.reform == "sport") & (H.group == g)].iloc[0]; rows.append([g, "", "", ci(r.est, r.se), f(r.n1, 0) if pd.notna(r.n1) else "", f(r.n0, 0) if pd.notna(r.n0) else ""])
table("s_het", "Effect on moving down by subgroup (percentage points)", ["Group", "2018: effect (s.e.)", "2025: effect (s.e.)", "Pooled or 2011: effect [95\\% CI]", "n reform", "n comparison"], rows, align="p{5.4cm}rrrrr",
      note="Returners up to 3\\% above a new lower limit; reform cohort against the cohort built two years earlier, with the estimator and covariates of the main analysis repeated over five random cross-fitting splits (median estimate; the standard error adds the variation across splits). Pooled: inverse-variance weighted mean of the 2018 and 2025 estimates (fixed effect). Youth: athletes with a record in a youth or under-17 competition during the baseline year; junior: a record in an under-20 division (without youth evidence); masters: a record in a masters division. Experience: time from the athlete's first record in the federation's files, in any division, to the switch. Powerlifting age groups use the age recorded at baseline. Subgroups with fewer than 25 athletes in either cohort (20 in powerlifting) are not estimated.")
RN2 = {"R18": "2018", "R25": "2025", "pooled": "2018 and 2025 pooled", "PL2011": "powerlifting, 2011", "sport": "weightlifting against powerlifting"}
rows = [[RN2[r.reform], r.dimension, f"{r.chi2:.1f} ({int(r.df)})", pv(r.p), "" if pd.isna(r.p_lpm) else pv(r.p_lpm), pv(r.q_bh), pv(r.p_holm)] for r in T.itertuples()]
table("s_hettests", "Tests of equality of the effect on moving down across subgroups", ["Reform", "Dimension", "$\\chi^2$ (df)", "p", "p, linear model", "q (Benjamini-Hochberg)", "p (Holm)"], rows,
      note="Wald test that the subgroup estimates of Supplementary Table~\\ref{tab:s_het} are equal (subgroups are disjoint sets of athletes). p, linear model: joint test of the interaction terms between the reform cohort and the subgroup in a linear probability model with the covariates of the main analysis and federation effects, standard errors clustered by person. The Benjamini-Hochberg and Holm corrections treat the 18 tests of the table as one family. The analyses are exploratory.")
OUTA = ["moving down", "loss of 2% or more of body mass", "over the new upper limit", "gain of 2% or more of body mass"]
SAMPLE = {"moving down": "up to 3% above a new lower limit", "loss of 2% or more of body mass": "up to 3% above a new lower limit", "over the new upper limit": "up to 3% below a new upper limit",
          "gain of 2% or more of body mass": "3 to 8% below a new upper limit"}
AG = ["youth (17 or younger)", "junior (under 20)", "open (senior)", "masters (35 or older)"]; AGP = ["sub-junior (under 18)", "junior (18 to 23)", "open (24 to 39)", "masters (40 or older)"]
rows = []
for o in OUTA:
    rows.append(f"{o} (athletes {SAMPLE[o]})")
    for g, gp in zip(AG, AGP):
        c = []
        for Rr, gg in [("R18", g), ("R25", g), ("PL2011", gp)]:
            x = A[(A.reform == Rr) & (A.outcome == o) & (A.age_group == gg)]; c.append(es(x.est.iloc[0], x.se.iloc[0]) if len(x) else "")
        rows.append([f"{g} / {gp}"] + c)
table("s_hetage", "Effects by age group on moving down, rapid loss of mass and crossing a new upper limit (percentage points)", ["Age group (weightlifting / powerlifting)", "2018", "2025", "Powerlifting 2011"], rows, align="p{7.2cm}rrr",
      note="Effects (standard errors), reform cohort against the cohort built two years earlier, among returners. Loss or gain of 2\\% or more: change of the median weigh-in mass between baseline and follow-up. Over the new upper limit: follow-up mass above the new limit above the baseline mass. Cells with fewer than 25 athletes in either cohort (20 in powerlifting) are empty.")
rows = []
for Rr in ["R18", "R25"]:
    for r in H[(H.reform == Rr) & (H.dimension == "sex, by position of the old limit")].itertuples(): rows.append([RN2[Rr], r.group, es(r.est, r.se), f(r.y1), f(r.cf), f(r.n1, 0), f(r.n0, 0)])
table("s_hetsex", "Effect on moving down by sex and by the position of the nearest old limit (percentage points)", ["Reform", "Athletes", "Effect (s.e.)", "Reform (\\%)", "Counterfactual (\\%)", "n reform", "n comparison"], rows, align="lp{6.4cm}rrrrr",
      note="Returners up to 3\\% above a new lower limit. In 2018, four of the women's new limits (49, 59, 64 and 76 kg) lay 1 kg above a limit of the outgoing set (48, 58, 63 and 75 kg), where athletes of the comparison cohort also gathered; no men's new limit did.")

# ---------------- performance ----------------
NF = R("prf_nearfar.csv"); IV = R("prf_iv.csv"); E = R("prf_effects.csv"); LAD = R("prf_ladder.csv"); PT = R("prf_tests.csv")
OUTP = [("dtot", "Total (%)"), ("dsn", "Best snatch (%)"), ("dcj", "Best clean and jerk (%)"), ("dsin", "Sinclair total (%)"), ("dallo", "Total over body mass$^{2/3}$ (%)"),
        ("dtot_first", "Total, first competition after the switch against the last before (%)"), ("dsucc", "Successful attempts (percentage points)"), ("dbomb", "Competitions without a total (percentage points)"),
        ("down", "Moved down (percentage points)")]
rows = []
for o, lab in OUTP:
    x = NF[(NF.reform == "pooled") & (NF.outcome == o)].iloc[0]
    iv = IV[(IV.reform == "pooled") & (IV.outcome == o) & IV.instrument.str.startswith("reform cohort x near")]
    rows.append([lab, ci(x.near, x.near_se, 2), ci(x.far, x.far_se, 2), ci(x["diff"], x.diff_se, 2), ci(iv.est.iloc[0], iv.se.iloc[0], 2) if len(iv) else ""])
table("s_perf", "Effects of the 2018 and 2025 reforms on performance, near and far from a new limit (pooled)", ["Outcome", "Up to 3\\% above a new limit", "5\\% or more above it", "Difference", "Per athlete who moved down"], rows, align="p{5.6cm}rrrr",
      note="Effects [95\\% CI] on the change between the baseline year and the 120 days after the switch, reform cohort against the cohort built two years earlier, among returners (estimator of the main analysis repeated over five cross-fitting splits, median), pooled over the two reforms by inverse-variance weights. Performance in each window is the median over the athlete's competitions; percentage changes are winsorised at the 1st and 99th percentiles of each reform. Sinclair total: constants of 2021--2024 for every year. Difference: effect near a new limit minus effect far from one, which removes changes common to all athletes of a reform. Per athlete who moved down: two-stage least squares of the outcome on moving down, with the reform cohort interacted with being near a new limit as instrument and the reform cohort for each federation, being near, the covariates and federation effects as controls (first stage 20 points in 2018 and 27 in 2025).")
rows = []
for Rr in ["R18", "R25"]:
    rows.append(RN2[Rr] + " reform")
    for o, lab in OUTP:
        x = NF[(NF.reform == Rr) & (NF.outcome == o)]
        if len(x): x = x.iloc[0]; rows.append([lab, es(x.near, x.near_se, 2), es(x.far, x.far_se, 2), es(x["diff"], x.diff_se, 2)])
x = NF[(NF.reform == "R25") & (NF.outcome == "dsinadj")]
if len(x): x = x.iloc[0]; rows.append(["Sinclair total, 250 g deduction added back (%)", es(x.near, x.near_se, 2), es(x.far, x.far_se, 2), es(x["diff"], x.diff_se, 2)])
table("s_perfreform", "Effects on performance by reform, near and far from a new limit", ["Outcome", "Up to 3\\% above (s.e.)", "5\\% or more above (s.e.)", "Difference (s.e.)"], rows, align="p{7cm}rrr",
      note="As Supplementary Table~\\ref{tab:s_perf}, for each reform. The last row recomputes the Sinclair total of the 2025 reform cohort after adding back the 250 g deduction to the body masses recorded under the rule of 17 March 2025.")
BANDS = ["0-1%", "1-2%", "2-3%", "3-5%", "5-8%", "8% or more"]; rows = []
for o, lab in OUTP[:4] + OUTP[6:8]:
    rows.append([lab] + [es(E[(E.reform == "pooled") & (E["sample"] == "distance band") & (E.group == b) & (E.outcome == o)].est.iloc[0], E[(E.reform == "pooled") & (E["sample"] == "distance band") & (E.group == b) & (E.outcome == o)].se.iloc[0], 2) for b in BANDS])
table("s_perfbands", "Effects on performance by distance above the new lower limit (pooled)", ["Outcome"] + [b.replace("%", "\\%") for b in BANDS], rows, align="p{5.2cm}" + "r" * 6,
      note="Effects (standard errors), reform cohort against the cohort built two years earlier, pooled over 2018 and 2025. Tests of equality across the six distance groups: Supplementary Table~\\ref{tab:s_perftests}.")
rows = []
for s_, groups in [("sex", ["women", "men"]), ("competitive level", ["lower third", "middle third", "upper third"])]:
    rows.append(s_)
    for g in groups:
        rows.append([g] + [es(E[(E.reform == "pooled") & (E["sample"] == s_) & (E.group == g) & (E.outcome == o)].est.iloc[0], E[(E.reform == "pooled") & (E["sample"] == s_) & (E.group == g) & (E.outcome == o)].se.iloc[0], 2) for o in ["dtot", "dsin", "dsucc", "dbomb"]])
table("s_perfsub", "Effects on performance by sex and competitive level, athletes up to 3\\% above a new lower limit (pooled)", ["Group", "Total (\\%)", "Sinclair total (\\%)", "Successful attempts (points)", "Without a total (points)"], rows,
      note="Effects (standard errors), pooled over 2018 and 2025. Tests of equality: Supplementary Table~\\ref{tab:s_perftests}.")
rows = [[RN2[r.reform], r.dimension, dict(OUTP).get(r.outcome, r.outcome), f"{r.chi2:.1f} ({int(r.df)})", pv(r.p), pv(r.q_bh)] for r in PT.itertuples()]
table("s_perftests", "Tests of equality of the effects on performance across subgroups and distance groups", ["Reform", "Dimension", "Outcome", "$\\chi^2$ (df)", "p", "q (Benjamini-Hochberg)"], rows, align="llp{5.2cm}rrr",
      note="Wald tests that the estimates of each set of groups are equal. The Benjamini-Hochberg correction treats the 54 tests of the table as one family.")
rows = []
for Rr in ["R18", "R25"]:
    rows.append(RN2[Rr] + " reform")
    for r in LAD[LAD.reform == Rr].itertuples(): rows.append([r.model, {"dtot": "total", "dsin": "Sinclair total"}[r.outcome], es(r.est, r.se, 2), f(r.n, 0)])
table("s_perfladder", "Specifications of the effect on the change in the total and the Sinclair total (per cent), athletes up to 3\\% above a new lower limit", ["Specification", "Outcome", "Effect (s.e.)", "n"], rows, align="p{8cm}lrr",
      note="(1) to (3): least squares of the change on the reform cohort, without covariates, with the covariates of the main analysis and federation effects, and adding federation-by-class fixed effects. (4): athletes up to 3\\% above a new limit and 5\\% or more above it, with a reform-cohort effect for each federation; the coefficient on the reform cohort for athletes near a new limit. Standard errors clustered by person. AIPW: the estimator of the main analysis, median over five cross-fitting splits.")
json.dump(INDEX, open(os.path.join(LOG, "tables_ext_index.json"), "w")); print(INDEX)
