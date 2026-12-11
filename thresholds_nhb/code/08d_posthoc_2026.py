# 08d_posthoc_2026.py: descriptions of the 2026 validation added after the internal review of the first draft. Everything here was computed AFTER the
# outcomes of 2026 had been read and is exploratory. The frozen predictions are used as they stand (data/validation_2026.csv.gz); the
# three simple profiles of block P1 are new fits that use training data only and were not part of the frozen protocol.
#   P1  harder benchmarks for the primary target: distance profiles applied to every limit regardless of whether it moved
#   P2  observed minus predicted by size and direction of the change of the limit
#   P3  calibration in subgroups (sex, division, number of baseline weigh-ins, athletes with and without rows in the training data)
#   P4  flow of athletes: with a frozen prediction, returners, events, by federation
#   P5  excess over the no-response benchmark by distance (diagnostic version of confirmatory test 4)
#   P6  calibration in development when a reform or a federation was left out
#   P7  intervals when competitions (federation by date of first follow-up competition) are resampled instead of athletes
exec(open("thresholds_nhb/code/00_config.py").read())
exec(open("thresholds_nhb/code/nhb_lib.py").read())
exec(open("thresholds_nhb/code/pred_lib.py").read())
import json, warnings; warnings.filterwarnings("ignore")
v = pd.read_csv(os.path.join(DATA, "validation_2026.csv.gz"), parse_dates=["first_post"]); r = v[v.returned == 1].reset_index(drop=True); OUT = {}
y = r.down.values.astype(float); SEL = "p_down|selected"

# ---------------- P1: harder benchmarks ----------------
tr = load_training()
def bins(d): d = np.clip(np.asarray(d, float), 0, 12); return np.column_stack([(d >= lo) & (d < hi) for lo, hi in zip(BINS[1:-1], BINS[2:])]).astype(float)
def profile(rows): m = LogisticRegression(C=1e4, max_iter=5000).fit(bins(rows.dL), rows.down.astype(int)); return m.predict_proba(bins(r.dL))[:, 1]
P = {"base rate": r["p_down|base rate"].values, "no response": r["p_down|no response"].values,
     "2025 profile applied to every limit": profile(tr[(tr.regime == "reform") & (tr.era == "R25")]),
     "2018 and 2025 profile applied to every limit": profile(tr[tr.regime == "reform"]),
     "profile of limits in force (stable years) applied to every limit": profile(tr[tr.regime == "stable"]),
     "distance only (frozen; separate profiles for moved and kept limits)": r["p_down|distance only"].values,
     "selected model (frozen)": r[SEL].values, "gradient boosting (frozen)": r["p_down|gradient boosting"].values}
SCOPES = [("all returners", np.ones(len(r), bool)), ("limit below moved", r.new_lo.values == 1), ("limit below kept", r.new_lo.values == 0),
          ("within 3% over a limit that moved", (r.new_lo.values == 1) & (r.dL.values < 3)), ("within 3% over a limit that was kept", (r.new_lo.values == 0) & (r.dL.values < 3))]
rows = []
for sc, m in SCOPES:
    for nm, p in P.items():
        k = metrics(y[m], p[m]); rows.append(dict(scope=sc, model=nm, n=int(m.sum()), observed=k["rate"], predicted=k["pred"], brier=k["brier"], auc=k["auc"], cal_slope=k["cal_slope"]))
x1 = pd.DataFrame(rows); b0 = x1[x1.model == "base rate"].set_index("scope").brier; x1["gain_share"] = np.nan
g_sel = (b0 - x1[x1.model == "selected model (frozen)"].set_index("scope").brier)
x1["gain_share"] = [100 * (b0[s] - b) / g_sel[s] if g_sel[s] > 0 else np.nan for s, b in zip(x1.scope, x1.brier)]      # share of the selected model's gain over the base rate
x1.to_csv(os.path.join(TAB, "x1_benchmarks_2026.csv"), index=False); pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 70); print(x1.round(4).to_string(index=False))

# ---------------- P2: observed minus predicted by change of the limit ----------------
def shift(sex, L): return float(L - SCALES["S25"][sex][SCALES["S26"][sex].index(L)])
r["shift"] = [shift(s, int(L)) for s, L in zip(r.sex, r.L_lo)]; rows = []
for grp, m in [("all distances", np.ones(len(r), bool)), ("within 3% over the limit", r.dL.values < 3)]:
    for sh, d in r[m].groupby("shift"):
        p = d.down.mean(); se = np.sqrt(p * (1 - p) / len(d)); rows.append(dict(group=grp, change_kg=sh, limits=", ".join(sorted(set(d.sex.map({"M": "men", "F": "women"}) + " " + d.L_lo.astype(int).astype(str)))), n=len(d), events=int(d.down.sum()),
                                                                           observed=100 * p, predicted=100 * d[SEL].mean(), obs_minus_pred=100 * (p - d[SEL].mean()), se=100 * se, women_pct=100 * (d.sex == "F").mean()))
x2 = pd.DataFrame(rows); x2.to_csv(os.path.join(TAB, "x2_error_by_shift_2026.csv"), index=False); print(x2.round(1).to_string(index=False))

# ---------------- P3: subgroups ----------------
seen = set(tr.xid); r["in_training"] = r.xid.isin(seen); rows = []
SUB = [("sex", "women", r.sex == "F"), ("sex", "men", r.sex == "M"), ("division", "open", (r.masters == 0) & (r.junior == 0)), ("division", "masters", r.masters == 1), ("division", "junior", r.junior == 1),
       ("baseline weigh-ins", "one", r.n_base == 1), ("baseline weigh-ins", "two or more", r.n_base >= 2), ("person in the training data", "yes", r.in_training), ("person in the training data", "no", ~r.in_training)]
for f in sorted(r.fed.unique()): SUB.append(("federation", FED_NAME[f], r.fed == f))
for kind, nm, m in SUB:
    m = np.asarray(m); k = metrics(y[m], r[SEL].values[m]); lp = np.log(r[SEL].values[m] / (1 - r[SEL].values[m]))
    try: fit = sm.Logit(y[m], sm.add_constant(lp)).fit(disp=0); lo, hi = fit.conf_int()[1]
    except Exception: lo = hi = np.nan
    rows.append(dict(subgroup=kind, level=nm, n=int(m.sum()), events=int(y[m].sum()), observed=k["rate"], predicted=k["pred"], obs_minus_pred=k["citl"], auc=k["auc"], cal_slope=k["cal_slope"], slope_lo=lo, slope_hi=hi, brier=k["brier"]))
x3 = pd.DataFrame(rows); x3.to_csv(os.path.join(TAB, "x3_subgroups_2026.csv"), index=False); print(x3.round(3).to_string(index=False))

# ---------------- P4: flow ----------------
rows = []
for f, g in v.groupby("fed"):
    rr = g[g.returned == 1]; rows.append(dict(federation=FED_NAME[f], with_prediction=len(g), returners=len(rr), return_pct=100 * len(rr) / len(g), events=int(rr.down.sum()), limit_moved=int((rr.new_lo == 1).sum()), limit_kept=int((rr.new_lo == 0).sum()),
                                              near_moved=int(((rr.new_lo == 1) & (rr.dL < 3)).sum()), near_kept=int(((rr.new_lo == 0) & (rr.dL < 3)).sum()), one_followup_pct=100 * (rr.n_post == 1).mean(), in_training_data="yes" if f in FEDS_SEEN else "no"))
x4 = pd.DataFrame(rows); tot = dict(federation="All", with_prediction=len(v), returners=len(r), return_pct=100 * len(r) / len(v), events=int(y.sum()), limit_moved=int((r.new_lo == 1).sum()), limit_kept=int((r.new_lo == 0).sum()),
                                    near_moved=int(((r.new_lo == 1) & (r.dL < 3)).sum()), near_kept=int(((r.new_lo == 0) & (r.dL < 3)).sum()), one_followup_pct=100 * (r.n_post == 1).mean(), in_training_data="")
x4 = pd.concat([x4, pd.DataFrame([tot])], ignore_index=True); x4.to_csv(os.path.join(TAB, "x4_flow_2026.csv"), index=False); print(x4.round(1).to_string(index=False))
OUT["mean_prediction_all_athletes"] = float(100 * v[SEL].mean()); OUT["one_baseline_weighin_pct"] = float(100 * (r.n_base == 1).mean()); OUT["persons_in_training_pct"] = float(100 * r.in_training.mean())

# ---------------- P5: excess over the no-response benchmark by distance ----------------
r["bin"] = pd.cut(r.dL, BINS, right=False, labels=BLAB).astype(object); rows = []
for st, nm in [(1, "limit below moved"), (0, "limit below kept")]:
    for b in BLAB:
        d = r[(r.new_lo == st) & (r.bin == b)]
        if len(d): p = d.down.mean(); rows.append(dict(status=nm, distance=b, n=len(d), observed=100 * p, no_response=100 * d["p_down|no response"].mean(), predicted=100 * d[SEL].mean(), excess=100 * (p - d["p_down|no response"].mean()), se=100 * np.sqrt(p * (1 - p) / len(d))))
x5 = pd.DataFrame(rows); x5.to_csv(os.path.join(TAB, "x5_excess_by_distance_2026.csv"), index=False); print(x5.round(1).to_string(index=False))

# ---------------- P6: calibration in development by left-out unit ----------------
dev = pd.read_csv(os.path.join(TAB, "p1_development.csv")); sel = json.load(open(os.path.join(LOG, "model_selection.json")))
d = dev[(dev.target == "down") & (dev.model == sel["down"]["selected"])]
x6 = d[["scheme", "n_train", "n", "rate", "pred", "citl", "brier", "auc", "cal_slope"]].copy(); x6.to_csv(os.path.join(TAB, "x6_development_calibration.csv"), index=False); print(x6.round(3).to_string(index=False))
lofo = x6[x6.scheme.str.contains("federation")].citl.values; loro = x6[x6.scheme.str.contains("reform")].citl.values
OUT["lofo_citl"] = [float(c) for c in lofo]; OUT["lofo_rms"] = float(np.sqrt((lofo ** 2).mean())); OUT["loro_citl"] = [float(c) for c in loro]

# ---------------- P7: resampling competitions ----------------
r["grp"] = r.fed + "|" + r.first_post.dt.strftime("%Y-%m-%d"); G = r.grp.values; ug = np.unique(G); idx = {g: np.where(G == g)[0] for g in ug}; rng = np.random.default_rng(11); B = 2000
ps = r[SEL].values; pn = r["p_down|no response"].values; pd_ = r["p_down|distance only"].values; pb = r["p_down|base rate"].values; draws = []
for _ in range(B):
    ii = np.concatenate([idx[g] for g in rng.choice(ug, len(ug))]); yy = y[ii]
    bs = ((ps[ii] - yy) ** 2).mean(); draws.append((100 * (yy.mean() - ps[ii].mean()), 1 - bs / ((pn[ii] - yy) ** 2).mean(), 1 - bs / ((pd_[ii] - yy) ** 2).mean(), 1 - bs / ((pb[ii] - yy) ** 2).mean()))
dr = np.array(draws); rows = []
for j, nm in enumerate(["observed minus predicted (points)", "skill against no response", "skill against distance only", "skill against the base rate"]):
    rows.append(dict(quantity=nm, lo=np.quantile(dr[:, j], .025), hi=np.quantile(dr[:, j], .975)))
x7 = pd.DataFrame(rows).assign(groups=len(ug), draws=B); x7.to_csv(os.path.join(TAB, "x7_competition_bootstrap_2026.csv"), index=False); print(x7.round(3).to_string(index=False))
json.dump(OUT, open(os.path.join(LOG, "posthoc_2026.json"), "w"), indent=1)
