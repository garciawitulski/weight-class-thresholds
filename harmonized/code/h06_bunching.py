# h06_bunching.py: bunching at removed, new and retained limits estimated against a counterfactual density.
# Weigh-ins of each sex are counted in 0.5-kg bins of body mass (bin k covers ((k-1)/2, k/2] kg). The counterfactual density is a
# cubic spline in mass (knots every 4 kg) fitted to the bins that lie outside every limit's bunching window (L - w, L] and outside
# the 1 kg above every limit, for all limits of the outgoing and the incoming scale at once, so that a limit of one scale does not
# contaminate the counterfactual of a limit of the other. Excess mass at a limit is the observed minus the fitted count in its window;
# for each type of limit (removed, new, retained) and period, b = sum of excess / sum of fitted counts in the windows (0 means no
# bunching; 1 means twice the counterfactual density). Intervals from 300 Poisson bootstrap draws over athletes. Periods: the four
# quarters before each federation's switch and the four after it (one after the 2026 switch), federations pooled.
# Weightlifting 2018, 2025 (recorded and harmonised masses) and 2026; powerlifting 2011 (IPF affiliates; USA Powerlifting kept the
# old classes). Outputs: harmonized/results/h06_bunching.csv, h06_bunching_quarters.csv, h06_bunching_sens.csv, h06_contamination.csv
import os
exec(open("harmonized/code/common.py").read())
from sklearn.preprocessing import SplineTransformer
W0 = os.path.join(WORK, "h_main")
g = frozen_env(W0, unblind=True)
for k in ["SCALES", "REFORMS", "load_perf"]: globals()[k] = g[k]
SCALES = dict(SCALES); SCALES["IPFold"] = {"M": [52, 56, 60, 67.5, 75, 82.5, 90, 100, 110, 125], "F": [44, 48, 52, 56, 60, 67.5, 75, 82.5, 90]}
SCALES["IPFnew"] = {"M": [59, 66, 74, 83, 93, 105, 120], "F": [47, 52, 57, 63, 72, 84]}
rng = np.random.default_rng(20261212); NB = 300
RANGE = {"M": (50.0, 125.0), "F": (42.0, 100.0)}                         # mass range of the fit (kg); limits inside it are estimated

ph = load_perf(); ph = ph[ph["div"].isin(["Open", "Junior", "Masters"])].copy()                      # harmonised masses (all records)
pr = pd.read_csv(os.path.join(FROZEN, "data", "perf.csv.gz"), parse_dates=["date"], low_memory=False); pr = pr[pr["div"].isin(["Open", "Junior", "Masters"])].copy()
pl = pd.read_csv(os.path.join(FROZEN, "data", "pl", "perf_pl.csv.gz"), parse_dates=["date"], low_memory=False)
first_wl = pr.groupby("pid").date.min(); first_pl = pl.groupby("pid").date.min()

def limit_types(old, new, sex):
    o = set(SCALES[old][sex]); n = set(SCALES[new][sex])
    return {"removed": sorted(o - n), "new": sorted(n - o), "retained": sorted(o & n)}, sorted(o | n)

def design(sex, lims, w=1.0, spacing=4.0):
    lo, hi = RANGE[sex]; ks = np.arange(int(np.ceil(lo / 0.5)) + 1, int(hi / 0.5) + 1); edge_hi = ks / 2; edge_lo = (ks - 1) / 2
    fit = np.ones(len(ks), bool)
    for L in lims: fit &= ~((edge_hi > L - w + 1e-9) & (edge_lo < L + 1 - 1e-9))
    mid = ((edge_lo + edge_hi) / 2).reshape(-1, 1)
    st = SplineTransformer(degree=3, knots=np.arange(lo, hi + spacing, spacing).reshape(-1, 1), extrapolation="linear").fit(mid)
    A = st.transform(mid)
    return dict(ks=ks, fit=fit, A=A, lo=lo, hi=hi, w=w)

def estimate(d, sex_lims, w=1.0, spacing=4.0, nb=NB):
    """d: weigh-ins of one period; sex_lims: {sex: (limits of the type, all limits of both scales)}."""
    pid = pd.factorize(d.pid)[0]; npid = pid.max() + 1 if len(pid) else 0
    if npid == 0: return dict(b=np.nan, se=np.nan, lo=np.nan, hi=np.nan, n_limits=0, n=0)
    Wt = np.vstack([np.ones(npid), rng.poisson(1.0, size=(nb, npid))])
    num = np.zeros(nb + 1); den = np.zeros(nb + 1); used = 0
    for sex, (targets, lims) in sex_lims.items():
        D = design(sex, lims, w, spacing); s = (d.sex == sex).values
        k = np.ceil(np.round(d.bw.values[s], 6) / 0.5).astype(int); m = (k >= D["ks"][0]) & (k <= D["ks"][-1])
        b = k[m] - D["ks"][0]; ath = pid[s][m]; nbins = len(D["ks"])
        C = np.vstack([np.bincount(b, weights=Wt[r, ath], minlength=nbins) for r in range(nb + 1)])        # (nb+1, bins)
        coef = np.linalg.lstsq(D["A"][D["fit"]], C[:, D["fit"]].T, rcond=None)[0]; CF = (D["A"] @ coef).T
        for L in targets:
            if not (D["lo"] + 3 <= L <= D["hi"] - 3): continue
            win = (D["ks"] / 2 > L - w + 1e-9) & (D["ks"] / 2 <= L + 1e-9)
            num += (C[:, win] - CF[:, win]).sum(1); den += CF[:, win].sum(1); used += 1
    if used == 0 or den[0] <= 0: return dict(b=np.nan, se=np.nan, lo=np.nan, hi=np.nan, n_limits=0, n=len(d))
    bs = num / np.maximum(den, 1e-9)
    return dict(b=bs[0], se=bs[1:].std(ddof=1), lo=np.quantile(bs[1:], .025), hi=np.quantile(bs[1:], .975), n_limits=used, n=len(d))

def quarter(d, S): return np.floor((d.date - S).dt.days / 91.3125).astype(int).values

REF = [("2018 weightlifting", "recorded", pr, "S98", "S18", dict(REFORMS["R18"]["switch"], UK="2018-10-01"), first_wl, [0, 1, 2, 3]),
       ("2025 weightlifting", "harmonised", ph, "S18", "S25", REFORMS["R25"]["switch"], first_wl, [0, 1, 2, 3]),
       ("2025 weightlifting", "recorded", pr, "S18", "S25", REFORMS["R25"]["switch"], first_wl, [0, 1, 2, 3]),
       ("2026 weightlifting", "recorded", pr, "S25", "S26", REFORMS["R26"]["switch"], first_wl, [0]),
       ("2011 powerlifting (IPF affiliates)", "recorded", pl[pl.fed == "IPF11"], "IPFold", "IPFnew", {"IPF11": "2011-01-01"}, first_pl, [0, 1, 2, 3]),
       ("2011 powerlifting, USA Powerlifting (old classes kept)", "recorded", pl[pl.fed == "USAPL"], "IPFold", "IPFnew", {"USAPL": "2011-01-01"}, first_pl, [0, 1, 2, 3])]

rows, qrows, sens = [], [], []
for name, basis, P_, old, new, sw, first, post_q in REF:
    pre_p, post_p, byq = [], [], {}
    for fed, S in sw.items():
        S = pd.Timestamp(S); d = P_[P_.fed == fed].copy(); d["incumbent"] = (d.pid.map(first) < S).values; q = quarter(d, S)
        pre_p.append(d[np.isin(q, [-4, -3, -2, -1])]); post_p.append(d[np.isin(q, post_q)])
        for qq in range(-8, (max(post_q) + 5) if len(post_q) > 1 else 1): byq.setdefault(qq, []).append(d[q == qq])
    pre = pd.concat(pre_p); post = pd.concat(post_p)
    for typ in ["removed", "new", "retained"]:
        sl = {}
        for sex in ("M", "F"):
            T, lims = limit_types(old, new, sex)
            if T[typ]: sl[sex] = (T[typ], lims)
        if not sl: continue
        aft = "after (4 quarters)" if len(post_q) > 1 else "after (120 days)"
        for per, d in [("before (4 quarters)", pre), (aft, post), ("after, incumbents", post[post.incumbent]), ("after, entrants", post[~post.incumbent])]:
            rows.append(dict(reform=name, basis=basis, limits=typ, period=per, **estimate(d, sl)))
        for w, sp in [(0.5, 4.0), (1.5, 4.0), (1.0, 3.0), (1.0, 6.0)]:
            for per, d in [("before", pre), ("after", post)]:
                sens.append(dict(reform=name, basis=basis, limits=typ, period=per, window_kg=w, knot_spacing_kg=sp, **estimate(d, sl, w=w, spacing=sp, nb=100)))
        for qq, parts in sorted(byq.items()):
            d = pd.concat(parts)
            if len(d) >= 500: qrows.append(dict(reform=name, basis=basis, limits=typ, quarter=qq, **estimate(d, sl, nb=100)))
    print(name, basis, "done", flush=True)
R = pd.DataFrame(rows); Q = pd.DataFrame(qrows); Sn = pd.DataFrame(sens)
R.to_csv(os.path.join(RES, "h06_bunching.csv"), index=False); Q.to_csv(os.path.join(RES, "h06_bunching_quarters.csv"), index=False); Sn.to_csv(os.path.join(RES, "h06_bunching_sens.csv"), index=False)

# limits with a limit of the other scale within 3 kg (inside the bands of the descriptive excess ratio)
cont = []
for nm, old, new in [("2018", "S98", "S18"), ("2025", "S18", "S25"), ("2026", "S25", "S26"), ("2011 powerlifting", "IPFold", "IPFnew")]:
    for sex in ("M", "F"):
        T, lims = limit_types(old, new, sex)
        for typ, Ls in T.items():
            for L in Ls:
                near = [L2 for L2 in lims if L2 != L and -3 <= L2 - L <= 3]
                cont.append(dict(reform=nm, sex=sex, limit=L, type=typ, other_limits_within_3kg=" ".join(f"{x:g}" for x in near), contaminated=int(len(near) > 0)))
C = pd.DataFrame(cont); C.to_csv(os.path.join(RES, "h06_contamination.csv"), index=False)
pd.set_option("display.width", 250); print(R.round(3).to_string(index=False)); print(C.groupby(["reform", "type"]).contaminated.agg(["sum", "size"]))
