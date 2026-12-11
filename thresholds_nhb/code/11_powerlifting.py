# 11_powerlifting.py: the change of weight classes of the International Powerlifting Federation (IPF) on 1 January 2011,
# from OpenPowerlifting. Federations affiliated to the IPF adopted the new classes on that date; USA Powerlifting kept the old
# classes during 2011, which gives a contemporaneous comparison. Same construction as the weightlifting episodes.
exec(open("thresholds_nhb/code/00_config.py").read())
SCALES["IPFold"] = {"M": [52, 56, 60, 67.5, 75, 82.5, 90, 100, 110, 125], "F": [44, 48, 52, 56, 60, 67.5, 75, 82.5, 90]}
SCALES["IPFnew"] = {"M": [59, 66, 74, 83, 93, 105, 120], "F": [47, 52, 57, 63, 72, 84]}
exec(open("thresholds_nhb/code/nhb_lib.py").read())
import json, glob, warnings; warnings.filterwarnings("ignore")
PL = os.path.join(DATA, "pl"); os.makedirs(os.path.join(PL, "ep"), exist_ok=True)
src = os.path.join(CACHE.replace("owl_nhb", "opl"), "ipf_2006_2013.csv.gz")

# ---------- harmonise ----------
r = pd.read_csv(src, low_memory=False); n0 = len(r)
r = r[r.Event == "SBD"].copy()                                      # full competitions (squat, bench press and deadlift)
r["date"] = pd.to_datetime(r.Date, errors="coerce"); r["bw"] = pd.to_numeric(r.BodyweightKg, errors="coerce"); r["tot"] = pd.to_numeric(r.TotalKg, errors="coerce").fillna(0.0)
r["sex"] = r.Sex.map({"M": "M", "F": "F"}); r = r[r.sex.notna() & r.date.notna() & r.bw.between(35, 250)].copy()
lab = r.WeightClassKg.astype(str); r["lab_plus"] = lab.str.endswith("+"); r["lab_lim"] = pd.to_numeric(lab.str.replace("+", "", regex=False), errors="coerce")
ac = r.AgeClass.astype(str); dv = r.Division.astype(str).str.lower(); age = pd.to_numeric(r.Age, errors="coerce")
r["div"] = np.where(dv.str.contains("master") | (age >= 40), "Masters", np.where(dv.str.contains("jun|teen|youth|sub") | (age < 24), "Junior", "Open"))
r["usapl"] = r.Federation == "USAPL"; r["fed"] = np.where(r.usapl, "USAPL", "IPF11")           # IPF11: every other IPF affiliate, switch on 1 January 2011
INTL = ["IPF", "EPF", "NAPF", "AsianPF", "OceaniaPF", "AfricanPF", "FESUPO", "NordicPF", "CommonwealthPF"]
r["meet_type"] = np.where(r.Federation.isin(INTL), "international", "unclassified")
nm = r["lifter"] if "lifter" in r.columns else r["Name"]          # anonymous key in the shared extract
r["pid"] = r.fed + "|" + r.sex + "|" + nm; r["xid"] = r.sex + "|" + nm; r["key"] = nm; r["file"] = r.Federation + "|" + r.Date + "|" + r.MeetName.astype(str); r["event"] = r.MeetName
r = r.drop_duplicates(["pid", "date", "bw", "tot"])
def valid_in(scale):
    out = np.zeros(len(r), bool)
    for s in ("M", "F"):
        lims = SCALES[scale][s]; m = (r.sex == s).values; out |= m & np.where(r.lab_plus.values, r.lab_lim.values == lims[-1], np.isin(r.lab_lim.values, lims))
    return out
for sc in ["IPFold", "IPFnew"]: r["v_" + sc] = valid_in(sc) & r.lab_lim.notna().values
evt = r.groupby("file").agg(n_lab=("lab_lim", lambda s: s.notna().sum()), **{"n_" + sc: ("v_" + sc, "sum") for sc in ["IPFold", "IPFnew"]}).reset_index()
for sc in ["IPFold", "IPFnew"]: evt["sh_" + sc] = evt["n_" + sc] / evt.n_lab.clip(lower=1)
r = r.merge(evt[["file", "sh_IPFold", "sh_IPFnew"]], on="file", how="left"); r["valid_total"] = (r.tot > 0).astype(int)
r["natfed"] = r.Federation
perf = r[["fed", "pid", "xid", "key", "sex", "date", "file", "event", "meet_type", "div", "lab_lim", "lab_plus", "bw", "tot", "valid_total", "sh_IPFold", "sh_IPFnew", "natfed", "Equipment"]].copy()
perf.to_csv(os.path.join(PL, "perf_pl.csv.gz"), index=False)
r["ym"] = r.date.dt.to_period("Q").astype(str)
ch = r[(r.date >= "2010-01-01") & (r.date < "2013-01-01")].groupby(["fed", "ym"]).agg(n=("pid", "size"), old=("v_IPFold", "mean"), new=("v_IPFnew", "mean")).round(3)
ch.to_csv(os.path.join(TAB, "pl_label_chronology.csv")); print(ch.to_string())
print("records read %d, full-competition records kept %d, athletes %d; IPF11 %d, USAPL %d" % (n0, len(perf), perf.pid.nunique(), (perf.fed == "IPF11").sum(), (perf.fed == "USAPL").sum()))

# ---------- episodes ----------
reg = []
def make(eid, fed, S, mode, H):
    a = build_cohort(perf, fed, S, "IPFold", "IPFnew", mode, tag=eid)
    a = add_outcomes(a, perf, H); nf = perf[perf.fed == fed].groupby("pid").natfed.agg(lambda s: s.value_counts().index[0]); a["natfed"] = a.pid.map(nf)
    intl = perf[(perf.fed == fed) & (perf.meet_type == "international") & (perf.date < pd.Timestamp(S)) & (perf.date >= pd.Timestamp(S) - pd.Timedelta(days=365))].pid.unique()
    a["intl_base"] = a.pid.isin(intl).astype(float)
    a.to_csv(os.path.join(PL, "ep", eid + ".csv.gz"), index=False)
    i = a[a.edge == "interior"]; reg.append(dict(id=eid, fed=fed, switch=S, mode=mode, H=H, cohort=len(a), interior=len(i), returners=int(i.returned.sum()), near=int(((i.dL < 3) & (i.returned == 1)).sum())))
for H in (120, 365):
    make(f"PL_IPF11_R2011_h{H}", "IPF11", "2011-01-01", "real", H); make(f"PL_IPF11_P2009_h{H}", "IPF11", "2009-01-01", "pseudo", H)
    make(f"PL_USAPL_C2011_h{H}", "USAPL", "2011-01-01", "control", H); make(f"PL_USAPL_P2009_h{H}", "USAPL", "2009-01-01", "pseudo", H)
    for y in (2008, 2010): make(f"PL_IPF11_P{y}_h{H}", "IPF11", f"{y}-01-01", "pseudo", H)
reg = pd.DataFrame(reg); reg.to_csv(os.path.join(PL, "episodes_pl.csv"), index=False); print(reg.to_string(index=False))

# ---------- estimates ----------
XB = COV + ["dL", "dU"]
def lp(i): return pd.read_csv(os.path.join(PL, "ep", i + ".csv.gz"), parse_dates=["switch"], low_memory=False)
rows = []; bins = []
for H in (120, 365):
    a = pd.concat([lp(f"PL_IPF11_R2011_h{H}").assign(D=1), lp(f"PL_IPF11_P2009_h{H}").assign(D=0)], ignore_index=True); a = a[(a.edge == "interior") & (a.returned == 1)]
    for g, m in [("near (<3%)", a.dL < 3), ("middle (3-5%)", (a.dL >= 3) & (a.dL < 5)), ("far (5%+)", a.dL >= 5)]:
        for y in ["down", "at_new_limit", "at_old_limit", "loss2", "gain2", "dmass"]:
            res = aipw_att(a[m], y, XB); sc = 1 if y == "dmass" else 100
            rows.append(dict(design="reform cohort against two years earlier", horizon=H, group=g, outcome=y, est=sc * res["est"], se=sc * res["se"], y1=sc * res["y1"], cf=sc * res["cf"], n1=res["n1"], n0=res["n0"]))
    for b in BLAB:
        d = a[a.bin == b]
        if (d.D == 1).sum() >= 25 and (d.D == 0).sum() >= 25:
            res = aipw_att(d, "down", XB); bins.append(dict(horizon=H, bin=b, est=100 * res["est"], se=100 * res["se"], y1=100 * res["y1"], cf=100 * res["cf"], n1=res["n1"], n0=res["n0"]))
    # same months: federations that switched against USA Powerlifting, which had not
    c = pd.concat([lp(f"PL_IPF11_R2011_h{H}").assign(D=1), lp(f"PL_USAPL_C2011_h{H}").assign(D=0)], ignore_index=True); c = c[(c.edge == "interior") & (c.returned == 1)]
    for g, m in [("near (<3%)", c.dL < 3), ("far (5%+)", c.dL >= 5)]:
        res = aipw_att(c[m], "down", XB); rows.append(dict(design="same months: switched against USA Powerlifting (not yet switched)", horizon=H, group=g, outcome="down", est=100 * res["est"], se=100 * res["se"], y1=100 * res["y1"], cf=100 * res["cf"], n1=res["n1"], n0=res["n0"]))
    # USA Powerlifting in 2011 against 2009: classes announced by the IPF but not adopted
    u = pd.concat([lp(f"PL_USAPL_C2011_h{H}").assign(D=1), lp(f"PL_USAPL_P2009_h{H}").assign(D=0)], ignore_index=True); u = u[(u.edge == "interior") & (u.returned == 1)]
    res = aipw_att(u[u.dL < 3], "down", XB); rows.append(dict(design="USA Powerlifting 2011 against 2009 (classes not adopted)", horizon=H, group="near (<3%)", outcome="down", est=100 * res["est"], se=100 * res["se"], y1=100 * res["y1"], cf=100 * res["cf"], n1=res["n1"], n0=res["n0"]))
    # placebo: 2010 against 2008
    pz = pd.concat([lp(f"PL_IPF11_P2010_h{H}").assign(D=1), lp(f"PL_IPF11_P2008_h{H}").assign(D=0)], ignore_index=True); pz = pz[(pz.edge == "interior") & (pz.returned == 1)]
    res = aipw_att(pz[pz.dL < 3], "down", XB); rows.append(dict(design="placebo: 2010 against 2008", horizon=H, group="near (<3%)", outcome="down", est=100 * res["est"], se=100 * res["se"], y1=100 * res["y1"], cf=100 * res["cf"], n1=res["n1"], n0=res["n0"]))
pl1 = pd.DataFrame(rows); pl1.to_csv(os.path.join(TAB, "pl1_estimates.csv"), index=False); print(pl1.round(2).to_string(index=False))
pl2 = pd.DataFrame(bins); pl2.to_csv(os.path.join(TAB, "pl2_distance.csv"), index=False); print(pl2.round(2).to_string(index=False))
# by national federation (reform cohort against two years earlier, 365 days, near group)
a = pd.concat([lp("PL_IPF11_R2011_h365").assign(D=1), lp("PL_IPF11_P2009_h365").assign(D=0)], ignore_index=True); a = a[(a.edge == "interior") & (a.returned == 1) & (a.dL < 3)]; rows = []
for f, d in a.groupby("natfed"):
    if (d.D == 1).sum() >= 40 and (d.D == 0).sum() >= 40:
        res = aipw_att(d, "down", XB); rows.append(dict(federation=f, est=100 * res["est"], se=100 * res["se"], y1=100 * res["y1"], cf=100 * res["cf"], n1=res["n1"], n0=res["n0"]))
pl3 = pd.DataFrame(rows); pl3.to_csv(os.path.join(TAB, "pl3_federations.csv"), index=False); print(pl3.round(2).to_string(index=False)); print({k: round(v, 3) for k, v in meta(pl3.est, pl3.se).items()})

# ---------- bunching under old and new limits by quarter around 1 January 2011 (population level) ----------
def band_counts(d, scale):
    lo, up = around(d.bw.values, d.sex.values, scale); gap_up = up - d.bw.values; gap_lo = d.bw.values - lo
    at = (gap_up >= 0) & (gap_up <= 1); ref = ((gap_up > 1) & (gap_up <= 3)) | ((gap_lo > 0) & (gap_lo <= 2)); return at.sum(), ref.sum() / 4
SCALES["IPFold_only"] = {s: [l for l in SCALES["IPFold"][s] if l not in SCALES["IPFnew"][s]] for s in ("M", "F")}
SCALES["IPFnew_only"] = {s: [l for l in SCALES["IPFnew"][s] if l not in SCALES["IPFold"][s]] for s in ("M", "F")}
rows = []; S = pd.Timestamp("2011-01-01"); first = perf.groupby("pid").date.min()
for fed in ("IPF11", "USAPL"):
    d = perf[perf.fed == fed].copy(); d["q"] = np.floor((d.date - S).dt.days / 91.3125).astype(int); d = d[(d.q >= -8) & (d.q <= 7)]; d["incumbent"] = d.pid.map(first) < S
    for q, g in d.groupby("q"):
        for who, gg in [("all", g), ("incumbents", g[g.incumbent]), ("entrants", g[~g.incumbent])]:
            if len(gg) < 100: continue
            ao, ro = band_counts(gg, "IPFold_only"); an, rn = band_counts(gg, "IPFnew_only")       # limits removed and limits created (women's 52 kg is in both scales)
            rows.append(dict(fed=fed, quarter=int(q), who=who, n=len(gg), share_old=100 * ao / len(gg), share_new=100 * an / len(gg), excess_old=ao / max(ro, 1), excess_new=an / max(rn, 1)))
pl5 = pd.DataFrame(rows); pl5.to_csv(os.path.join(TAB, "pl5_bunching_dynamics.csv"), index=False); print(pl5[pl5.who == "all"].round(2).to_string(index=False))
