# 07_freeze.py: trains every model class on the 2018 and 2025 reforms and on stable years, writes the predictions for the
# athletes of the 2026 cohorts from their baseline features, and records hashes. Run BEFORE any outcome of 2026 is read:
# the library withholds records dated on or after 1 August 2026 (UNBLIND is not set here).
exec(open("thresholds_nhb/code/00_config.py").read())
exec(open("thresholds_nhb/code/nhb_lib.py").read())
exec(open("thresholds_nhb/code/pred_lib.py").read())
import json, hashlib, warnings, datetime; warnings.filterwarnings("ignore")
assert not globals().get("UNBLIND", False)

D = load_training(); sel = json.load(open(os.path.join(LOG, "model_selection.json")))
T = pd.concat([prep(load_ep(f"{f}_R26_features")) for f in REFORMS["R26"]["switch"]], ignore_index=True)
assert not any(c in T.columns for c in ["w1", "returned", "n_post", "dmass", "down"]), "outcome columns in the 2026 feature tables"
keep = ["pid", "xid", "fed", "sex", "w0", "n_base", "L_lo", "L_up", "old_lo", "old_up", "new_lo", "new_up", "dL", "dU", "kg_below_old", "bunched_old", "lvl", "masters", "junior"]
out = T[keep].copy(); comp = comparison_for(D)
for y in TARGETS:
    for m in MODELS:
        f = fit_model(m, D, y, comp if m == "no response" else None); out[f"p_{y}|{m}"] = np.clip(f(T), 1e-4, 1 - 1e-4).round(6)
    out[f"p_{y}|selected"] = out[f"p_{y}|{sel[y]['selected']}"]
out.to_csv(os.path.join(DATA, "pred_2026_frozen.csv"), index=False)

def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()
files = ["data/pred_2026_frozen.csv", "code/pred_lib.py", "code/nhb_lib.py", "code/00_config.py", "code/02_episodes.py", "code/06_predict_dev.py", "code/07_freeze.py",
         "logs/model_selection.json", "tables/p1_development.csv", "data/perf.csv.gz"]
H = {f: (sha256_file(os.path.join(P, f), 64) if f.endswith(".gz") else sha(os.path.join(P, f))) for f in files}
meta = dict(frozen_at_utc=datetime.datetime.utcnow().isoformat(timespec="seconds") + "Z", openweightlifting_commit=OWL_COMMIT, blind_from=BLIND_FROM,
            athletes_2026=int(len(T)), by_federation=T.fed.value_counts().to_dict(), training_rows=int(len(D)), training_by_regime=D.regime.value_counts().to_dict(),
            selected={y: sel[y]["selected"] for y in TARGETS}, sha256=H,
            mean_prediction_selected={y: float(out[f"p_{y}|selected"].mean()) for y in TARGETS})
json.dump(meta, open(os.path.join(LOG, "freeze.json"), "w"), indent=1)
print(json.dumps(meta, indent=1))
# description of the frozen predictions (features only; no outcome exists in this session)
g = out.assign(regime=np.where(out.new_lo == 1, "lower limit new", "lower limit unchanged"), near=np.where(out.dL < 3, "within 3%", np.where(out.dL < 5, "3-5%", "5%+")))
print((100 * g.groupby(["regime", "near"])["p_down|selected"].agg(["mean", "size"])).round(1).assign(size=lambda x: (x["size"] / 100).astype(int)).to_string())
print((100 * g.groupby("fed")[[f"p_{y}|selected" for y in TARGETS]].mean()).round(1).to_string())
