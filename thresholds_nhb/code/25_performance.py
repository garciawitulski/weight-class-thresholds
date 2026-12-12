# 25_performance.py: consequences of the 2018 and 2025 weightlifting reforms for competitive performance, added for the
# sports-science version. The comparison is the same as for moving down (reform cohort against the cohort built two years
# earlier, by distance to the new lower limit), so the estimates are intention-to-treat effects of facing a new limit at a given
# distance, not comparisons between athletes who chose to lose mass and athletes who did not.
# Performance at baseline and follow-up is the median over an athlete's competitions in each window (365 days before and 120 days
# after the switch): total, best snatch, best clean and jerk, Sinclair total (constants of 2021-2024), total over body mass to the
# power 2/3, share of successful attempts and share of competitions without a total. Changes are in per cent (lifts and scaled
# totals) or percentage points (shares); percentage changes are winsorised at the 1st and 99th percentiles of each reform.
# The acute effect compares the athlete's first competition after the switch with the last one before it. Effects use the
# estimator of the main analysis repeated over five cross-fitting splits (median reported; ext_lib.aipw_med).
# Outputs: tables/prf_effects.csv, tables/prf_tests.csv, tables/prf_ladder.csv, tables/prf_iv.csv, tables/prf_nearfar.csv, logs/performance.json
exec(open("thresholds_nhb/code/00_config.py").read())
exec(open("thresholds_nhb/code/nhb_lib.py").read())
exec(open("thresholds_nhb/code/ext_lib.py").read())   # aipw_med: median over five cross-fitting splits
import warnings; warnings.filterwarnings("ignore")
XB = COV + ["dL", "dU"]
def fdum(a): return ["fed_" + f for f in sorted(a.fed.unique())[1:]]

P = pd.read_csv(os.path.join(DATA, "perf.csv.gz"), parse_dates=["date"], low_memory=False)
L = pd.read_csv(os.path.join(DATA, "lifts.csv.gz"), parse_dates=["date"], low_memory=False)
assert (P.pid.values == L.pid.values).all()
for c in ["sn", "cj", "made", "att", "sinclair", "allo", "coef"]: P[c] = L[c].values
# Sinclair total with the 250 g weigh-in deduction added back (reform cohorts of 2025 in federations that applied it; see 26_weighin_audit.py)
DEDUCT = {"IWF": "2025-03-17", "UK": "2025-03-13", "US": "2025-06-01"}

def sinclair(tot, bw, sex):
    A = np.where(sex == "F", 0.787004341, 0.722762521); b = np.where(sex == "F", 153.757, 193.609); x = np.log10(bw / b)
    return np.where(tot > 0, tot * np.where(bw < b, 10 ** (A * x ** 2), 1.0), np.nan)

def outcomes(eid):
    a = load_ep(eid); r0 = a.iloc[0]
    base, post = episode_windows(P, r0.fed, r0.switch, r0.old, r0.new, r0["mode"], H_DAYS)
    base = base[base.pid.isin(a.pid)].copy(); post = post[post.pid.isin(a.pid)].copy()
    post["sin_adj"] = post.sinclair
    if r0["mode"] == "real" and r0.new == "S25" and r0.fed in DEDUCT:
        m = post.date >= pd.Timestamp(DEDUCT[r0.fed]); post.loc[m, "sin_adj"] = sinclair(post.tot[m].values, post.bw[m].values + 0.25, post.sex[m].values)
    base["sin_adj"] = base.sinclair
    def agg(d, s):
        g = d.groupby("pid"); v = d[d.tot > 0].groupby("pid")
        return pd.DataFrame({f"tot_{s}": v.tot.median(), f"sn_{s}": d[d.sn > 0].groupby("pid").sn.median(), f"cj_{s}": d[d.cj > 0].groupby("pid").cj.median(),
                             f"sin_{s}": v.sinclair.median(), f"sinadj_{s}": v.sin_adj.median(), f"allo_{s}": v.allo.median(),
                             f"succ_{s}": g.made.sum() / g.att.sum().where(g.att.sum() > 0), f"bomb_{s}": (d.tot <= 0).groupby(d.pid).mean()})
    o = agg(base, "b").join(agg(post, "f"), how="outer")
    lb = base.sort_values("date").groupby("pid").tot.last(); ff = post.sort_values("date").groupby("pid").tot.first()
    o["tot_lastb"] = lb; o["tot_firstf"] = ff
    o = o.reset_index(); o["episode_id"] = eid
    return o

PCT = {"dtot": ("tot_f", "tot_b"), "dsn": ("sn_f", "sn_b"), "dcj": ("cj_f", "cj_b"), "dsin": ("sin_f", "sin_b"), "dsinadj": ("sinadj_f", "sin_b"),
       "dallo": ("allo_f", "allo_b"), "dtot_first": ("tot_firstf", "tot_lastb")}
PTS = {"dsucc": ("succ_f", "succ_b"), "dbomb": ("bomb_f", "bomb_b")}
LABEL = {"dtot": "total (%)", "dsn": "best snatch (%)", "dcj": "best clean and jerk (%)", "dsin": "Sinclair total (%)", "dsinadj": "Sinclair total, 250 g deduction added back (%)",
         "dallo": "total over body mass^(2/3) (%)", "dtot_first": "total, first competition after the switch against the last before (%)",
         "dsucc": "successful attempts (percentage points)", "dbomb": "competitions without a total (percentage points)"}
OUTS = list(PCT) + list(PTS)

DATAR = {}
for R in ["R18", "R25"]:
    a = load_reform(R)
    o = pd.concat([outcomes(e) for pr in PAIRS[R] for e in pr], ignore_index=True)
    a["episode_id"] = np.where(a.D == 1, a.pair, a.pair.map(dict(PAIRS[R])))
    x = a.merge(o, on=["episode_id", "pid"], how="left")
    x = x[x.returned == 1].copy()
    for y, (f, b) in PCT.items():
        v = np.where((x[f] > 0) & (x[b] > 0), 100 * (x[f] / x[b] - 1), np.nan); lo, hi = np.nanpercentile(v, [1, 99]); x[y] = np.clip(v, lo, hi)
    for y, (f, b) in PTS.items(): x[y] = 100 * (x[f] - x[b])
    DATAR[R] = x

def eff(d, y):
    r = aipw_med(d, y, XB + [c for c in fdum(d) if d[c].std() > 0])
    return dict(est=r["est"], se=r["se"], n1=r["n1"], n0=r["n0"], y1=r["y1"], cf=r["cf"])
def pool(xs):
    w = np.array([1 / v["se"] ** 2 for v in xs]); e = np.array([v["est"] for v in xs]); return dict(est=(w * e).sum() / w.sum(), se=np.sqrt(1 / w.sum()), n1=sum(v["n1"] for v in xs), n0=sum(v["n0"] for v in xs))
def wald_equal(est, se):
    est = np.asarray(est, float); w = 1 / np.asarray(se, float) ** 2; m = (w * est).sum() / w.sum(); q = (w * (est - m) ** 2).sum(); return q, len(est) - 1, stats.chi2.sf(q, len(est) - 1)

BANDS = [("0-1%", 0, 1), ("1-2%", 1, 2), ("2-3%", 2, 3), ("3-5%", 3, 5), ("5-8%", 5, 8), ("8% or more", 8, 100)]
rows, tests = [], []
for R, x in DATAR.items():
    x["near"] = (x.dL < 3).astype(float)
    x["level_g"] = np.where(x.lvl_miss == 1, None, pd.cut(x.lvl, [0, 33.34, 66.67, 100.01], right=False, labels=["lower third", "middle third", "upper third"]).astype(object))
    x["sex_g"] = x.sex.map({"F": "women", "M": "men"})
    for y in OUTS:
        n = x[x.dL < 3]
        if y == "dsinadj" and R == "R18": continue
        rows.append(dict(reform=R, sample="up to 3% above a new lower limit", group="all", outcome=y, **eff(n, y)))
        rows.append(dict(reform=R, sample="5% or more above the new lower limit", group="all", outcome=y, **eff(x[x.dL >= 5], y)))
        for nm, lo, hi in BANDS:
            d = x[(x.dL >= lo) & (x.dL < hi)]
            if d.dropna(subset=[y]).D.sum() >= 40 and (1 - d.dropna(subset=[y]).D).sum() >= 40: rows.append(dict(reform=R, sample="distance band", group=nm, outcome=y, **eff(d, y)))
        for dim, col in [("sex", "sex_g"), ("competitive level", "level_g")]:
            for g, d in n.dropna(subset=[col]).groupby(col): rows.append(dict(reform=R, sample=dim, group=g, outcome=y, **eff(d, y)))
E = pd.DataFrame(rows)
# pooled estimates (2018 and 2025) and tests of equality across subgroups and distance bands
prow = []
for (s, g, y), d in E[E.reform.isin(["R18", "R25"])].groupby(["sample", "group", "outcome"]):
    if set(d.reform) == {"R18", "R25"}: prow.append(dict(reform="pooled", sample=s, group=g, outcome=y, **pool(d.to_dict("records"))))
E = pd.concat([E, pd.DataFrame(prow)], ignore_index=True)
for R in ["R18", "R25", "pooled"]:
    for s in ["sex", "competitive level", "distance band"]:
        for y in ["dtot", "dsn", "dcj", "dsin", "dsucc", "dbomb"]:
            d = E[(E.reform == R) & (E["sample"] == s) & (E.outcome == y)]
            if len(d) >= 2:
                q, df, p = wald_equal(d.est, d.se); tests.append(dict(reform=R, dimension=s, outcome=y, groups=len(d), chi2=q, df=df, p=p))
T = pd.DataFrame(tests); T["q_bh"] = bh(T.p.values)
E["outcome_label"] = E.outcome.map(LABEL)

# ---------- ladder of specifications for the total and the Sinclair total (near group), and the near-far contrast ----------
lad = []
for R, x in DATAR.items():
    for y in ["dtot", "dsin"]:
        n = x[x.dL < 3].dropna(subset=[y]).copy(); fd = fdum(n); n["one"] = 1.0
        b, V = cl_ols(n[y], n[["one", "D"]].values, n.xid); lad.append(dict(reform=R, outcome=y, model="(1) unadjusted", est=b[1], se=np.sqrt(V[1, 1]), n=len(n)))
        X = ["one", "D"] + XB + fd; b, V = cl_ols(n[y], n[X].values, n.xid); lad.append(dict(reform=R, outcome=y, model="(2) with covariates", est=b[1], se=np.sqrt(V[1, 1]), n=len(n)))
        cls = pd.get_dummies(n.fed + "_" + n.old_up.astype(str), drop_first=True).astype(float)
        Xm = np.column_stack([n[X].values, cls.values]); b, V = cl_ols(n[y], Xm, n.xid); lad.append(dict(reform=R, outcome=y, model="(3) with federation-by-class fixed effects", est=b[1], se=np.sqrt(V[1, 1]), n=len(n)))
        nf = x[(x.dL < 3) | (x.dL >= 5)].dropna(subset=[y]).copy(); nf["one"] = 1.0; nf["Dn"] = nf.D * nf.near
        for f in sorted(nf.fed.unique()): nf["D_" + f] = nf.D * (nf.fed == f)
        Xn = ["one", "near", "Dn"] + ["D_" + f for f in sorted(nf.fed.unique())] + XB + fdum(nf)
        b, V = cl_ols(nf[y], nf[Xn].values, nf.xid); lad.append(dict(reform=R, outcome=y, model="(4) near-far contrast with a cohort effect for each federation", est=b[2], se=np.sqrt(V[2, 2]), n=len(nf)))
        r = eff(n, y); lad.append(dict(reform=R, outcome=y, model="AIPW (estimator of the main analysis)", est=r["est"], se=r["se"], n=r["n1"] + r["n0"]))
LAD = pd.DataFrame(lad)

# ---------- scaled effect of moving down (two-stage least squares, the reform as instrument, near group) ----------
def tsls(d, y, X, inst="D"):
    """Just-identified two-stage least squares of y on moving down, with one instrument (the reform cohort, or the reform cohort
    interacted with being near a new limit) and the columns X as controls; standard errors clustered by person."""
    d = d.dropna(subset=[y, "down"]).copy()
    C = d[X].astype(float); C = C.loc[:, C.std() > 0]; C.insert(0, "one", 1.0); C = C.values
    Z = np.column_stack([d[inst].values.astype(float), C]); W = np.column_stack([d.down.values.astype(float), C])
    A = np.linalg.pinv(Z.T @ W); b = A @ (Z.T @ d[y].values); u = d[y].values - W @ b
    cl = pd.factorize(d.xid)[0]; G = pd.DataFrame(Z * u[:, None]).groupby(cl).sum().values; S = G.T @ G
    Vb = A @ S @ A.T; fs = np.linalg.lstsq(Z, d.down.values.astype(float), rcond=None)[0][0]
    return dict(est=b[0], se=np.sqrt(Vb[0, 0]), first_stage=fs, n=len(d))
ivr, nfr = [], []
for R, x in DATAR.items():
    n = x[x.dL < 3]; fd = fdum(n)
    nf = x[(x.dL < 3) | (x.dL >= 5)].copy(); nf["Dn"] = nf.D * nf.near
    for f in sorted(nf.fed.unique()): nf["D_" + f] = nf.D * (nf.fed == f)
    ctrl = ["near"] + ["D_" + f for f in sorted(nf.fed.unique())] + XB + fdum(nf)
    for y in ["dtot", "dsn", "dcj", "dsin", "dallo", "dsucc", "dbomb", "dtot_first"]:
        ivr.append(dict(reform=R, instrument="reform cohort (near group only)", outcome=y, **tsls(n, y, XB + fd)))
        ivr.append(dict(reform=R, instrument="reform cohort x near a new limit (near and far groups)", outcome=y, **tsls(nf, y, ctrl, inst="Dn")))
    for y in OUTS + ["down"]:
        if y == "dsinadj" and R == "R18": continue
        sc = 100 if y == "down" else 1
        a1 = eff(x[x.dL < 3], y); a2 = eff(x[x.dL >= 5], y)
        nfr.append(dict(reform=R, outcome=y, near=sc * a1["est"], near_se=sc * a1["se"], far=sc * a2["est"], far_se=sc * a2["se"],
                        diff=sc * (a1["est"] - a2["est"]), diff_se=sc * np.sqrt(a1["se"] ** 2 + a2["se"] ** 2)))
IV = pd.DataFrame(ivr); NF = pd.DataFrame(nfr)
ip = []
for (ins, y), d in IV.groupby(["instrument", "outcome"]):
    w = 1 / d.se ** 2; ip.append(dict(reform="pooled", instrument=ins, outcome=y, est=(w * d.est).sum() / w.sum(), se=np.sqrt(1 / w.sum()), n=int(d.n.sum())))
IV = pd.concat([IV, pd.DataFrame(ip)], ignore_index=True)
npool = []
for y, d in NF.groupby("outcome"):
    if len(d) < 2: continue
    row = dict(reform="pooled", outcome=y)
    for c in ["near", "far", "diff"]:
        w = 1 / d[c + "_se"] ** 2; row[c] = (w * d[c]).sum() / w.sum(); row[c + "_se"] = np.sqrt(1 / w.sum())
    npool.append(row)
NF = pd.concat([NF, pd.DataFrame(npool)], ignore_index=True); NF["label"] = NF.outcome.map({**LABEL, "down": "moving down (percentage points)"})
NF.to_csv(os.path.join(TAB, "prf_nearfar.csv"), index=False)

E.to_csv(os.path.join(TAB, "prf_effects.csv"), index=False); T.to_csv(os.path.join(TAB, "prf_tests.csv"), index=False)
LAD.to_csv(os.path.join(TAB, "prf_ladder.csv"), index=False); IV.to_csv(os.path.join(TAB, "prf_iv.csv"), index=False)
log = {R: dict(returners=int(len(x)), near=int((x.dL < 3).sum()), with_total_both=int(x.dtot.notna().sum()),
               median_dtot_reform=float(x[x.D == 1].dtot.median()), median_dtot_comparison=float(x[x.D == 0].dtot.median())) for R, x in DATAR.items()}
json.dump(log, open(os.path.join(LOG, "performance.json"), "w"), indent=1)
pd.set_option("display.width", 250)
print(E[E["sample"].isin(["up to 3% above a new lower limit", "5% or more above the new lower limit"])].round(2).to_string(index=False))
print(LAD.round(2).to_string(index=False)); print(IV.round(2).to_string(index=False)); print(NF.round(2).to_string(index=False)); print(log)
