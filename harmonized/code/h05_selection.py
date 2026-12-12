# h05_selection.py: selection into competing again. With R(d) the potential indicator of competing within the follow-up and Y(d)
# the potential indicator of a median follow-up mass at or below the new lower limit, the design identifies, among the whole near
# cohort (returners or not), the effect on R, the effect on the joint outcome R*Y and, among returners, the contrast of the main
# analysis, which equals the effect on Y for athletes who would return in either state only if the reform does not change who
# returns. Lee bounds trim the cohort with the higher return rate; they are computed pooled and within cells of federation and
# distance (monotonicity conditional on the cell). Follow-up windows of 60 to 240 days. Harmonised records (harmonized/work/h_main).
# Outputs: harmonized/results/h05_estimands.csv, h05_lee.csv, h05_windows.csv
import os
exec(open("harmonized/code/common.py").read())
W0 = os.path.join(WORK, "h_main")
g = frozen_env(W0); exec(open(os.path.join(FROZEN, "code", "ext_lib.py")).read(), g)
for k in ["load_ep", "load_reform", "add_outcomes", "aipw_att", "aipw_med", "PAIRS", "meta", "COV", "load_perf", "BINS", "BLAB"]: globals()[k] = g[k]
XB = COV + ["dL", "dU"]
def fdum(a): return ["fed_" + f for f in sorted(a.fed.unique())[1:]]
OUTC = ["n_post", "w1", "w1_first", "first_post", "sd_post", "returned", "down", "up_class", "dmass", "loss2", "gain2", "down_first", "any_down", "share_below",
        "at_new_limit", "at_old_limit", "days_to_first"]

def lp(i): return pd.read_csv(os.path.join(W0, "data", "pl", "ep", i + ".csv.gz"), parse_dates=["switch"], low_memory=False)
def sets():
    for R in ["R18", "R25"]: yield R, load_reform(R)
    for H in (120, 365):
        a = pd.concat([lp(f"PL_IPF11_R2011_h{H}").assign(D=1), lp(f"PL_IPF11_P2009_h{H}").assign(D=0)], ignore_index=True)
        a = a[a.edge == "interior"].copy(); a["fed_IPF11"] = 1.0; yield f"PL{H}", a

def estimands(a, R):
    n = a[a.dL < 3].copy(); n["joint"] = np.where(n.returned == 1, n.down, 0.0); X = XB + [c for c in fdum(a) if n[c].std() > 0]
    # the single cross-fitting split of the main analysis (seed 7), so that the contrast among returners equals the main estimate
    rR = aipw_att(n, "returned", X); rJ = aipw_att(n, "joint", X); rY = aipw_att(n[n.returned == 1], "down", X)
    p1 = n[n.D == 1].returned.mean(); j1 = n[n.D == 1].joint.mean(); cfR = rR["cf"]; cfJ = rJ["cf"]
    return [dict(reform=R, estimand="effect on competing again within the follow-up, P(R(1)=1) - P(R(0)=1)", est=100 * rR["est"], se=100 * rR["se"], y1=100 * p1, cf=100 * cfR, n1=rR["n1"], n0=rR["n0"]),
            dict(reform=R, estimand="effect on competing again at or below the new lower limit, P(R(1)Y(1)=1) - P(R(0)Y(0)=1)", est=100 * rJ["est"], se=100 * rJ["se"], y1=100 * j1, cf=100 * cfJ, n1=rJ["n1"], n0=rJ["n0"]),
            dict(reform=R, estimand="contrast among returners, E[Y | R=1] (main analysis)", est=100 * rY["est"], se=100 * rY["se"], y1=100 * rY["y1"], cf=100 * rY["cf"], n1=rY["n1"], n0=rY["n0"]),
            dict(reform=R, estimand="decomposition of the joint effect: return rate of the reform cohort times the contrast among returners", est=100 * p1 * rY["est"]),
            dict(reform=R, estimand="decomposition of the joint effect: counterfactual share at or below among returners times the effect on returning",
                 est=100 * (cfJ / cfR) * rR["est"] if cfR > 0 else np.nan)]

def lee(n):
    """Lee (2009) bounds on the effect on Y for athletes who would compete again under either state, from one cell."""
    t = n[n.D == 1]; c = n[n.D == 0]; p1 = t.returned.mean(); p0 = c.returned.mean()
    y1 = t[t.returned == 1].down.mean(); y0 = c[c.returned == 1].down.mean(); n1 = int(t.returned.sum()); n0 = int(c.returned.sum())
    if min(n1, n0) == 0: return None
    if p1 >= p0:
        q = (p1 - p0) / p1; lo = max(0.0, (y1 - q) / (1 - q)) - y0; hi = min(1.0, y1 / (1 - q)) - y0; trimmed = "reform"; w = n1 * (1 - q)
    else:
        q = (p0 - p1) / p0; lo = y1 - min(1.0, y0 / (1 - q)); hi = y1 - max(0.0, (y0 - q) / (1 - q)); trimmed = "comparison"; w = n1
    return dict(p1=p1, p0=p0, y1=y1, y0=y0, q=q, lo=lo, hi=hi, trimmed=trimmed, w=w, n1=n1, n0=n0)

E, L = [], []
for R, a in sets():
    E += estimands(a, R)
    n = a[a.dL < 3]; x = lee(n); L.append(dict(reform=R, version="pooled, unadjusted", lo=100 * x["lo"], hi=100 * x["hi"], trimmed_share=100 * x["q"], trimmed=x["trimmed"],
                                               diff=100 * (x["y1"] - x["y0"]), cells=1, cells_reform_returns_more=int(x["p1"] >= x["p0"])))
    for nm, cell in [("within federation", ["fed"]), ("within federation and 1-point distance band", ["fed", "dbin"]), ("within federation, sex and distance band", ["fed", "sex", "dbin"])]:
        n = n.assign(dbin=np.floor(n.dL.clip(0, 2.999)))
        rows = [r for _, c in n.groupby(cell) if (r := lee(c)) is not None and r["n1"] >= 10 and r["n0"] >= 10]
        w = np.array([r["w"] for r in rows]); lo = np.average([r["lo"] for r in rows], weights=w); hi = np.average([r["hi"] for r in rows], weights=w)
        df_ = np.average([r["y1"] - r["y0"] for r in rows], weights=w)
        L.append(dict(reform=R, version=f"cells {nm}, weighted by reform returners kept after trimming", lo=100 * lo, hi=100 * hi, diff=100 * df_,
                      trimmed_share=100 * np.average([r["q"] for r in rows], weights=w), cells=len(rows), cells_reform_returns_more=int(sum(r["p1"] >= r["p0"] for r in rows))))
E = pd.DataFrame(E); L = pd.DataFrame(L)
E.to_csv(os.path.join(RES, "h05_estimands.csv"), index=False); L.to_csv(os.path.join(RES, "h05_lee.csv"), index=False)
pd.set_option("display.width", 250); print(E.round(2).to_string(index=False)); print(L.round(2).to_string(index=False), flush=True)

# ---------------- follow-up windows ----------------
perf = load_perf(); Wr = []
for R in ["R18", "R25"]:
    for H in (60, 90, 120, 180, 240):
        parts = []
        for rid, cid in PAIRS[R]:
            for eid, Dv in [(rid, 1), (cid, 0)]:
                b = load_ep(eid); b = b[[c for c in b.columns if c not in OUTC and not c.endswith("_18m")]]
                x = add_outcomes(b, perf, H); x["D"] = Dv; parts.append(x)
        a = pd.concat(parts, ignore_index=True); a = a[a.edge == "interior"].copy()
        for f in a.fed.unique(): a["fed_" + f] = (a.fed == f).astype(float)
        for e in estimands(a, R)[:3]: Wr.append(dict(window_days=H, **e))
Wr = pd.DataFrame(Wr); Wr.to_csv(os.path.join(RES, "h05_windows.csv"), index=False); print(Wr.round(2).to_string(index=False))
