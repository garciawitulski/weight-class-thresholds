# h03_harmonization_variants.py: the 2025 estimates under alternative assumptions on the weigh-in rules (costume mass, dates at
# which national federations adopted the 2023 and 2025 rules, records at the class limit under the 2023 rule). For each variant the
# reform and comparison cohorts of 2025 are rebuilt from the adjusted records with the frozen construction (build_cohort and
# add_outcomes) and estimated with the estimator of the main analysis (single split, as in Table 3; and the median of five splits).
# Output: harmonized/results/h03_harmonization_variants.csv
import os, time
exec(open("harmonized/code/common.py").read())
g = frozen_env(os.path.join(WORK, "scratch_h03"))
g["DATA"] = os.path.join(FROZEN, "data")                                   # episode metadata of the frozen project, read only
exec(open(os.path.join(FROZEN, "code", "ext_lib.py")).read(), g)
load_ep, build_cohort, add_outcomes, aipw_att, aipw_med, PAIRS = (g[k] for k in ["load_ep", "build_cohort", "add_outcomes", "aipw_att", "aipw_med", "PAIRS"])
XB = g["COV"] + ["dL", "dU"]
perf0 = pd.read_csv(os.path.join(FROZEN, "data", "perf.csv.gz"), parse_dates=["date"], low_memory=False)
perf0 = perf0[perf0.date < pd.Timestamp("2026-08-01")].copy()           # the analysis files withhold the 2026 records (load_perf)
META = {e: load_ep(e).iloc[0][["fed", "switch", "old", "new", "mode"]] for pr in PAIRS["R25"] for e in pr}

def rebuild(p):
    out = []
    for rid, cid in PAIRS["R25"]:
        parts = []
        for eid, Dv in [(rid, 1), (cid, 0)]:
            r0 = META[eid]; x = add_outcomes(build_cohort(p, r0.fed, r0.switch, r0.old, r0.new, r0["mode"], tag=eid), p, g["H_DAYS"]); x["D"] = Dv; parts.append(x)
        x = pd.concat(parts, ignore_index=True); x = x[x.edge == "interior"].copy(); x["pair"] = rid; out.append(x)
    a = pd.concat(out, ignore_index=True)
    for f in a.fed.unique(): a["fed_" + f] = (a.fed == f).astype(float)
    return a

def estimates(a, label, group):
    r = a[a.returned == 1]; fd = ["fed_" + f for f in sorted(a.fed.unique())[1:]]; rows = []
    for nm, m, y, sc in [("moving down, up to 3% above the new lower limit", r.dL < 3, "down", 100), ("moving down, within 1% above the new lower limit", r.dL < 1, "down", 100),
                         ("over the new upper limit, up to 3% below it", r.dU < 3, "up_class", 100), ("mean change of mass (%), all athletes", r.dL > -1, "dmass", 1)]:
        d = r[m]; xc = XB + [c for c in fd if d[c].std() > 0]; x1 = aipw_att(d, y, xc); xm = aipw_med(d, y, xc)
        rows.append(dict(group=group, variant=label, outcome=nm, est=sc * x1["est"], se=sc * x1["se"], est_med5=sc * xm["est"], se_med5=sc * xm["se"],
                         y1=sc * x1["y1"], cf=sc * x1["cf"], n1=x1["n1"], n0=x1["n0"]))
    rr = a[a.dL < 3]; x2 = aipw_att(rr, "returned", XB + fd)
    rows.append(dict(group=group, variant=label, outcome="returned within 120 days, up to 3% above (whole cohort)", est=100 * x2["est"], se=100 * x2["se"], n1=x2["n1"], n0=x2["n0"]))
    return rows

V = [("as recorded", "recorded", None),
     ("main: costume 250 g, national adoption 1 Oct 2023, censored records at the lower end", "main", dict()),
     ("costume 150 g", "costume mass", dict(c=0.15)), ("costume 200 g", "costume mass", dict(c=0.20)),
     ("costume 300 g", "costume mass", dict(c=0.30)), ("costume 350 g", "costume mass", dict(c=0.35)),
     ("national adoption of the 2023 rule on 26 Jul 2023 (IWF date)", "adoption dates", dict(nat2023="2023-07-26")),
     ("national adoption of the 2023 rule on 1 Jan 2024", "adoption dates", dict(nat2023="2024-01-01")),
     ("United Kingdom: 2025 rule from 1 Jul 2025 (at-limit records)", "adoption dates", dict(uk_ded="2025-07-01")),
     ("national federations never weighed athletes in the costume (IWF events only)", "adoption dates", dict(iwf_only=True)),
     ("records at the limit under the 2023 rule: midpoint of their interval", "censoring", dict(censor="mid")),
     ("records at the limit under the 2023 rule: upper end of their interval", "censoring", dict(censor="high")),
     ("records at the limit under the 2023 rule removed", "censoring", dict(censor="drop"))]
rows = []
for label, group, kw in V:
    t0 = time.time(); p = perf0 if kw is None else harmonize(perf0, **kw)
    rows += estimates(rebuild(p), label, group); print(f"{label}: {time.time() - t0:.0f} s", flush=True)
out = pd.DataFrame(rows); out.to_csv(os.path.join(RES, "h03_harmonization_variants.csv"), index=False)
pd.set_option("display.width", 250); print(out[out.outcome.str.startswith("moving down, up to")].round(2).to_string(index=False))
