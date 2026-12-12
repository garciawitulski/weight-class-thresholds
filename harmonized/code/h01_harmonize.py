# h01_harmonize.py: weigh-in masses on a common basis (body mass without the costume) and every episode rebuilt on it.
# Main basis: costume of 250 g (the IWF's own deduction), the 2023 rule at IWF events from 26 July 2023 and at national events
# from 1 October 2023 (the quarter in which the share of records exactly at the class limit rose in the United States, Australia
# and France), the 2025 rule from the dates in DED_MAIN, records at the limit under the 2023 rule placed at the lower end of
# their interval. The frozen episode code (02_episodes.py) runs unchanged on the harmonised records and writes to
# harmonized/work/h_main/. Outputs: harmonized/work/h_main/data/{perf,lifts,events}.csv.gz, episodes, panels; harmonized/results/h01_check.json
import os, json, shutil
exec(open("harmonized/code/common.py").read())
W0 = os.path.join(WORK, "h_main"); os.makedirs(os.path.join(W0, "data"), exist_ok=True)

perf = pd.read_csv(os.path.join(FROZEN, "data", "perf.csv.gz"), parse_dates=["date"], low_memory=False)
h = harmonize(perf)
h.to_csv(os.path.join(W0, "data", "perf.csv.gz"), index=False, compression={"method": "gzip", "mtime": 0})
shutil.copy(os.path.join(FROZEN, "data", "events.csv.gz"), os.path.join(W0, "data", "events.csv.gz"))
# lifts: Sinclair coefficient and allometric total recomputed with the harmonised mass (same rows, same order as perf)
L = pd.read_csv(os.path.join(FROZEN, "data", "lifts.csv.gz"), parse_dates=["date"], low_memory=False)
assert (L.pid.values == h.pid.values).all()
A = np.where(h.sex == "F", 0.787004341, 0.722762521); b = np.where(h.sex == "F", 153.757, 193.609); x = np.log10(h.bw.values / b)
L["coef"] = np.where(h.bw.values < b, 10 ** (A * x ** 2), 1.0); L["sinclair"] = np.where(h.tot > 0, h.tot * L.coef, np.nan)
L["allo"] = np.where(h.tot > 0, h.tot / h.bw ** (2 / 3), np.nan)
L.to_csv(os.path.join(W0, "data", "lifts.csv.gz"), index=False, compression={"method": "gzip", "mtime": 0})

chk = dict(records=int(len(h)), shifted=int((h.bw != h.bw_rec).sum()), by_rule={int(k): int(v) for k, v in h.rule.value_counts().items()},
           shifted_by_fed={f: int(((h.fed == f) & (h.bw != h.bw_rec)).sum()) for f in sorted(h.fed.unique())},
           at_limit_2023_rule=int(((h.rule == 1) & ~h.lab_plus & (np.round(h.lab_lim - h.bw_rec, 2) == 0)).sum()))
print(chk)

# ---- every episode of the frozen design, rebuilt from the harmonised records (02_episodes.py unchanged, outputs redirected)
g = run_frozen("02_episodes.py", W0)
reg = pd.read_csv(os.path.join(W0, "data", "episodes.csv"))
# episodes that must be identical to the frozen ones (no weigh-in after 25 July 2023 in their windows)
same = []
for eid in ["US_R18", "IWF_R18", "AUS_R18", "US_P2016_S18", "IWF_P2016_S18", "AUS_P2016_S18", "US_P2017_S18", "AUS_P2023_S25", "UK_P2022_S25"]:
    a = pd.read_csv(os.path.join(FROZEN, "data", "ep", eid + ".csv.gz")); b_ = pd.read_csv(os.path.join(W0, "data", "ep", eid + ".csv.gz"))
    same.append((eid, bool(a.shape == b_.shape and np.allclose(a.select_dtypes("number").fillna(-9).values, b_.select_dtypes("number").fillna(-9).values))))
chk["unchanged_episodes_identical"] = same
print(same)
json.dump(chk, open(os.path.join(RES, "h01_check.json"), "w"), indent=1, default=str)
