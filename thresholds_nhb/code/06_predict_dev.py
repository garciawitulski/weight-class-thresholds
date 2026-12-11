# 06_predict_dev.py: development of the prediction model on the 2018 and 2025 reforms and on years with a stable scale.
# No record dated on or after 1 August 2026 is read (the library withholds them). The script compares model classes by
# leave-one-reform-out and leave-one-federation-out validation and writes the comparison that the frozen protocol cites.
exec(open("thresholds_nhb/code/00_config.py").read())
exec(open("thresholds_nhb/code/nhb_lib.py").read())
import json, warnings; warnings.filterwarnings("ignore")
from sklearn.preprocessing import SplineTransformer
from sklearn.metrics import roc_auc_score
exec(open("thresholds_nhb/code/pred_lib.py").read())

D = load_training()                                                # reform cohorts 2018 and 2025, stable-scale cohorts (returners, interior)
print(D.groupby(["regime", "era", "fed"]).size().unstack(fill_value=0).to_string())
print("outcome rates by regime (%):"); print((100 * D.groupby("regime")[TARGETS].mean()).round(1).to_string())

# ---------------- validation schemes ----------------
def schemes(D):
    out = []
    ref = D.regime == "reform"
    out.append(("reform out: train 2018, predict 2025", (D.era == "S98") | ((D.era == "R18")), ref & (D.era == "R25")))
    out.append(("reform out: train 2025, predict 2018", (D.era == "S18") | ((D.era == "R25")), ref & (D.era == "R18")))
    for f in ["US", "IWF", "AUS", "UK", "FFH"]:
        out.append((f"federation out: {f}", D.fed != f, ref & (D.fed == f)))
    return out

rows = []; preds = []
for name, tr, te in schemes(D):
    tr_d = D[tr]; te_d = D[te]
    for y in TARGETS:
        for mname in MODELS:
            p = fit_predict_model(mname, tr_d, te_d, y, D)
            rows.append(dict(scheme=name, target=y, model=mname, n_train=len(tr_d), n_test=len(te_d), **metrics(te_d[y].values, p)))
            if y == "down": preds.append(pd.DataFrame(dict(scheme=name, model=mname, pid=te_d.pid.values, fed=te_d.fed.values, era=te_d.era.values, dL=te_d.dL.values, y=te_d[y].values, p=p)))
dev = pd.DataFrame(rows); dev.to_csv(os.path.join(TAB, "p1_development.csv"), index=False)
pd.concat(preds).to_csv(os.path.join(DATA, "dev_predictions_down.csv.gz"), index=False)
pv = dev[dev.target == "down"].pivot_table(index="scheme", columns="model", values="logloss").reindex(columns=list(MODELS))
print("log-loss, primary target:"); print(pv.round(4).to_string())
print("Brier:"); print(dev[dev.target == "down"].pivot_table(index="scheme", columns="model", values="brier").reindex(columns=list(MODELS)).round(4).to_string())
print("AUC:"); print(dev[dev.target == "down"].pivot_table(index="scheme", columns="model", values="auc").reindex(columns=list(MODELS)).round(3).to_string())
print("calibration slope:"); print(dev[dev.target == "down"].pivot_table(index="scheme", columns="model", values="cal_slope").reindex(columns=list(MODELS)).round(2).to_string())
print("observed minus predicted (points):"); print(dev[dev.target == "down"].pivot_table(index="scheme", columns="model", values="citl").reindex(columns=list(MODELS)).round(1).to_string())
summ = dev.assign(kind=np.where(dev.scheme.str.startswith("reform out"), "leave one reform out", "leave one federation out")).groupby(["target", "kind", "model"])[["logloss", "brier", "auc", "cal_slope", "citl", "ece"]].mean().reset_index()
summ.to_csv(os.path.join(TAB, "p1_development_summary.csv"), index=False)
for k in ["leave one reform out", "leave one federation out"]:
    print(k, "log-loss"); print(summ[summ.kind == k].pivot_table(index="target", columns="model", values="logloss").reindex(columns=list(MODELS)).round(4).to_string())
# Selection rule (docs/prediction_protocol.md): for each target, the candidate with the lowest mean log-loss over the two
# leave-one-reform-out directions; a simpler candidate within 1% of the best is preferred (order of CANDIDATES).
sel = {}
for y in TARGETS:
    ll = summ[(summ.kind == "leave one reform out") & (summ.target == y)].set_index("model").logloss[CANDIDATES]
    best = ll.idxmin(); sel[y] = dict(selected=next(m for m in CANDIDATES if ll[m] <= ll[best] * 1.01), best=best, logloss={k: float(v) for k, v in ll.items()})
    print(y, {k: round(v, 4) for k, v in ll.items()}, "->", sel[y]["selected"])
json.dump(sel, open(os.path.join(LOG, "model_selection.json"), "w"), indent=1)
