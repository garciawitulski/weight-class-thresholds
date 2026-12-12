# h07_performance_audit.py: (1) performance: reduced form, first stage and two-stage least squares on the harmonised records, with
# the specification and weights of each estimate made explicit; (2) audits: the men's 98 kg class of 2025, the women's 52 kg class
# kept by the IPF in 2011, the time between the switch (and the announcement) and the first competition, and the cleaning and
# linkage of records. Outputs: harmonized/results/h07_*.csv
import os
exec(open("harmonized/code/common.py").read())
from scipy import stats
W0 = os.path.join(WORK, "h_main")
g = run_frozen("25_performance.py", W0)                       # rebuilds the athlete-level performance changes (DATAR) on harmonised records
for k in ["DATAR", "XB", "fdum", "cl_ols", "aipw_med", "aipw_att", "load_ep", "load_reform", "PAIRS", "REFORMS", "meta", "load_perf", "COV"]: globals()[k] = g[k]

# ---------------- (1) reduced form, first stage, 2SLS ----------------
def ols_iv(d, y):
    """Near and far returners; instrument Dn = reform cohort x near; controls: near, a cohort effect for each federation, the covariates
    and federation effects. Unweighted least squares, standard errors clustered by person."""
    d = d.dropna(subset=[y, "down"]).copy(); d["one"] = 1.0; d["Dn"] = d.D * d.near
    for f in sorted(d.fed.unique()): d["D_" + f] = d.D * (d.fed == f)
    C = ["one", "near"] + ["D_" + f for f in sorted(d.fed.unique())] + XB + fdum(d); C = [c for c in C if c == "one" or d[c].std() > 0]
    rf, Vr = cl_ols(d[y], d[["Dn"] + C].values, d.xid); fs, Vf = cl_ols(100 * d.down, d[["Dn"] + C].values, d.xid)
    Z = d[["Dn"] + C].values.astype(float); Wm = np.column_stack([d.down.values.astype(float), d[C].values.astype(float)])
    A = np.linalg.pinv(Z.T @ Wm); b = A @ (Z.T @ d[y].values); u = d[y].values - Wm @ b
    G = pd.DataFrame(Z * u[:, None]).groupby(pd.factorize(d.xid)[0]).sum().values; Vb = A @ (G.T @ G) @ A.T
    return dict(rf=rf[0], rf_se=np.sqrt(Vr[0, 0]), fs=fs[0], fs_se=np.sqrt(Vf[0, 0]), F=(fs[0] / np.sqrt(Vf[0, 0])) ** 2, iv=b[0], iv_se=np.sqrt(Vb[0, 0]),
                n=len(d), n_near=int(d.near.sum()), n_far=int((1 - d.near).sum()))
rows = []
for R, x in DATAR.items():
    nf = x[(x.dL < 3) | (x.dL >= 5)].copy(); nf["near"] = (nf.dL < 3).astype(float)
    for y in ["dtot", "dsn", "dcj", "dsin", "dsucc", "dbomb", "dtot_first"]: rows.append(dict(reform=R, outcome=y, **ols_iv(nf, y)))
P = pd.DataFrame(rows); pooled = []
for y, d in P.groupby("outcome"):
    row = dict(reform="pooled", outcome=y)
    for c in ["rf", "fs", "iv"]:
        w = 1 / d[c + "_se"] ** 2; row[c] = (w * d[c]).sum() / w.sum(); row[c + "_se"] = np.sqrt(1 / w.sum())
    row["F"] = (row["fs"] / row["fs_se"]) ** 2; row["n"] = int(d.n.sum()); pooled.append(row)
P = pd.concat([P, pd.DataFrame(pooled)], ignore_index=True)
NF = pd.read_csv(os.path.join(W0, "tables", "prf_nearfar.csv"))            # AIPW contrasts (near - far), same harmonised run
aipw = NF.set_index(["reform", "outcome"])
for i, r in P.iterrows():
    key = (r.reform if r.reform != "pooled" else "pooled", r.outcome)
    if key in aipw.index and (key[0], "down") in aipw.index:
        P.loc[i, "aipw_rf"] = aipw.loc[key, "diff"]; P.loc[i, "aipw_rf_se"] = aipw.loc[key, "diff_se"]; P.loc[i, "aipw_fs"] = aipw.loc[(key[0], "down"), "diff"]
        P.loc[i, "aipw_ratio"] = 100 * aipw.loc[key, "diff"] / aipw.loc[(key[0], "down"), "diff"]
P.to_csv(os.path.join(RES, "h07_iv.csv"), index=False)
pd.set_option("display.width", 250); print(P.round(3).to_string(index=False), flush=True)

# ---------------- (2a) the women's 52 kg class kept by the IPF in 2011 ----------------
# Moved to h07b_pl52.py, which reads the frozen powerlifting episodes (an earlier run of this section read files that h10 was
# rewriting at the same time). h07b writes harmonized/results/h07_powerlifting52.csv.


# ---------------- (2b) time from the switch and from the announcement to the first competition ----------------
T = []
for R in ["R18", "R25"]:
    a = load_reform(R); r = a[(a.D == 1) & (a.returned == 1) & (a.dL < 3)]
    ann = pd.Timestamp(REFORMS[R]["announce"]); since_ann = r.days_to_first + (r.switch - ann).dt.days
    T.append(dict(reform=R, athletes=len(r), days_switch_p25=r.days_to_first.quantile(.25), days_switch_median=r.days_to_first.median(), days_switch_p75=r.days_to_first.quantile(.75),
                  days_announce_p25=since_ann.quantile(.25), days_announce_median=since_ann.median(), days_announce_p75=since_ann.quantile(.75),
                  share_first_within_30_days=100 * (r.days_to_first <= 30).mean()))
for H in (120,):
    a = lp(f"PL_IPF11_R2011_h{H}"); r = a[(a.edge == "interior") & (a.returned == 1) & (a.dL < 3)]
    T.append(dict(reform="PL2011", athletes=len(r), days_switch_p25=r.days_to_first.quantile(.25), days_switch_median=r.days_to_first.median(), days_switch_p75=r.days_to_first.quantile(.75)))
pd.DataFrame(T).to_csv(os.path.join(RES, "h07_timing.csv"), index=False); print(pd.DataFrame(T).round(1).to_string(index=False), flush=True)

# ---------------- (2c) cleaning and linkage ----------------
# ---------------- (2c) cleaning and linkage ----------------
# Moved to h07d_cleaning.py, which uses the single cross-fitting split of the main analysis (seed 7) so that its first row
# equals the main estimate. h07d writes harmonized/results/h07_cleaning.csv.
