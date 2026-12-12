# h10_powerlifting.py: the 2011 powerlifting reform with the women's 52 kg limit, which the IPF kept, treated as a kept limit.
# The frozen code (11_powerlifting.py) counted as "interior" every athlete with a limit of the new set below and above the baseline
# mass, so women whose lower or upper limit was the kept 52 kg limit entered the reform estimates although that limit did not move.
# Here the frozen code runs unchanged except that such athletes are labelled "kept limit" instead of "interior" before the episode
# files are written, so they leave every causal estimate (they remain in the bunching analysis, h06_bunching.py, as the kept limit).
# The heterogeneity code (24_heterogeneity.py), which pools powerlifting with weightlifting, is then run again.
# Outputs: harmonized/work/h_main/data/pl/*, harmonized/work/h_main/tables/pl1-pl3, pl5, het_*.csv; harmonized/results/h10_pl_sample.json
import os, json
exec(open("harmonized/code/common.py").read())
W0 = os.path.join(WORK, "h_main")
old = 'a.to_csv(os.path.join(PL, "ep", eid + ".csv.gz"), index=False)'
new = ('kept = np.array([(l in SCALES["IPFold"][s]) or (u in SCALES["IPFold"][s]) for l, u, s in zip(a.L_lo, a.L_up, a.sex)]) & (a.edge == "interior").values\n'
       '    a.loc[kept, "edge"] = "kept limit"\n    ' + old)
g = run_frozen("11_powerlifting.py", W0, patch=[(old, new)])
reg = pd.read_csv(os.path.join(W0, "data", "pl", "episodes_pl.csv")); fz = pd.read_csv(os.path.join(FROZEN, "data", "pl", "episodes_pl.csv"))
json.dump(dict(revised=reg.to_dict("records"), frozen=fz.to_dict("records")), open(os.path.join(RES, "h10_pl_sample.json"), "w"), indent=1, default=str)
run_frozen("24_heterogeneity.py", W0)
pl1 = pd.read_csv(os.path.join(W0, "tables", "pl1_estimates.csv")); pl1f = pd.read_csv(os.path.join(FROZEN, "tables", "pl1_estimates.csv"))
m = pl1.merge(pl1f, on=["design", "horizon", "group", "outcome"], suffixes=("", "_frozen"))
print(m[(m.outcome == "down")][["design", "horizon", "group", "est", "se", "n1", "n0", "est_frozen", "se_frozen", "n1_frozen", "n0_frozen"]].round(2).to_string(index=False))
