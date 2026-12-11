# 12_powerlifting_transport.py: the models trained on weightlifting (2018, 2025, stable years) applied, without refitting or
# recalibration, to the powerlifting reform of 2011. Features are computed inside the powerlifting data with the same rules; the
# absolute level is standardised within powerlifting, because totals of the two sports are on different scales.
exec(open("thresholds_nhb/code/00_config.py").read())
SCALES["IPFold"] = {"M": [52, 56, 60, 67.5, 75, 82.5, 90, 100, 110, 125], "F": [44, 48, 52, 56, 60, 67.5, 75, 82.5, 90]}
SCALES["IPFnew"] = {"M": [59, 66, 74, 83, 93, 105, 120], "F": [47, 52, 57, 63, 72, 84]}
exec(open("thresholds_nhb/code/nhb_lib.py").read())
exec(open("thresholds_nhb/code/pred_lib.py").read())
import json, warnings; warnings.filterwarnings("ignore")
PL = os.path.join(DATA, "pl")
_add_abs_wl = add_abs
def add_abs(a, coef):                                               # absolute level standardised within the sport when the table carries it
    if "abs_domain" in a.columns: a = a.copy(); a["abs"] = a["abs_domain"]; return a
    return _add_abs_wl(a, coef)

D = load_training(); sel = json.load(open(os.path.join(LOG, "model_selection.json"))); comp = comparison_for(D)
fitted = {(y, m): fit_model(m, D, y, comp if m == "no response" else None) for y in TARGETS for m in MODELS}

def lp(i): return pd.read_csv(os.path.join(PL, "ep", i + ".csv.gz"), parse_dates=["switch"], low_memory=False)
def prep_pl(a):
    a = prep(a.assign(old="IPFold")); a["intl"] = a.intl_base.values                        # international: any international meet in the baseline year
    c = fit_abslvl(a); a = _add_abs_wl(a, c); a["abs_domain"] = a["abs"]; return a
rows = []; cal = []; agg = []
for H in (120, 365):
    T = add_targets(prep_pl(lp(f"PL_IPF11_R2011_h{H}")).query("returned == 1").reset_index(drop=True))
    C = add_targets(prep_pl(lp(f"PL_IPF11_P2009_h{H}")).query("returned == 1").reset_index(drop=True))
    for y in TARGETS:
        flag = "new_" + SIDE[y]
        for m in MODELS + ["selected"]:
            p = np.clip(fitted[(y, sel[y]["selected"] if m == "selected" else m)](T), 1e-4, 1 - 1e-4); T[f"p_{y}|{m}"] = p
            for sc, msk in [("all", np.ones(len(T), bool)), ("limit new", (T[flag] == 1).values), ("limit unchanged", (T[flag] == 0).values)]:
                if msk.sum() >= 50 and T[y][msk].nunique() > 1: rows.append(dict(horizon=H, target=y, scope=sc, model=m, **metrics(T[y].values[msk], p[msk])))
        # in the comparison cohort (limits not in force) the no-response model should be the calibrated one
        for m in ["selected", "no response"]:
            p = np.clip(fitted[(y, sel[y]["selected"] if m == "selected" else m)](C), 1e-4, 1 - 1e-4)
            rows.append(dict(horizon=H, target=y, scope="comparison cohort 2009 (limits not in force)", model=m, **metrics(C[y].values, p)))
        dist = "dL" if SIDE[y] == "lo" else "dU"; b = pd.cut(T[dist], BINS, right=False, labels=BLAB).astype(object)
        for g in BLAB:
            d = T[(b == g) & (T[flag] == 1)]
            if len(d) >= 20: agg.append(dict(horizon=H, target=y, bin=g, n=len(d), observed=100 * d[y].mean(), predicted=100 * d[f"p_{y}|selected"].mean(), no_response=100 * d[f"p_{y}|no response"].mean()))
        p = T[f"p_{y}|selected"].values; q = pd.qcut(p, 10, duplicates="drop")
        g = pd.DataFrame(dict(y=T[y].values, p=p, q=q)).groupby("q", observed=True).agg(obs=("y", "mean"), pred=("p", "mean"), n=("y", "size")).reset_index(drop=True); cal.append(g.assign(horizon=H, target=y))
    T.to_csv(os.path.join(PL, f"transport_h{H}.csv.gz"), index=False)
t = pd.DataFrame(rows)
for bname in ["base rate", "no response"]:
    ref = t[t.model == bname].set_index(["horizon", "target", "scope"]).brier; t["bss_" + bname.replace(" ", "_")] = 1 - t.brier / t.set_index(["horizon", "target", "scope"]).index.map(ref).values
t.to_csv(os.path.join(TAB, "pl4_transport.csv"), index=False); pd.concat(cal).to_csv(os.path.join(TAB, "pl4_calibration.csv"), index=False); pd.DataFrame(agg).to_csv(os.path.join(TAB, "pl4_by_distance.csv"), index=False)
for H in (120, 365):
    print("horizon", H); print(t[(t.horizon == H) & (t.scope == "all")].pivot_table(index="target", columns="model", values="brier").reindex(columns=MODELS + ["selected"]).reindex(TARGETS).round(4).to_string())
print(t[(t.target == "down") & (t.model.isin(["selected", "no response", "base rate", "distance only", "gradient boosting", "behavioural logit"]))][["horizon", "scope", "model", "n", "rate", "pred", "citl", "brier", "logloss", "auc", "cal_slope", "bss_base_rate", "bss_no_response"]].round(3).to_string(index=False))
print(pd.DataFrame(agg).query("target == 'down'").round(1).to_string(index=False))
