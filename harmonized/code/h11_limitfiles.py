# h11_limitfiles.py: the check of results files that record the class limit as every athlete's body mass (frozen code
# 26_weighin_audit.py, part 4) repeated on the harmonised records. The 44 flagged files are read from the frozen audit table
# (tables/aud_limit_files.csv, read only); the main 2018 and 2025 effects are re-estimated without the athletes who have a record
# from one of these files in either window, with the estimator repeated over five cross-fitting splits as in the frozen check.
# Output: harmonized/results/h11_limitfiles.csv
import os
exec(open("harmonized/code/common.py").read())
W0 = os.path.join(WORK, "h_main")
g = frozen_env(W0, unblind=True); exec(open(os.path.join(FROZEN, "code", "ext_lib.py")).read(), g)
for k in ["load_ep", "load_reform", "aipw_med", "PAIRS", "COV", "load_perf", "episode_windows", "H_DAYS"]: globals()[k] = g[k]
XB = COV + ["dL", "dU"]
def fdum(a): return ["fed_" + f for f in sorted(a.fed.unique())[1:]]
EV = pd.read_csv(os.path.join(FROZEN, "tables", "aud_limit_files.csv"), dtype={"file": str})
LIMF = set(zip(EV.fed, EV.file.astype(str)))
perf = load_perf(); perf["limit_file"] = [(f, str(x)) in LIMF for f, x in zip(perf.fed, perf.file)]
def flagged(eid):
    a = load_ep(eid); r0 = a.iloc[0]
    base, post = episode_windows(perf, r0.fed, r0.switch, r0.old, r0.new, r0["mode"], H_DAYS)
    x = pd.concat([base, post]); x = x[x.pid.isin(a.pid)]
    return set(x.loc[x.limit_file, "pid"])
out = []
for R in ["R18", "R25"]:
    a = load_reform(R); FL = {e: flagged(e) for pr in PAIRS[R] for e in pr}
    a["episode_id"] = np.where(a.D == 1, a.pair, a.pair.map(dict(PAIRS[R])))
    a["limit_file"] = [k in FL[e] for e, k in zip(a.episode_id, a.pid)]
    r = a[a.returned == 1]
    for nm, keep in [("all returners (median over five splits)", np.ones(len(r), bool)), ("without athletes with a record from such a file", ~r.limit_file.values)]:
        for onm, m, y, sc in [("moving down, up to 3% above the new lower limit", r.dL < 3, "down", 100), ("mean change of mass (%), all athletes", r.dL > -1, "dmass", 1)]:
            d = r[m & keep]; x = aipw_med(d, y, XB + [c for c in fdum(d) if d[c].std() > 0])   # median over five splits: removing athletes changes the folds
            out.append(dict(reform=R, sample=nm, outcome=onm, est=sc * x["est"], se=sc * x["se"], n1=x["n1"], n0=x["n0"],
                            flagged_reform=int(r[m & (r.D == 1)].limit_file.sum()), flagged_comparison=int(r[m & (r.D == 0)].limit_file.sum())))
O = pd.DataFrame(out); O.to_csv(os.path.join(RES, "h11_limitfiles.csv"), index=False)
pd.set_option("display.width", 220); print(O.round(2).to_string(index=False))
