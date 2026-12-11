# 09_simulations.py: simulations of alternative class configurations with the frozen models. The population is the baseline
# cohort of 2026 (athletes active in the year before 1 August 2026 under the 2025 scale). For each configuration the features are
# rebuilt as if that configuration replaced the 2025 scale, and the frozen models give the predicted responses at 120 days among
# athletes who would return. Results are conditional on the models; configurations outside the range of the training reforms are flagged.
exec(open("thresholds_nhb/code/00_config.py").read())
exec(open("thresholds_nhb/code/nhb_lib.py").read())
exec(open("thresholds_nhb/code/pred_lib.py").read())
import json, warnings; warnings.filterwarnings("ignore")
assert not globals().get("UNBLIND", False)                         # baseline records only
B = 30
S25 = SCALES["S25"]
def shifted(k): return {s: [l + k for l in S25[s]] for s in ("M", "F")}
def geometric(n):
    out = {}
    for s in ("M", "F"):
        lo, hi = S25[s][0], S25[s][-1]; out[s] = [round(lo * (hi / lo) ** (i / (n - 1))) for i in range(n)]
    return out
SCEN = {"2025 scale kept (no reform)": S25, "2026 scale as adopted": SCALES["S26"], "return to the 2018 scale": SCALES["S18"],
        "Olympic classes only (Los Angeles 2028)": {"M": [65, 75, 85, 95, 110], "F": [53, 61, 69, 77, 86]}}
for k in (-3, -2, -1, 1, 2, 3): SCEN[f"every limit {abs(k)} kg {'lower' if k < 0 else 'higher'}"] = shifted(k)
SCEN["one limit removed (men 71, women 58)"] = {"M": [l for l in S25["M"] if l != 71], "F": [l for l in S25["F"] if l != 58]}
SCEN["one limit added (men 75, women 66)"] = {"M": sorted(S25["M"] + [75]), "F": sorted(S25["F"] + [66])}
SCEN["equal relative spacing, seven limits"] = geometric(7); SCEN["equal relative spacing, nine limits"] = geometric(9)
json.dump(SCEN, open(os.path.join(LOG, "scenarios.json"), "w"), indent=1)

perf = load_perf(); perf["sh_SIM"] = perf["sh_S26"]             # baseline competitions selected exactly as in the 2026 episode
D = load_training(); sel = json.load(open(os.path.join(LOG, "model_selection.json")))
feds = list(REFORMS["R26"]["switch"])
def population(name, scale):
    SCALES["SIM"] = scale; out = []
    for f in feds: out.append(build_cohort(perf, f, REFORMS["R26"]["switch"][f], "S25", "SIM", "real", tag=name))
    a = pd.concat(out, ignore_index=True); n_all = len(a); a = prep(a); a["scenario"] = name; a.attrs["interior_share"] = len(a) / n_all
    return a
POP = {name: population(name, sc) for name, sc in SCEN.items()}

def summarise(a, P):
    """Aggregate outcomes of a configuration from individual probabilities P[target]."""
    near_new = ((a.dL < 3) & (a.new_lo == 1)).mean(); mid_new = ((a.dL >= 2) & (a.dL < 5) & (a.new_lo == 1)).mean()
    return dict(interior_share=100 * a.attrs["interior_share"], new_lower_limit=100 * a.new_lo.mean(), within3_over_new_limit=100 * near_new, between2and5_over_new_limit=100 * mid_new,
                down=100 * P["down"].mean(), up_class=100 * P["up_class"].mean(), change_class=100 * (P["down"] + P["up_class"]).mean(), loss2=100 * P["loss2"].mean(), gain2=100 * P["gain2"].mean(),
                move2=100 * (P["loss2"] + P["gain2"]).mean(), at_limit=100 * (P["at_lo"] + P["at_up"]).mean(),
                out_of_range=100 * ((a.shift_lo.abs() > 6) | (a.shift_up.abs() > 6) | (a.width > D.width.quantile(0.995)) | (a.dL > 12) | (a.dU > 12)).mean())
def run(Dtr):
    models = {y: fit_model(sel[y]["selected"], Dtr, y) for y in TARGETS}; out = {}
    for name, a in POP.items(): out[name] = summarise(a, {y: np.clip(models[y](a), 1e-4, 1 - 1e-4) for y in TARGETS})
    return pd.DataFrame(out).T
point = run(D)
rng = np.random.default_rng(909); cl = pd.factorize(D.xid)[0]; G = cl.max() + 1; idx_by = pd.Series(np.arange(len(D))).groupby(cl).apply(lambda s: s.values); boots = []
for b in range(B):
    rows = np.concatenate(idx_by.values[rng.integers(0, G, G)]); boots.append(run(D.iloc[rows]))
    if b % 10 == 9: print("bootstrap", b + 1, flush=True)
arr = np.stack([x.values for x in boots]); base = "2025 scale kept (no reform)"
lo = pd.DataFrame(np.quantile(arr, .025, 0), point.index, point.columns); hi = pd.DataFrame(np.quantile(arr, .975, 0), point.index, point.columns)
# induced responses: configuration minus the 2025 scale kept, with paired bootstrap intervals
ib = point.index.get_loc(base); diff = arr - arr[:, [ib], :]
dpt = point - point.loc[base]; dlo = pd.DataFrame(np.quantile(diff, .025, 0), point.index, point.columns); dhi = pd.DataFrame(np.quantile(diff, .975, 0), point.index, point.columns)
res = []
for name in point.index:
    for c in point.columns:
        res.append(dict(scenario=name, measure=c, value=point.loc[name, c], lo=lo.loc[name, c], hi=hi.loc[name, c], induced=dpt.loc[name, c], induced_lo=dlo.loc[name, c], induced_hi=dhi.loc[name, c]))
s1 = pd.DataFrame(res); s1.to_csv(os.path.join(TAB, "s1_simulations.csv"), index=False)
show = point[["new_lower_limit", "within3_over_new_limit", "down", "up_class", "loss2", "gain2", "at_limit", "out_of_range"]].round(1); print(show.to_string())
print("induced (minus the 2025 scale kept):"); print(dpt[["down", "up_class", "change_class", "loss2", "gain2", "move2", "at_limit"]].round(1).to_string())
# exposure and induced response across configurations (design rule): induced moves down against athletes within 3% over a new limit
rel = pd.DataFrame(dict(exposed=point.within3_over_new_limit, induced_down=dpt.down, induced_loss2=dpt.loss2, induced_gain2=dpt.gain2)).drop(index=base)
ok = rel[point.loc[rel.index, "out_of_range"] < 20]; slope = np.polyfit(ok.exposed, ok.induced_down, 1); r = np.corrcoef(ok.exposed, ok.induced_down)[0, 1]
print(rel.round(2).to_string()); print("induced moves down per point of athletes within 3%% over a new limit: slope %.3f, intercept %.2f, r %.3f (configurations in range: %d)" % (slope[0], slope[1], r, len(ok)))
json.dump(dict(slope=float(slope[0]), intercept=float(slope[1]), r=float(r), n=int(len(ok)), bootstrap=B), open(os.path.join(LOG, "simulations.json"), "w"), indent=1)
# per-class detail for the adopted 2026 scale and for the uniform shifts (figure)
det = []
for name in ["2026 scale as adopted", "every limit 2 kg lower", "every limit 2 kg higher", base]:
    a = POP[name]; models = {y: fit_model(sel[y]["selected"], D, y) for y in ["down", "loss2", "gain2"]}
    a = a.assign(p_down=models["down"](a), p_loss2=models["loss2"](a), p_gain2=models["gain2"](a))
    g = a.groupby(["sex", "L_lo", "L_up"]).agg(n=("pid", "size"), new_lo=("new_lo", "mean"), near=("dL", lambda x: 100 * (x < 3).mean()), p_down=("p_down", "mean"), p_loss2=("p_loss2", "mean"), p_gain2=("p_gain2", "mean")).reset_index()
    det.append(g.assign(scenario=name))
pd.concat(det).to_csv(os.path.join(TAB, "s2_simulation_classes.csv"), index=False)
