# 04_eventstudy.py: designs that address what the cohort comparison leaves open.
#   E1  stacked event study with athlete fixed effects (weigh-ins in 120-day periods around the switch), near and far groups,
#       and their difference (triple difference); 2018 followed for 18 months
#   E2  sensitivity of the first post-reform period to violations of parallel trends (relative-magnitude bounds)
#   E3  staggered adoption in 2025: federations that had switched against federations still under the old scale, same months
#   E4  anticipation: limits announced but not yet in force
#   E5  years without a reform: placebo distribution of the near-limit crossing rate and of placebo effects
exec(open("thresholds_nhb/code/00_config.py").read())
exec(open("thresholds_nhb/code/nhb_lib.py").read())
import json, warnings; warnings.filterwarnings("ignore")
XB = COV + ["dL", "dU"]; P = 120                                   # period length in days

def load_panel(eid):
    p = pd.read_csv(os.path.join(DATA, "panel", eid + ".csv.gz"), parse_dates=["date"]); a = load_ep(eid)
    p = p.merge(a[["pid", "xid", "fed"]], on="pid"); p["episode"] = eid; p["uid"] = eid + "|" + p.pid
    p["e"] = np.floor(p.days / P).astype(int)
    return p[p.edge == "interior"]

def stack(R, long=False):
    out = []
    for r, c in PAIRS[R]:
        out += [load_panel(r).assign(D=1.0), load_panel(c).assign(D=0.0)]
    p = pd.concat(out, ignore_index=True); hi = 540 if long else 120
    p = p[(p.days >= -720) & (p.days < hi)].copy()
    p["grp"] = np.where(p.dL < 3, "near", np.where(p.dL >= 5, "far", "mid"))
    return p

def event_study(p, groups=("near",), ddd=False):
    """below (0/100) on athlete fixed effects, federation-by-period effects and reform-by-period effects (reference period -1).
    With ddd=True the sample holds the near and far groups, period effects are group specific, and the reform-by-period-by-near
    terms give the triple difference."""
    p = p[p.grp.isin(groups)].copy(); periods = sorted(x for x in p.e.unique() if x != -1); X = {}
    for f in sorted(p.fed.unique()):
        for g in groups:
            for e in periods: X[f"t|{f}|{g}|{e}"] = ((p.fed == f) & (p.grp == g) & (p.e == e)).astype(float)
    for e in periods: X[f"D|{e}"] = p.D * (p.e == e)
    if ddd:
        for e in periods: X[f"DN|{e}"] = p.D * (p.e == e) * (p.grp == "near")
    X = pd.DataFrame(X, index=p.index); X = X.loc[:, X.sum() > 0]; d = pd.concat([p[["below", "uid", "xid"]], X], axis=1)
    b, V = fe_ols(d, "below", list(X.columns), "uid", "xid"); key = "DN|" if ddd else "D|"
    cols = [key + str(e) for e in periods]; return pd.Series(b[cols].values, periods), pd.DataFrame(V.loc[cols, cols].values, periods, periods), len(d), d.xid.nunique()

def rm_bounds(b, V, post=0, Ms=np.arange(0, 3.01, 0.25), draws=20000, seed=3):
    """Relative-magnitude restriction: the violation of parallel trends between consecutive periods after the reform is at most M
    times the largest violation between consecutive periods before it. Identified set for period `post`: estimate +/- (post+1) M dmax.
    Confidence limits from draws of the coefficient vector (cluster-robust covariance); the plug-in maximum is biased upwards by
    sampling noise, which makes the bounds conservative."""
    pre = [e for e in b.index if e < -1]; order = pre + [post]
    rng = np.random.default_rng(seed); Z = rng.multivariate_normal(b[order].values, V.loc[order, order].values, draws)
    def dmax(z): seq = np.column_stack([z[:, :len(pre)], np.zeros(len(z))]); return np.abs(np.diff(seq, axis=1)).max(1)
    dm = dmax(Z); dm_hat = dmax(b[order].values[None, :])[0]; out = []
    for M in Ms:
        lo = np.quantile(Z[:, -1] - (post + 1) * M * dm, 0.025); hi = np.quantile(Z[:, -1] + (post + 1) * M * dm, 0.975)
        out.append(dict(M=M, set_lo=b[post] - (post + 1) * M * dm_hat, set_hi=b[post] + (post + 1) * M * dm_hat, ci_lo=lo, ci_hi=hi))
    out = pd.DataFrame(out); ok = out[out.ci_lo > 0]
    grid = np.arange(0, 50.01, 0.05); lo = np.array([np.quantile(Z[:, -1] - (post + 1) * M * dm, 0.025) for M in grid])
    brk = float(grid[lo > 0].max()) if (lo > 0).any() else 0.0
    return out, dm_hat, brk

# ---------------- E1 and E2 ----------------
rows = []; rmrows = []; summ = []
for R in PAIRS:
    for long in ([False, True] if R == "R18" else [False]):
        p = stack(R, long)
        for label, kw in [("near", dict(groups=("near",))), ("far", dict(groups=("far",))), ("near minus far", dict(groups=("near", "far"), ddd=True))]:
            b, V, n, na = event_study(p, **kw)
            for e in b.index: rows.append(dict(reform=R, horizon="18 months" if long else "120 days", group=label, period=e, est=b[e], se=np.sqrt(V.loc[e, e]), weighins=n, athletes=na))
            if not long:
                pre = [e for e in b.index if e < -1]; W = float(b[pre].values @ np.linalg.pinv(V.loc[pre, pre].values) @ b[pre].values)
                rm, dm, brk = rm_bounds(b, V)
                rmrows.append(rm.assign(reform=R, group=label))
                summ.append(dict(reform=R, group=label, post=b[0], post_se=np.sqrt(V.loc[0, 0]), pre_max_abs=float(np.abs(b[pre]).max()), pre_wald=W, pre_df=len(pre),
                                 pre_p=float(stats.chi2.sf(W, len(pre))), max_pre_step=dm, breakdown_M=brk, weighins=n, athletes=na))
e1 = pd.DataFrame(rows); e1.to_csv(os.path.join(TAB, "e1_event_study.csv"), index=False)
e2 = pd.concat(rmrows); e2.to_csv(os.path.join(TAB, "e2_rm_bounds.csv"), index=False)
e2s = pd.DataFrame(summ); e2s.to_csv(os.path.join(TAB, "e2_summary.csv"), index=False)
print(e1[e1.horizon == "120 days"].pivot_table(index=["reform", "group"], columns="period", values="est").round(2).to_string())
print(e1[e1.horizon == "120 days"].pivot_table(index=["reform", "group"], columns="period", values="se").round(2).to_string())
print(e1[e1.horizon == "18 months"].pivot_table(index=["reform", "group"], columns="period", values="est").round(2).to_string())
print(e2s.round(3).to_string(index=False)); print(e2[e2.M.isin([0, 0.5, 1, 1.5, 2, 3])].round(2).to_string(index=False))

# raw shares by period (shows the mechanical dip inside the baseline window and its rebound in both cohorts)
raw = []
for R in PAIRS:
    p = stack(R, long=(R == "R18")); g = p[p.grp.isin(["near", "far"])].groupby(["grp", "D", "e"]).agg(below=("below", "mean"), n=("below", "size")).reset_index()
    raw.append(g.assign(reform=R))
pd.concat(raw).to_csv(os.path.join(TAB, "e1_raw_shares.csv"), index=False)

# ---------------- E3: staggered adoption in 2025 ----------------
def cat(ids, **kw): return pd.concat([load_ep(i).assign(**kw) for i in ids], ignore_index=True)
DESIGNS = {"Australia (switch 1 Jan 2025) against the United States and France": (["AUS_R25"], ["US_C20250101_S25", "FFH_C20250101_S25"], ["AUS_P2023_S25"], ["US_P20230101_S25_h120", "FFH_P20230101_S25_h120"]),
           "United Kingdom (14 Apr 2025) against France": (["UK_R25"], ["FFH_C20250414_S25"], ["UK_P2023_S25"], ["FFH_P20230414_S25_h120"]),
           "United States and IWF (1 Jun 2025) against France, 92 days": (["US_R25_h92", "IWF_R25_h92"], ["FFH_C20250601_S25"], ["US_P2023_S25_h92", "IWF_P2023_S25_h92"], ["FFH_P20230601_S25_h92"])}
rows = []
for name, (t25, c25, t23, c23) in DESIGNS.items():
    a = pd.concat([cat(t25, yr25=1.0, sw=1.0), cat(c25, yr25=1.0, sw=0.0), cat(t23, yr25=0.0, sw=1.0), cat(c23, yr25=0.0, sw=0.0)], ignore_index=True)
    a = a[(a.edge == "interior") & (a.returned == 1)].copy()
    for g, m in [("near (<3%)", a.dL < 3), ("far (5%+)", a.dL >= 5)]:
        d = a[m].copy(); d["both"] = d.yr25 * d.sw; d["one"] = 1.0; d["y"] = 100 * d.down
        for f in d.fed.unique(): d["f_" + f] = (d.fed == f).astype(float)
        fd = ["f_" + f for f in sorted(d.fed.unique())[1:]]
        # (i) same months, switched against not yet switched (covariate adjusted)
        cur = d[d.yr25 == 1].assign(D=lambda x: x.sw.astype(int)); r1 = aipw_att(cur, "down", XB)
        rows.append(dict(design=name, group=g, estimator="same months: switched against not yet switched", est=100 * r1["est"], se=100 * r1["se"], n1=r1["n1"], n0=r1["n0"], y1=100 * r1["y1"], cf=100 * r1["cf"]))
        # (ii) the same contrast net of the contrast between the same federations in the same months two years earlier
        X = ["one", "both", "yr25"] + fd + XB
        b, V = cl_ols(d.y, d[X].values, d.xid); rows.append(dict(design=name, group=g, estimator="net of the same federations and months two years earlier", est=b[1], se=np.sqrt(V[1, 1]), n1=int((d.both == 1).sum()), n0=int((d.both == 0).sum())))
e3 = pd.DataFrame(rows); e3.to_csv(os.path.join(TAB, "e3_staggered.csv"), index=False); print(e3.round(2).to_string(index=False))
m3 = []
for est in e3.estimator.unique():
    for g in e3.group.unique():
        d = e3[(e3.estimator == est) & (e3.group == g)]; m3.append(dict(estimator=est, group=g, **meta(d.est, d.se)))
m3 = pd.DataFrame(m3); m3.to_csv(os.path.join(TAB, "e3_staggered_meta.csv"), index=False); print(m3.round(3).to_string(index=False))

# ---------------- E4: announced but not in force ----------------
ANT = {"United States, Jan-Apr 2025": ("US_C20250101_S25", "US_P20230101_S25_h120"), "France, Jan-Apr 2025": ("FFH_C20250101_S25", "FFH_P20230101_S25_h120"),
       "France, Apr-Aug 2025": ("FFH_C20250414_S25", "FFH_P20230414_S25_h120"), "France, Jun-Aug 2025": ("FFH_C20250601_S25", "FFH_P20230601_S25_h92")}
rows = []
for name, (c, pz) in ANT.items():
    a = pd.concat([load_ep(c).assign(D=1), load_ep(pz).assign(D=0)], ignore_index=True); a = a[(a.edge == "interior") & (a.returned == 1)]
    for g, m in [("near (<3%)", a.dL < 3), ("far (5%+)", a.dL >= 5)]:
        for y in ["down", "at_new_limit"]:
            r = aipw_att(a[m], y, XB); rows.append(dict(window=name, group=g, outcome=y, est=100 * r["est"], se=100 * r["se"], y1=100 * r["y1"], cf=100 * r["cf"], n1=r["n1"], n0=r["n0"]))
e4 = pd.DataFrame(rows); e4.to_csv(os.path.join(TAB, "e4_anticipation.csv"), index=False); print(e4.round(2).to_string(index=False))
d = e4[(e4.group == "near (<3%)") & (e4.outcome == "down") & e4.window.isin(["United States, Jan-Apr 2025", "France, Apr-Aug 2025"])]
print("anticipation, pooled (US Jan-Apr and France Apr-Aug):", {k: round(v, 3) for k, v in meta(d.est, d.se).items()})

# ---------------- E5: years without a reform ----------------
reg = pd.read_csv(os.path.join(DATA, "episodes.csv")); rows = []
def stat(a):
    r = a[(a.edge == "interior") & (a.returned == 1)]; n = r[r.dL < 3]; f = r[r.dL >= 5]
    return dict(near=100 * n.down.mean(), far=100 * f.down.mean(), diff=100 * (n.down.mean() - f.down.mean()), n_near=len(n), n_far=len(f),
                at_new=100 * r.at_new_limit.mean(), n=len(r))
for new, R in [("S18", "R18"), ("S25", "R25")]:
    for r, c in PAIRS[R]:
        fed = r.split("_")[0]; rows.append(dict(scale=new, fed=fed, year=int(REFORMS[R]["switch"][fed][:4]), kind="reform", **stat(load_ep(r))))
        for eid in reg[(reg.fed == fed) & (reg.new == new) & (reg["mode"] == "pseudo") & reg.id.str.match(rf"^{fed}_P\d{{4}}_{new}$")].id:
            rows.append(dict(scale=new, fed=fed, year=int(eid.split("_P")[1][:4]), kind="no reform", **stat(load_ep(eid))))
e5 = pd.DataFrame(rows).sort_values(["scale", "fed", "year"]); e5.to_csv(os.path.join(TAB, "e5_placebo_years.csv"), index=False)
rows = []
for (sc, fed), g in e5.groupby(["scale", "fed"]):
    pl = g[g.kind == "no reform"]; rf = g[g.kind == "reform"].iloc[0]; n = len(pl)
    for v in ["near", "diff", "at_new"]:
        sd = pl[v].std(ddof=1) if n > 1 else np.nan; t = (rf[v] - pl[v].mean()) / (sd * np.sqrt(1 + 1 / n)) if n > 1 else np.nan
        rows.append(dict(scale=sc, fed=fed, stat=v, reform=rf[v], placebo_mean=pl[v].mean(), placebo_sd=sd, placebo_min=pl[v].min(), placebo_max=pl[v].max(), n_years=n,
                         t=t, p=2 * stats.t.sf(abs(t), n - 1) if n > 1 else np.nan, rank_p=1 / (n + 1) if rf[v] > pl[v].max() else np.nan))
e5s = pd.DataFrame(rows); e5s.to_csv(os.path.join(TAB, "e5_placebo_summary.csv"), index=False)
print(e5.round(1).to_string(index=False)); print(e5s.round(3).to_string(index=False))
# placebo effects: each year without a reform against the cohort two years before it, same estimator as the main analysis
rows = []
for (sc, fed), g in e5[e5.kind == "no reform"].groupby(["scale", "fed"]):
    yrs = set(g.year)
    for y in sorted(yrs):
        if y - 2 in yrs:
            a = pd.concat([load_ep(f"{fed}_P{y}_{sc}").assign(D=1), load_ep(f"{fed}_P{y - 2}_{sc}").assign(D=0)], ignore_index=True)
            a = a[(a.edge == "interior") & (a.returned == 1) & (a.dL < 3)]
            if (a.D == 1).sum() >= 25 and (a.D == 0).sum() >= 25:
                r = aipw_att(a, "down", XB); rows.append(dict(scale=sc, fed=fed, year=y, against=y - 2, est=100 * r["est"], se=100 * r["se"], n1=r["n1"], n0=r["n0"]))
e5p = pd.DataFrame(rows); e5p.to_csv(os.path.join(TAB, "e5_placebo_effects.csv"), index=False); print(e5p.round(2).to_string(index=False))
print("placebo effects: mean %.2f, sd %.2f, min %.2f, max %.2f, n %d" % (e5p.est.mean(), e5p.est.std(), e5p.est.min(), e5p.est.max(), len(e5p)))
