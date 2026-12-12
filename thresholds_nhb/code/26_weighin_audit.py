# 26_weighin_audit.py: audit of how the 2025 rules were implemented, added for the sports-science version.
# (1) The men's 98 kg class announced on 20 December 2024 and replaced by 94 kg on 8 May 2025: records with a 98 kg label in
#     the harmonised file (the cleaning step drops them because 98 kg belongs to no scale) and first use of the 94 kg class.
# (2) The weigh-in in the competition costume. From 26 July 2023 the IWF rules weighed athletes in their costume, deducted up to
#     250 g from athletes over the limit of their category and recorded the others as shown on the scale; from 17 March 2025 the
#     rules deduct 250 g from every athlete. The share of weigh-ins recorded exactly at the limit of the class entered (where an
#     athlete over the limit had just enough deducted) and over it is tabulated by federation and quarter.
# (3) Sensitivity of the 2025 estimates to the change in the recorded mass: (b) follow-up weigh-ins of the reform cohort taken
#     under the 250 g deduction put back on the basis of its baseline (+0.25 kg); (c, d) every weigh-in on the basis of body mass
#     without the costume (-0.25 kg for weigh-ins under the 2023 rule), with cohorts rebuilt from the adjusted records, under two
#     assumptions on when national federations adopted the 2023 rule. Same single split as the main analysis; the range over five
#     splits is recorded. The 2018 reform (both cohorts in underwear) and the 2026 reform (both windows under the 2025 rule) are not
#     affected.
# (4) Files that record class limits as body masses: listed, left out of the shares in (2), and the main 2018 and 2025 effects
#     re-estimated without the athletes who have a record from one of them.
# Outputs: tables/aud_labels98.csv, tables/aud_limit_records.csv, tables/aud_limit_periods.csv, tables/aud_weighin_2025.csv,
#          tables/aud_limit_files.csv, tables/aud_limit_files_sens.csv, logs/weighin_audit.json
exec(open("thresholds_nhb/code/00_config.py").read())
UNBLIND = True
exec(open("thresholds_nhb/code/nhb_lib.py").read())
exec(open("thresholds_nhb/code/ext_lib.py").read())
import warnings; warnings.filterwarnings("ignore")
XB = COV + ["dL", "dU"]
def fdum(a): return ["fed_" + f for f in sorted(a.fed.unique())[1:]]
perf = load_perf()

# ---------- (1) the 98 kg class ----------
raw = pd.read_csv(RAW, dtype=str, keep_default_na=False, usecols=["fed", "date", "category", "gender", "event"])
raw["date"] = pd.to_datetime(raw.date, errors="coerce")
lab = pd.Series(np.where(raw.fed == "AUS", raw.gender.astype(str), raw.category.astype(str)), index=raw.index)
w = raw[(raw.date >= "2024-12-01") & (raw.date < "2026-08-01")]
l98 = lab[w.index].str.contains(r"(?<![\d.])98(?:\.0)?\s*(?:kg|KG|Kg)?\s*$", regex=True) | lab[w.index].str.contains(r"(?<![\d.+])98\s*kg", case=False, regex=True)   # includes four youth +98 kg records in the UK
l94 = lab[w.index].str.contains(r"(?<![\d.+])94(?:\.0)?\s*(?:kg)?(?![\d.])", case=False, regex=True) & lab[w.index].str.lower().str.contains(r"\bm\d|\bm\b|men|male")
rows = []
for f in ["US", "IWF", "AUS", "UK", "FFH", "CH", "IRE"]:
    a = w[(w.fed == f) & l98]; b = w[(w.fed == f) & l94 & (w.date >= "2025-01-01")]
    rows.append(dict(fed=f, records_98=int(len(a)), first_98=str(a.date.min().date()) if len(a) else "", last_98=str(a.date.max().date()) if len(a) else "",
                     first_94_in_2025=str(b.date.min().date()) if len(b) else ""))
A1 = pd.DataFrame(rows)

# ---------- (2a) events whose files record the class limit in place of the body mass ----------
# Some results files give every athlete the limit of the class entered as body mass. An event with at least 15 weigh-ins in limited
# classes of which 80% or more equal the class limit is treated as such a file; these events are left out of the shares below and
# section (4) re-estimates the main effects without the athletes who have a record from one of them in either window.
e = perf[~perf.lab_plus & perf.lab_lim.notna()].assign(at=lambda d: (d.lab_lim - d.bw).round(2) == 0)
EV = e.groupby(["fed", "file"]).agg(event=("event", "first"), date=("date", "min"), n=("at", "size"), at_share=("at", "mean")).reset_index()
EV["limit_file"] = (EV.n >= 15) & (EV.at_share >= 0.8)
LIMF = set(map(tuple, EV.loc[EV.limit_file, ["fed", "file"]].astype(str).values))
perf["limit_file"] = [(f, str(x)) in LIMF for f, x in zip(perf.fed, perf.file)]

# ---------- (2) weigh-ins at and over the limit of the class entered ----------
p = perf[(perf.date >= "2021-01-01") & ~perf.lab_plus & perf.lab_lim.notna() & ~perf.limit_file].copy()
p["gap"] = (p.lab_lim - p.bw).round(2); p["quarter"] = p.date.dt.to_period("Q").astype(str)
q = p[(p.gap >= -0.3) & (p.gap <= 2.0)]
A2 = q.groupby(["fed", "quarter"]).apply(lambda g: pd.Series({"n": len(g), "over_limit_pct": 100 * (g.gap < 0).mean(), "at_limit_pct": 100 * (g.gap == 0).mean(),
                                                              "within_250g_pct": 100 * ((g.gap > 0) & (g.gap <= 0.25)).mean()})).reset_index()
A2 = A2[A2.n >= 80]
# the same shares by period of the IWF rules (federations adopted them at different dates; see the quarterly table)
q = q.assign(period=np.select([q.date < "2023-07-26", q.date < "2025-03-17"], ["underwear, no deduction (to 25 Jul 2023)", "costume, up to 250 g off if over (26 Jul 2023 to 16 Mar 2025)"],
                              default="costume, 250 g off for every athlete (from 17 Mar 2025)"))
A2p = q.groupby(["fed", "period"]).apply(lambda g: pd.Series({"n": len(g), "over_limit_pct": 100 * (g.gap < 0).mean(), "at_limit_pct": 100 * (g.gap == 0).mean(),
                                                              "within_250g_pct": 100 * ((g.gap > 0) & (g.gap <= 0.25)).mean()})).reset_index()

# ---------- (3) sensitivity of the 2025 estimates ----------
def post_rows(eid):
    a = load_ep(eid); r0 = a.iloc[0]
    _, post = episode_windows(perf, r0.fed, r0.switch, r0.old, r0.new, r0["mode"], H_DAYS)
    return post[post.pid.isin(a.pid)][["pid", "date", "bw"]]
POST = {e: post_rows(e) for pr in PAIRS["R25"] for e in pr}
A25 = load_reform("R25")
def recompute(a, shift_reform=None, shift_comp=None, fixed=None):
    out = a.copy(); w1n = {}
    for rid, cid in PAIRS["R25"]:
        for eid, D, sh in [(rid, 1, shift_reform), (cid, 0, shift_comp)]:
            pp = POST[eid].copy(); f = eid.split("_")[0]
            if sh and f in sh:
                t0, kg = sh[f]; pp.loc[pp.date >= pd.Timestamp(t0), "bw"] += kg
            w1n.update({(D, k): v for k, v in pp.groupby("pid").bw.median().items()})
    out["w1"] = [w1n.get((D, k), np.nan) for D, k in zip(out.D, out.pid)]
    r = out.returned == 1
    out["down"] = np.where(r, (out.w1 <= out.L_lo).astype(float), np.nan); out["up_class"] = np.where(r, (out.w1 > out.L_up).astype(float), np.nan)
    out["dmass"] = 100 * (out.w1 - out.w0) / out.w0
    return out
def est_set(a, label):
    r = a[a.returned == 1]; res = []
    sets = [("moving down, up to 3% above the new lower limit", r.dL < 3, "down", 100), ("moving down, within 1% above the new lower limit", r.dL < 1, "down", 100),
            ("over the new upper limit, up to 3% below it", r.dU < 3, "up_class", 100), ("mean change of mass (%), all athletes", r.dL > -1, "dmass", 1)]
    for nm, m, y, sc in sets:
        d = r[m]; xc = XB + [c for c in fdum(d) if d[c].std() > 0]; x = aipw_att(d, y, xc); xm = aipw_med(d, y, xc)
        res.append(dict(variant=label, outcome=nm, est=sc * x["est"], se=sc * x["se"], n1=x["n1"], n0=x["n0"], est_med5=sc * xm["est"], split_range=sc * xm["split_range"]))
    return res
DED = {"IWF": ("2025-03-17", 0.25), "UK": ("2025-03-13", 0.25), "US": ("2025-06-01", 0.25)}         # 250 g deducted from every athlete
# Weigh-ins on the basis of body mass without the costume. Under the 2023 rule an athlete weighed in the costume made the class with
# up to 250 g over its limit and was recorded at the limit, and under the 2025 rule 250 g is taken from every athlete, so both rules
# admit a costume mass up to the limit plus 250 g. With a costume of 250 g (the IWF's allowance), a weigh-in under the 2023 rule
# records body mass plus the costume, a weigh-in under the 2025 rule records body mass, and a weigh-in in underwear records body
# mass. Variants (c) and (d) subtract 250 g from every weigh-in under the 2023 rule, in both cohorts and both windows, and rebuild
# baseline masses, the new limits around them, the distances and the outcomes (national federations adopting the 2023 rule on
# 1 October or on 26 July 2023; the 2025 rule from 17 March 2025 at IWF events, 13 March 2025 in the United Kingdom and 1 June 2025
# in the United States; Australia and France are treated as applying the 2023 rule throughout their 2025 windows).
COST0 = {"IWF": "2023-07-26"}; DED0 = {"IWF": "2025-03-17", "UK": "2025-03-13", "US": "2025-06-01"}
def nude_perf(cost_nat):
    p_ = perf.copy(); sh = np.zeros(len(p_))
    for f in p_.fed.unique():
        c0 = pd.Timestamp(COST0.get(f, cost_nat)); d0 = pd.Timestamp(DED0.get(f, "2100-01-01"))
        sh[((p_.fed == f) & (p_.date >= c0) & (p_.date < d0)).values] = -0.25
    p_["bw"] = p_.bw + sh; return p_
def rebuild(pn):
    out_ = []
    for rid, cid in PAIRS["R25"]:
        parts = []
        for eid, Dv in [(rid, 1), (cid, 0)]:
            r0 = load_ep(eid).iloc[0]
            x = add_outcomes(build_cohort(pn, r0.fed, r0.switch, r0.old, r0.new, r0["mode"], tag=eid), pn, H_DAYS); x["D"] = Dv; parts.append(x)
        x = pd.concat(parts, ignore_index=True); x = x[x.edge == "interior"].copy(); x["pair"] = rid; out_.append(x)
    a_ = pd.concat(out_, ignore_index=True)
    for f in a_.fed.unique(): a_["fed_" + f] = (a_.fed == f).astype(float)
    return a_
out = []
out += est_set(recompute(A25), "(a) as recorded (main analysis)")
out += est_set(recompute(A25, DED), "(b) reform cohort: the 250 g deduction added back to its follow-up weigh-ins")
check = est_set(rebuild(perf), "rebuilt from the records, as recorded")       # must reproduce (a)
assert abs(check[0]["est"] - out[0]["est"]) < 1e-9 and check[0]["n1"] == out[0]["n1"], (check[0], out[0])
out += est_set(rebuild(nude_perf("2023-10-01")), "(c) every weigh-in without the costume (national federations adopting the 2023 rule on 1 Oct 2023)")
out += est_set(rebuild(nude_perf("2023-07-26")), "(d) every weigh-in without the costume (national federations adopting the 2023 rule on 26 Jul 2023)")
A3 = pd.DataFrame(out)

# ---------- (4) main effects without athletes who have a record from an event that records class limits ----------
def flagged(eid):
    a = load_ep(eid); r0 = a.iloc[0]
    base, post = episode_windows(perf, r0.fed, r0.switch, r0.old, r0.new, r0["mode"], H_DAYS)
    x = pd.concat([base, post]); x = x[x.pid.isin(a.pid)]
    return set(x.loc[x.limit_file, "pid"])
out4 = []
for R in ["R18", "R25"]:
    a = load_reform(R); FL = {e: flagged(e) for pr in PAIRS[R] for e in pr}
    a["episode_id"] = np.where(a.D == 1, a.pair, a.pair.map(dict(PAIRS[R])))
    a["limit_file"] = [k in FL[e] for e, k in zip(a.episode_id, a.pid)]
    r = a[a.returned == 1]
    for nm, keep in [("all returners (main analysis)", np.ones(len(r), bool)), ("without athletes with a record from such an event", ~r.limit_file.values)]:
        for onm, m, y, sc in [("moving down, up to 3% above the new lower limit", r.dL < 3, "down", 100), ("mean change of mass (%), all athletes", r.dL > -1, "dmass", 1)]:
            d = r[m & keep]; x = aipw_med(d, y, XB + [c for c in fdum(d) if d[c].std() > 0])      # median over five splits (one split is unstable here)
            out4.append(dict(reform=R, sample=nm, outcome=onm, est=sc * x["est"], se=sc * x["se"], n1=x["n1"], n0=x["n0"],
                             flagged_reform=int(r[m & (r.D == 1)].limit_file.sum()), flagged_comparison=int(r[m & (r.D == 0)].limit_file.sum())))
A4 = pd.DataFrame(out4)
EV[EV.limit_file].sort_values("date").to_csv(os.path.join(TAB, "aud_limit_files.csv"), index=False); A4.to_csv(os.path.join(TAB, "aud_limit_files_sens.csv"), index=False)
A1.to_csv(os.path.join(TAB, "aud_labels98.csv"), index=False); A2.to_csv(os.path.join(TAB, "aud_limit_records.csv"), index=False); A2p.to_csv(os.path.join(TAB, "aud_limit_periods.csv"), index=False); A3.to_csv(os.path.join(TAB, "aud_weighin_2025.csv"), index=False)
iwf = A2[A2.fed == "IWF"].set_index("quarter").at_limit_pct
log = dict(limit_files=int(EV.limit_file.sum()), limit_file_records=int(EV.loc[EV.limit_file, "n"].sum()), labelled_records=int(EV.n.sum()),
           iwf_at_limit_2021Q2_2023Q2=round(float(iwf.loc["2021Q2":"2023Q2"].mean()), 1), iwf_at_limit_2023Q3_2024Q4=round(float(iwf.loc["2023Q3":"2024Q4"].mean()), 1),
           iwf_at_limit_2025Q3_2026Q4=round(float(iwf.loc["2025Q3":"2026Q4"].mean()), 1))
json.dump(log, open(os.path.join(LOG, "weighin_audit.json"), "w"), indent=1)
print(A1.to_string(index=False)); print(A3.round(2).to_string(index=False)); print(A4.round(2).to_string(index=False)); print(log)
