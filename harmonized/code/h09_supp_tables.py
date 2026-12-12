# h09_supp_tables.py: regenerates the supplementary tables of the frozen project on the harmonised records.
#   1. result tables and logs that the harmonisation does not touch are copied from the frozen project when absent from the run
#   2. 08_validate_2026.py and 08d_posthoc_2026.py run unchanged on the harmonised records: the frozen predictions are scored
#      again (the 2026 cohorts are on the same basis in both versions, so the metrics must be identical) and the exploratory
#      comparison of the 2026 reform with the cohort built two years earlier, whose records fall under the 2023 rule, is recomputed
#   3. the generators 16_tables.py and 16c_tables_ext.py run unchanged and write harmonized/work/h_main/tables/tex/*.tex
import os, shutil, glob, json
exec(open("harmonized/code/common.py").read())
W0 = os.path.join(WORK, "h_main")
for f in ["pred_2026_frozen.csv", "pred_2026_boot.npz", "dev_predictions_down.csv.gz"]:
    if not os.path.exists(os.path.join(W0, "data", f)): shutil.copy(os.path.join(FROZEN, "data", f), os.path.join(W0, "data", f))
copied = []
for pat, sub in [("tables/*.csv", "tables"), ("logs/*.json", "logs")]:
    for f in glob.glob(os.path.join(FROZEN, pat)):
        dst = os.path.join(W0, sub, os.path.basename(f))
        if not os.path.exists(dst): shutil.copy(f, dst); copied.append(os.path.basename(f))
print("copied from the frozen project:", sorted(copied))
v1_frozen = pd.read_csv(os.path.join(FROZEN, "tables", "v1_metrics.csv"))
for s in ["08_validate_2026.py", "08d_posthoc_2026.py"]: run_frozen(s, W0, unblind=True); print(s, "done", flush=True)
v1 = pd.read_csv(os.path.join(W0, "tables", "v1_metrics.csv"))
m = v1.merge(v1_frozen, on=["target", "scope", "model"], suffixes=("", "_f"))
chk = dict(rows=len(m), max_abs_brier_diff=float((m.brier - m.brier_f).abs().max()), max_abs_rate_diff=float((m.rate - m.rate_f).abs().max()))
json.dump(chk, open(os.path.join(RES, "h09_validation_identical.json"), "w"), indent=1); print(chk)
for s in ["16_tables.py", "16c_tables_ext.py"]: run_frozen(s, W0); print(s, "done", flush=True)
