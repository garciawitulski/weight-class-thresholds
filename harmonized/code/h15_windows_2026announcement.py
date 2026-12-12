# h15_windows_2026announcement.py: does the announcement of the 2026 limits (3 November 2025) contaminate the follow-up of the 2025
# reform? The 2025 follow-up windows of h05 (60 to 240 days after each federation's switch) cross that date for France from 63 days,
# for the United States and IWF events from 155 days and for the United Kingdom from 203 days. This script repeats the estimands of
# h05 (effect on competing again, joint outcome, contrast among returners; AIPW, single split of the main analysis) with every 2025
# follow-up ended on 2 November 2025, before the announcement: for each federation the window lasts min(H, days from its switch to
# 3 November 2025), and its comparison cohort, two years earlier, gets the same number of days. Harmonised records.
# Output: harmonized/results/h15_windows_2026announcement.csv
import os
exec(open("harmonized/code/common.py").read())
W0 = os.path.join(WORK, "h_main")
g = frozen_env(W0); exec(open(os.path.join(FROZEN, "code", "ext_lib.py")).read(), g)
for k in ["load_ep", "add_outcomes", "aipw_att", "PAIRS", "COV", "load_perf", "REFORMS"]: globals()[k] = g[k]
XB = COV + ["dL", "dU"]
def fdum(a): return ["fed_" + f for f in sorted(a.fed.unique())[1:]]
OUTC = ["n_post", "w1", "w1_first", "first_post", "sd_post", "returned", "down", "up_class", "dmass", "loss2", "gain2", "down_first", "any_down", "share_below",
        "at_new_limit", "at_old_limit", "days_to_first"]
ANN26 = pd.Timestamp(REFORMS["R26"]["announce"])
perf = load_perf(); rows = []
for H in (60, 90, 120, 180, 240):
    for censor in (False, True):
        parts = []; days = {}
        for rid, cid in PAIRS["R25"]:
            fed = rid.split("_")[0]; S = pd.Timestamp(REFORMS["R25"]["switch"][fed])
            Hf = min(H, (ANN26 - S).days) if censor else H; days[fed] = Hf
            for eid, Dv in [(rid, 1), (cid, 0)]:
                b = load_ep(eid); b = b[[c for c in b.columns if c not in OUTC and not c.endswith("_18m")]]
                x = add_outcomes(b, perf, Hf); x["D"] = Dv; parts.append(x)
        a = pd.concat(parts, ignore_index=True); a = a[a.edge == "interior"].copy()
        for f in a.fed.unique(): a["fed_" + f] = (a.fed == f).astype(float)
        n = a[a.dL < 3].copy(); n["joint"] = np.where(n.returned == 1, n.down, 0.0); X = XB + [c for c in fdum(a) if n[c].std() > 0]
        rR = aipw_att(n, "returned", X); rJ = aipw_att(n, "joint", X); rY = aipw_att(n[n.returned == 1], "down", X)
        rows.append(dict(window_days=H, ended_before_2026_announcement=censor, days_by_federation=" ".join(f"{k}:{v}" for k, v in days.items()),
                         return_effect=100 * rR["est"], return_se=100 * rR["se"], joint=100 * rJ["est"], joint_se=100 * rJ["se"],
                         theta=100 * rY["est"], theta_se=100 * rY["se"], n1=rY["n1"], n0=rY["n0"]))
        print(rows[-1], flush=True)
O = pd.DataFrame(rows); O.to_csv(os.path.join(RES, "h15_windows_2026announcement.csv"), index=False)
pd.set_option("display.width", 250); print(O.round(2).to_string(index=False))
