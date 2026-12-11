# 08c_limit_shift_2026.py: the 2026 reform by size and direction of the change of the limit below each athlete (exploratory, run
# after the validation). The 2025 and 2026 scales have seven limits per sex; each limit of the 2026 scale is matched to the limit of the
# 2025 scale in the same position, and the change is the new limit minus the old one (0 for limits that were kept). Observed shares are compared with the frozen predictions.
exec(open("thresholds_nhb/code/00_config.py").read())
v = pd.read_csv(os.path.join(DATA, "validation_2026.csv.gz")); r = v[v.returned == 1].copy()
def shift(sex, L): return float(L - SCALES["S25"][sex][SCALES["S26"][sex].index(L)])       # both scales have seven limits per sex, matched in order
r["shift"] = [shift(s, int(L)) for s, L in zip(r.sex, r.L_lo)]; r["limit"] = r.sex.map({"M": "men", "F": "women"}) + " " + r.L_lo.astype(int).astype(str) + " kg"
rows = []
for (sh, lim), g in r.groupby(["shift", "limit"]):
    for nm, d in [("all distances", g), ("within 3% over the limit", g[g.dL < 3])]:
        if len(d) < 30: continue
        p = d.down.mean(); se = np.sqrt(p * (1 - p) / len(d))
        rows.append(dict(change_kg=sh, limit=lim, group=nm, n=len(d), observed=100 * p, lo=100 * (p - 1.96 * se), hi=100 * (p + 1.96 * se), predicted=100 * d["p_down|selected"].mean(), no_response=100 * d["p_down|no response"].mean()))
for sh, g in r.groupby("shift"):
    for nm, d in [("all distances", g), ("within 3% over the limit", g[g.dL < 3])]:
        p = d.down.mean(); se = np.sqrt(p * (1 - p) / len(d))
        rows.append(dict(change_kg=sh, limit="all limits with this change", group=nm, n=len(d), observed=100 * p, lo=100 * (p - 1.96 * se), hi=100 * (p + 1.96 * se), predicted=100 * d["p_down|selected"].mean(), no_response=100 * d["p_down|no response"].mean()))
v8 = pd.DataFrame(rows); v8["excess"] = v8.observed - v8.no_response; v8 = v8.sort_values(["group", "change_kg", "limit"]); v8.to_csv(os.path.join(TAB, "v8_limit_shift_2026.csv"), index=False); print(v8.round(1).to_string(index=False))
