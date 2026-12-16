# pred_lib.py: features, model classes and metrics of the prediction exercise. Loaded after 00_config.py and methods.py.
# Every feature is computed from records dated before the switch of the episode it belongs to.
#
# Structure taken from the choice framework. Each target is tied to one limit: crossing or reaching the limit below the athlete
# (down, loss2, at_lo) or the limit above (up_class, gain2, at_up). The response to a limit depends on whether that limit is new,
# that is, absent from the outgoing scale. In the reforms of 2018 and 2025 every limit was new and in stable years none was, so the
# data cannot tell the two flags apart; the model therefore uses only the flag of the limit the target is tied to. This matters in
# 2026, when many athletes have one limit that moved and one that did not.
from sklearn.preprocessing import SplineTransformer
from sklearn.metrics import roc_auc_score

SIDE = {"down": "lo", "loss2": "lo", "at_lo": "lo", "up_class": "up", "gain2": "up", "at_up": "up"}
TARGETS = list(SIDE)                                                # primary target: down
MODELS = ["base rate", "no response", "distance only", "behavioural logit", "behavioural logit + federation", "spline logit", "gradient boosting"]
CANDIDATES = ["behavioural logit", "behavioural logit + federation", "spline logit", "gradient boosting"]      # ordered from simplest
REFORM_IDS = {"R18": ["US_R18", "IWF_R18", "AUS_R18", "UK_R18"], "R25": ["US_R25", "IWF_R25", "AUS_R25", "UK_R25", "FFH_R25"]}
COMPARISON_IDS = {"R18": ["US_P2016_S18", "IWF_P2016_S18", "AUS_P2016_S18"], "R25": ["US_P2023_S25", "IWF_P2023_S25", "AUS_P2023_S25", "UK_P2023_S25", "FFH_P2023_S25"]}
FEDS_SEEN = ["US", "IWF", "AUS", "UK", "FFH"]

def in_scale(lim, sex, scale):
    return np.array([l in SCALES[scale][s] for l, s in zip(lim, sex)])

def prep(a):
    """Model features of a cohort table (baseline information only)."""
    a = a[a.edge == "interior"].copy(); old = a.old.iloc[0]
    a["new_lo"] = (~in_scale(a.L_lo, a.sex, old)).astype(float); a["new_up"] = (~in_scale(a.L_up, a.sex, old)).astype(float)   # limit absent from the outgoing scale
    a["old_edge"] = (a.old_lo.isna() | a.old_up.isna()).astype(float)   # baseline mass outside the limits of the outgoing scale
    a["dLc"] = a.dL.clip(0, 12); a["dUc"] = a.dU.clip(0, 12); a["kgb"] = a.kg_below_old.clip(0, 12).fillna(12.0); a["kga"] = a.kg_above_old.clip(0, 12).fillna(12.0)
    a["s_lo"] = a.shift_lo.clip(-6, 6).fillna(0.0); a["s_up"] = a.shift_up.clip(-6, 6).fillna(0.0); a["intl"] = (a.fed == "IWF").astype(float)
    a["gain_dn"] = a.rank_gain_down_f / 100; a["loss_up"] = a.rank_loss_up_f / 100; a["lvl01"] = a.lvl / 100; a["ltot"] = np.log(a.tot0.where(a.tot0 > 0))
    for f in FEDS_SEEN: a["f_" + f] = (a.fed == f).astype(float)
    return a

def add_targets(a):
    """Outcome columns of the six targets from the follow-up mass (returners only)."""
    a = a.copy()
    a["at_lo"] = (((a.L_lo - a.w1) >= 0) & ((a.L_lo - a.w1) <= 1)).astype(float); a["at_up"] = (((a.L_up - a.w1) >= 0) & ((a.L_up - a.w1) <= 1)).astype(float)
    for y in ["down", "up_class", "loss2", "gain2"]: a[y] = a[y].astype(float)
    return a

def load_training():
    out = []; reg = pd.read_csv(os.path.join(DATA, "episodes.csv"))
    for R, ids in REFORM_IDS.items():
        for i in ids: out.append(prep(load_ep(i)).assign(regime="reform", era=R))
    for i in reg[reg.role == "stable scale"].id:
        a = load_ep(i)
        if (a.returned == 1).sum() < 100: continue                # years with almost no competition in the window
        out.append(prep(a).assign(regime="stable", era=i.split("_")[-1]))
    D = pd.concat(out, ignore_index=True); return add_targets(D[D.returned == 1].reset_index(drop=True))

def load_comparison():
    out = []
    for R, ids in COMPARISON_IDS.items():
        for i in ids: out.append(prep(load_ep(i)).assign(regime="comparison", era=R))
    D = pd.concat(out, ignore_index=True); return add_targets(D[D.returned == 1].reset_index(drop=True))

def fit_abslvl(tr):
    """Absolute level: residual of the log of the best baseline total on sex and a quadratic in log body mass (coefficients from
    the training rows). Separates international from local lifters without using the federation."""
    d = tr[tr.ltot.notna()]; A = np.column_stack([np.ones(len(d)), d.female, d.lw0, d.lw0 ** 2, d.female * d.lw0])
    b = np.linalg.lstsq(A, d.ltot.values, rcond=None)[0]; sd = float((d.ltot.values - A @ b).std()); return b, sd

def add_abs(a, coef):
    b, sd = coef; A = np.column_stack([np.ones(len(a)), a.female, a.lw0, a.lw0 ** 2, a.female * a.lw0])
    v = ((a.ltot.values - A @ b) / sd).clip(-3, 3); a = a.copy(); a["abs"] = np.where(np.isnan(v), 0.0, v); return a

BASE = ["female", "lw0", "lvl01", "abs", "lvl_miss", "lnb", "masters", "junior", "intl", "gain_dn", "loss_up", "rank_miss", "old_edge"]

def side_vars(a, side):
    r = a["new_" + side].values; dist = a["dLc" if side == "lo" else "dUc"].values; oth = a["dUc" if side == "lo" else "dLc"].values
    stake = a["gain_dn" if side == "lo" else "loss_up"].values; shift = a["s_" + side].values
    return r, dist, oth, stake, shift

def X_logit(a, side, fed=False):
    """Behavioural logit: the response to the limit depends on whether it is new, on the distance to it, on the distance to the limit
    on the other side (how much unused mass the athlete carries), on prior bunching and on the stakes; a limit that did not move
    keeps its own distance profile."""
    r, dist, oth, stake, shift = side_vars(a, side); d = pd.DataFrame(index=a.index); d["new"] = r
    for nm, ind in [("new", r), ("old", 1 - r)]:
        d[nm + "_d"] = ind * dist; d[nm + "_d2"] = ind * dist ** 2 / 10; d[nm + "_lt1"] = ind * (dist < 1); d[nm + "_other"] = ind * oth
    d["new_bunched"] = r * a.bunched_old; d["new_abs"] = r * a["abs"]; d["new_intl"] = r * a.intl; d["new_kgb"] = r * a.kgb; d["new_dabs"] = r * dist * a["abs"] / 10
    d["new_stake"] = r * stake; d["new_shift"] = r * shift; d["new_female"] = r * a.female; d["new_masters"] = r * a.masters
    for c in BASE + ["bunched_old", "kgb"]: d[c] = a[c].values
    if fed:
        for f in FEDS_SEEN: d["f_" + f] = a["f_" + f].values; d["new_f_" + f] = r * a["f_" + f].values
    return d

def X_spline(a, side, st=None):
    r, dist, oth, stake, shift = side_vars(a, side); Z = np.column_stack([dist, oth, a.kgb, a["abs"], a.lw0])
    if st is None: st = SplineTransformer(n_knots=6, degree=3, include_bias=False, extrapolation="linear").fit(Z)
    S = st.transform(Z); nb = S.shape[1] // Z.shape[1]
    lin = a[BASE + ["bunched_old"]].values
    inter = np.column_stack([r, r * a.bunched_old, r * a["abs"], r * a.intl, r * stake, r * shift, r * a.female, r * a.masters])
    return np.column_stack([S, S[:, :nb] * r[:, None], S[:, nb:2 * nb] * r[:, None], lin, inter]), st

def X_gb(a, side):
    r, dist, oth, stake, shift = side_vars(a, side)
    return np.column_stack([r, a.dLc, a.dUc, a.dL_kg, a.dU_kg, a.width, a.kgb, a.kga, a.bunched_old, shift] + [a[c] for c in BASE])

def X_dist(a, side):
    r, dist, oth, stake, shift = side_vars(a, side); B = [(dist >= lo) & (dist < hi) for lo, hi in zip(BINS[:-1], BINS[1:])]
    return np.column_stack([r] + B[1:] + [r * b for b in B[1:]]).astype(float)

def _logit(C=1.0): return make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=5000))

def fit_model(mname, tr, y, comp=None):
    """Returns a function that maps a prepared cohort table to predicted probabilities. Hyperparameters are fixed here."""
    side = SIDE[y]; Y = tr[y].values.astype(int)
    if mname == "base rate":
        r = tr[tr.regime == "reform"][y].mean(); return lambda te: np.full(len(te), r)
    coef = fit_abslvl(tr); trx = add_abs(tr, coef)
    if mname == "no response":      # mass moves as in years without a reform: a new limit is a line with no force (comparison cohorts),
        c = add_abs(comp, coef)     # an unchanged limit keeps the profile of a stable year; same design as the behavioural logit
        m = _logit().fit(X_logit(c, side).values, c[y].values.astype(int)); return lambda te: m.predict_proba(X_logit(add_abs(te, coef), side).values)[:, 1]
    if mname == "distance only":
        m = _logit().fit(X_dist(trx, side), Y); return lambda te: m.predict_proba(X_dist(te, side))[:, 1]
    if mname == "behavioural logit":
        m = _logit().fit(X_logit(trx, side).values, Y); return lambda te: m.predict_proba(X_logit(add_abs(te, coef), side).values)[:, 1]
    if mname == "behavioural logit + federation":
        m = _logit().fit(X_logit(trx, side, True).values, Y); return lambda te: m.predict_proba(X_logit(add_abs(te, coef), side, True).values)[:, 1]
    if mname == "spline logit":
        Xs, st = X_spline(trx, side); m = _logit(0.3).fit(Xs, Y); return lambda te: m.predict_proba(X_spline(add_abs(te, coef), side, st)[0])[:, 1]
    if mname == "gradient boosting":
        m = HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=300, min_samples_leaf=40, l2_regularization=1.0, random_state=0).fit(X_gb(trx, side), Y)
        return lambda te: m.predict_proba(X_gb(add_abs(te, coef), side))[:, 1]
    raise ValueError(mname)

def comparison_for(tr):
    comp = load_comparison(); eras = set(tr[tr.regime == "reform"].era); feds = set(tr.fed)
    return pd.concat([comp[comp.era.isin(eras) & comp.fed.isin(feds)], tr[tr.regime == "stable"]], ignore_index=True)

def fit_predict_model(mname, tr, te, y, D=None):
    comp = comparison_for(tr) if mname == "no response" else None
    return np.clip(fit_model(mname, tr, y, comp)(te), 1e-4, 1 - 1e-4)

def metrics(y, p):
    y = np.asarray(y, float); p = np.clip(np.asarray(p, float), 1e-4, 1 - 1e-4); lp = np.log(p / (1 - p))
    out = dict(n=len(y), rate=100 * y.mean(), pred=100 * p.mean(), citl=100 * (y.mean() - p.mean()), brier=float(((p - y) ** 2).mean()),
               logloss=float(-(y * np.log(p) + (1 - y) * np.log(1 - p)).mean()), auc=float(roc_auc_score(y, p)) if 0 < y.mean() < 1 and p.std() > 0 else np.nan)
    try:
        m = sm.Logit(y, sm.add_constant(lp)).fit(disp=0); out["cal_int"] = float(m.params[0]); out["cal_slope"] = float(m.params[1])
    except Exception: out["cal_int"] = np.nan; out["cal_slope"] = np.nan
    if p.std() > 0:
        q = pd.qcut(p, 10, duplicates="drop"); g = pd.DataFrame(dict(y=y, p=p, q=q)).groupby("q", observed=True).agg(y=("y", "mean"), p=("p", "mean"), n=("y", "size"))
        out["ece"] = float(100 * (np.abs(g.y - g.p) * g.n).sum() / g.n.sum())
    else: out["ece"] = float(100 * abs(y.mean() - p.mean()))
    return out
