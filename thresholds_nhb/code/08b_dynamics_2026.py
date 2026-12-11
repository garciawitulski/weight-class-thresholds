# 08b_dynamics_2026.py: bunching under the limits removed and created in 2026, by quarter around 1 August 2026 (population level).
# Reads records after the switch, so it runs after the validation; exploratory.
exec(open("thresholds_nhb/code/00_config.py").read())
UNBLIND = True
exec(open("thresholds_nhb/code/nhb_lib.py").read())
perf = load_perf(); perf = perf[perf["div"].isin(["Open", "Junior", "Masters"])]
SCALES["S25_only"] = {s: [l for l in SCALES["S25"][s] if l not in SCALES["S26"][s]] for s in ("M", "F")}      # limits removed in 2026
SCALES["S26_only"] = {s: [l for l in SCALES["S26"][s] if l not in SCALES["S25"][s]] for s in ("M", "F")}      # limits created in 2026
SCALES["S_kept"] = {s: [l for l in SCALES["S26"][s] if l in SCALES["S25"][s]] for s in ("M", "F")}            # limits kept
def band_counts(d, scale):
    lo, up = around(d.bw.values, d.sex.values, scale); gap_up = up - d.bw.values; gap_lo = d.bw.values - lo
    at = (gap_up >= 0) & (gap_up <= 1); ref = ((gap_up > 1) & (gap_up <= 3)) | ((gap_lo > 0) & (gap_lo <= 2)); return at.sum(), ref.sum() / 4
rows = []; S = pd.Timestamp("2026-08-01"); first = perf.groupby("pid").date.min()
d = perf[perf.fed.isin(["US", "IWF", "AUS", "UK", "CH", "IRE"])].copy(); d["q"] = np.floor((d.date - S).dt.days / 91.3125).astype(int); d = d[(d.q >= -4) & (d.q <= 1)]; d["incumbent"] = d.pid.map(first) < S
# after the switch keep competitions run under the new scale, before it competitions under the 2025 scale
d = d[((d.q < 0) & (d.sh_S25 >= d.sh_S26)) | ((d.q >= 0) & (d.sh_S26 >= d.sh_S25))]
for q, g in d.groupby("q"):
    for who, gg in [("all", g), ("incumbents", g[g.incumbent]), ("entrants", g[~g.incumbent])]:
        if len(gg) < 100: continue
        ao, ro = band_counts(gg, "S25_only"); an, rn = band_counts(gg, "S26_only"); ak, rk = band_counts(gg, "S_kept")
        rows.append(dict(quarter=int(q), who=who, n=len(gg), share_old=100 * ao / len(gg), share_new=100 * an / len(gg), share_kept=100 * ak / len(gg), excess_old=ao / max(ro, 1), excess_new=an / max(rn, 1), excess_kept=ak / max(rk, 1)))
v7 = pd.DataFrame(rows); v7.to_csv(os.path.join(TAB, "v7_bunching_2026.csv"), index=False); print(v7.round(2).to_string(index=False))
