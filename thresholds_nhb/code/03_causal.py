# 03_causal.py: causal estimates for the 2018 and 2025 reforms (reform cohort against the cohort built two years earlier).
# Population: athletes whose baseline mass has a limit of the new scale below and above it ("interior"); outcomes at 120 days.
# Estimand: average effect of putting the new scale in force on the reform cohort (ATT), by distance to the new limits.
exec(open("thresholds_nhb/code/00_config.py").read())
exec(open("thresholds_nhb/code/nhb_lib.py").read())
import json, warnings; warnings.filterwarnings("ignore")
LOGJ = {}
XB = COV + ["dL", "dU"]                                             # covariates used inside a distance group

# ---------------- C1: cohorts ----------------
rows = []
for R in PAIRS:
    for r, c in PAIRS[R]:
        for eid, role in [(r, "reform"), (c, "comparison")]:
            a = load_ep(eid); i = a[a.edge == "interior"]; ret = i[i.returned == 1]
            rows.append(dict(reform=R, fed=a.fed.iloc[0], cohort=role, switch=str(a.switch.iloc[0].date()), athletes=len(a), interior=len(i),
                             female_pct=100 * i.female.mean(), median_mass=i.w0.median(), n_base_mean=i.n_base.mean(), returners=len(ret),
                             return_pct=100 * i.returned.mean(), near=int((ret.dL < 3).sum()), far=int((ret.dL >= 5).sum()),
                             down_near=100 * ret[ret.dL < 3].down.mean(), down_far=100 * ret[ret.dL >= 5].down.mean(),
                             dmass_mean=ret.dmass.mean(), dmass_sd=ret.dmass.std()))
c1 = pd.DataFrame(rows); c1.to_csv(os.path.join(TAB, "c1_cohorts.csv"), index=False)
print(c1.round(2).to_string(index=False))

# ---------------- C2: specification ladder (pooled within reform) ----------------
def ladder(R, y="down"):
    a = load_reform(R); a = a[a.returned == 1].copy(); a["mid"] = ((a.dL >= 3) & (a.dL < 5)).astype(float)
    feds = sorted(a.fed.unique()); fd = ["fed_" + f for f in feds[1:]]
    a["cls"] = a.fed + "|" + a.sex + "|" + a.L_lo.astype(str); a["one"] = 1.0; Y = 100 * a[y]
    out = []; n = a[a.near == 1]
    b, V = cl_ols(100 * n[y], n[["one", "D"]].values, n.xid); out.append(("(1) unadjusted", b[1], np.sqrt(V[1, 1]), len(n), n.xid.nunique()))
    X = ["one", "D"] + XB + fd; b, V = cl_ols(100 * n[y], n[X].values, n.xid); out.append(("(2) + controls", b[1], np.sqrt(V[1, 1]), len(n), n.xid.nunique()))
    nn = n.assign(y100=100 * n[y]); b, V = fe_ols(nn, "y100", ["D"] + XB, "cls", "xid"); out.append(("(3) + class fixed effects", b["D"], np.sqrt(V.loc["D", "D"]), len(n), n.xid.nunique()))
    aa = a.assign(y100=Y); xs = []
    for f in feds: aa["D_" + f] = aa.D * (aa.fed == f); xs.append("D_" + f)                     # cohort effect of each federation
    aa["D_near"] = aa.D * aa.near; aa["D_mid"] = aa.D * aa.mid
    b, V = fe_ols(aa, "y100", ["D_near", "D_mid", "near", "mid"] + xs + XB, "cls", "xid")
    out.append(("(4) + cohort effects (near against far)", b["D_near"], np.sqrt(V.loc["D_near", "D_near"]), len(aa), aa.xid.nunique()))
    return pd.DataFrame(out, columns=["spec", "est", "se", "n", "athletes"]).assign(reform=R, outcome=y)
c2 = pd.concat([ladder(R) for R in PAIRS]); c2["p"] = 2 * stats.norm.sf(abs(c2.est / c2.se)); c2.to_csv(os.path.join(TAB, "c2_ladder.csv"), index=False)
print(c2.round(3).to_string(index=False))

# ---------------- C3: estimators for the near group ----------------
rows = []
for R in PAIRS:
    a = load_reform(R); n = a[(a.returned == 1) & (a.near == 1)].copy(); n["y"] = 100 * n.down
    X = XB + ["fed_" + f for f in sorted(a.fed.unique())[1:]]
    rows.append(dict(reform=R, estimator="difference in means", est=n[n.D == 1].y.mean() - n[n.D == 0].y.mean(), se=np.sqrt(n[n.D == 1].y.var() / (n.D == 1).sum() + n[n.D == 0].y.var() / (n.D == 0).sum())))
    ip = ipwra_att(n, "y", X); rows.append(dict(reform=R, estimator="odds-weighted regression adjustment (earlier versions)", est=ip["est"], se=np.nan, note=f"augmentation term {ip['augmentation']:.2e}"))
    for lr, lab in [("logit", "AIPW, cross-fitted, parametric nuisance models"), ("gb", "AIPW, cross-fitted, gradient boosting (double machine learning)")]:
        n2 = n.assign(yb=n.down); res = aipw_att(n2, "yb", X, learner=lr); rows.append(dict(reform=R, estimator=lab, est=100 * res["est"], se=100 * res["se"], n1=res["n1"], n0=res["n0"], ess0=res["ess0"]))
    for sd in range(5):                                             # stability of the cross-fitted estimate across fold assignments
        res = aipw_att(n.assign(yb=n.down), "yb", X, learner="logit", seed=100 + sd); rows.append(dict(reform=R, estimator=f"AIPW parametric, fold seed {sd}", est=100 * res["est"], se=100 * res["se"]))
c3 = pd.DataFrame(rows); c3.to_csv(os.path.join(TAB, "c3_estimators.csv"), index=False); print(c3.round(3).to_string(index=False))

# ---------------- C4: response by distance (pooled within reform) and by episode ----------------
def by_group(a, y, groups, X, lr="logit"):
    out = []
    for g, m in groups:
        d = a[m & a[y].notna()]
        if (d.D == 1).sum() < 25 or (d.D == 0).sum() < 25: continue
        r = aipw_att(d, y, X, learner=lr); out.append(dict(group=g, **r))
    return pd.DataFrame(out)

rows = []
for R in PAIRS:
    a = load_reform(R); ret = a[a.returned == 1]; fd = ["fed_" + f for f in sorted(a.fed.unique())[1:]]
    g = by_group(ret, "down", [(b, ret.bin == b) for b in BLAB], XB + fd).assign(reform=R, outcome="down", axis="distance above the new lower limit (%)"); rows.append(g)
    ubin = pd.cut(ret.dU, BINS, right=False, labels=BLAB).astype(object)
    for y in ["up_class", "gain2", "at_new_limit"]:
        rows.append(by_group(ret, y, [(b, ubin == b) for b in BLAB], XB + fd).assign(reform=R, outcome=y, axis="distance below the new upper limit (%)"))
    for y in ["loss2", "at_new_limit", "dmass"]:
        rows.append(by_group(ret, y, [(b, ret.bin == b) for b in BLAB], XB + fd).assign(reform=R, outcome=y, axis="distance above the new lower limit (%)"))
c4 = pd.concat(rows, ignore_index=True)
for c in ["est", "se", "y1", "y0", "cf"]: c4[c] = np.where(c4.outcome == "dmass", c4[c], 100 * c4[c])
c4.to_csv(os.path.join(TAB, "c4_distance.csv"), index=False)
print(c4[c4.outcome.isin(["down", "up_class"])][["reform", "outcome", "group", "est", "se", "y1", "cf", "n1", "n0"]].round(2).to_string(index=False))

rows = []                                                           # each federation and reform separately: near, middle, far
GRP = [("near (<3%)", lambda d: d.dL < 3), ("middle (3-5%)", lambda d: (d.dL >= 3) & (d.dL < 5)), ("far (5%+)", lambda d: d.dL >= 5)]
for R in PAIRS:
    for r, c in PAIRS[R]:
        a = load_pair(r, c); ret = a[a.returned == 1]
        for g, f in GRP:
            d = ret[f(ret)]
            if (d.D == 1).sum() < 20 or (d.D == 0).sum() < 20: continue
            res = aipw_att(d, "down", XB); rows.append(dict(reform=R, fed=a.fed.iloc[0], group=g, **{k: (100 * v if k in ("est", "se", "y1", "y0", "cf") else v) for k, v in res.items()}))
c4e = pd.DataFrame(rows); c4e.to_csv(os.path.join(TAB, "c4_episodes.csv"), index=False)
rows = []
for g in c4e.group.unique():
    for scope, m in [("both reforms", c4e.group == g), ("2018", (c4e.group == g) & (c4e.reform == "R18")), ("2025", (c4e.group == g) & (c4e.reform == "R25"))]:
        d = c4e[m]; rows.append(dict(group=g, scope=scope, **meta(d.est, d.se)))
c4m = pd.DataFrame(rows); c4m.to_csv(os.path.join(TAB, "c4_meta.csv"), index=False)
print(c4e.round(2).to_string(index=False)); print(c4m.round(3).to_string(index=False))

# ---------------- C5: other outcomes, with multiplicity correction ----------------
rows = []
SETS = [("near the new lower limit (<3% above)", lambda d: d.dL < 3), ("near the new upper limit (<3% below)", lambda d: d.dU < 3), ("all interior athletes", lambda d: d.dL > -1)]
for R in PAIRS:
    a = load_reform(R); ret = a[a.returned == 1]; fd = ["fed_" + f for f in sorted(a.fed.unique())[1:]]
    for s, f in SETS:
        d = ret[f(ret)]
        for y in ["down", "up_class", "stay", "loss2", "gain2", "dmass", "absd", "at_new_limit", "at_old_limit", "down_first"]:
            res = aipw_att(d, y, XB + fd); sc = 1 if y in ("dmass", "absd") else 100
            rows.append(dict(reform=R, sample=s, outcome=y, est=sc * res["est"], se=sc * res["se"], y1=sc * res["y1"], cf=sc * res["cf"], n1=res["n1"], n0=res["n0"], y0=sc * res["y0"], ess0=res["ess0"]))
c5 = pd.DataFrame(rows); c5["p"] = 2 * stats.norm.sf(abs(c5.est / c5.se)); c5["q_bh"] = bh(c5.p.values)
c5.to_csv(os.path.join(TAB, "c5_outcomes.csv"), index=False); print(c5.round(3).to_string(index=False))

# ---------------- C6: participation, selection of returners, full-cohort outcome ----------------
rows = []
for R in PAIRS:
    a = load_reform(R); fd = ["fed_" + f for f in sorted(a.fed.unique())[1:]]
    for s, m in [("near (<3%)", a.dL < 3), ("far (5%+)", a.dL >= 5), ("all", a.dL > -1)]:
        d = a[m]
        r1 = aipw_att(d, "returned", XB + fd); r2 = aipw_att(d, "any_down", XB + fd)
        rows.append(dict(reform=R, sample=s, outcome="returned within 120 days", est=100 * r1["est"], se=100 * r1["se"], y1=100 * r1["y1"], cf=100 * r1["cf"], n1=r1["n1"], n0=r1["n0"], y0=100 * r1["y0"], ess0=r1["ess0"]))
        rows.append(dict(reform=R, sample=s, outcome="competed at or below the new lower limit (whole cohort)", est=100 * r2["est"], se=100 * r2["se"], y1=100 * r2["y1"], cf=100 * r2["cf"], n1=r2["n1"], n0=r2["n0"], y0=100 * r2["y0"], ess0=r2["ess0"]))
    # differential return of near athletes (near against far, reform against comparison), cohort effects by federation
    aa = a.assign(y100=100 * a.returned, mid=((a.dL >= 3) & (a.dL < 5)).astype(float)); xs = []
    for f in sorted(a.fed.unique()): aa["D_" + f] = aa.D * (aa.fed == f); xs.append("D_" + f)
    aa["D_near"] = aa.D * aa.near; aa["D_mid"] = aa.D * aa.mid; aa["cls"] = aa.fed + "|" + aa.sex + "|" + aa.L_lo.astype(str)
    b, V = fe_ols(aa, "y100", ["D_near", "D_mid", "near", "mid"] + xs + XB, "cls", "xid")
    rows.append(dict(reform=R, sample="near against far", outcome="returned within 120 days (differential)", est=b["D_near"], se=np.sqrt(V.loc["D_near", "D_near"]), n1=int(aa.D.sum()), n0=int((1 - aa.D).sum())))
    # Lee bounds for the near group
    n = a[a.near == 1]; p1 = n[n.D == 1].returned.mean(); p0 = n[n.D == 0].returned.mean()
    y1 = n[(n.D == 1) & (n.returned == 1)].down.mean(); y0 = n[(n.D == 0) & (n.returned == 1)].down.mean()
    if p1 >= p0: q = (p1 - p0) / p1; lo = max(0.0, (y1 - q) / (1 - q)) - y0; hi = min(1.0, y1 / (1 - q)) - y0
    else: q = (p0 - p1) / p0; lo = y1 - min(1.0, y0 / (1 - q)); hi = y1 - max(0.0, (y0 - q) / (1 - q))
    rows.append(dict(reform=R, sample="near (<3%)", outcome="Lee bounds on the effect on moving down (unadjusted)", est=100 * (y1 - y0), lee_lo=100 * lo, lee_hi=100 * hi, trimmed_share=100 * q, y1=100 * p1, cf=100 * p0))
c6 = pd.DataFrame(rows); c6.to_csv(os.path.join(TAB, "c6_participation.csv"), index=False); print(c6.round(3).to_string(index=False))

# ---------------- C7: baseline closed at the announcement ----------------
rows = []
for R in PAIRS:
    out = []
    for r, c in PAIRS[R]:
        fed = r.split("_")[0]; a = load_pair(f"{fed}_{R}_preann", c + "_preann"); a["pair"] = r; out.append(a)
    a = pd.concat(out, ignore_index=True)
    for f in a.fed.unique(): a["fed_" + f] = (a.fed == f).astype(float)
    fd = ["fed_" + f for f in sorted(a.fed.unique())[1:]]; ret = a[a.returned == 1]
    for g, f in GRP:
        res = aipw_att(ret[f(ret)], "down", XB + fd); rows.append(dict(reform=R, group=g, est=100 * res["est"], se=100 * res["se"], y1=100 * res["y1"], cf=100 * res["cf"], n1=res["n1"], n0=res["n0"], y0=100 * res["y0"], ess0=res["ess0"]))
c7 = pd.DataFrame(rows); c7.to_csv(os.path.join(TAB, "c7_preannouncement.csv"), index=False); print(c7.round(3).to_string(index=False))

# ---------------- C8: the same person in several federations ----------------
rows = []
for R in PAIRS:
    a = load_reform(R); r = a[(a.D == 1) & (a.returned == 1)]
    multi = r.groupby("xid").fed.nunique(); rows.append(dict(reform=R, item="returners in the reform cohorts (athlete-federation records)", value=len(r)))
    rows.append(dict(reform=R, item="distinct persons", value=r.xid.nunique())); rows.append(dict(reform=R, item="persons in two or more federations", value=int((multi > 1).sum())))
    fd = ["fed_" + f for f in sorted(a.fed.unique()) if f not in ("IWF", sorted(a.fed.unique())[0])]
    d = a[(a.returned == 1) & (a.near == 1) & (a.fed != "IWF")]; res = aipw_att(d, "down", XB + fd)
    rows.append(dict(reform=R, item="effect on moving down, near group, national federations only", value=100 * res["est"], se=100 * res["se"], ess0=res["ess0"], y1=100 * res["y1"], cf=100 * res["cf"], y0=100 * res["y0"]))
c8 = pd.DataFrame(rows); c8.to_csv(os.path.join(TAB, "c8_overlap.csv"), index=False); print(c8.round(3).to_string(index=False))
json.dump(dict(covariates=XB, note="AIPW-ATT, five-fold cross-fitting by athlete, propensity clipped to [0.01, 0.99], influence-function standard errors clustered by athlete"),
          open(os.path.join(LOG, "causal.json"), "w"), indent=1)
