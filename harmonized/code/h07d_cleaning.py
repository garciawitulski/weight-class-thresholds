# h07d_cleaning.py: cleaning and linkage audit on the harmonised records (harmonized/work/h_main). The main effect on moving down among
# near returners after removing athletes whose records suggest a linkage or recording problem, and the counts of the cleaning and
# linkage steps. Removing athletes changes the cross-fitting folds, and a single split can then give an unstable propensity fit in
# one fold (the reason the frozen code uses the median over five splits for subgroups), so every row, the reference row on all
# near returners included, uses the median over five splits (aipw_med); the main analysis uses the first split (seed 7).
# Output: harmonized/results/h07_cleaning.csv (moved here from h07_performance_audit.py).
import os, json
exec(open("harmonized/code/common.py").read())
W0 = os.path.join(WORK, "h_main")
g = frozen_env(W0); exec(open(os.path.join(FROZEN, "code", "ext_lib.py")).read(), g)
for k in ["load_reform", "aipw_med", "load_perf", "COV"]: globals()[k] = g[k]
XB = COV + ["dL", "dU"]
def fdum(a): return ["fed_" + f for f in sorted(a.fed.unique())[1:]]

perf = load_perf(); perf = perf.sort_values(["pid", "date"])
lw = np.log(perf.bw); gp = perf.groupby("pid")
jump = ((lw - np.log(gp.bw.shift())).abs() > np.log(1.08)) & ((perf.date - gp.date.shift()).dt.days <= 30)
strict = set(perf.loc[jump, "pid"])                                           # two weigh-ins within 30 days that differ by more than 8%
atlim = perf[(~perf.lab_plus) & (np.round(perf.lab_lim - perf.bw_rec, 2) == 0) & (perf.rule != 1)]
atlim_pids = set(atlim.pid)                                                     # a record exactly at the class limit outside the 2023 rule
xs = perf.groupby("xid").pid.nunique(); multi = set(perf[perf.xid.isin(xs[xs > 1].index)].pid)
C = []
for R in ["R18", "R25"]:
    a = load_reform(R); n = a[(a.returned == 1) & (a.dL < 3)]
    for nm, keep in [("all near returners (median over five splits)", np.ones(len(n), bool)), ("without athletes with two weigh-ins within 30 days differing by more than 8%", ~n.pid.isin(strict).values),
                     ("without athletes with a record exactly at the class limit (outside the 2023 rule)", ~n.pid.isin(atlim_pids).values),
                     ("without athletes linked to records in another federation", ~n.pid.isin(multi).values)]:
        d = n[keep]; x = aipw_med(d, "down", XB + [c for c in fdum(a) if d[c].std() > 0])
        C.append(dict(reform=R, sample=nm, est=100 * x["est"], se=100 * x["se"], n1=x["n1"], n0=x["n0"], dropped=int((~keep).sum())))
flow = pd.read_csv(os.path.join(FROZEN, "tables", "cleaning_flow.csv")); bj = json.load(open(os.path.join(FROZEN, "logs", "build.json")))
C.append(dict(reform="all", sample="name keys", est=bj["person_key"]["name_keys"])); C.append(dict(reform="all", sample="persons after cross-federation linkage", est=bj["person_key"]["persons"]))
C.append(dict(reform="all", sample="largest person cluster (name keys)", est=bj["person_key"]["largest_cluster"])); C.append(dict(reform="all", sample="name keys excluded as homonyms", est=bj["homonym_keys"]))
for st, d in flow.groupby("step", sort=False): C.append(dict(reform="all", sample="cleaning: " + st, est=int(d.n.sum()), dropped=int(d.removed.sum())))
pd.DataFrame(C).to_csv(os.path.join(RES, "h07_cleaning.csv"), index=False); print(pd.DataFrame(C).round(2).to_string(index=False))
