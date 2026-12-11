# 13_revision.py: analyses added after the internal review of the first draft (11 December 2026). None of them changes the frozen prediction
# models, their inputs or the validation of 2026. Each block states the objection that it answers. Outputs: tables/r*.csv.
#   R1  design-based inference: every reform year against the same statistic in years without a reform (common shocks)
#   R2  three reference situations for an athlete within 3% over a line: a line with no force, a limit in force for years, a new limit
#   R3  men's 98 kg limit used in Australia and the United Kingdom during the first months of 2025: sensitivity of the 2025 estimates
#   R4  participation: differential return with the main estimator; athletes seen only at competitions run under the outgoing limits
#   R5  placebo years before 2018 for the 2025 limits, men and limits other than 94 kg (limits that did not exist before 2018)
#   R6  event study with the reference period closed before the announcement
#   R7  history test: limits restored in 2025, athletes who had competed before 2018 (and former occupants of the limit) against later entrants
#   R8  formal contrasts between subgroups (stakes and sex), with Benjamini-Hochberg correction within the family
exec(open("thresholds_nhb/code/00_config.py").read())
exec(open("thresholds_nhb/code/nhb_lib.py").read())
import json, warnings; warnings.filterwarnings("ignore")
XB = COV + ["dL", "dU"]; perf = load_perf(); reg = pd.read_csv(os.path.join(DATA, "episodes.csv")); OUT = {}

def year_stats(a):
    """Unadjusted statistics of one cohort among interior returners (shares in %, mean change in % of body mass)."""
    r = a[(a.edge == "interior") & (a.returned == 1)]; n = r[r.dL < 3]; f = r[r.dL >= 5]; u = r[r.dU < 3]
    return dict(near=100 * n.down.mean(), far=100 * f.down.mean(), diff=100 * (n.down.mean() - f.down.mean()), n_near=len(n), n_far=len(f),
                up_near=100 * u.up_class.mean(), n_up=len(u), dmass=r.dmass.mean(), changed2=100 * (r.dmass.abs() >= 2).mean(), loss2=100 * r.loss2.mean(),
                gain2=100 * r.gain2.mean(), at_old=100 * r.at_old_limit.mean(), at_new=100 * r.at_new_limit.mean(), n=len(r),
                ret_near=100 * a[(a.edge == "interior") & (a.dL < 3)].returned.mean(), whole_near=100 * a[(a.edge == "interior") & (a.dL < 3)].any_down.mean(),
                n_whole=int(((a.edge == "interior") & (a.dL < 3)).sum()))

def design_ci(reform_val, placebo_vals):
    """Reform-year value against k years without a reform: difference from their mean, with the standard error of a new draw
    (between-year standard deviation times sqrt(1 + 1/k)) and a t interval on k - 1 degrees of freedom."""
    v = np.asarray(placebo_vals, float); k = len(v); m = v.mean(); sd = v.std(ddof=1); se = sd * np.sqrt(1 + 1 / k); t = stats.t.ppf(.975, k - 1); eff = reform_val - m
    return dict(reform_year=reform_val, placebo_mean=m, placebo_sd=sd, placebo_min=v.min(), placebo_max=v.max(), k=k, effect=eff, se_design=se, lo=eff - t * se, hi=eff + t * se,
                p_t=2 * stats.t.sf(abs(eff / se), k - 1), p_rank=1 / (k + 1) if (reform_val > v.max() or reform_val < v.min()) else np.nan)

# ---------------- R1: design-based inference ----------------
rows = []
for new, R in [("S18", "R18"), ("S25", "R25")]:
    for r, c in PAIRS[R]:
        fed = r.split("_")[0]; rows.append(dict(scale=new, fed=fed, year=int(REFORMS[R]["switch"][fed][:4]), kind="reform", **year_stats(load_ep(r))))
        for eid in reg[(reg.fed == fed) & (reg.new == new) & (reg["mode"] == "pseudo") & reg.id.str.match(rf"^{fed}_P\d{{4}}_{new}$")].id:
            rows.append(dict(scale=new, fed=fed, year=int(eid.split("_P")[1][:4]), kind="no reform", **year_stats(load_ep(eid))))
yrs = pd.DataFrame(rows).sort_values(["scale", "fed", "year"]); yrs.to_csv(os.path.join(TAB, "r1_years.csv"), index=False)
STATS = ["near", "diff", "up_near", "whole_near", "dmass", "changed2", "loss2", "gain2", "at_old", "at_new"]; WT = {"up_near": "n_up", "whole_near": "n_whole"}
rows = []
for sc, R in [("S18", "2018"), ("S25", "2025")]:
    g = yrs[yrs.scale == sc]; rf = g[g.kind == "reform"].set_index("fed"); pl = g[g.kind == "no reform"]
    for st in STATS:
        wcol = WT.get(st, "n_near" if st in ("near", "diff") else "n")
        for fed in rf.index:
            rows.append(dict(reform=R, unit=FED_NAME[fed], stat=st, years=", ".join(str(y) for y in sorted(pl[pl.fed == fed].year)), **design_ci(rf.loc[fed, st], pl[pl.fed == fed][st].values), df=len(pl[pl.fed == fed]) - 1))
        for nm, fs in [("pooled", list(rf.index)), ("pooled, national federations", [f for f in rf.index if f != "IWF"])]:
            w = rf.loc[fs, wcol] / rf.loc[fs, wcol].sum()
            # (i) pooled series over the years common to the federations, weights fixed at the reform cohorts
            common = sorted(set.intersection(*[set(pl[pl.fed == f].year) for f in fs]))
            ser = [sum(w[f] * pl[(pl.fed == f) & (pl.year == y)][st].iloc[0] for f in fs) for y in common]
            a_ = design_ci(float((w * rf.loc[fs, st]).sum()), ser)
            # (ii) federation-level placebo distributions combined as independent year shocks, all placebo years of each federation;
            #      t quantile on the smallest number of degrees of freedom among the federations
            per = {f: design_ci(rf.loc[f, st], pl[pl.fed == f][st].values) for f in fs}
            eff = sum(w[f] * per[f]["effect"] for f in fs); se = np.sqrt(sum((w[f] * per[f]["se_design"]) ** 2 for f in fs)); df = min(per[f]["k"] for f in fs) - 1; t = stats.t.ppf(.975, df)
            rows.append(dict(reform=R, unit=nm + " (i) common years", stat=st, years=", ".join(map(str, common)), **a_, df=a_["k"] - 1))
            rows.append(dict(reform=R, unit=nm + " (ii) federation-level years", stat=st, years="all", reform_year=float((w * rf.loc[fs, st]).sum()), placebo_mean=float(sum(w[f] * per[f]["placebo_mean"] for f in fs)),
                             effect=eff, se_design=se, lo=eff - t * se, hi=eff + t * se, k=sum(per[f]["k"] for f in fs), df=df, p_t=2 * stats.t.sf(abs(eff / se), df)))
r1 = pd.DataFrame(rows); r1.to_csv(os.path.join(TAB, "r1_design_inference.csv"), index=False)
print(r1[r1.stat.isin(["near", "diff", "whole_near"])].drop(columns=["years", "p_rank"]).round(2).to_string(index=False))
print(r1[r1.unit.str.startswith("pooled (") & ~r1.stat.isin(["near", "diff", "whole_near"])].drop(columns=["years", "p_rank"]).round(2).to_string(index=False))

# ---------------- R2: a line with no force, a limit in force, a new limit ----------------
rows = []
for R, new in [("R18", "S18"), ("R25", "S25")]:
    feds = [r.split("_")[0] for r, c in PAIRS[R]]; old = REFORMS[R]["old"]
    ref = pd.concat([load_ep(r) for r, c in PAIRS[R]]); cmp_ = pd.concat([load_ep(c) for r, c in PAIRS[R]])
    stab = pd.concat([load_ep(i) for i in reg[(reg.role == "stable scale") & (reg.new.isin([old, "S98pre"] if old == "S98" else [old])) & reg.fed.isin(feds)].id])
    for nm, a in [("new limit (reform cohort)", ref), ("line with no force (cohort two years earlier)", cmp_), (f"limit in force (stable years under the outgoing limits)", stab)]:
        i = a[(a.edge == "interior") & (a.returned == 1)]
        for lab, m in [("0-1", i.dL < 1), ("1-2", (i.dL >= 1) & (i.dL < 2)), ("2-3", (i.dL >= 2) & (i.dL < 3)), ("within 3%", i.dL < 3), ("3-5", (i.dL >= 3) & (i.dL < 5)), ("5+", i.dL >= 5)]:
            d = i[m]; p = d.down.mean(); rows.append(dict(reform=R, situation=nm, distance=lab, n=len(d), down=100 * p, se=100 * np.sqrt(p * (1 - p) / len(d)), episodes=a.episode.nunique()))
    # adjusted contrast: reform cohort near a new limit against stable-year athletes near a limit in force (same federations)
    d = pd.concat([ref.assign(D=1), stab.assign(D=0)], ignore_index=True); d = d[(d.edge == "interior") & (d.returned == 1) & (d.dL < 3)].copy()
    for f in feds: d["fed_" + f] = (d.fed == f).astype(float)
    res = aipw_att(d, "down", XB + ["fed_" + f for f in sorted(feds)[1:]]); OUT[f"new_vs_inforce_{R}"] = {k: (100 * v if k in ("est", "se", "y1", "y0", "cf") else v) for k, v in res.items()}
    # between-year variation of the in-force share (stable years pooled by year)
    s = stab[(stab.edge == "interior") & (stab.returned == 1) & (stab.dL < 3)]; by = s.groupby(s.switch.dt.year).down.mean() * 100
    OUT[f"inforce_by_year_{R}"] = {int(k): round(float(v), 2) for k, v in by.items()}
r2 = pd.DataFrame(rows); r2.to_csv(os.path.join(TAB, "r2_three_situations.csv"), index=False)
print(r2[r2.distance.isin(["within 3%", "5+"])].round(1).to_string(index=False)); print({k: v for k, v in OUT.items() if "inforce" in k})

# ---------------- R3: the men's 98 kg limit in Australia and the United Kingdom, January to July 2025 ----------------
raw = pd.read_csv(RAW, usecols=["date", "category", "gender", "fed", "bodyweight"], low_memory=False); raw["date"] = pd.to_datetime(raw.date, errors="coerce")
lab = pd.Series(np.where(raw.fed == "AUS", raw.gender.astype(str), raw.category.astype(str)), index=raw.index); low = lab.str.lower()
raw["sex"] = np.select([low.str.contains(r"women|female|girl"), low.str.contains(r"\bmen|\bmale|boy")], ["F", "M"], default="")
raw["lab"] = pd.to_numeric(lab.str.extract(r"(\d+(?:\.\d+)?)\D*$")[0], errors="coerce")
x = raw[(raw.sex == "M") & (raw.lab == 98) & (raw.date >= "2025-01-01") & (raw.date < "2026-08-01")]
OUT["label_98"] = {f: dict(records=int(len(g)), first=str(g.date.min().date()), last=str(g.date.max().date())) for f, g in x.groupby("fed")}
x94 = raw[(raw.sex == "M") & (raw.lab == 94) & (raw.date >= "2025-01-01") & (raw.date < "2026-08-01")]; OUT["label_94_first"] = {f: str(g.date.min().date()) for f, g in x94.groupby("fed")}
print(OUT["label_98"], OUT["label_94_first"])
rows = []
a = load_reform("R25"); fd = ["fed_" + f for f in sorted(a.fed.unique())[1:]]
aff = a.fed.isin(["AUS", "UK"]) & (a.sex == "M") & (a.w0 > 79)                       # men whose class had the 88 kg or the 98/94 kg limit on one side
ret = a[a.returned == 1]
for nm, m in [("all athletes (main estimate)", ret.dL > -9), ("excluding Australian and UK men above 79 kg", ~(ret.fed.isin(["AUS", "UK"]) & (ret.sex == "M") & (ret.w0 > 79))),
              ("excluding men above 79 kg in every federation", ~((ret.sex == "M") & (ret.w0 > 79))), ("excluding Australia and the United Kingdom", ~ret.fed.isin(["AUS", "UK"]))]:
    for y, s, f in [("down", "near the new lower limit (<3% above)", lambda d: d.dL < 3), ("up_class", "near the new upper limit (<3% below)", lambda d: d.dU < 3)]:
        d = ret[m]; d = d[f(d)]; X = XB + [c for c in fd if d[c].std() > 0]; res = aipw_att(d, y, X)
        rows.append(dict(sample=nm, outcome=y, group=s, est=100 * res["est"], se=100 * res["se"], y1=100 * res["y1"], cf=100 * res["cf"], n1=res["n1"], n0=res["n0"], ess0=res["ess0"]))
for fed in ["AUS", "UK"]:
    for nm, m in [("all athletes", ret.dL > -9), ("excluding men above 79 kg", ~((ret.sex == "M") & (ret.w0 > 79)))]:
        d = ret[m & (ret.fed == fed) & (ret.dL < 3)]; res = aipw_att(d, "down", XB)
        rows.append(dict(sample=f"{FED_NAME[fed]}: {nm}", outcome="down", group="near the new lower limit (<3% above)", est=100 * res["est"], se=100 * res["se"], y1=100 * res["y1"], cf=100 * res["cf"], n1=res["n1"], n0=res["n0"], ess0=res["ess0"]))
r3 = pd.DataFrame(rows); r3.to_csv(os.path.join(TAB, "r3_limit98.csv"), index=False); print(r3.round(2).to_string(index=False))
OUT["affected_2025"] = dict(reform_returners_near=int(((a.D == 1) & (a.returned == 1) & (a.dL < 3)).sum()), of_which_affected=int(((a.D == 1) & (a.returned == 1) & (a.dL < 3) & aff).sum()),
                            reform_interior=int((a.D == 1).sum()), interior_affected=int(((a.D == 1) & aff).sum()))
tr = pd.concat([load_ep(f"{f}_R25") for f in ["AUS", "UK"]]); tr = tr[(tr.edge == "interior") & (tr.returned == 1)]
OUT["training_rows_affected"] = int(((tr.sex == "M") & (tr.w0 > 79)).sum()); print(OUT["affected_2025"], OUT["training_rows_affected"])

# ---------------- R4: participation ----------------
rows = []
for R in PAIRS:
    c6 = pd.read_csv(os.path.join(TAB, "c6_participation.csv")); g = c6[(c6.reform == R) & (c6.outcome == "returned within 120 days")].set_index("sample")
    rows.append(dict(reform=R, item="differential return, near minus far, main estimator", value=g.loc["near (<3%)", "est"] - g.loc["far (5%+)", "est"], se=np.sqrt(g.loc["near (<3%)", "se"] ** 2 + g.loc["far (5%+)", "se"] ** 2)))
    tot = only_old = 0
    for r, c in PAIRS[R]:
        a = load_ep(r); a = a[a.edge == "interior"]; fed = a.fed.iloc[0]; S = a.switch.iloc[0]
        p = perf[(perf.fed == fed) & (perf.date >= S) & (perf.date < S + pd.Timedelta(days=H_DAYS)) & perf.pid.isin(a.pid)]
        anyc = set(p.pid); newc = set(a[a.returned == 1].pid); tot += len(anyc); only_old += len(anyc - newc)
    rows.append(dict(reform=R, item="reform-cohort athletes with a record in the 120 days", value=tot)); rows.append(dict(reform=R, item="of whom only at competitions run under the outgoing limits", value=only_old))
r4 = pd.DataFrame(rows); r4.to_csv(os.path.join(TAB, "r4_participation.csv"), index=False); print(r4.round(2).to_string(index=False))

# ---------------- R5: placebo years before 2018 for the 2025 limits (men, limits other than 94 kg) ----------------
rows = []
YEARS = {"US": [2013, 2014, 2015, 2016, 2017, 2019, 2022, 2023, 2024], "IWF": [2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2019, 2022, 2023, 2024]}
def men_stat(a):
    r = a[(a.edge == "interior") & (a.returned == 1) & (a.sex == "M") & (a.L_lo != 94)]; n = r[r.dL < 3]; f = r[r.dL >= 5]
    return dict(near=100 * n.down.mean(), far=100 * f.down.mean(), diff=100 * (n.down.mean() - f.down.mean()), n_near=len(n), n_far=len(f))
for fed, years in YEARS.items():                                     # federations that switched on 1 June 2025, after the 94 kg limit had been fixed
    S25 = REFORMS["R25"]["switch"][fed]; rows.append(dict(fed=fed, year=2025, kind="reform", **men_stat(load_ep(f"{fed}_R25"))))
    for y in years:
        S = pd.Timestamp(year=y, month=pd.Timestamp(S25).month, day=pd.Timestamp(S25).day)
        a = build_cohort(perf, fed, S, scale_in_force(fed, S - pd.Timedelta(days=1)), "S25", "pseudo", tag=f"{fed}_P{y}_S25_men")
        if len(a): rows.append(dict(fed=fed, year=y, kind="no reform", **men_stat(add_outcomes(a, perf))))
r5y = pd.DataFrame(rows); r5y.to_csv(os.path.join(TAB, "r5_men_placebo_years.csv"), index=False); rows = []
for fed, g in r5y.groupby("fed"):
    pl = g[(g.kind == "no reform") & (g.n_near >= 30)]; rf = g[g.kind == "reform"].iloc[0]
    for st in ["near", "diff"]:
        rows.append(dict(fed=fed, stat=st, set="all placebo years", **design_ci(rf[st], pl[st].values)))
        rows.append(dict(fed=fed, stat=st, set="placebo years before 2018 only", **design_ci(rf[st], pl[pl.year < 2018][st].values)))
r5 = pd.DataFrame(rows); r5.to_csv(os.path.join(TAB, "r5_men_placebo.csv"), index=False); print(r5y.round(1).to_string(index=False)); print(r5.round(2).to_string(index=False))


# ---------------- R6: event study with the reference period closed before the announcement ----------------
P_DAYS = 120
def load_panel(eid):
    p = pd.read_csv(os.path.join(DATA, "panel", eid + ".csv.gz"), parse_dates=["date"]); a = load_ep(eid)
    p = p.merge(a[["pid", "xid", "fed"]], on="pid"); p["episode"] = eid; p["uid"] = eid + "|" + p.pid; p["e"] = np.floor(p.days / P_DAYS).astype(int)
    return p[p.edge == "interior"]
def stack(R):
    out = []
    for r, c in PAIRS[R]: out += [load_panel(r).assign(D=1.0), load_panel(c).assign(D=0.0)]
    p = pd.concat(out, ignore_index=True); p = p[(p.days >= -720) & (p.days < 120)].copy(); p["grp"] = np.where(p.dL < 3, "near", np.where(p.dL >= 5, "far", "mid")); return p
def event_study(p, groups, ref, ddd=False):
    """Same specification as 04_eventstudy.py with the reference period as an argument."""
    p = p[p.grp.isin(groups)].copy(); periods = sorted(x for x in p.e.unique() if x != ref); X = {}
    for f in sorted(p.fed.unique()):
        for g in groups:
            for e in periods: X[f"t|{f}|{g}|{e}"] = ((p.fed == f) & (p.grp == g) & (p.e == e)).astype(float)
    for e in periods: X[f"D|{e}"] = p.D * (p.e == e)
    if ddd:
        for e in periods: X[f"DN|{e}"] = p.D * (p.e == e) * (p.grp == "near")
    X = pd.DataFrame(X, index=p.index); X = X.loc[:, X.sum() > 0]; d = pd.concat([p[["below", "uid", "xid"]], X], axis=1)
    b, V = fe_ols(d, "below", list(X.columns), "uid", "xid"); key = "DN|" if ddd else "D|"; cols = [key + str(e) for e in periods]
    return pd.Series(b[cols].values, periods), pd.DataFrame(V.loc[cols, cols].values, periods, periods)
rows = []
for R, ref in [("R18", -1), ("R18", -2), ("R25", -1), ("R25", -3)]:
    p = stack(R)
    for label, kw in [("near", dict(groups=("near",))), ("near minus far", dict(groups=("near", "far"), ddd=True))]:
        b, V = event_study(p, ref=ref, **kw); pre = [e for e in b.index if e < ref]; W = float(b[pre].values @ np.linalg.pinv(V.loc[pre, pre].values) @ b[pre].values)
        for e in b.index: rows.append(dict(reform=R, reference=ref, group=label, period=e, est=b[e], se=np.sqrt(V.loc[e, e]), pre_wald=W, pre_df=len(pre), pre_p=float(stats.chi2.sf(W, len(pre)))))
r6 = pd.DataFrame(rows); r6.to_csv(os.path.join(TAB, "r6_event_study_reference.csv"), index=False)
print(r6.pivot_table(index=["reform", "reference", "group"], columns="period", values="est").round(1).to_string()); print(r6.groupby(["reform", "reference", "group"])[["pre_wald", "pre_df", "pre_p"]].first().round(3).to_string())

# R6b: the 18-month series of 2018 with the same early reference period (for Fig. 3a; the main table keeps the reference of 04_eventstudy.py)
def stack_long(R, hi=540):
    out = []
    for r, c in PAIRS[R]: out += [load_panel(r).assign(D=1.0), load_panel(c).assign(D=0.0)]
    p = pd.concat(out, ignore_index=True); p = p[(p.days >= -720) & (p.days < hi)].copy(); p["grp"] = np.where(p.dL < 3, "near", np.where(p.dL >= 5, "far", "mid")); return p
rows = []; pL = stack_long("R18")
for label, kw in [("near", dict(groups=("near",))), ("near minus far", dict(groups=("near", "far"), ddd=True))]:
    b, V = event_study(pL, ref=-2, **kw)
    for e in b.index: rows.append(dict(reform="R18", reference=-2, horizon="18 months", group=label, period=e, est=b[e], se=np.sqrt(V.loc[e, e])))
r6b = pd.DataFrame(rows); r6b.to_csv(os.path.join(TAB, "r6b_event_study_long.csv"), index=False); print(r6b.pivot_table(index="group", columns="period", values="est").round(1).to_string())

# ---------------- R7: history test at the limits restored in 2025 ----------------
# The 2025 set brought back five women's limits (48, 53, 58, 63, 69) and the men's 94 kg of the set in force until 2018. If athletes kept
# an attachment to a limit they had used, those who had competed under it before 2018 should return to it more readily than (i) athletes
# who entered later and (ii) equally experienced athletes facing a limit that never existed before. Unadjusted contrasts (reform cohort
# against the cohort two years earlier) because the adjusted estimator has almost no overlap in the small cells of earlier entrants.
def raw_did(d, y):
    t = d[d.D == 1][y].dropna(); c = d[d.D == 0][y].dropna()
    if len(t) < 20 or len(c) < 20: return None
    p1, p0 = t.mean(), c.mean(); return dict(y1=100 * p1, y0=100 * p0, diff=100 * (p1 - p0), se=100 * np.sqrt(p1 * (1 - p1) / len(t) + p0 * (1 - p0) / len(c)), n1=len(t), n0=len(c))
A = load_reform("R25"); A = A[(A.returned == 1) & (A.dL < 3)].copy(); pre18 = perf[perf.date < pd.Timestamp("2018-08-01")]
A["veteran"] = A.xid.isin(set(pre18.xid)).astype(float)                          # the person has a record before the first 2018 switch
occ = pre18.merge(A[["xid", "L_lo"]].drop_duplicates(), on="xid"); occ = occ[(occ.bw <= occ.L_lo) & (occ.bw > occ.L_lo - 1)]
A["former"] = pd.MultiIndex.from_frame(A[["xid", "L_lo"]]).isin(pd.MultiIndex.from_frame(occ[["xid", "L_lo"]].drop_duplicates())).astype(float)   # weighed within 1 kg under this limit before 2018
A["restored"] = (((A.sex == "F") & A.L_lo.isin([48, 53, 58, 63, 69])) | ((A.sex == "M") & (A.L_lo == 94))).astype(float)
clean = ~(A.fed.isin(["AUS", "UK"]) & (A.sex == "M") & (A.w0 > 79))              # see R3
LIMS = [("women, restored limits (48, 53, 58, 63, 69)", (A.sex == "F") & (A.restored == 1)), ("women, limits that are new (77, 86)", (A.sex == "F") & (A.restored == 0)),
        ("men, limits that are new (60, 65, 71, 79, 88)", (A.sex == "M") & (A.restored == 0) & clean), ("men, restored limit (94), federations that switched after 8 May 2025", (A.sex == "M") & (A.restored == 1) & A.fed.isin(["US", "IWF", "FFH"]))]
WHO = [("first record after the 2018 switch", A.veteran == 0), ("competed before the 2018 switch", A.veteran == 1), ("of whom never within 1 kg under this limit before 2018", (A.veteran == 1) & (A.former == 0)),
       ("of whom within 1 kg under this limit before 2018", (A.veteran == 1) & (A.former == 1))]
rows = []; cell = {}
for lim, m in LIMS:
    for who, mm in WHO:
        for y in ["down", "at_new_limit"]:
            r_ = raw_did(A[m & mm], y)
            if r_: rows.append(dict(limits=lim, athletes=who, outcome=y, **r_)); cell[(lim, who, y)] = r_
def dd(k1, k0, label):
    for y in ["down", "at_new_limit"]:
        if (k1[0], k1[1], y) in cell and (k0[0], k0[1], y) in cell:
            a_, b_ = cell[(k1[0], k1[1], y)], cell[(k0[0], k0[1], y)]; d_ = a_["diff"] - b_["diff"]; se = np.sqrt(a_["se"] ** 2 + b_["se"] ** 2)
            rows.append(dict(limits="contrast", athletes=label, outcome=y, diff=d_, se=se, lo=d_ - 1.96 * se, hi=d_ + 1.96 * se, p=2 * stats.norm.sf(abs(d_ / se))))
W, M_ = LIMS[0][0], LIMS[2][0]
dd((W, WHO[1][0]), (W, WHO[0][0]), "women, restored limits: earlier minus later entrants")
dd((M_, WHO[1][0]), (M_, WHO[0][0]), "men, new limits: earlier minus later entrants")
dd((W, WHO[3][0]), (W, WHO[2][0]), "women, restored limits, earlier entrants: former occupants minus others")
r7 = pd.DataFrame(rows); r7.to_csv(os.path.join(TAB, "r7_history_test.csv"), index=False); print(r7.round(1).to_string(index=False))

# ---------------- R8: formal contrasts between subgroups ----------------
m5 = pd.read_csv(os.path.join(TAB, "m5_incentives.csv")); rows = []
def contrast(R, split, hi, lo, label):
    g = m5[(m5.reform == R) & (m5.split == split)].set_index("level")
    if hi in g.index and lo in g.index:
        d = g.loc[hi, "est"] - g.loc[lo, "est"]; se = np.sqrt(g.loc[hi, "se"] ** 2 + g.loc[lo, "se"] ** 2)
        rows.append(dict(reform=R, contrast=label, high=g.loc[hi, "est"], low=g.loc[lo, "est"], diff=d, se=se, lo=d - 1.96 * se, hi=d + 1.96 * se, p=2 * stats.norm.sf(abs(d / se)),
                         ess_min=min(g.loc[hi, "ess0"], g.loc[lo, "ess0"])))
LV = "level (percentile of best total in old class)"; PL = "places gained by moving to the lighter class"; OL = "Olympic status of the lighter class"; MT = "type of meeting at baseline (United States)"
for R in ["R18", "R25"]:
    contrast(R, LV, "upper third", "lower third", "level: upper against lower third"); contrast(R, PL, "large gain of places", "small gain of places", "places gained: large against small")
    contrast(R, MT, "competed in a national meet", "local meets only", "United States: national against local competitions")
    contrast(R, OL, "lighter class on the Tokyo programme", "lighter class not on the programme", "lighter class on the Olympic programme against not")
    contrast(R, "sex", "M", "F", "men against women"); contrast(R, "division", "masters", "open", "masters against open division")
r8 = pd.DataFrame(rows); r8["q_bh"] = bh(r8.p.values); r8.to_csv(os.path.join(TAB, "r8_subgroup_contrasts.csv"), index=False); print(r8.round(3).to_string(index=False))
sl = m5[m5.split == "single model"]; print(sl.round(3).to_string(index=False))

json.dump(OUT, open(os.path.join(LOG, "revision.json"), "w"), indent=1, default=str)
