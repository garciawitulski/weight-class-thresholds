# h14_samemonths_dependence.py: inference for the pooled same-month comparisons when the designs share athletes.
# In 2025 every design of h04 uses France as the federation not yet switched (the first also the United States, which is a switched
# federation in the third), and in 2018 both designs use IWF events. h04 pooled the designs with inverse-variance weights as if
# they were independent. This script rebuilds the designs exactly as h04 does, draws 200 bootstrap samples of persons (xid) over the
# union of each reform's designs, re-estimates every design in each draw (AIPW single split for the same-month contrast, least
# squares for the difference in differences and the triple difference), and computes the standard error of the same
# inverse-variance-weighted pooled estimate from the bootstrap covariance across designs, which includes the shared athletes.
# Point estimates are those of h04. Output: harmonized/results/h14_samemonths_dependence.csv
import os
exec(open("harmonized/code/common.py").read())
W0 = os.path.join(WORK, "h_main")
g = frozen_env(W0); exec(open(os.path.join(FROZEN, "code", "ext_lib.py")).read(), g)
for k in ["load_ep", "build_cohort", "add_outcomes", "aipw_att", "meta", "cl_ols", "COV", "load_perf"]: globals()[k] = g[k]
XB = COV + ["dL", "dU"]
perf = load_perf()
src = open("harmonized/code/h04_identification.py").read()
exec(src[src.index("def make(fed, S, old, new, mode, H"):src.index("def near_est(")])                       # make() as in h04
exec(src[src.index("EXTRA = {}"):src.index("B = []\ndef designs():")])                                        # design specifications
exec(src[src.index("def designs():"):src.index("for R, name, a in designs():")])

def prep(a):
    a = a[(a.edge == "interior") & (a.returned == 1)].copy(); a["near"] = (a.dL < 3).astype(float); a["one"] = 1.0; a["y"] = 100 * a.down
    for f in a.fed.unique(): a["f_" + f] = (a.fed == f).astype(float)
    return a
def three(a):
    """The three estimators of h04 on one design (a prepared)."""
    fd = ["f_" + f for f in sorted(a.fed.unique())[1:]]; out = []
    cur = a[(a.yr == 1) & (a.near == 1)].assign(D=lambda x: x.sw.astype(int))
    out.append(100 * aipw_att(cur, "down", XB)["est"])
    d = a[a.near == 1].copy(); d["both"] = d.sw * d.yr; X = ["one", "both", "yr"] + fd + XB; b, V = cl_ols(d.y, d[X].values, d.xid); out.append(b[1])
    d = a[(a.dL < 3) | (a.dL >= 5)].copy(); d["both"] = d.sw * d.yr
    for c in ["both", "yr", "sw"]: d[c + "_n"] = d[c] * d.near
    fn = []
    for f in sorted(d.fed.unique())[1:]: d["fn_" + f] = d["f_" + f] * d.near; fn.append("fn_" + f)
    X = ["one", "both_n", "both", "yr", "yr_n", "near", "sw_n"] + fd + fn + XB; X = [x for x in X if d[x].std() > 0 or x == "one"]
    b, V = cl_ols(d.y, d[X].values, d.xid); out.append(b[X.index("both_n")])
    return out

D = {}
for R, name, a in designs(): D.setdefault(R, []).append((name, prep(a)))
B = pd.read_csv(os.path.join(RES, "h04_same_months.csv"))
EST = ["same months: switched against not yet switched (near)", "difference in differences, net of the same federations and months two years earlier (near)",
       "triple difference: difference in differences, near minus far"]
rows = []; rng = np.random.default_rng(2026); NB = 200
for R, des in D.items():
    ids = np.unique(np.concatenate([d.xid.unique() for _, d in des]))
    draws = np.full((NB, len(des), 3), np.nan)
    for bdraw in range(NB):
        pick = pd.Series(rng.choice(ids, len(ids), replace=True)).value_counts()
        for j, (_, d) in enumerate(des):
            m = d[d.xid.isin(pick.index)].copy(); rep = m.xid.map(pick).astype(int).values
            m = m.loc[m.index.repeat(rep)].copy(); m["xid"] = m.xid.astype(str) + "_" + m.groupby(level=0).cumcount().astype(str)
            try: draws[bdraw, j, :] = three(m)
            except Exception: pass
        if bdraw % 50 == 0: print(R, bdraw, flush=True)
    for k, est in enumerate(EST):
        b = B[(B.reform.astype(str) == R) & (B.estimator == est)].set_index("design").loc[[n for n, _ in des]]
        w = 1 / b.se.values ** 2; w = w / w.sum(); pooled = float((w * b.est.values).sum())
        X = draws[:, :, k]; ok = ~np.isnan(X).any(1); C = np.cov(X[ok].T)
        se_dep = float(np.sqrt(w @ C @ w)); se_ind = float(np.sqrt(1 / (1 / b.se.values ** 2).sum()))
        cor = np.corrcoef(X[ok].T)
        rows.append(dict(reform=R, estimator=est, designs=len(des), pooled=pooled, se_independent=se_ind, se_bootstrap_dependent=se_dep,
                         se_bootstrap_design=" ".join(f"{s:.2f}" for s in np.sqrt(np.diag(C))), se_analytic_design=" ".join(f"{s:.2f}" for s in b.se.values),
                         mean_corr_across_designs=float(cor[np.triu_indices(len(des), 1)].mean()), draws_used=int(ok.sum())))
O = pd.DataFrame(rows); O.to_csv(os.path.join(RES, "h14_samemonths_dependence.csv"), index=False)
pd.set_option("display.width", 250); print(O.round(3).to_string(index=False))
