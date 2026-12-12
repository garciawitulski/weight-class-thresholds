# h13_rr_preannouncement.py: sensitivity of the event study to violations of parallel trends (relative-magnitudes restriction of
# Rambachan and Roth 2023), with the reference period placed before the announcement of each reform, as in the event study of the
# paper (Figure 1c, pre-tests). Harmonised records (harmonized/work/h_main).
#
# The frozen script 04_eventstudy.py (table e2_summary) normalises the event study to the last 120 days before the switch and
# counts the periods between announcement and switch among the pre-periods, so that anticipation enters the pre-period changes, and
# it builds its confidence limit from simulated draws of the plug-in lower bound. This script keeps the specification of the event
# study (13_revision.py, R6: athlete-by-cohort effects, federation-by-group-by-period effects, cluster-robust covariance by person)
# with the reference e0 = the last 120-day period that ends before the announcement (-2 in 2018, -3 in 2025) and applies the
# restriction to the effect in the first 120 days after the switch (period 0):
#   pre-period changes  D_j = beta_{j+1} - beta_j over the periods before e0, closing with beta_{e0} = 0;
#   restriction         every change after e0 is at most M times max_j |D_j|; period 0 lies k = -e0 changes after e0, so the
#                       violation accumulated by period 0 is at most k * M * max_j |D_j|;
#   identified set      beta_0 -/+ k * M * max_j |D_j|;
#   confidence limit    projection: a simultaneous (sup-t) 95% band for (beta_0, D_1, ..., D_J) from the cluster-robust covariance,
#                       and the lower limit (beta_0 - c se_0) - k * M * max_j (|D_j| + c se_j), which is valid and conservative.
# The breakdown value is the largest M at which the lower limit stays above zero.
# Output: harmonized/results/h13_rr_preannouncement.csv
import os, re
exec(open("harmonized/code/common.py").read())
from scipy import stats
W0 = os.path.join(WORK, "h_main")
g = frozen_env(W0)
src = open(os.path.join(FROZEN, "code", "13_revision.py")).read()
seg = src[src.index("P_DAYS = 120"):src.index("rows = []\nfor R, ref in [(\"R18\", -1)")]
exec(seg, g)
stack, event_study = g["stack"], g["event_study"]

def rr(b, V, ref, Ms=(0.5, 1.0, 1.5, 2.0), draws=200000, seed=11):
    pre = [e for e in sorted(b.index) if e < ref]; seq = pre + [ref]
    # D_j = beta_{seq[j+1]} - beta_{seq[j]}, with beta_ref = 0; vector v = (beta_0, D_1..D_J) = A @ beta
    idx = list(b.index); A = []
    row = np.zeros(len(idx)); row[idx.index(0)] = 1; A.append(row)
    for j in range(len(seq) - 1):
        row = np.zeros(len(idx))
        if seq[j + 1] != ref: row[idx.index(seq[j + 1])] += 1
        row[idx.index(seq[j])] -= 1; A.append(row)
    A = np.array(A); v = A @ b.values; S = A @ V.values @ A.T; se = np.sqrt(np.diag(S))
    rng = np.random.default_rng(seed); Z = rng.multivariate_normal(np.zeros(len(v)), S, draws) / se
    c = float(np.quantile(np.abs(Z).max(1), 0.95))                       # sup-t critical value
    k = -ref; dmax = float(np.abs(v[1:]).max()); dmax_up = float((np.abs(v[1:]) + c * se[1:]).max()); lo0 = v[0] - c * se[0]
    out = dict(post=v[0], post_se=se[0], k=k, max_pre_change=dmax, max_pre_change_upper=dmax_up, supt_c=c,
               breakdown_identified=(v[0] / (k * dmax)) if v[0] > 0 else 0.0,
               breakdown_ci=(lo0 / (k * dmax_up)) if lo0 > 0 else 0.0)
    for M in Ms:
        out[f"set_lo_M{M}"] = v[0] - k * M * dmax; out[f"ci_lo_M{M}"] = lo0 - k * M * dmax_up
    return out

rows = []
for R, ref in [("R18", -2), ("R25", -3)]:
    p = stack(R)
    for label, kw in [("near", dict(groups=("near",))), ("near minus far", dict(groups=("near", "far"), ddd=True))]:
        b, V = event_study(p, ref=ref, **kw)
        pre = [e for e in b.index if e < ref]; W = float(b[pre].values @ np.linalg.pinv(V.loc[pre, pre].values) @ b[pre].values)
        rows.append(dict(reform=R, reference=ref, group=label, pre_wald=W, pre_df=len(pre), pre_p=float(stats.chi2.sf(W, len(pre))),
                         coefs=" ".join(f"{e}:{b[e]:.2f}({np.sqrt(V.loc[e, e]):.2f})" for e in b.index), **rr(b, V, ref)))
        print(R, label, flush=True)
O = pd.DataFrame(rows)
e2 = pd.read_csv(os.path.join(W0, "tables", "e2_summary.csv"))
O = O.merge(e2[["reform", "group", "post", "breakdown_M"]].rename(columns={"post": "frozen_post_ref_minus1", "breakdown_M": "frozen_breakdown_ref_minus1"}), on=["reform", "group"], how="left")
O.to_csv(os.path.join(RES, "h13_rr_preannouncement.csv"), index=False)
pd.set_option("display.width", 250); print(O.drop(columns=["coefs"]).round(3).T.to_string()); print(O[["reform", "group", "coefs"]].to_string(index=False))
