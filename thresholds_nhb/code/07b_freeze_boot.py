# 07b_freeze_boot.py: bootstrap refits of the selected model of each target (athlete clusters), for prediction intervals.
# Run before any outcome of 2026 is read; the library withholds records dated on or after 1 August 2026.
exec(open("thresholds_nhb/code/00_config.py").read())
exec(open("thresholds_nhb/code/nhb_lib.py").read())
exec(open("thresholds_nhb/code/pred_lib.py").read())
import json, hashlib, warnings; warnings.filterwarnings("ignore")
assert not globals().get("UNBLIND", False)
B = 100
D = load_training(); sel = json.load(open(os.path.join(LOG, "model_selection.json")))
T = pd.concat([prep(load_ep(f"{f}_R26_features")) for f in REFORMS["R26"]["switch"]], ignore_index=True)
frozen = pd.read_csv(os.path.join(DATA, "pred_2026_frozen.csv")); assert (frozen.pid.values == T.pid.values).all()
rng = np.random.default_rng(2026); cl = pd.factorize(D.xid)[0]; G = cl.max() + 1; idx_by = pd.Series(np.arange(len(D))).groupby(cl).apply(lambda s: s.values)
boot = {y: np.zeros((len(T), B), np.float32) for y in TARGETS}
for b in range(B):
    draw = rng.integers(0, G, G); rows = np.concatenate(idx_by.values[draw]); Db = D.iloc[rows]
    for y in TARGETS: boot[y][:, b] = np.clip(fit_model(sel[y]["selected"], Db, y)(T), 1e-4, 1 - 1e-4)
    if b % 10 == 9: print("bootstrap refit", b + 1, flush=True)
np.savez_compressed(os.path.join(DATA, "pred_2026_boot.npz"), pid=T.pid.values.astype(str), **boot)
fz = json.load(open(os.path.join(LOG, "freeze.json")))
fz["bootstrap_refits"] = B; fz["sha256"]["data/pred_2026_boot.npz (arrays)"] = hashlib.sha256(b"".join(boot[y].tobytes() for y in TARGETS)).hexdigest()
json.dump(fz, open(os.path.join(LOG, "freeze.json"), "w"), indent=1); print(fz["sha256"]["data/pred_2026_boot.npz (arrays)"])
