# h08_prediction.py: additional, exploratory analyses of the out-of-sample validation on the held-out 2026 reform. The frozen
# protocol, predictions and results are not modified; every model here is refitted with the frozen code and hyperparameters.
#   (1) training data rebuilt after removing every record dated from 1 August 2026 BEFORE the cleaning rules run (in the frozen run
#       the cleaning saw the whole series and the records were withheld afterwards)
#   (2) training data with the 2025 weigh-ins on the harmonised basis (and both changes together)
#   (3) simple benchmarks: distance-only logit (frozen class) and a lookup of training rates by limit status and distance band
#   (4) athletes absent from the training data and federations without training data
#   (5) an interval for the aggregate share that adds the error observed across earlier reforms (leave-one-reform-out and powerlifting)
# Outputs: harmonized/results/h08_*.csv
import os, json
exec(open("harmonized/code/common.py").read())
from scipy import stats
RC, RCH, HM = (os.path.join(WORK, x) for x in ("rc", "rc_h", "h_main"))

# ---------------- (1) cleaning on the records before 1 August 2026 only ----------------
if not os.path.exists(os.path.join(RC, "data", "perf.csv.gz")):
    g = frozen_env(RC)
    src = open(os.path.join(FROZEN, "code", "01_build.py")).read()
    start = src.index('owl["date"] = pd.to_datetime(owl["date"], errors="coerce")')
    body = src[start:].replace('owl["date"] = pd.to_datetime(owl["date"], errors="coerce")',
                               'owl["date"] = pd.to_datetime(owl["date"], errors="coerce")\nowl = owl[owl.date < pd.Timestamp(BLIND_FROM)].reset_index(drop=True)', 1)
    feds_line = next(l for l in src.splitlines() if l.startswith("FEDS = "))          # definitions used below the cut, taken from the frozen source
    pre = 'import glob\n' + feds_line + '\nowl = pd.read_csv(RAW, dtype=str, keep_default_na=False)\nlog = {}\n'
    exec(compile(pre + body, "01_build_truncated", "exec"), g)
    fz = pd.read_csv(os.path.join(FROZEN, "data", "perf.csv.gz"), parse_dates=["date"], low_memory=False); fz = fz[fz.date < pd.Timestamp("2026-08-01")]
    rc = pd.read_csv(os.path.join(RC, "data", "perf.csv.gz"), parse_dates=["date"], low_memory=False)
    k = ["pid", "date", "bw", "file"]; m = fz[k].merge(rc[k], how="outer", indicator=True)
    json.dump(dict(frozen_pre_switch=int(len(fz)), rebuilt=int(len(rc)), only_frozen=int((m._merge == "left_only").sum()), only_rebuilt=int((m._merge == "right_only").sum()),
                   athletes_differing=int(m[m._merge != "both"].pid.nunique())), open(os.path.join(RES, "h08_reclean_check.json"), "w"), indent=1)
    run_frozen("02_episodes.py", RC)
if not os.path.exists(os.path.join(RCH, "data", "perf.csv.gz")):
    os.makedirs(os.path.join(RCH, "data"), exist_ok=True)
    p = pd.read_csv(os.path.join(RC, "data", "perf.csv.gz"), parse_dates=["date"], low_memory=False)
    harmonize(p).to_csv(os.path.join(RCH, "data", "perf.csv.gz"), index=False, compression={"method": "gzip", "mtime": 0})
    run_frozen("02_episodes.py", RCH)
print(json.load(open(os.path.join(RES, "h08_reclean_check.json"))), flush=True)

# ---------------- (2) refit and predict ----------------
V = pd.read_csv(os.path.join(FROZEN, "data", "validation_2026.csv.gz"), low_memory=False)
sel = json.load(open(os.path.join(FROZEN, "logs", "model_selection.json"))); SELD = sel["down"]["selected"]
OUT = V[["pid", "xid", "fed", "returned", "down", "loss2", "at_lo", "up_class", "gain2", "at_up", "new_lo", "new_up", "dL"]].copy()
TRAIN_X = {}
def refit(work, tag, data=None):
    g = frozen_env(work)
    if data: g["DATA"] = data                                                     # read-only use of the frozen data
    exec(open(os.path.join(FROZEN, "code", "pred_lib.py")).read(), g)
    D = g["load_training"](); comp = g["comparison_for"](D); TRAIN_X[tag] = set(D.xid)
    T = pd.concat([g["prep"](g["load_ep"](f"{f}_R26_features")) for f in g["REFORMS"]["R26"]["switch"]], ignore_index=True)
    P = T[["pid"]].copy()
    for m in g["MODELS"]:
        P[f"{tag}|down|{m}"] = np.clip(g["fit_model"](m, D, "down", comp if m == "no response" else None)(T), 1e-4, 1 - 1e-4)
    for y in ["loss2", "at_lo", "up_class", "gain2", "at_up"]:
        m = sel[y]["selected"]; P[f"{tag}|{y}|selected"] = np.clip(g["fit_model"](m, D, y, comp if m == "no response" else None)(T), 1e-4, 1 - 1e-4)
    # lookup benchmark: training rate of the target by status of the lower limit and distance band (same bands as the frozen design)
    tb = pd.cut(T.dLc, g["BINS"], right=False, labels=g["BLAB"]).astype(str); db = pd.cut(D.dLc, g["BINS"], right=False, labels=g["BLAB"]).astype(str)
    rate = D.assign(b=db).groupby(["new_lo", "b"]).down.mean()
    P[f"{tag}|down|lookup by limit status and distance"] = np.clip([rate.get((nl, b), D.down.mean()) for nl, b in zip(T.new_lo, tb)], 1e-4, 1 - 1e-4)
    P[f"{tag}|n_train"] = len(D)
    return P
PRED = OUT.copy()
for work, tag in [(os.path.join(FROZEN), "frozen code, frozen data"), (RC, "cleaned before the switch"), (HM, "harmonised 2025"), (RCH, "cleaned before the switch + harmonised 2025")]:
    if work == FROZEN:                                    # refit on the frozen data: must reproduce the frozen predictions
        P = refit(os.path.join(WORK, "scratch_h08"), tag, data=os.path.join(FROZEN, "data"))
        F = pd.read_csv(os.path.join(FROZEN, "data", "pred_2026_frozen.csv")).set_index("pid")
        chk = {m: float(np.abs(P.set_index("pid")[f"{tag}|down|{m}"] - F[f"p_down|{m}"].reindex(P.pid).values).max()) for m in ["spline logit", "distance only", "no response", "base rate"]}
        json.dump(chk, open(os.path.join(RES, "h08_refit_reproduces_frozen.json"), "w"), indent=1); print("max |refit - frozen|:", chk, flush=True)
        PRED = PRED.merge(P, on="pid", how="left")
    else:
        PRED = PRED.merge(refit(work, tag), on="pid", how="left")
    print(tag, "done", flush=True)
g = frozen_env(os.path.join(WORK, "scratch_h08")); exec(open(os.path.join(FROZEN, "code", "pred_lib.py")).read(), g); metrics = g["metrics"]
R = PRED[PRED.returned == 1].reset_index(drop=True)
R["seen_athlete"] = R.xid.isin(TRAIN_X["frozen code, frozen data"]); R["unseen_fed"] = R.fed.isin(["CH", "IRE"])
SC = [("all returners", R.index == R.index), ("athletes absent from the training data", ~R.seen_athlete), ("athletes in the training data", R.seen_athlete),
      ("federations without training data (Switzerland, Ireland)", R.unseen_fed), ("federations with training data", ~R.unseen_fed),
      ("lower limit moved", R.new_lo == 1), ("lower limit kept", R.new_lo == 0)]
rows = []
for col in [c for c in R.columns if "|down|" in c]:
    tag, _, m = col.split("|")
    for sc, mask in SC:
        d = R[mask & R[col].notna()]
        if len(d) >= 30 and d.down.nunique() == 2: rows.append(dict(training=tag, model=m, scope=sc, **metrics(d.down.values, d[col].values)))
M = pd.DataFrame(rows)
for b in ["base rate", "no response"]:
    ref = M[M.model == b].set_index(["training", "scope"]).brier; M["bss_" + b.replace(" ", "_")] = 1 - M.brier / M.set_index(["training", "scope"]).index.map(ref).values
M.to_csv(os.path.join(RES, "h08_metrics_down.csv"), index=False)
rows = []
for col in [c for c in R.columns if c.endswith("|selected") and "|down|" not in c]:
    tag, y, _ = col.split("|"); d = R[R[col].notna()]
    if d[y].nunique() == 2: rows.append(dict(training=tag, target=y, **metrics(d[y].values, d[col].values)))
pd.DataFrame(rows).to_csv(os.path.join(RES, "h08_metrics_other.csv"), index=False)
pd.set_option("display.width", 250)
print(M[M.model.isin([SELD, "distance only", "lookup by limit status and distance", "no response", "base rate"]) & (M.scope == "all returners")][["training", "model", "n", "rate", "pred", "citl", "brier", "logloss", "auc", "cal_slope", "bss_base_rate", "bss_no_response"]].round(4).to_string(index=False))
print(M[(M.model == SELD) & (M.training == "frozen code, frozen data")][["scope", "n", "rate", "pred", "citl", "brier", "auc", "cal_slope", "bss_base_rate"]].round(3).to_string(index=False))

# ---------------- (5) reform-level error of the aggregate share ----------------
# Errors (observed minus predicted share, percentage points) of the selected model when a whole reform, a whole federation or the
# other sport is held out of training (frozen development and transport tables, read only). The model-based 95% prediction interval
# of the frozen protocol reflects sampling of athletes given the fitted model; the intervals below add the dispersion of these
# reform-level errors: pred +/- t(0.975, k-1) * sd(errors) * sqrt(1 + 1/k), with k the number of held-out units.
dev = pd.read_csv(os.path.join(FROZEN, "tables", "p1_development.csv")); tr = pd.read_csv(os.path.join(FROZEN, "tables", "pl4_transport.csv"))
e = dev[(dev.target == "down") & (dev.model == SELD)][["scheme", "n", "rate", "pred", "citl"]].rename(columns={"citl": "error"})
t = tr[(tr.target == "down") & (tr.model == SELD) & (tr.scope == "all") & (tr.horizon == 120)][["n", "rate", "pred", "citl"]].rename(columns={"citl": "error"})
t.insert(0, "scheme", "sport out: weightlifting models applied to powerlifting 2011")
E = pd.concat([e, t], ignore_index=True); E.to_csv(os.path.join(RES, "h08_reform_errors.csv"), index=False); print(E.round(2).to_string(index=False))
v1 = pd.read_csv(os.path.join(FROZEN, "tables", "v1_metrics.csv"))
p26 = v1[(v1.target == "down") & (v1.model == SELD) & (v1.scope == "all federations")].iloc[0]
rows = [dict(set="model-based (frozen protocol)", k=np.nan, sd=np.nan, pred=p26.pred, lo=np.nan, hi=np.nan, observed=p26.rate)]
for nm, m in [("reforms held out (2018, 2025) and powerlifting", E.scheme.str.startswith("reform out") | E.scheme.str.startswith("sport out")),
              ("federations held out", E.scheme.str.startswith("federation out")), ("all held-out units", E.scheme.notna())]:
    x = E[m].error.values; k = len(x); sd = x.std(ddof=1); h = stats.t.ppf(0.975, k - 1) * sd * np.sqrt(1 + 1 / k)
    rows.append(dict(set=nm, k=k, sd=sd, mean_error=x.mean(), max_abs_error=np.abs(x).max(), pred=p26.pred, lo=p26.pred - h, hi=p26.pred + h, observed=p26.rate))
I = pd.DataFrame(rows); I.to_csv(os.path.join(RES, "h08_reform_interval.csv"), index=False); print(I.round(2).to_string(index=False))
