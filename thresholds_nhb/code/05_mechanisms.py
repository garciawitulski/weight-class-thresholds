# 05_mechanisms.py: tests of the predictions of the choice framework on the 2018 and 2025 reforms (exploratory unless stated).
#   M1  asymmetry between losing mass to get under a limit below and gaining mass towards a limit above, at equal distance
#   M2  path dependence at limits that the reform removed
#   M3  speed: first competition under the new scale, time to return, 18-month horizon (2018)
#   M4  prior position in the old scale, and the two-dimensional distance surface
#   M5  incentive intensity: level, type of meeting, division, sex, places gained by changing class, Olympic classes
#   M6  mean change against individual reorganisation
#   M7  bunching below old and new limits over time, incumbents and entrants (population level)
exec(open("thresholds_nhb/code/00_config.py").read())
exec(open("thresholds_nhb/code/nhb_lib.py").read())
import warnings; warnings.filterwarnings("ignore")
XB = COV + ["dL", "dU"]
def fdum(a): return ["fed_" + f for f in sorted(a.fed.unique())[1:]]
def eff(d, y, X, scale=100):
    r = aipw_att(d, y, X); return dict(est=scale * r["est"], se=scale * r["se"], y1=scale * r["y1"], cf=scale * r["cf"], n1=r["n1"], n0=r["n0"], y0=scale * r["y0"], ess0=r["ess0"])
RET = {}
for R in PAIRS:
    a = load_reform(R); r = a[a.returned == 1].copy()
    r["near_lo"] = ((r.L_lo - r.w1) >= 0) & ((r.L_lo - r.w1) <= 1); r["near_up"] = ((r.L_up - r.w1) >= 0) & ((r.L_up - r.w1) <= 1)
    r["near_lo"] = r.near_lo.astype(float); r["near_up"] = r.near_up.astype(float)
    r["band0"] = np.floor(r.kg_below_old); r["same_band"] = (np.floor(r.old_up - r.w1) == r.band0).astype(float)      # same 1-kg band of the old scale as at baseline
    r["moved2"] = ((r.loss2 == 1) | (r.gain2 == 1)).astype(float); r["changed_class"] = ((r.down == 1) | (r.up_class == 1)).astype(float)
    RET[R] = r

# ---------------- M1: asymmetry ----------------
rows = []; DB = [0, 1, 2, 3, 4, 5, 6, 8, 100]
for R in PAIRS:
    r = RET[R]; fd = fdum(r)
    for side, dist, reach, sign in [("limit below (requires losing mass)", "dL", "near_lo", -1), ("limit above (requires gaining mass)", "dU", "near_up", 1)]:
        b = pd.cut(r[dist], DB, right=False, labels=BLAB).astype(object)
        for g in BLAB:
            d = r[b == g]
            if (d.D == 1).sum() < 60 or (d.D == 0).sum() < 60: continue
            rows.append(dict(reform=R, side=side, bin=g, outcome="within 1 kg of the limit, admissible side", **eff(d, reach, XB + fd)))
            a1 = d[d.D == 1].dmass; a0 = d[d.D == 0].dmass
            e = dict(est=sign * (a1.mean() - a0.mean()), se=np.sqrt(a1.var() / len(a1) + a0.var() / len(a0)), y1=sign * a1.mean(), cf=sign * a0.mean(), n1=len(a1), n0=len(a0), y0=sign * a0.mean(), ess0=float(len(a0)))
            rows.append(dict(reform=R, side=side, bin=g, outcome="mean change of mass towards the limit (%)", **e))
            rows.append(dict(reform=R, side=side, bin=g, outcome="change of 2% or more towards the limit", **eff(d, "loss2" if sign < 0 else "gain2", XB + fd)))
m1 = pd.DataFrame(rows); m1.to_csv(os.path.join(TAB, "m1_asymmetry.csv"), index=False)
print(m1.pivot_table(index=["reform", "outcome", "side"], columns="bin", values="est")[BLAB].round(1).to_string())
# contrast at equal distance (1-4%), with the two estimates treated as independent (different athletes for the most part)
rows = []
for R in PAIRS:
    r = RET[R]; fd = fdum(r)
    lo = eff(r[(r.dL >= 1) & (r.dL < 4)], "loss2", XB + fd); up = eff(r[(r.dU >= 1) & (r.dU < 4)], "gain2", XB + fd)
    lo2 = eff(r[(r.dL >= 1) & (r.dL < 4)], "near_lo", XB + fd); up2 = eff(r[(r.dU >= 1) & (r.dU < 4)], "near_up", XB + fd)
    for nm, x, y in [("change of 2% or more towards the limit", lo, up), ("within 1 kg of the limit, admissible side", lo2, up2)]:
        dlt = x["est"] - y["est"]; se = np.hypot(x["se"], y["se"])
        rows.append(dict(reform=R, outcome=nm, below=x["est"], below_se=x["se"], above=y["est"], above_se=y["se"], difference=dlt, se=se, p=2 * stats.norm.sf(abs(dlt / se))))
m1c = pd.DataFrame(rows); m1c.to_csv(os.path.join(TAB, "m1_asymmetry_contrast.csv"), index=False); print(m1c.round(3).to_string(index=False))

# ---------------- M2: path dependence at removed limits ----------------
rows = []
for R in PAIRS:
    r = RET[R]; fd = fdum(r)
    for nm, m in [("bunched under an old limit at baseline (within 1 kg)", r.band0 == 0), ("1-2 kg under an old limit", r.band0 == 1), ("2-4 kg under an old limit", r.band0.isin([2, 3]))]:
        rows.append(dict(reform=R, group=nm, outcome="follow-up mass in the same 1-kg band as baseline", **eff(r[m], "same_band", XB + fd)))
        rows.append(dict(reform=R, group=nm, outcome="within 1 kg under a limit of the new scale", **eff(r[m], "at_new_limit", XB + fd)))
        rows.append(dict(reform=R, group=nm, outcome="mean change of mass (%)", **eff(r[m], "dmass", XB + fd, 1)))
    # within the reform cohort: persistence of bunched athletes against athletes 1-4 kg under the old limit (no limit acts on either band)
    d = r[(r.D == 1) & r.band0.isin([0, 1, 2, 3])].copy(); d["b0"] = (d.band0 == 0).astype(float); d["one"] = 1.0; d["y"] = 100 * d.same_band
    b, V = cl_ols(d.y, d[["one", "b0"] + COV + fd].values, d.xid)
    rows.append(dict(reform=R, group="reform cohort: bunched against 1-4 kg under the old limit", outcome="follow-up mass in the same 1-kg band as baseline (excess persistence)", est=b[1], se=np.sqrt(V[1, 1]), n1=int(d.b0.sum()), n0=int((1 - d.b0).sum())))
    d = r[(r.D == 0) & r.band0.isin([0, 1, 2, 3])].copy(); d["b0"] = (d.band0 == 0).astype(float); d["one"] = 1.0; d["y"] = 100 * d.same_band
    b, V = cl_ols(d.y, d[["one", "b0"] + COV + fd].values, d.xid)
    rows.append(dict(reform=R, group="comparison cohort: bunched against 1-4 kg under the old limit", outcome="follow-up mass in the same 1-kg band as baseline (pull of a limit in force)", est=b[1], se=np.sqrt(V[1, 1]), n1=int(d.b0.sum()), n0=int((1 - d.b0).sum())))
a18 = load_reform("R18"); r18 = a18[a18.returned_18m == 1].copy(); r18["band0"] = np.floor(r18.kg_below_old)
r18["same_band_18m"] = (np.floor(r18.old_up - r18.w1_18m) == r18.band0).astype(float)
d = r18[(r18.D == 1) & r18.band0.isin([0, 1, 2, 3])].copy(); d["b0"] = (d.band0 == 0).astype(float); d["one"] = 1.0; d["y"] = 100 * d.same_band_18m
b, V = cl_ols(d.y, d[["one", "b0"] + COV + fdum(a18)].values, d.xid)
rows.append(dict(reform="R18", group="reform cohort, 18 months: bunched against 1-4 kg under the old limit", outcome="follow-up mass in the same 1-kg band as baseline (excess persistence)", est=b[1], se=np.sqrt(V[1, 1]), n1=int(d.b0.sum()), n0=int((1 - d.b0).sum())))
m2 = pd.DataFrame(rows); m2.to_csv(os.path.join(TAB, "m2_path_dependence.csv"), index=False); print(m2.round(2).to_string(index=False))

# ---------------- M3: speed ----------------
rows = []
for R in PAIRS:
    r = RET[R]; fd = fdum(r); n = r[r.dL < 3]
    rows.append(dict(reform=R, item="near group: at or below the new lower limit at the first competition", **eff(n, "down_first", XB + fd)))
    rows.append(dict(reform=R, item="near group: median follow-up mass at or below the new lower limit", **eff(n, "down", XB + fd)))
    rows.append(dict(reform=R, item="near group: days from the switch to the first competition", **eff(n, "days_to_first", XB + fd, 1)))
    f = r[r.dL >= 5]; rows.append(dict(reform=R, item="far group: days from the switch to the first competition", **eff(f, "days_to_first", XB + fd, 1)))
    m = n[n.n_post >= 2]; rows.append(dict(reform=R, item="near group with two or more competitions: share of them at or below the limit", **eff(m, "share_below", XB + fd)))
n18 = r18[r18.dL < 3]; fd = fdum(a18)
for y, nm in [("down_18m", "near group, 18 months: at or below the new lower limit"), ("gain2_18m", "near group, 18 months: gain of 2% or more"), ("loss2_18m", "near group, 18 months: loss of 2% or more")]:
    rows.append(dict(reform="R18", item=nm, **eff(n18, y, XB + fd)))
u18 = r18[(r18.dU >= 3) & (r18.dU < 8)]; u = RET["R18"]; u = u[(u.dU >= 3) & (u.dU < 8)]
rows.append(dict(reform="R18", item="3-8% under the new upper limit, 120 days: gain of 2% or more", **eff(u, "gain2", XB + fd)))
rows.append(dict(reform="R18", item="3-8% under the new upper limit, 18 months: gain of 2% or more", **eff(u18, "gain2_18m", XB + fd)))
rows.append(dict(reform="R18", item="3-8% under the new upper limit, 120 days: within 1 kg under a new limit", **eff(u, "at_new_limit", XB + fd)))
rows.append(dict(reform="R18", item="3-8% under the new upper limit, 18 months: within 1 kg under a new limit", **eff(u18, "at_new_limit_18m", XB + fd)))
m3 = pd.DataFrame(rows); m3.to_csv(os.path.join(TAB, "m3_speed.csv"), index=False); print(m3.round(2).to_string(index=False))

# ---------------- M4: prior position and the two-dimensional surface ----------------
rows = []
for R in PAIRS:
    r = RET[R]; fd = fdum(r); n = r[r.dL < 3]
    for nm, m in [("bunched under an old limit", n.bunched_old == 1), ("not bunched", n.bunched_old == 0)]:
        rows.append(dict(reform=R, split="prior position", level=nm, outcome="down", **eff(n[m], "down", XB + fd)))
    q = pd.qcut(n.kg_above_old / (n.old_up - n.old_lo), 3, labels=["bottom third of the old class", "middle third", "top third"]).astype(object)
    for g in ["bottom third of the old class", "middle third", "top third"]: rows.append(dict(reform=R, split="position within the old class", level=g, outcome="down", **eff(n[q == g], "down", XB + fd)))
    # interaction in a single model: does prior bunching add to distance?
    d = n.copy(); d["y"] = 100 * d.down; d["one"] = 1.0; d["D_b"] = d.D * d.bunched_old; d["D_dL"] = d.D * d.dL; d["D_dU"] = d.D * d.dU
    X = ["one", "D", "D_b", "D_dL", "D_dU", "bunched_old"] + XB + fd; b, V = cl_ols(d.y, d[X].values, d.xid)
    rows.append(dict(reform=R, split="single model", level="reform x bunched (additional effect, points)", outcome="down", est=b[2], se=np.sqrt(V[2, 2]), n1=int(d.D.sum()), n0=int((1 - d.D).sum())))
    rows.append(dict(reform=R, split="single model", level="reform x distance to the upper limit (points per 1%)", outcome="down", est=b[4], se=np.sqrt(V[4, 4]), n1=int(d.D.sum()), n0=int((1 - d.D).sum())))
    rows.append(dict(reform=R, split="single model", level="reform x distance to the lower limit (points per 1%)", outcome="down", est=b[3], se=np.sqrt(V[3, 3]), n1=int(d.D.sum()), n0=int((1 - d.D).sum())))
m4 = pd.DataFrame(rows); m4.to_csv(os.path.join(TAB, "m4_prior_position.csv"), index=False); print(m4.round(2).to_string(index=False))
rows = []; G2 = [(0, 2), (2, 4), (4, 6), (6, 100)]
def diff(d, y, scale=100):
    """Difference in means between reform and comparison cohorts within a cell of the two distances (cells are narrow in both
    distances, so no covariate adjustment; the weighted estimator is unstable in cells that hold a single class)."""
    a1 = d[d.D == 1][y].dropna(); a0 = d[d.D == 0][y].dropna()
    return dict(est=scale * (a1.mean() - a0.mean()), se=scale * np.sqrt(a1.var() / len(a1) + a0.var() / len(a0)), y1=scale * a1.mean(), cf=scale * a0.mean(), n1=len(a1), n0=len(a0))
both = pd.concat([RET["R18"].assign(reform_id="R18"), RET["R25"].assign(reform_id="R25")], ignore_index=True)
for R, r in [("R18", RET["R18"]), ("R25", RET["R25"]), ("both", both)]:
    for lo, hi in G2:
        for ulo, uhi in G2:
            d = r[(r.dL >= lo) & (r.dL < hi) & (r.dU >= ulo) & (r.dU < uhi)]
            if (d.D == 1).sum() < 60 or (d.D == 0).sum() < 60: continue                     # cells with fewer than 60 athletes in a cohort are left blank
            for y, sc in [("down", 100), ("dmass", 1), ("up_class", 100), ("at_new_limit", 100)]:
                rows.append(dict(reform=R, dL=f"{lo}-{hi}" if hi < 100 else f"{lo}+", dU=f"{ulo}-{uhi}" if uhi < 100 else f"{ulo}+", outcome=y, **diff(d, y, sc)))
m4s = pd.DataFrame(rows); m4s.to_csv(os.path.join(TAB, "m4_surface.csv"), index=False)
for y in ["down", "dmass"]:
    print(y); print(m4s[m4s.outcome == y].pivot_table(index=["reform", "dL"], columns="dU", values="est").round(1).to_string())

# ---------------- M5: incentive intensity ----------------
OLY18 = {"M": [61, 67, 73, 81, 96, 109], "F": [49, 55, 59, 64, 76, 87]}
rows = []
for R in PAIRS:
    r = RET[R]; fd = fdum(r); n = r[r.dL < 3].copy()
    n["lvl_t"] = np.where(n.lvl_miss == 1, "no valid total", pd.cut(n.lvl, [0, 33.34, 66.67, 100.01], right=False, labels=["lower third", "middle third", "upper third"]).astype(object))
    n["gain_t"] = np.where(n.rank_miss == 1, "not computed", pd.qcut(n.rank_gain_down.where(n.rank_miss == 0), 3, labels=["small gain of places", "medium", "large gain of places"]).astype(object))
    n["division"] = np.where(n.masters == 1, "masters", np.where(n.junior == 1, "junior", "open"))
    SPL = [("level (percentile of best total in old class)", "lvl_t"), ("places gained by moving to the lighter class", "gain_t"), ("division", "division"), ("sex", "sex"), ("federation", "fed")]
    if R == "R18":
        n["olympic"] = np.where([l in OLY18[s] for l, s in zip(n.L_lo, n.sex)], "lighter class on the Tokyo programme", "lighter class not on the programme"); SPL.append(("Olympic status of the lighter class", "olympic"))
    us = n[n.fed == "US"].copy(); us["meet"] = np.where(us.nat_base == 1, "competed in a national meet", "local meets only")
    for nm, col in SPL:
        for g, d in n.groupby(col):
            if (d.D == 1).sum() < 25 or (d.D == 0).sum() < 25: continue
            X = XB + ([] if col == "fed" else [c for c in fd if d[c].std() > 0]); rows.append(dict(reform=R, split=nm, level=g, **eff(d, "down", X)))
    for g, d in us.groupby("meet"): rows.append(dict(reform=R, split="type of meeting at baseline (United States)", level=g, **eff(d, "down", XB)))
    # continuous interactions in one model (near group): level and places gained
    d = n[(n.rank_miss == 0)].copy(); d["y"] = 100 * d.down; d["one"] = 1.0; d["D_gain"] = d.D * (d.rank_gain_down - d.rank_gain_down.mean()) / 10; d["D_lvl"] = d.D * (d.lvl - 50) / 10
    d["g10"] = d.rank_gain_down / 10; X = ["one", "D", "D_gain", "D_lvl", "g10"] + XB + fd; b, V = cl_ols(d.y, d[X].values, d.xid)
    rows.append(dict(reform=R, split="single model", level="reform x places gained (points per 10 percentile points)", est=b[2], se=np.sqrt(V[2, 2]), n1=int(d.D.sum()), n0=int((1 - d.D).sum())))
    rows.append(dict(reform=R, split="single model", level="reform x level (points per 10 percentile points)", est=b[3], se=np.sqrt(V[3, 3]), n1=int(d.D.sum()), n0=int((1 - d.D).sum())))
m5 = pd.DataFrame(rows); m5["p"] = 2 * stats.norm.sf(abs(m5.est / m5.se)); m5.to_csv(os.path.join(TAB, "m5_incentives.csv"), index=False); print(m5.round(2).to_string(index=False))

# ---------------- M6: mean change against individual reorganisation ----------------
rows = []
for R in PAIRS:
    r = RET[R]; fd = fdum(r)
    for y, nm, sc in [("dmass", "mean change of mass (%)", 1), ("absd", "mean absolute change (%)", 1), ("moved2", "changed mass by 2% or more in either direction", 100), ("loss2", "lost 2% or more", 100),
                      ("gain2", "gained 2% or more", 100), ("changed_class", "follow-up mass outside the class of the new scale that held the baseline mass", 100),
                      ("at_new_limit", "within 1 kg under a limit of the new scale", 100), ("at_old_limit", "within 1 kg under a limit of the old scale", 100)]:
        rows.append(dict(reform=R, outcome=nm, **eff(r, y, XB + fd, sc)))
    s1 = r[r.D == 1].dmass.std(); s0 = r[r.D == 0].dmass.std()
    rows.append(dict(reform=R, outcome="standard deviation of the change of mass (%), reform and comparison", y1=s1, cf=s0, est=s1 - s0, n1=int((r.D == 1).sum()), n0=int((r.D == 0).sum())))
m6 = pd.DataFrame(rows); m6.to_csv(os.path.join(TAB, "m6_reorganisation.csv"), index=False); print(m6.round(3).to_string(index=False))

# ---------------- M7: bunching over time (population level; records before the 2026 switch only) ----------------
perf = load_perf(); perf = perf[perf["div"].isin(["Open", "Junior", "Masters"])]
def band_counts(d, scale):
    """Weigh-ins within 1 kg under a limit of the scale, and in the reference bands 1-3 kg under and 0-2 kg over it (per kg)."""
    lo, up = around(d.bw.values, d.sex.values, scale); gap_up = up - d.bw.values; gap_lo = d.bw.values - lo
    at = (gap_up >= 0) & (gap_up <= 1); ref = ((gap_up > 1) & (gap_up <= 3)) | ((gap_lo > 0) & (gap_lo <= 2))
    return at.sum(), ref.sum() / 4
rows = []
first = perf.groupby("pid").date.min()
for R, old, new in [("R18", "S98", "S18"), ("R25", "S18", "S25")]:
    sw = dict(REFORMS[R]["switch"]);
    if R == "R18": sw["UK"] = "2018-10-01"
    for fed, S in sw.items():
        S = pd.Timestamp(S); d = perf[perf.fed == fed].copy(); d["q"] = np.floor((d.date - S).dt.days / 91.3125).astype(int); d = d[(d.q >= -8) & (d.q <= 7)]
        d["incumbent"] = d.pid.map(first) < S
        for q, g in d.groupby("q"):
            for who, gg in [("all", g), ("incumbents", g[g.incumbent]), ("entrants", g[~g.incumbent])]:
                if len(gg) < 100: continue
                ao, ro = band_counts(gg, old); an, rn = band_counts(gg, new)
                rows.append(dict(reform=R, fed=fed, quarter=int(q), who=who, n=len(gg), share_old=100 * ao / len(gg), share_new=100 * an / len(gg),
                                 excess_old=ao / max(ro, 1), excess_new=an / max(rn, 1)))
m7 = pd.DataFrame(rows); m7.to_csv(os.path.join(TAB, "m7_bunching_dynamics.csv"), index=False)
pool = m7[m7.who == "all"].groupby(["reform", "quarter"]).apply(lambda g: pd.Series(dict(excess_old=np.average(g.excess_old, weights=g.n), excess_new=np.average(g.excess_new, weights=g.n),
                                                                                         share_old=np.average(g.share_old, weights=g.n), share_new=np.average(g.share_new, weights=g.n), n=g.n.sum()))).reset_index()
pool.to_csv(os.path.join(TAB, "m7_bunching_pooled.csv"), index=False); print(pool.round(2).to_string(index=False))
pw = m7[m7.who != "all"].groupby(["reform", "who", "quarter"]).apply(lambda g: pd.Series(dict(excess_old=np.average(g.excess_old, weights=g.n), excess_new=np.average(g.excess_new, weights=g.n), n=g.n.sum()))).reset_index()
pw.to_csv(os.path.join(TAB, "m7_bunching_who.csv"), index=False); print(pw[pw.quarter >= 0].round(2).to_string(index=False))
