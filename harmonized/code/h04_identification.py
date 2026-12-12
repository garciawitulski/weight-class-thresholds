# h04_identification.py: identification checks on the harmonised records (harmonized/work/h_main).
#   A  the change of the weightlifting tie-break rule on 1 January 2017 (bodyweight no longer breaks ties): the 2018 reform against
#      the cohort built one year earlier, whose follow-up ran under the same rule, with and without a baseline restricted to 2017
#   B  comparisons within the same calendar months: federations that had switched against federations that had not (2018 and 2025),
#      as differences, as differences in differences net of the same months two years earlier, and as triple differences (near - far)
#   C  overlap of the cohorts in the estimated propensity (main estimator)
#   D  inference with few reforms: federation-level random effects, placebo years, cluster-robust by federation-cohort
# Outputs: harmonized/results/h04_*.csv
import os
exec(open("harmonized/code/common.py").read())
W0 = os.path.join(WORK, "h_main")
g = frozen_env(W0); exec(open(os.path.join(FROZEN, "code", "ext_lib.py")).read(), g)
for k in ["load_ep", "load_pair", "load_reform", "build_cohort", "add_outcomes", "aipw_att", "aipw_med", "PAIRS", "meta", "bh", "cl_ols", "fe_ols", "REFORMS",
          "H_DAYS", "COV", "scale_in_force", "_fit_prob", "_fit_mean", "load_perf"]:
    globals()[k] = g[k]
from scipy import stats
XB = COV + ["dL", "dU"]
perf = load_perf()

def fdum(a): return ["fed_" + f for f in sorted(a.fed.unique())[1:]]
def adddum(a):
    for f in a.fed.unique(): a["fed_" + f] = (a.fed == f).astype(float)
    return a
def make(fed, S, old, new, mode, H, base_days=365, tag=""):
    return add_outcomes(build_cohort(perf, fed, S, old, new, mode, base_days=base_days, tag=tag), perf, H)
def near_est(a, label, **kw):
    r = a[(a.edge == "interior") & (a.returned == 1) & (a.dL < 3)]; X = XB + [c for c in fdum(a) if r[c].std() > 0]
    x = aipw_att(r, "down", X); m = aipw_med(r, "down", X)
    dm = 100 * (r[r.D == 1].down.mean() - r[r.D == 0].down.mean())
    return dict(label=label, est=100 * x["est"], se=100 * x["se"], est_med5=100 * m["est"], se_med5=100 * m["se"], y1=100 * x["y1"], cf=100 * x["cf"],
                diff_means=dm, n1=x["n1"], n0=x["n0"], ess0=x["ess0"], **kw)

# =============================== A: tie-break rule ===============================
A = []
sw18 = REFORMS["R18"]["switch"]
pairs16 = [(f"{f}_R18", f"{f}_P2016_S18") for f in ["US", "IWF", "AUS"]]
pairs17 = [(f"{f}_R18", f"{f}_P2017_S18") for f in ["US", "IWF", "AUS"]]
def stack(pairs):
    out = []
    for r, c in pairs:
        a = pd.concat([load_ep(r).assign(D=1), load_ep(c).assign(D=0)], ignore_index=True); a["pair"] = r; out.append(a)
    return adddum(pd.concat(out, ignore_index=True))
A.append(near_est(stack(pairs16), "main: comparison cohort two years earlier (2016; bodyweight tie-break in force)", comparison="2016"))
A.append(near_est(stack(pairs17), "comparison cohort one year earlier (2017; follow-up under the tie-break of the reform cohort)", comparison="2017"))
for f in ["US", "IWF", "AUS"]:
    for c in ["2016", "2017"]:
        a = adddum(pd.concat([load_ep(f"{f}_R18").assign(D=1), load_ep(f"{f}_P{c}_S18").assign(D=0)], ignore_index=True))
        A.append(near_est(a, f"{f}: comparison {c}", comparison=c, fed=f))
# baseline restricted to records from 1 January of the switch year (2017 for the comparison cohort: all under the new tie-break)
parts = []
for f in ["US", "IWF", "AUS"]:
    S = pd.Timestamp(sw18[f]); S17 = pd.Timestamp(year=2017, month=S.month, day=S.day); bd = (S - pd.Timestamp(year=S.year, month=1, day=1)).days
    parts += [make(f, S, "S98", "S18", "real", H_DAYS, bd, f"{f}_R18_b").assign(D=1, pair=f), make(f, S17, "S98", "S18", "pseudo", H_DAYS, bd, f"{f}_P2017_b").assign(D=0, pair=f)]
A.append(near_est(adddum(pd.concat(parts, ignore_index=True)), "comparison 2017, both baselines from 1 January (no record of the comparison cohort under the old tie-break)", comparison="2017, baseline from 1 Jan"))
# the 2016 and 2017 comparison cohorts against each other: change in the rate of crossing a line with no force between the two tie-break rules
c16_17 = []
for f in ["US", "IWF", "AUS"]:
    c16_17.append(pd.concat([load_ep(f"{f}_P2017_S18").assign(D=1), load_ep(f"{f}_P2016_S18").assign(D=0)], ignore_index=True))
A.append(near_est(adddum(pd.concat(c16_17, ignore_index=True)), "2017 cohort against 2016 cohort, both with the future 2018 limits (no reform)", comparison="placebo: 2017 vs 2016"))
pd.DataFrame(A).to_csv(os.path.join(RES, "h04_tiebreak.csv"), index=False)
print(pd.DataFrame(A).round(2).to_string(index=False), flush=True)

# =============================== B: same calendar months ===============================
EXTRA = {}
def ep(eid, fed, S, old, new, mode, H):
    if eid not in EXTRA: EXTRA[eid] = make(fed, S, old, new, mode, H, tag=eid)
    return EXTRA[eid]
D18 = {"United States (1 Aug 2018) against IWF events, 92 days":
           ([("US", "2018-08-01", "S98", "S18", "real", 92)], [("IWF", "2018-08-01", "S98", "S18", "control", 92)],
            [("US", "2016-08-01", "S98pre", "S18", "pseudo", 92)], [("IWF", "2016-08-01", "S98pre", "S18", "pseudo", 92)]),
       "Australia (1 Sep 2018) against IWF events, 61 days":
           ([("AUS", "2018-09-01", "S98", "S18", "real", 61)], [("IWF", "2018-09-01", "S98", "S18", "control", 61)],
            [("AUS", "2016-09-01", "S98pre", "S18", "pseudo", 61)], [("IWF", "2016-09-01", "S98pre", "S18", "pseudo", 61)])}
def cohorts_from_spec(spec):
    out = []
    for fed, S, old, new, mode, H in spec:
        eid = f"{fed}_{mode}_{S}_{H}"; out.append(ep(eid, fed, S, old, new, mode, H))
    return pd.concat(out, ignore_index=True)
D25 = {"Australia (switch 1 Jan 2025) against the United States and France": (["AUS_R25"], ["US_C20250101_S25", "FFH_C20250101_S25"], ["AUS_P2023_S25"], ["US_P20230101_S25_h120", "FFH_P20230101_S25_h120"]),
       "United Kingdom (14 Apr 2025) against France": (["UK_R25"], ["FFH_C20250414_S25"], ["UK_P2023_S25"], ["FFH_P20230414_S25_h120"]),
       "United States and IWF (1 Jun 2025) against France, 92 days": (["US_R25_h92", "IWF_R25_h92"], ["FFH_C20250601_S25"], ["US_P2023_S25_h92", "IWF_P2023_S25_h92"], ["FFH_P20230601_S25_h92"])}
def cat(ids, **kw): return pd.concat([load_ep(i).assign(**kw) for i in ids], ignore_index=True)
B = []
def designs():
    for name, (t, c, t2, c2) in D18.items():
        yield "2018", name, pd.concat([cohorts_from_spec(t).assign(yr=1.0, sw=1.0), cohorts_from_spec(c).assign(yr=1.0, sw=0.0),
                                       cohorts_from_spec(t2).assign(yr=0.0, sw=1.0), cohorts_from_spec(c2).assign(yr=0.0, sw=0.0)], ignore_index=True)
    for name, (t, c, t2, c2) in D25.items():
        yield "2025", name, pd.concat([cat(t, yr=1.0, sw=1.0), cat(c, yr=1.0, sw=0.0), cat(t2, yr=0.0, sw=1.0), cat(c2, yr=0.0, sw=0.0)], ignore_index=True)
for R, name, a in designs():
    a = a[(a.edge == "interior") & (a.returned == 1)].copy(); a["near"] = (a.dL < 3).astype(float); a["one"] = 1.0; a["y"] = 100 * a.down
    for f in a.fed.unique(): a["f_" + f] = (a.fed == f).astype(float)
    fd = ["f_" + f for f in sorted(a.fed.unique())[1:]]
    n_cells = {f"n_{int(s)}{int(y)}_near": int(((a.sw == s) & (a.yr == y) & (a.near == 1)).sum()) for s in (1, 0) for y in (1, 0)}
    cur = a[(a.yr == 1) & (a.near == 1)].assign(D=lambda x: x.sw.astype(int))
    try:
        r1 = aipw_att(cur, "down", XB); B.append(dict(reform=R, design=name, estimator="same months: switched against not yet switched (near)", est=100 * r1["est"], se=100 * r1["se"], n1=r1["n1"], n0=r1["n0"], **n_cells))
    except Exception as e: B.append(dict(reform=R, design=name, estimator="same months: switched against not yet switched (near)", note=str(e)[:80], **n_cells))
    d = a[a.near == 1].copy(); d["both"] = d.sw * d.yr
    X = ["one", "both", "yr"] + fd + XB; b, V = cl_ols(d.y, d[X].values, d.xid)
    B.append(dict(reform=R, design=name, estimator="difference in differences, net of the same federations and months two years earlier (near)", est=b[1], se=np.sqrt(V[1, 1]), n1=int((d.both == 1).sum()), n0=int((d.both == 0).sum()), **n_cells))
    d = a[(a.dL < 3) | (a.dL >= 5)].copy(); d["both"] = d.sw * d.yr
    for c in ["both", "yr", "sw"]: d[c + "_n"] = d[c] * d.near
    fn = []
    for f in sorted(d.fed.unique())[1:]: d["fn_" + f] = d["f_" + f] * d.near; fn.append("fn_" + f)
    X = ["one", "both_n", "both", "yr", "yr_n", "near", "sw_n"] + fd + fn + XB; X = [x for x in X if d[x].std() > 0 or x == "one"]
    b, V = cl_ols(d.y, d[X].values, d.xid); i = X.index("both_n")
    B.append(dict(reform=R, design=name, estimator="triple difference: difference in differences, near minus far", est=b[i], se=np.sqrt(V[i, i]), n1=int((d.both == 1).sum()), n0=int((d.both == 0).sum()), **n_cells))
B = pd.DataFrame(B)
pool = []
for (R, est), d in B.dropna(subset=["se"]).groupby(["reform", "estimator"]):
    pool.append(dict(reform=R, estimator=est, **meta(d.est, d.se)))
for est, d in B.dropna(subset=["se"]).groupby("estimator"):
    pool.append(dict(reform="2018 and 2025", estimator=est, **meta(d.est, d.se)))
B.to_csv(os.path.join(RES, "h04_same_months.csv"), index=False); pd.DataFrame(pool).to_csv(os.path.join(RES, "h04_same_months_pooled.csv"), index=False)
pd.set_option("display.width", 250); print(B.round(2).to_string(index=False)); print(pd.DataFrame(pool).round(2).to_string(index=False), flush=True)

# =============================== C: overlap ===============================
def propensity(d, X, seed=7, K=5, clip=0.01):
    d = d.reset_index(drop=True); T = d.D.values.astype(int); Xm = d[X].values.astype(float); Xm = Xm[:, Xm.std(0) > 0]
    cl = pd.factorize(d.xid)[0]; fold = np.random.default_rng(seed).permutation(cl.max() + 1)[cl] % K; e = np.zeros(len(d))
    for k in range(K):
        tr = fold != k; e[~tr] = _fit_prob(Xm[tr], T[tr], Xm[~tr], "logit")
    return d, T, np.clip(e, clip, 1 - clip), (e <= clip) | (e >= 1 - clip)
C = []; SMD = []
for R in ["R18", "R25"]:
    a = load_reform(R); n = a[(a.returned == 1) & (a.dL < 3)]; X = XB + fdum(a)
    d, T, e, clipped = propensity(n, X); w = e / (1 - e); w0 = w[T == 0]
    C.append(dict(reform=R, n1=int(T.sum()), n0=int((1 - T).sum()), e_min=e.min(), e_p01=np.quantile(e, .01), e_p99=np.quantile(e, .99), e_max=e.max(),
                  share_clipped=100 * clipped.mean(), share_e_above_09_comparison=100 * (e[T == 0] > .9).mean(), ess0=w0.sum() ** 2 / (w0 ** 2).sum(),
                  max_weight_share=100 * w0.max() / w0.sum(), e_mean_reform=e[T == 1].mean(), e_mean_comparison=e[T == 0].mean()))
    for c in XB + fdum(a):
        x1 = d[c].values[T == 1]; x0 = d[c].values[T == 0]; s = np.sqrt((x1.var() + x0.var()) / 2) or 1.0
        SMD.append(dict(reform=R, covariate=c, smd_raw=(x1.mean() - x0.mean()) / s, smd_weighted=(x1.mean() - np.average(x0, weights=w0)) / s))
pd.DataFrame(C).to_csv(os.path.join(RES, "h04_overlap.csv"), index=False); pd.DataFrame(SMD).to_csv(os.path.join(RES, "h04_balance.csv"), index=False)
print(pd.DataFrame(C).round(3).to_string(index=False)); S_ = pd.DataFrame(SMD); print(S_.groupby("reform")[["smd_raw", "smd_weighted"]].agg(lambda x: np.abs(x).max()).round(3), flush=True)

# =============================== D: inference with few reforms ===============================
Dr = []
c2 = pd.read_csv(os.path.join(W0, "tables", "c3_estimators.csv"))
c4e = pd.read_csv(os.path.join(W0, "tables", "c4_episodes.csv")); c4m = pd.read_csv(os.path.join(W0, "tables", "c4_meta.csv"))
r1 = pd.read_csv(os.path.join(W0, "tables", "r1_design_inference.csv"))
for R, lab in [("R18", "2018"), ("R25", "2025")]:
    m = c2[(c2.reform == R) & (c2.estimator == "AIPW, cross-fitted, parametric nuisance models")].iloc[0]
    Dr.append(dict(reform=lab, method="influence function, clustered by person (main)", est=m.est, lo=m.est - 1.96 * m.se, hi=m.est + 1.96 * m.se, units=f"{int(m.n1)}+{int(m.n0)} athletes"))
    mm = c4m[(c4m.group == "near (<3%)") & (c4m.scope == lab)].iloc[0]; ee = c4e[(c4e.reform == R) & (c4e.group == "near (<3%)")]
    Dr.append(dict(reform=lab, method="federation-level estimates, random effects with Hartung-Knapp interval", est=mm.re, lo=mm.re_lo, hi=mm.re_hi, units=f"{int(mm.k)} federations",
                   tau=mm.tau, I2=mm.I2, fed_min=ee.est.min(), fed_max=ee.est.max()))
    for unit in ["pooled (i) common years", "pooled (ii) federation-level years"]:
        x = r1[(r1.reform.astype(str) == lab) & (r1.unit == unit) & (r1.stat == "near")]
        if len(x): x = x.iloc[0]; Dr.append(dict(reform=lab, method=f"years without a reform as reference distribution, {unit.replace('pooled ', '')}", est=x.effect, lo=x.lo, hi=x.hi, units=f"{int(x.k)} placebo years", p=x.p_t))
    pv = r1[(r1.reform.astype(str) == lab) & (r1.stat == "near") & ~r1.unit.str.startswith("pooled")]
    Dr.append(dict(reform=lab, method="rank of each federation's reform year among its years without a reform", est=np.nan,
                   units="; ".join(f"{u}: " + (f"above all {int(k)} years, p=1/{int(k) + 1}" if r_ > mx else f"inside the range of {int(k)} years") for u, r_, mx, k in zip(pv.unit, pv.reform_year, pv.placebo_max, pv.k))))
    # cluster-robust by federation and cohort (few clusters; shown to document why it is not used)
    a = load_reform(R); n = a[(a.returned == 1) & (a.dL < 3)].copy(); n["one"] = 1.0; n["cl"] = n.fed + "|" + n.D.astype(str)
    X = ["one", "D"] + XB + fdum(a); b, V = cl_ols(100 * n.down, n[X].values, n.cl); G = n.cl.nunique(); t = stats.t.ppf(.975, G - 1)
    Dr.append(dict(reform=lab, method=f"linear model with covariates, clustered by federation and cohort ({G} clusters, t with {G - 1} df)", est=b[1], lo=b[1] - t * np.sqrt(V[1, 1]), hi=b[1] + t * np.sqrt(V[1, 1]), units=f"{G} clusters"))
    for f in sorted(a.fed.unique()):                           # leave one federation out
        a2 = a[a.fed != f]; n2 = a2[(a2.returned == 1) & (a2.dL < 3)]; x = aipw_att(n2, "down", XB + [c for c in fdum(a2) if n2[c].std() > 0])
        Dr.append(dict(reform=lab, method=f"leave one federation out: without {f}", est=100 * x["est"], lo=100 * (x["est"] - 1.96 * x["se"]), hi=100 * (x["est"] + 1.96 * x["se"]), units=f"{x['n1']}+{x['n0']}"))
pd.DataFrame(Dr).to_csv(os.path.join(RES, "h04_inference.csv"), index=False)
print(pd.DataFrame(Dr).round(2).to_string(index=False))
