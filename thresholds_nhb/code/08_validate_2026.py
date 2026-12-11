# 08_validate_2026.py: the only script that reads records dated on or after 1 August 2026. It checks the hash of the frozen
# predictions, builds the outcomes of the 2026 cohorts with the rules of the earlier reforms and scores the frozen predictions
# with the metrics and tests listed in docs/prediction_protocol.md. No model is refitted or recalibrated here.
exec(open("thresholds_nhb/code/00_config.py").read())
UNBLIND = True
exec(open("thresholds_nhb/code/nhb_lib.py").read())
exec(open("thresholds_nhb/code/pred_lib.py").read())
import json, hashlib, warnings; warnings.filterwarnings("ignore")
fz = json.load(open(os.path.join(LOG, "freeze.json")))
h = hashlib.sha256(open(os.path.join(DATA, "pred_2026_frozen.csv"), "rb").read()).hexdigest()
assert h == fz["sha256"]["data/pred_2026_frozen.csv"], "frozen predictions changed after the freeze"
F = pd.read_csv(os.path.join(DATA, "pred_2026_frozen.csv")); bz = np.load(os.path.join(DATA, "pred_2026_boot.npz"), allow_pickle=True)
assert (bz["pid"] == F.pid.values).all()
sel = fz["selected"]; perf = load_perf(); print("records from the switch onwards now available:", int((perf.date >= BLIND_FROM).sum()))

# ---------------- outcomes of the 2026 cohorts ----------------
out = []
for fed, S in REFORMS["R26"]["switch"].items():
    a = build_cohort(perf, fed, S, "S25", "S26", "real", tag=f"{fed}_R26"); f0 = load_ep(f"{fed}_R26_features")
    assert len(a) == len(f0) and (a.pid.values == f0.pid.values).all() and np.allclose(a.w0.values, f0.w0.values), "cohort differs from the frozen feature table"
    a = add_outcomes(a, perf, H_DAYS); a.to_csv(os.path.join(DATA, "ep", f"{fed}_R26.csv.gz"), index=False)
    panel(a, perf).to_csv(os.path.join(DATA, "panel", f"{fed}_R26.csv.gz"), index=False); out.append(a)
A = add_targets(prep(pd.concat(out, ignore_index=True)))
V = F.merge(A[["pid", "returned", "w1", "w1_first", "n_post", "dmass", "down_first", "first_post"] + TARGETS + ["dLc", "dUc", "female", "lw0", "lnb", "lvl_miss", "lvl", "lvl2", "lw0_f", "edge"]], on="pid", how="left", validate="one_to_one", suffixes=("", "_y"))
V.to_csv(os.path.join(DATA, "validation_2026.csv.gz"), index=False)
R = V[V.returned == 1].reset_index(drop=True); ridx = np.where(V.returned.values == 1)[0]
cohort = V.groupby("fed").agg(interior=("pid", "size"), returners=("returned", "sum"), new_lo=("new_lo", "mean")).assign(return_pct=lambda d: 100 * d.returners / d.interior)
cohort["first_new_scale"] = A[A.returned == 1].groupby("fed").first_post.min().astype(str); cohort["last"] = perf[perf.date >= BLIND_FROM].groupby("fed").date.max().astype(str)
cohort.to_csv(os.path.join(TAB, "v0_cohorts_2026.csv")); print(cohort.round(2).to_string())

# ---------------- V1: metrics of every frozen model ----------------
SCOPES = [("all federations", lambda d: d.fed.notna())] + [(f, (lambda f: lambda d: d.fed == f)(f)) for f in ["US", "IWF", "AUS", "UK", "CH", "IRE"]] + \
         [("seen federations", lambda d: d.fed.isin(["US", "IWF", "AUS", "UK"])), ("unseen federations (CH, IRE)", lambda d: d.fed.isin(["CH", "IRE"]))]
rows = []
for y in TARGETS:
    flag = "new_" + SIDE[y]
    for sc, f in SCOPES + [("limit new", lambda d: d[flag] == 1), ("limit unchanged", lambda d: d[flag] == 0)]:
        d = R[f(R)]
        if len(d) < 30 or d[y].nunique() < 2: continue
        for m in MODELS + ["selected"]:
            rows.append(dict(target=y, scope=sc, model=m, selected_class=sel[y], **metrics(d[y].values, d[f"p_{y}|{m}"].values)))
v1 = pd.DataFrame(rows)
for b in ["base rate", "no response"]:
    ref = v1[v1.model == b].set_index(["target", "scope"]).brier; v1["bss_" + b.replace(" ", "_")] = 1 - v1.brier / v1.set_index(["target", "scope"]).index.map(ref).values
v1.to_csv(os.path.join(TAB, "v1_metrics.csv"), index=False)
show = v1[(v1.scope == "all federations")].pivot_table(index="target", columns="model", values="brier").reindex(columns=MODELS + ["selected"]).reindex(TARGETS)
print("Brier, pooled:"); print(show.round(4).to_string())
for v in ["logloss", "auc", "citl", "cal_slope"]:
    print(v); print(v1[(v1.scope == "all federations")].pivot_table(index="target", columns="model", values=v).reindex(columns=MODELS + ["selected"]).reindex(TARGETS).round(3).to_string())
print(v1[(v1.target == "down") & (v1.model == "selected")][["scope", "n", "rate", "pred", "citl", "brier", "logloss", "auc", "cal_slope", "ece", "bss_base_rate", "bss_no_response"]].round(3).to_string(index=False))

# bootstrap intervals for the skill of the selected model (athlete level, 2,000 draws)
rng = np.random.default_rng(11); n = len(R); draws = rng.integers(0, n, (2000, n)); rows = []
for y in TARGETS:
    yy = R[y].values; ps = R[f"p_{y}|selected"].values
    def bs(p, idx): return ((p[idx] - yy[idx]) ** 2).mean(1)
    b_sel = bs(ps, draws)
    for m in ["base rate", "no response", "distance only", "gradient boosting", "behavioural logit", "spline logit"]:
        b_ref = bs(R[f"p_{y}|{m}"].values, draws); diff = b_ref - b_sel; skill = 1 - b_sel / b_ref
        rows.append(dict(target=y, against=m, brier_selected=float(((ps - yy) ** 2).mean()), brier_reference=float(((R[f"p_{y}|{m}"].values - yy) ** 2).mean()),
                         skill=float(1 - ((ps - yy) ** 2).mean() / ((R[f"p_{y}|{m}"].values - yy) ** 2).mean()), skill_lo=float(np.quantile(skill, .025)), skill_hi=float(np.quantile(skill, .975)),
                         p_one_sided=float((diff <= 0).mean())))
v1b = pd.DataFrame(rows); v1b.to_csv(os.path.join(TAB, "v1_skill.csv"), index=False); print(v1b.round(4).to_string(index=False))
# intervals of the headline metrics of the primary target
yy = R["down"].values; ps = R["p_down|selected"].values; st = []
for i in range(1000):
    idx = draws[i]; m = metrics(yy[idx], ps[idx]); st.append([m["auc"], m["citl"], m["cal_slope"], m["brier"], m["logloss"]])
st = np.array(st); ci = pd.DataFrame(dict(metric=["auc", "citl", "cal_slope", "brier", "logloss"], lo=np.quantile(st, .025, 0), hi=np.quantile(st, .975, 0)))
ci["est"] = [metrics(yy, ps)[k] for k in ci.metric]; ci.to_csv(os.path.join(TAB, "v1_primary_ci.csv"), index=False); print(ci.round(4).to_string(index=False))

# ---------------- V2: calibration and aggregate accuracy ----------------
rows = []
for y in TARGETS:
    for m in ["selected", "no response", "base rate", "distance only", "gradient boosting", "behavioural logit"]:
        p = R[f"p_{y}|{m}"].values
        if p.std() == 0: continue
        q = pd.qcut(p, 10, duplicates="drop"); g = pd.DataFrame(dict(y=R[y].values, p=p, q=q)).groupby("q", observed=True).agg(obs=("y", "mean"), pred=("p", "mean"), n=("y", "size")).reset_index(drop=True)
        g["se"] = np.sqrt(g.obs * (1 - g.obs) / g.n); rows.append(g.assign(target=y, model=m, decile=np.arange(len(g)) + 1))
v2 = pd.concat(rows); v2.to_csv(os.path.join(TAB, "v2_calibration.csv"), index=False)
def pi(mask, y, B=bz):
    """95% prediction interval of the rate of a group: bootstrap refits of the selected model and binomial sampling."""
    P = B[y][ridx][mask]; r2 = np.random.default_rng(5); sims = []
    for b in range(P.shape[1]):
        sims.append(r2.binomial(1, np.tile(P[:, b], (20, 1))).mean(1))
    s = np.concatenate(sims); return float(np.quantile(s, .025)), float(np.quantile(s, .975))
rows = []
for y in TARGETS:
    dist = "dL" if SIDE[y] == "lo" else "dU"; flag = "new_" + SIDE[y]; b = pd.cut(R[dist], BINS, right=False, labels=BLAB).astype(object)
    groups = [("distance bin, limit new", f"{g}", ((b == g) & (R[flag] == 1)).values) for g in BLAB] + [("distance bin, limit unchanged", f"{g}", ((b == g) & (R[flag] == 0)).values) for g in BLAB]
    groups += [("federation", f, (R.fed == f).values) for f in ["US", "IWF", "AUS", "UK", "CH", "IRE"]] + [("pooled", "all", np.ones(len(R), bool))]
    groups += [("class", f"{s} {int(lo)}-{int(up)}", ((R.sex == s) & (R.L_lo == lo) & (R.L_up == up)).values) for (s, lo, up), _ in R.groupby(["sex", "L_lo", "L_up"])]
    for kind, g, m in groups:
        if m.sum() < 20: continue
        lo, hi = pi(m, y); d = R[m]
        rows.append(dict(target=y, kind=kind, group=g, n=int(m.sum()), observed=100 * d[y].mean(), predicted=100 * d[f"p_{y}|selected"].mean(), pi_lo=100 * lo, pi_hi=100 * hi,
                         no_response=100 * d[f"p_{y}|no response"].mean(), base_rate=100 * d[f"p_{y}|base rate"].mean(), gb=100 * d[f"p_{y}|gradient boosting"].mean(), logit=100 * d[f"p_{y}|behavioural logit"].mean()))
v3 = pd.DataFrame(rows); v3["covered"] = (v3.observed >= v3.pi_lo) & (v3.observed <= v3.pi_hi); v3["abs_err"] = (v3.observed - v3.predicted).abs(); v3["abs_err_nr"] = (v3.observed - v3.no_response).abs()
v3.to_csv(os.path.join(TAB, "v3_aggregates.csv"), index=False)
print(v3[v3.kind.isin(["pooled", "federation"])][["target", "group", "n", "observed", "predicted", "pi_lo", "pi_hi", "no_response", "covered"]].round(1).to_string(index=False))
print(v3[(v3.target == "down") & v3.kind.str.startswith("distance")][["kind", "group", "n", "observed", "predicted", "pi_lo", "pi_hi", "no_response", "covered"]].round(1).to_string(index=False))
agg = v3.groupby(["target", "kind"]).apply(lambda g: pd.Series(dict(groups=len(g), mae=np.average(g.abs_err, weights=g.n), mae_no_response=np.average(g.abs_err_nr, weights=g.n), coverage=100 * g.covered.mean()))).reset_index()
agg.to_csv(os.path.join(TAB, "v3_aggregate_summary.csv"), index=False); print(agg.round(2).to_string(index=False))

# distribution across the classes of the new scale: predicted from down and up_class, against the static benchmark
rows = []
for (fed_scope, mf) in [("all federations", np.ones(len(R), bool))] + [(f, (R.fed == f).values) for f in ["US", "IWF", "AUS", "UK"]]:
    for s in ("M", "F"):
        d = R[mf & (R.sex == s).values]; lims = SCALES["S26"][s]
        if len(d) < 50: continue
        k0 = np.searchsorted(lims, d.w0.values, side="left"); k1 = np.searchsorted(lims, d.w1.values, side="left"); K = len(lims) + 1
        obs = np.bincount(k1, minlength=K) / len(d); stat = np.bincount(k0, minlength=K) / len(d)
        for m in ["selected", "no response"]:
            pd_, pu = d[f"p_down|{m}"].values, d[f"p_up_class|{m}"].values; pred = np.zeros(K)
            np.add.at(pred, np.clip(k0 - 1, 0, K - 1), pd_); np.add.at(pred, np.clip(k0 + 1, 0, K - 1), pu); np.add.at(pred, k0, 1 - pd_ - pu); pred /= len(d)
            rows.append(dict(scope=fed_scope, sex=s, model=m, n=len(d), tvd_model=50 * np.abs(pred - obs).sum(), tvd_static=50 * np.abs(stat - obs).sum()))
v4 = pd.DataFrame(rows); v4.to_csv(os.path.join(TAB, "v4_class_distribution.csv"), index=False); print(v4.round(2).to_string(index=False))

# ---------------- V5: confirmatory tests ----------------
tests = []
s1 = v1b[(v1b.target == "down") & v1b.against.isin(["base rate", "no response"])]
for _, r_ in s1.iterrows(): tests.append(dict(test="1 skill", item=f"Brier of the selected model below {r_.against}", estimate=r_.skill, lo=r_.skill_lo, hi=r_.skill_hi, p=r_.p_one_sided, passed=bool(r_.p_one_sided < 0.05)))
c = ci.set_index("metric")
tests.append(dict(test="2 calibration", item="observed minus predicted, points (tolerance 5)", estimate=c.est["citl"], lo=c.lo["citl"], hi=c.hi["citl"], passed=bool(abs(c.est["citl"]) <= 5)))
tests.append(dict(test="2 calibration", item="calibration slope (tolerance 0.7 to 1.3)", estimate=c.est["cal_slope"], lo=c.lo["cal_slope"], hi=c.hi["cal_slope"], passed=bool(0.7 <= c.est["cal_slope"] <= 1.3)))
near = R[R.dL < 3].copy(); near["D"] = near.new_lo.astype(int); XB = COV + ["dL", "dU"]
for f in ["IWF", "AUS", "UK", "CH", "IRE"]: near["fd_" + f] = (near.fed == f).astype(float)
FD = ["fd_" + f for f in ["IWF", "AUS", "UK", "CH", "IRE"]]
res = aipw_att(near, "down", XB + FD)
tests.append(dict(test="3 new against unchanged", item="adjusted difference in moving down, within 3% (points)", estimate=100 * res["est"], lo=100 * (res["est"] - 1.96 * res["se"]), hi=100 * (res["est"] + 1.96 * res["se"]),
                  p=float(stats.norm.sf(res["est"] / res["se"])), passed=bool(res["est"] / res["se"] > 1.645), note=f"new {100 * res['y1']:.1f}% (n={res['n1']}), unchanged {100 * res['y0']:.1f}% (n={res['n0']}); effective comparison n {res['ess0']:.0f}"))
# The limits kept in 2026 lie in other classes than the limits that moved, so body mass barely overlaps between the two groups.
# Two variants written before the outcomes were read: the raw difference and the adjustment without the body-mass terms.
y1 = near[near.D == 1].down; y0 = near[near.D == 0].down; dd = y1.mean() - y0.mean(); sd = np.sqrt(y1.var() / len(y1) + y0.var() / len(y0))
tests.append(dict(test="3 new against unchanged", item="variant: unadjusted difference (points)", estimate=100 * dd, lo=100 * (dd - 1.96 * sd), hi=100 * (dd + 1.96 * sd), p=float(stats.norm.sf(dd / sd)), passed=bool(dd / sd > 1.645)))
r2 = aipw_att(near, "down", [c for c in XB if c not in ("lw0", "lw0_f")] + FD)
tests.append(dict(test="3 new against unchanged", item="variant: adjusted without body-mass terms (points)", estimate=100 * r2["est"], lo=100 * (r2["est"] - 1.96 * r2["se"]), hi=100 * (r2["est"] + 1.96 * r2["se"]),
                  p=float(stats.norm.sf(r2["est"] / r2["se"])), passed=bool(r2["est"] / r2["se"] > 1.645), note=f"effective comparison n {r2['ess0']:.0f}"))
un = (R.dL < 3) & (R.new_lo == 0); lo_, hi_ = pi(un.values, "down")
tests.append(dict(test="3 new against unchanged", item="unchanged limit, within 3%: observed rate against the prediction interval", estimate=100 * R[un].down.mean(), lo=100 * lo_, hi=100 * hi_, passed=bool(lo_ <= R[un].down.mean() <= hi_),
                  note=f"predicted {100 * R[un]['p_down|selected'].mean():.1f}%, n={int(un.sum())}"))
nw = R[R.new_lo == 1]; m_ = sm.Logit(nw.down.values, sm.add_constant(nw.dL.values)).fit(disp=0)
tests.append(dict(test="4 distance decay", item="logistic slope of moving down on distance (new lower limit)", estimate=float(m_.params[1]), lo=float(m_.conf_int()[1][0]), hi=float(m_.conf_int()[1][1]), p=float(m_.pvalues[1]), passed=bool(m_.params[1] < 0 and m_.pvalues[1] < 0.05)))
def under(w, sex, lims):
    o = np.zeros(len(w), bool)
    for s in ("M", "F"):
        for L in lims[s]: o |= (sex == s) & (L - w >= 0) & (L - w <= 1)
    return o
NEW_ONLY = {s: [l for l in SCALES["S26"][s] if l not in SCALES["S25"][s]] for s in ("M", "F")}; OLD_ONLY = {s: [l for l in SCALES["S25"][s] if l not in SCALES["S26"][s]] for s in ("M", "F")}
for nm, lims in [("limits only in the 2026 scale", NEW_ONLY), ("limits only in the outgoing scale", OLD_ONLY)]:
    b0 = under(R.w0.values, R.sex.values, lims).astype(float); b1 = under(R.w1.values, R.sex.values, lims).astype(float); dlt = b1 - b0; se = dlt.std(ddof=1) / np.sqrt(len(dlt))
    tests.append(dict(test="5 relocation of bunching", item=f"share within 1 kg under {nm}: follow-up minus baseline (points)", estimate=100 * dlt.mean(), lo=100 * (dlt.mean() - 1.96 * se), hi=100 * (dlt.mean() + 1.96 * se),
                      p=float(2 * stats.norm.sf(abs(dlt.mean() / se))), passed=bool((dlt.mean() > 0) if "2026" in nm else (dlt.mean() < 0)) and abs(dlt.mean() / se) > 1.96, note=f"baseline {100 * b0.mean():.1f}%, follow-up {100 * b1.mean():.1f}%"))
v5 = pd.DataFrame(tests); v5.to_csv(os.path.join(TAB, "v5_confirmatory.csv"), index=False); print(v5.round(3).to_string(index=False))
rates = R.assign(bin=pd.cut(R.dL, BINS, right=False, labels=BLAB).astype(object), status=np.where(R.new_lo == 1, "new", "unchanged")).groupby(["status", "bin"]).agg(n=("down", "size"), down=("down", "mean"), pred=("p_down|selected", "mean"), nr=("p_down|no response", "mean")).reset_index()
rates[["down", "pred", "nr"]] *= 100; rates.to_csv(os.path.join(TAB, "v5_rates_by_distance.csv"), index=False); print(rates.round(1).to_string(index=False))

# ---------------- V6: the 2026 reform against the cohort two years earlier (same estimator as 2018 and 2025; exploratory) ----------------
rows = []
OKF = [f for f in ["US", "IWF", "AUS", "UK"] if (load_ep(f"{f}_P2024_S26").returned == 1).sum() >= 100 and (load_ep(f"{f}_R26").returned == 1).sum() >= 100]   # federations with both cohorts
print("federations in the 2026 cohort comparison:", OKF)
for scope, feds in [("all", OKF)] + [(f, [f]) for f in OKF]:
    a = pd.concat([pd.concat([load_ep(f"{f}_R26").assign(D=1), load_ep(f"{f}_P2024_S26").assign(D=0)]) for f in feds], ignore_index=True)
    a = prep(a); a = a[(a.returned == 1) & (a.new_lo == 1) & ~((a.sex == "F") & (a.L_lo == 49))]            # 49 kg was a limit of the 2018 scale in force in 2024
    for f in feds[1:]: a["fd_" + f] = (a.fed == f).astype(float)
    for g, m in [("near (<3%)", a.dL < 3), ("middle (3-5%)", (a.dL >= 3) & (a.dL < 5)), ("far (5%+)", a.dL >= 5)]:
        d = a[m]
        if (d.D == 1).sum() < 25 or (d.D == 0).sum() < 25: continue
        r_ = aipw_att(d, "down", XB + ["fd_" + f for f in feds[1:]]); rows.append(dict(scope=scope, group=g, est=100 * r_["est"], se=100 * r_["se"], y1=100 * r_["y1"], cf=100 * r_["cf"], n1=r_["n1"], n0=r_["n0"]))
v6 = pd.DataFrame(rows); v6.to_csv(os.path.join(TAB, "v6_causal_2026.csv"), index=False); print(v6.round(2).to_string(index=False))
# speed and reorganisation in 2026 (exploratory)
ex = dict(returners=len(R), down_first_near_new=100 * R[(R.dL < 3) & (R.new_lo == 1)].down_first.mean(), down_near_new=100 * R[(R.dL < 3) & (R.new_lo == 1)].down.mean(),
          mean_dmass=R.dmass.mean(), sd_dmass=R.dmass.std(), loss2=100 * R.loss2.mean(), gain2=100 * R.gain2.mean(), mean_abs=R.dmass.abs().mean())
json.dump(ex, open(os.path.join(LOG, "validation_extra.json"), "w"), indent=1); print(ex)
