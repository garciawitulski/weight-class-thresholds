# nhb_lib.py: functions shared by the analysis scripts (episode construction, covariates, estimators).
# Loaded with exec(open("thresholds_nhb/code/nhb_lib.py").read()) after 00_config.py.
import statsmodels.api as sm
from scipy import stats

BINS = [0, 1, 2, 3, 4, 5, 6, 8, 100]
BLAB = ["0-1", "1-2", "2-3", "3-4", "4-5", "5-6", "6-8", "8+"]
MID = {"0-1": .5, "1-2": 1.5, "2-3": 2.5, "3-4": 3.5, "4-5": 4.5, "5-6": 5.5, "6-8": 7, "8+": 9.5}
COV = ["female", "lw0", "lw0_f", "lvl", "lvl2", "lvl_miss", "lnb", "masters", "junior"]

def load_perf():
    p = pd.read_csv(os.path.join(DATA, "perf.csv.gz"), parse_dates=["date"], low_memory=False)
    if not globals().get("UNBLIND", False): p = p[p.date < pd.Timestamp(BLIND_FROM)].copy()   # validation period withheld until the freeze
    return p

def around(w, sex, scale):
    """Vectorised lower and upper limits of a scale around body mass w (NaN where the scale has none)."""
    lo = np.full(len(w), np.nan); up = np.full(len(w), np.nan)
    for s in ("M", "F"):
        lims = np.array(SCALES[scale][s], float); m = (sex == s)
        idx = np.searchsorted(lims, w[m], side="left")              # number of limits strictly below w
        lo[m] = np.where(idx > 0, lims[np.clip(idx - 1, 0, len(lims) - 1)], np.nan)
        up[m] = np.where(idx < len(lims), lims[np.clip(idx, 0, len(lims) - 1)], np.nan)
    return lo, up

def scale_in_force(fed, date):
    """Scale that a federation's competitions used on a date (for pseudo-reform cohorts)."""
    d = pd.Timestamp(date)
    s18 = pd.Timestamp(REFORMS["R18"]["switch"].get(fed, "2018-11-01")); s25 = pd.Timestamp(REFORMS["R25"]["switch"].get(fed, "2025-06-01"))
    s26 = pd.Timestamp(REFORMS["R26"]["switch"].get(fed, "2026-08-01"))
    if d >= s26: return "S26"
    if d >= s25: return "S25"
    if d >= s18: return "S18"
    return "S98" if d >= pd.Timestamp("2017-01-01") else "S98pre"

def episode_windows(perf, fed, S, old, new, mode, H=H_DAYS, base_days=BASE_DAYS, base_end=None):
    """Baseline and follow-up weigh-ins of one episode. mode "real": baseline weigh-ins come from competitions run under the
    outgoing scale and follow-up weigh-ins from competitions run under the new scale (ties by date). mode "control": a federation
    that had not yet switched, so both windows keep competitions run under the outgoing scale. mode "pseudo": a year without a
    reform, all competitions kept."""
    S = pd.Timestamp(S); be = S if base_end is None else pd.Timestamp(base_end)      # base_end: baseline closed earlier (announcement)
    b0 = be - pd.Timedelta(days=base_days); end = S + pd.Timedelta(days=H)
    d = perf[perf.fed == fed]
    base = d[(d.date >= b0) & (d.date < be)]; post = d[(d.date >= S) & (d.date < end)]
    if mode in ("real", "control"):
        base = base[base["sh_" + old] >= base["sh_" + new]]
        post = post[post["sh_" + new] >= post["sh_" + old]] if mode == "real" else post[post["sh_" + old] >= post["sh_" + new]]
    return base, post

def build_cohort(perf, fed, S, old, new, mode, base_days=BASE_DAYS, tag="", base_end=None):
    """Athlete-level baseline table of one episode: baseline mass, geometry of the new scale around it, position in the outgoing
    scale and baseline covariates. No follow-up information is used."""
    base, _ = episode_windows(perf, fed, S, old, new, mode, 1, base_days, base_end)
    base = base.sort_values(["pid", "date"]).assign(lbw=lambda d: 100 * np.log(d.bw), is_m=lambda d: (d["div"] == "Masters").astype(float),
                                                     is_j=lambda d: (d["div"] == "Junior").astype(float),
                                                     is_n=lambda d: d.meet_type.isin(["national", "international"]).astype(float))
    g = base.groupby("pid")
    a = g.agg(xid=("xid", "first"), sex=("sex", "first"), w0=("bw", "median"), n_base=("date", "nunique"), w_last=("bw", "last"),
              sd_base=("lbw", lambda x: x.std(ddof=0) if len(x) > 1 else np.nan), masters=("is_m", "max"), junior=("is_j", "max"),
              nat_base=("is_n", "max"), last_base=("date", "max")).reset_index()
    vb = base[base.tot > 0]; a["tot0"] = a.pid.map(vb.groupby("pid").tot.max())
    a["fed"] = fed; a["episode"] = tag; a["mode"] = mode; a["real"] = int(mode == "real"); a["switch"] = pd.Timestamp(S); a["old"] = old; a["new"] = new
    w = a.w0.values; sx = a.sex.values
    a["L_lo"], a["L_up"] = around(w, sx, new)
    a["old_lo"], a["old_up"] = around(w, sx, old)
    a["dL"] = 100 * (a.w0 - a.L_lo) / a.w0; a["dU"] = 100 * (a.L_up - a.w0) / a.w0
    a["dL_kg"] = a.w0 - a.L_lo; a["dU_kg"] = a.L_up - a.w0
    a["edge"] = np.where(a.L_lo.isna(), "lightest class", np.where(a.L_up.isna(), "open top class", "interior"))
    a["width"] = 100 * (a.L_up - a.L_lo) / a.w0
    a["kg_below_old"] = a.old_up - a.w0; a["kg_above_old"] = a.w0 - a.old_lo
    a["bunched_old"] = (a.kg_below_old.between(0, 1.0)).astype(float)          # within 1 kg below a limit of the outgoing scale
    a["shift_lo"] = a.L_lo - a.old_lo; a["shift_up"] = a.L_up - a.old_up        # how the limits around the athlete moved (kg)
    a["same_lo"] = (a.L_lo == a.old_lo).astype(float); a["same_up"] = (a.L_up == a.old_up).astype(float)
    # competitive level: percentile of the best baseline total among cohort athletes of the same sex and outgoing class
    a["cls_old"] = a.old_up.fillna(999)
    a["lvl"] = a.groupby(["sex", "cls_old"]).tot0.rank(pct=True) * 100
    a["lvl_miss"] = a.lvl.isna().astype(float); a["lvl"] = a.lvl.fillna(50.0); a["lvl2"] = (a.lvl - 50) ** 2 / 100
    a["female"] = (a.sex == "F").astype(float); a["lw0"] = np.log(a.w0); a["lw0_f"] = a.lw0 * a.female; a["lnb"] = np.log(a.n_base)
    a["bin"] = pd.cut(a.dL, BINS, right=False, labels=BLAB).astype(object)
    return add_incentive(a, new)

def add_incentive(a, new):
    """Competitive benefit of a change of class, reconstructed from baseline information only. For each athlete, the percentile
    of the best baseline total among cohort athletes of the same sex whose baseline mass lies in (i) the class of the new scale
    that contains the athlete, (ii) the class below and (iii) the class above. rank_gain_down = (ii) - (i): places gained, in
    percentile points, by taking the same total to the lighter class. rank_loss_up = (i) - (iii)."""
    a = a.copy(); a["rank_cur"] = np.nan; a["rank_low"] = np.nan; a["rank_high"] = np.nan
    for sx in ("M", "F"):
        lims = np.array(SCALES[new][sx], float); m = (a.sex == sx).values
        k = np.searchsorted(lims, a.w0.values[m], side="left"); tot = a.tot0.values[m]; ok = ~np.isnan(tot)
        pools = {c: np.sort(tot[ok & (k == c)]) for c in range(len(lims) + 1)}
        def pct(c, t):
            p = pools.get(c)
            return 100 * np.searchsorted(p, t, side="right") / len(p) if p is not None and len(p) >= 5 and not np.isnan(t) else np.nan
        idx = np.where(m)[0]
        a.iloc[idx, a.columns.get_loc("rank_cur")] = [pct(c, t) for c, t in zip(k, tot)]
        a.iloc[idx, a.columns.get_loc("rank_low")] = [pct(c - 1, t) for c, t in zip(k, tot)]
        a.iloc[idx, a.columns.get_loc("rank_high")] = [pct(c + 1, t) for c, t in zip(k, tot)]
    a["rank_gain_down"] = a.rank_low - a.rank_cur; a["rank_loss_up"] = a.rank_cur - a.rank_high
    a["rank_miss"] = a.rank_gain_down.isna().astype(float)
    for c in ["rank_cur", "rank_gain_down", "rank_loss_up"]: a[c + "_f"] = a[c].fillna(a[c].median() if a[c].notna().any() else 0.0)
    return a

def add_outcomes(a, perf, H=H_DAYS, suffix=""):
    """Follow-up outcomes within H days of the switch (new-scale competitions only in a real reform)."""
    r0 = a.iloc[0]
    _, post = episode_windows(perf, r0.fed, r0.switch, r0.old, r0.new, r0["mode"], H)
    post = post[post.pid.isin(a.pid)].sort_values(["pid", "date"])
    g = post.groupby("pid")
    o = pd.DataFrame({"n_post": g.date.nunique(), "w1": g.bw.median(), "w1_first": g.bw.first(), "first_post": g.date.min(),
                      "sd_post": post.assign(lbw=100 * np.log(post.bw)).groupby("pid").lbw.agg(lambda x: x.std(ddof=0) if len(x) > 1 else np.nan)}).reset_index()
    x = a.merge(o, on="pid", how="left")
    x["n_post"] = x.n_post.fillna(0); x["returned"] = (x.n_post > 0).astype(float); r = x.returned == 1
    x["down"] = np.where(r, (x.w1 <= x.L_lo).astype(float), np.nan)                 # median follow-up mass at or below the new lower limit
    x["up_class"] = np.where(r, (x.w1 > x.L_up).astype(float), np.nan)              # median follow-up mass above the new upper limit
    x["dmass"] = 100 * (x.w1 - x.w0) / x.w0
    x["loss2"] = np.where(r, (x.dmass <= -2).astype(float), np.nan); x["gain2"] = np.where(r, (x.dmass >= 2).astype(float), np.nan)
    x["down_first"] = np.where(r, (x.w1_first <= x.L_lo).astype(float), np.nan)
    pb = post.merge(x[["pid", "L_lo"]], on="pid"); pb["b"] = (pb.bw <= pb.L_lo).astype(float)
    x["any_down"] = x.pid.map(pb.groupby("pid").b.max()).fillna(0.0)                # full cohort: athletes who did not return count as 0
    x["share_below"] = x.pid.map(pb.groupby("pid").b.mean())
    n_lo, n_up = around(x.w1.fillna(1).values, x.sex.values, r0.new)
    x["at_new_limit"] = np.where(r, ((n_up - x.w1) <= 1.0).astype(float), np.nan)   # within 1 kg below a limit of the new scale
    o_lo, o_up = around(x.w1.fillna(1).values, x.sex.values, r0.old)
    x["at_old_limit"] = np.where(r, ((o_up - x.w1) <= 1.0).astype(float), np.nan)   # within 1 kg below a limit of the outgoing scale
    x["days_to_first"] = (x.first_post - x.switch).dt.days
    if suffix: x = x.rename(columns={c: c + suffix for c in ["n_post", "w1", "returned", "down", "up_class", "dmass", "loss2", "gain2", "any_down"]})
    return x

def panel(a, perf, days_before=730, days_after=540):
    """Weigh-ins of the cohort's athletes around the switch, with the quarter relative to the switch."""
    r0 = a.iloc[0]; S = r0.switch
    d = perf[(perf.fed == r0.fed) & perf.pid.isin(a.pid) & (perf.date >= S - pd.Timedelta(days=days_before)) & (perf.date < S + pd.Timedelta(days=days_after))]
    if r0["mode"] == "real":
        pre = d[(d.date < S) & (d["sh_" + r0.old] >= d["sh_" + r0.new])]; post = d[(d.date >= S) & (d["sh_" + r0.new] >= d["sh_" + r0.old])]
        d = pd.concat([pre, post])
    elif r0["mode"] == "control":
        d = d[d["sh_" + r0.old] >= d["sh_" + r0.new]]
    p = d[["pid", "date", "bw", "tot", "meet_type"]].merge(a[["pid", "L_lo", "L_up", "old_lo", "old_up", "w0", "dL", "dU", "bin", "edge"]], on="pid")
    p["days"] = (p.date - S).dt.days; p["q"] = np.floor(p.days / 91.3125).astype(int)
    p["below"] = 100.0 * (p.bw <= p.L_lo)
    return p

# ---------------------------------------------------------------- estimation helpers
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

def load_ep(eid):
    return pd.read_csv(os.path.join(DATA, "ep", eid + ".csv.gz"), parse_dates=["switch"], low_memory=False)

def cl_ols(y, X, cluster, w=None):
    """OLS or WLS with cluster-robust covariance (CR1). Returns the coefficients and their covariance."""
    y = np.asarray(y, float); X = np.asarray(X, float); w = np.ones(len(y)) if w is None else np.asarray(w, float)
    Xw = X * w[:, None]; XtXi = np.linalg.pinv(Xw.T @ X); b = XtXi @ (Xw.T @ y); u = y - X @ b
    g = pd.factorize(np.asarray(cluster))[0]; G = g.max() + 1
    S = np.zeros((G, X.shape[1])); np.add.at(S, g, Xw * u[:, None])
    n, k = X.shape; c = G / (G - 1) * (n - 1) / max(n - k, 1)
    return b, c * XtXi @ (S.T @ S) @ XtXi

def fe_ols(df, y, xcols, fe, cluster):
    """Within estimator: variables demeaned by the fixed effect, cluster-robust covariance (fixed effects nested in clusters)."""
    d = df[[y] + xcols].astype(float); dm = d - d.groupby(df[fe].values).transform("mean")
    b, V = cl_ols(dm[y].values, dm[xcols].values, df[cluster].values)
    return pd.Series(b, xcols), pd.DataFrame(V, xcols, xcols)

def _fit_prob(Xtr, ytr, Xte, learner):
    if learner == "gb":
        m = HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=150, min_samples_leaf=40, l2_regularization=1.0, random_state=0)
    else:
        m = make_pipeline(StandardScaler(), LogisticRegression(C=1e4, max_iter=2000))
    if len(np.unique(ytr)) < 2: return np.full(len(Xte), float(ytr.mean()))
    return m.fit(Xtr, ytr).predict_proba(Xte)[:, 1]

def _fit_mean(Xtr, ytr, Xte, learner, binary):
    if binary: return _fit_prob(Xtr, ytr.astype(int), Xte, learner)
    if learner == "gb":
        return HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, max_iter=150, min_samples_leaf=40, l2_regularization=1.0, random_state=0).fit(Xtr, ytr).predict(Xte)
    A = np.column_stack([np.ones(len(Xtr)), Xtr]); b = np.linalg.lstsq(A, ytr, rcond=None)[0]
    return np.column_stack([np.ones(len(Xte)), Xte]) @ b

def aipw_att(d, y, xcols, D="D", cluster="xid", K=5, learner="logit", seed=7, clip=0.01):
    """Augmented inverse-probability-weighted estimator of the average effect on the reform cohort (ATT), cross-fitted by
    athlete. tau = mean_R[Y - m0(X)] - weighted mean_C[Y - m0(X)], weights e/(1-e). Standard error from the influence function,
    clustered by athlete. Returns also the reform-cohort mean and the implied counterfactual."""
    d = d.dropna(subset=[y]).reset_index(drop=True)
    Y = d[y].values.astype(float); T = d[D].values.astype(int); X = d[xcols].values.astype(float)
    X = X[:, X.std(0) > 0]; binary = set(np.unique(Y)) <= {0.0, 1.0}
    cl = pd.factorize(d[cluster])[0]; fold = np.random.default_rng(seed).permutation(cl.max() + 1)[cl] % K
    e = np.zeros(len(d)); m0 = np.zeros(len(d))
    for k in range(K):
        tr = fold != k; te = ~tr; c = tr & (T == 0)
        e[te] = _fit_prob(X[tr], T[tr], X[te], learner); m0[te] = _fit_mean(X[c], Y[c], X[te], learner, binary)
    e = np.clip(e, clip, 1 - clip); w = e / (1 - e); p = T.mean(); r = Y - m0
    t1 = (T * r).sum() / T.sum(); t0 = ((1 - T) * w * r).sum() / ((1 - T) * w).sum(); tau = t1 - t0
    IF = T * (r - t1) / p - (1 - T) * w * (r - t0) / ((1 - T) * w).mean()
    se = np.sqrt((np.bincount(cl, IF) ** 2).sum()) / len(d)
    return dict(est=tau, se=se, n1=int(T.sum()), n0=int((1 - T).sum()), y1=float(Y[T == 1].mean()), y0=float(Y[T == 0].mean()), cf=float(Y[T == 1].mean() - tau),
                ess0=float(((1 - T) * w).sum() ** 2 / ((1 - T) * w ** 2).sum()))

def ipwra_att(d, y, xcols, D="D", cluster="xid"):
    """The estimator of the earlier versions of the project: odds-weighted least squares of the outcome on the covariates in the
    comparison cohort, prediction averaged over the reform cohort. Returns the estimate, the size of the augmentation term that an
    AIPW estimator with the same nuisance fits would add (zero by the normal equations) and the naive standard error."""
    d = d.dropna(subset=[y]).reset_index(drop=True)
    Y = d[y].values.astype(float); T = d[D].values.astype(int); X = d[xcols].values.astype(float); X = X[:, X.std(0) > 0]
    e = np.clip(make_pipeline(StandardScaler(), LogisticRegression(C=1e4, max_iter=2000)).fit(X, T).predict_proba(X)[:, 1], 0.01, 0.99); w = e / (1 - e)
    A = np.column_stack([np.ones(len(d)), X]); c = T == 0
    b, _ = cl_ols(Y[c], A[c], d[cluster].values[c], w[c]); m0 = A @ b
    tau = (Y[T == 1] - m0[T == 1]).mean(); aug = (w[c] * (Y[c] - m0[c])).sum() / w[c].sum()
    return dict(est=tau, augmentation=aug)

def meta(est, se):
    """Inverse-variance pooling across episodes: fixed effect, and random effects (DerSimonian-Laird) with the Hartung-Knapp
    interval, which treats each episode as one draw of a reform-level shock."""
    est = np.asarray(est, float); se = np.asarray(se, float); k = len(est); w = 1 / se ** 2
    fe = (w * est).sum() / w.sum(); Q = (w * (est - fe) ** 2).sum()
    tau2 = max(0.0, (Q - (k - 1)) / (w.sum() - (w ** 2).sum() / w.sum())) if k > 1 else 0.0
    wr = 1 / (se ** 2 + tau2); re = (wr * est).sum() / wr.sum()
    if k > 1:
        se_hk = max(np.sqrt((wr * (est - re) ** 2).sum() / (k - 1) / wr.sum()), np.sqrt(1 / wr.sum())); t = stats.t.ppf(.975, k - 1)
        p = 2 * stats.t.sf(abs(re / se_hk), k - 1)
    else: se_hk = se[0]; t = 1.96; p = 2 * stats.norm.sf(abs(re / se_hk))
    return dict(fe=fe, fe_se=np.sqrt(1 / w.sum()), re=re, re_se=se_hk, re_lo=re - t * se_hk, re_hi=re + t * se_hk, tau=np.sqrt(tau2),
                I2=100 * max(0.0, (Q - (k - 1)) / Q) if Q > 0 else 0.0, Q=Q, k=k, p_re=p)

def bh(p):
    """Benjamini-Hochberg adjusted p-values."""
    p = np.asarray(p, float); n = len(p); o = np.argsort(p); q = np.empty(n); prev = 1.0
    for rank, i in enumerate(o[::-1]):
        prev = min(prev, p[i] * n / (n - rank)); q[i] = prev
    return q

PAIRS = {"R18": [("US_R18", "US_P2016_S18"), ("IWF_R18", "IWF_P2016_S18"), ("AUS_R18", "AUS_P2016_S18")],
         "R25": [("US_R25", "US_P2023_S25"), ("IWF_R25", "IWF_P2023_S25"), ("AUS_R25", "AUS_P2023_S25"), ("UK_R25", "UK_P2023_S25"), ("FFH_R25", "FFH_P2023_S25")]}
RNAME = {"R18": "2018 reform", "R25": "2025 reform", "R26": "2026 reform"}

def load_pair(r, c, interior=True):
    a = pd.concat([load_ep(r).assign(D=1), load_ep(c).assign(D=0)], ignore_index=True)
    a["absd"] = a.dmass.abs(); a["stay"] = np.where(a.returned == 1, 1 - a.down - a.up_class, np.nan)
    a["near"] = (a.dL < 3).astype(float); a["far"] = (a.dL >= 5).astype(float)
    return a[a.edge == "interior"].copy() if interior else a

def load_reform(R, interior=True):
    out = []
    for r, c in PAIRS[R]:
        a = load_pair(r, c, interior); a["pair"] = r; out.append(a)
    a = pd.concat(out, ignore_index=True)
    for f in a.fed.unique(): a["fed_" + f] = (a.fed == f).astype(float)
    return a
