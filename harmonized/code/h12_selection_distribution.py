# h12_selection_distribution.py: selection into competing again for the distributional outcomes, a loss and a gain of at least 2%
# of body mass (and a change of at least 2% in either direction), on the harmonised records (harmonized/work/h_main).
# For each reform and sample the script estimates, with the estimator of the main analysis (AIPW, single cross-fitting split,
# seed 7, covariates XB and federation indicators, ATT weights e/(1-e) on the comparison cohort):
#   tau_S   effect on competing again within 120 days (the same for every outcome of a sample),
#   tau_SO  effect on the joint outcome "competed again and the outcome occurred" (non-returners count as 0), which needs no
#           assumption about who competes again,
#   theta   contrast among returners, which reproduces the published estimates of Table 5 and Supplementary Table s_reorganisation,
# and Lee (2009) bounds on the effect for athletes who would compete again under either set of limits, pooled and within cells of
# federation, sex and distance band. Lee bounds use the raw shares within each cell (they adjust only for the cell variables) and
# average the cells with weights equal to the estimated number of always-returners of the reform cohort, N1 * min(p1, p0), so that
# they target the same population as theta, the reform cohort.
# Samples: near the new lower limit (dL < 3), near the new upper limit (dU < 3) and all athletes with a new limit on both sides.
# Output: harmonized/results/h12_selection_distribution.csv
import os
exec(open("harmonized/code/common.py").read())
W0 = os.path.join(WORK, "h_main")
g = frozen_env(W0); exec(open(os.path.join(FROZEN, "code", "ext_lib.py")).read(), g)
for k in ["load_reform", "aipw_att", "COV", "BINS"]: globals()[k] = g[k]
XB = COV + ["dL", "dU"]
def fdum(a): return ["fed_" + f for f in sorted(a.fed.unique())[1:]]

def lee(c, y):
    t = c[c.D == 1]; k = c[c.D == 0]; p1 = t.returned.mean(); p0 = k.returned.mean()
    rt = t[t.returned == 1]; rk = k[k.returned == 1]
    if len(rt) == 0 or len(rk) == 0: return None
    y1 = rt[y].mean(); y0 = rk[y].mean()
    if p1 >= p0: q = (p1 - p0) / p1; lo = max(0.0, (y1 - q) / (1 - q)) - y0; hi = min(1.0, y1 / (1 - q)) - y0
    else: q = (p0 - p1) / p0; lo = y1 - min(1.0, y0 / (1 - q)); hi = y1 - max(0.0, (y0 - q) / (1 - q))
    return dict(lo=lo, hi=hi, q=q, w=len(t) * min(p1, p0), n1=len(rt), n0=len(rk), p1=p1, p0=p0)

def lee_cells(n, y, band):
    rows = [r for _, c in n.groupby(["fed", "sex", band]) if (r := lee(c, y)) is not None and r["n1"] >= 10 and r["n0"] >= 10]
    w = np.array([r["w"] for r in rows])
    return dict(lo=np.average([r["lo"] for r in rows], weights=w), hi=np.average([r["hi"] for r in rows], weights=w), cells=len(rows),
                cells_reform_returns_more=int(sum(r["p1"] >= r["p0"] for r in rows)))

SAMPLES = {"near the new lower limit (<3%)": lambda a: a.dL < 3, "near the new upper limit (<3%)": lambda a: a.dU < 3, "all athletes with a new limit on both sides": lambda a: a.dL >= 0}
OUT = {"loss2": "lost 2% or more", "gain2": "gained 2% or more", "moved2": "changed by 2% or more in either direction"}
rows = []
for R in ["R18", "R25"]:
    a = load_reform(R)
    for smp, f in SAMPLES.items():
        n = a[f(a)].copy(); X = XB + [c for c in fdum(a) if n[c].std() > 0]
        n["moved2"] = np.where(n.returned == 1, ((n.loss2 == 1) | (n.gain2 == 1)).astype(float), np.nan)
        if smp.startswith("near the new upper"): n["band"] = np.floor(n.dU.clip(0, 2.999))
        elif smp.startswith("near the new lower"): n["band"] = np.floor(n.dL.clip(0, 2.999))
        else: n["band"] = pd.cut(n.dL, BINS, right=False).astype(str)
        rS = aipw_att(n, "returned", X)
        for y, lab in OUT.items():
            n["j_" + y] = np.where(n.returned == 1, n[y], 0.0)
            rJ = aipw_att(n, "j_" + y, X); rT = aipw_att(n[n.returned == 1], y, X)
            lp = lee(n, y); lc = lee_cells(n, y, "band")
            rows.append(dict(reform=R, sample=smp, outcome=lab, tau_S=100 * rS["est"], tau_S_se=100 * rS["se"], ret1=100 * n[n.D == 1].returned.mean(), ret_cf=100 * rS["cf"],
                             joint=100 * rJ["est"], joint_se=100 * rJ["se"], joint_y1=100 * rJ["y1"], joint_cf=100 * rJ["cf"],
                             theta=100 * rT["est"], theta_se=100 * rT["se"], theta_y1=100 * rT["y1"], theta_cf=100 * rT["cf"], n1=rT["n1"], n0=rT["n0"],
                             N1=int((n.D == 1).sum()), N0=int((n.D == 0).sum()), lee_lo=100 * lp["lo"], lee_hi=100 * lp["hi"], trimmed=100 * lp["q"],
                             lee_cells_lo=100 * lc["lo"], lee_cells_hi=100 * lc["hi"], cells=lc["cells"], cells_reform_returns_more=lc["cells_reform_returns_more"]))
        print(R, smp, flush=True)
O = pd.DataFrame(rows); O.to_csv(os.path.join(RES, "h12_selection_distribution.csv"), index=False)
pd.set_option("display.width", 260)
print(O[["reform", "sample", "outcome", "tau_S", "tau_S_se", "joint", "joint_se", "joint_y1", "joint_cf", "theta", "theta_se", "lee_lo", "lee_hi", "lee_cells_lo", "lee_cells_hi", "cells", "n1", "n0"]].round(2).to_string(index=False))
# check against the published estimates (Table 5: c5_outcomes; all athletes: m6_reorganisation)
c5 = pd.read_csv(os.path.join(W0, "tables", "c5_outcomes.csv")); m6 = pd.read_csv(os.path.join(W0, "tables", "m6_reorganisation.csv"))
for _, r in O.iterrows():
    if r["sample"].startswith("all"):
        m = m6[(m6.reform == r.reform) & (m6.outcome.str.startswith({"lost 2% or more": "lost 2%", "gained 2% or more": "gained 2%", "changed by 2% or more in either direction": "changed mass by 2%"}[r.outcome]))]
    else:
        key = {"lost 2% or more": "loss2", "gained 2% or more": "gain2"}.get(r.outcome)
        m = c5[(c5.reform == r.reform) & c5["sample"].str.startswith(r["sample"][:17]) & (c5.outcome == key)] if key else c5.iloc[0:0]
    if len(m): print("check", r.reform, r["sample"][:25], r.outcome[:20], round(r.theta, 3), "published", round(float(m.est.iloc[0]), 3))
