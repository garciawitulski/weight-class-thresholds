# 24_heterogeneity.py: does the response to new limits differ between athletes? Exploratory analysis added for the sports-science
# version. Primary outcome: moving down among returners up to 3% above a new lower limit (reform cohort against the cohort built
# two years earlier, the estimator of the main analysis repeated over five cross-fitting splits, median reported). Dimensions: sex, age group (with evidence of youth age), competitive
# level, experience, body mass and sport (weightlifting against powerlifting). For each dimension, the subgroup estimates are
# compared with a Wald test of equality (subgroups are disjoint sets of athletes) and with the joint test of the interaction terms
# of a linear probability model; all interaction tests form one family for the Benjamini-Hochberg and Holm corrections.
# Age-related outcomes for the youngest athletes: moving down, moving over the new upper limit (athletes up to 3% under it),
# gaining 2% or more of body mass (athletes 3 to 8% under a new upper limit) and losing 2% or more (up to 3% above a new lower limit).
# Outputs: tables/het_subgroups.csv, tables/het_tests.csv, tables/het_age_outcomes.csv, logs/heterogeneity.json
exec(open("thresholds_nhb/code/00_config.py").read())
exec(open("thresholds_nhb/code/nhb_lib.py").read())
exec(open("thresholds_nhb/code/ext_lib.py").read())   # aipw_med: median over five cross-fitting splits
import warnings; warnings.filterwarnings("ignore")
XB = COV + ["dL", "dU"]
def fdum(a): return ["fed_" + f for f in sorted(a.fed.unique())[1:]]

# ---------- youth evidence and experience, from every record of the harmonised file (youth divisions included) ----------
raw = pd.read_csv(RAW, dtype=str, keep_default_na=False, usecols=["fed", "date", "category", "lifter_name", "event", "gender"])
raw["date"] = pd.to_datetime(raw.date, errors="coerce"); raw = raw[raw.date.notna()]
lab = pd.Series(np.where(raw.fed == "AUS", raw.gender.astype(str), raw.category.astype(str)), index=raw.index); low = lab.str.lower()
raw["sex"] = np.select([low.str.contains(r"women|female|girl"), low.str.contains(r"\bmen|\bmale|boy")], ["F", "M"], default="")
YOUTH_EV = r"youth|u17|u15|u13|u-17|u-15|school|kids|under 1[3-7]|children"
youth = ((raw.fed == "US") & lab.str.contains("Age Group")) | ((raw.fed == "FFH") & lab.str.match(r"U1[0-7]\b")) \
        | ((raw.fed == "UK") & lab.str.contains(r"Youth|Under 1[3-7]|U1[3-7]|Development|Boy|Girl")) \
        | (raw.fed.isin(["CH", "IRE"]) & low.str.contains(r"yth|u1[0-7]")) | raw.event.str.contains(YOUTH_EV, case=False, regex=True)
raw["youth"] = youth.astype(int); raw["pid"] = raw.fed + "|" + raw.sex + "|" + raw.lifter_name.map(norm_name)
first_seen = raw.groupby("pid").date.min()
youth_rows = raw[raw.youth == 1][["pid", "date"]]

def add_groups(a):
    a = a.copy()
    yb = youth_rows.merge(a[["pid", "switch"]].drop_duplicates(), on="pid")
    yb = yb[(yb.date < yb.switch) & (yb.date >= yb.switch - pd.Timedelta(days=BASE_DAYS))]
    yset = set(zip(yb.pid, yb.switch)); a["youth_base"] = [int((p, s) in yset) for p, s in zip(a.pid, a.switch)]
    a["age_group"] = np.where(a.youth_base == 1, "youth (17 or younger)", np.where(a.junior == 1, "junior (under 20)", np.where(a.masters == 1, "masters (35 or older)", "open (senior)")))
    a["exp_years"] = (a.switch - a.pid.map(first_seen)).dt.days / 365.25
    # experience is truncated by the first year of each federation's records, which affects the cohorts built two years earlier more;
    # the top group therefore starts at 3 years, which every cohort can observe (records start at least 3 years before each baseline)
    a["experience"] = pd.cut(a.exp_years, [-1, 1, 3, 200], right=False, labels=["less than 1 year", "1 to 3 years", "3 years or more"]).astype(object)
    a["level"] = np.where(a.lvl_miss == 1, None, pd.cut(a.lvl, [0, 33.34, 66.67, 100.01], right=False, labels=["lower third", "middle third", "upper third"]).astype(object))
    t = a.groupby(["sex"]).w0.transform(lambda x: pd.qcut(x.rank(method="first"), 3, labels=False))
    a["mass"] = pd.Series(t, index=a.index).map({0: "lighter third", 1: "middle third", 2: "heavier third"})
    a["sex_g"] = a.sex.map({"F": "women", "M": "men"})
    # new lower limit lying at most 1.5 kg above a limit of the outgoing scale (in 2018 four of the women's new limits did)
    a["old_below_new"] = ((a.L_lo - a.old_lo >= 0) & (a.L_lo - a.old_lo <= 1.5)).astype(int)
    return a

DIMS = [("sex", "sex_g"), ("age group", "age_group"), ("competitive level", "level"), ("experience", "experience"), ("body mass", "mass")]
def eff(d, y, X, scale=100):
    r = aipw_med(d, y, X); return dict(est=scale * r["est"], se=scale * r["se"], n1=r["n1"], n0=r["n0"], y1=scale * r["y1"], cf=scale * r["cf"])
def wald_equal(est, se):
    est = np.asarray(est, float); w = 1 / np.asarray(se, float) ** 2; m = (w * est).sum() / w.sum(); q = (w * (est - m) ** 2).sum(); k = len(est)
    return q, k - 1, stats.chi2.sf(q, k - 1)
def lpm_interaction(d, col, y="down"):
    d = d.dropna(subset=[col, y]).copy(); d["yy"] = 100 * d[y]; levels = sorted(d[col].unique()); fd = fdum(d)
    G = pd.get_dummies(d[col]).astype(float)[levels[1:]]; DG = G.mul(d.D, axis=0); DG.columns = ["Dx" + str(c) for c in DG.columns]
    X = pd.concat([pd.Series(1.0, index=d.index, name="one"), d[["D"]].astype(float), G, DG, d[XB + fd].astype(float)], axis=1)
    X = X.loc[:, X.std() > 0].copy(); X["one"] = 1.0
    b, V = cl_ols(d.yy, X.values, d.xid); idx = [list(X.columns).index(c) for c in DG.columns if c in X.columns]
    bb = b[idx]; VV = V[np.ix_(idx, idx)]; w = float(bb @ np.linalg.pinv(VV) @ bb)
    return w, len(idx), stats.chi2.sf(w, len(idx))

rows, tests, agerows = [], [], []
RET = {}
for R in ["R18", "R25"]:
    a = add_groups(load_reform(R)); RET[R] = a
    r = a[a.returned == 1]; n = r[r.dL < 3]
    for dim, col in DIMS:
        gl = []
        for g, d in n.dropna(subset=[col]).groupby(col):
            if (d.D == 1).sum() < 25 or (d.D == 0).sum() < 25: continue
            fd = [c for c in fdum(d) if d[c].std() > 0]; e = eff(d, "down", XB + fd); gl.append((g, e))
            rows.append(dict(reform=R, dimension=dim, group=g, outcome="moving down", **e))
        if len(gl) >= 2:
            q, df, p = wald_equal([e["est"] for _, e in gl], [e["se"] for _, e in gl]); wl, dfl, pl = lpm_interaction(n[n[col].isin([g for g, _ in gl])], col)
            tests.append(dict(reform=R, dimension=dim, groups=len(gl), chi2=q, df=df, p=p, chi2_lpm=wl, p_lpm=pl))
    # outcomes for age groups (youngest athletes)
    sets = [("moving down", "down", r.dL < 3), ("over the new upper limit", "up_class", r.dU < 3), ("gain of 2% or more of body mass", "gain2", (r.dU >= 3) & (r.dU < 8)),
            ("loss of 2% or more of body mass", "loss2", r.dL < 3)]
    for nm, y, m in sets:
        for g, d in r[m].groupby("age_group"):
            if (d.D == 1).sum() < 25 or (d.D == 0).sum() < 25: continue
            fd = [c for c in fdum(d) if d[c].std() > 0]; agerows.append(dict(reform=R, outcome=nm, age_group=g, **eff(d, y, XB + fd)))
# sex, separating athletes whose new lower limit lies at most 1.5 kg above a limit of the outgoing scale (where the comparison
# cohort also gathered); in 2018 half of the women near a new limit were in that position and none of the men
for R in ["R18", "R25"]:
    r = RET[R]; n = r[(r.returned == 1) & (r.dL < 3)]
    for (sx, ob), d in n.groupby(["sex_g", "old_below_new"]):
        if (d.D == 1).sum() < 25 or (d.D == 0).sum() < 25: continue
        fd = [c for c in fdum(d) if d[c].std() > 0]
        rows.append(dict(reform=R, dimension="sex, by position of the old limit", group=f"{sx}, " + ("old limit up to 1.5 kg below the new one" if ob else "no old limit just below"), outcome="moving down", **eff(d, "down", XB + fd)))
sub = pd.DataFrame(rows)

# pooled across the two reforms (inverse-variance, fixed effect) and its test of equality
for dim, col in DIMS:
    s = sub[sub.dimension == dim]; pooled = []
    for g, x in s.groupby("group"):
        if set(x.reform) != {"R18", "R25"}: continue
        w = 1 / x.se ** 2; est = (w * x.est).sum() / w.sum(); se = np.sqrt(1 / w.sum()); pooled.append((g, est, se))
        rows.append(dict(reform="pooled", dimension=dim, group=g, outcome="moving down", est=est, se=se, n1=int(x.n1.sum()), n0=int(x.n0.sum())))
    if len(pooled) >= 2:
        q, df, p = wald_equal([e for _, e, _ in pooled], [s_ for _, _, s_ in pooled]); tests.append(dict(reform="pooled", dimension=dim, groups=len(pooled), chi2=q, df=df, p=p))

# ---------- powerlifting: sex and age (the powerlifting file records age) ----------
PL = os.path.join(DATA, "pl")
def lp(i): return pd.read_csv(os.path.join(PL, "ep", i + ".csv.gz"), parse_dates=["switch"], low_memory=False)
ext = pd.read_csv(os.path.join(DATA, "raw", "ipf_2006_2013.csv.gz"), low_memory=False)
ext = ext[ext.Event == "SBD"].copy(); ext["date"] = pd.to_datetime(ext.Date, errors="coerce"); ext["age"] = pd.to_numeric(ext.Age, errors="coerce")
ext["fed"] = np.where(ext.Federation == "USAPL", "USAPL", "IPF11"); ext["pid"] = ext.fed + "|" + ext.Sex + "|" + ext.lifter
pa = pd.concat([lp("PL_IPF11_R2011_h120").assign(D=1), lp("PL_IPF11_P2009_h120").assign(D=0)], ignore_index=True)
pa = pa[(pa.edge == "interior") & (pa.returned == 1)].copy()
eb = ext.merge(pa[["pid", "switch"]].drop_duplicates(), on="pid"); eb = eb[(eb.date < eb.switch) & (eb.date >= eb.switch - pd.Timedelta(days=BASE_DAYS))]
age0 = eb.groupby(["pid", "switch"]).age.min()
pa["age0"] = [age0.get((p, s), np.nan) for p, s in zip(pa.pid, pa.switch)]
pa["age_group"] = pd.cut(pa.age0, [0, 18, 24, 40, 120], right=False, labels=["sub-junior (under 18)", "junior (18 to 23)", "open (24 to 39)", "masters (40 or older)"]).astype(object)
pa["sex_g"] = pa.sex.map({"F": "women", "M": "men"})
pn = pa[pa.dL < 3]
for dim, col in [("sex", "sex_g"), ("age group", "age_group")]:
    gl = []
    for g, d in pn.dropna(subset=[col]).groupby(col):
        if (d.D == 1).sum() < 20 or (d.D == 0).sum() < 20: continue
        e = eff(d, "down", XB); gl.append((g, e)); rows.append(dict(reform="PL2011", dimension=dim, group=g, outcome="moving down", **e))
    if len(gl) >= 2:
        q, df, p = wald_equal([e["est"] for _, e in gl], [e["se"] for _, e in gl]); wl, dfl, pl = lpm_interaction(pn[pn[col].isin([g for g, _ in gl])].assign(**{f: 0.0 for f in []}), col)
        tests.append(dict(reform="PL2011", dimension=dim, groups=len(gl), chi2=q, df=df, p=p, chi2_lpm=wl, p_lpm=pl))
for nm, y, m in [("moving down", "down", pa.dL < 3), ("over the new upper limit", "up_class", pa.dU < 3), ("loss of 2% or more of body mass", "loss2", pa.dL < 3)]:
    for g, d in pa[m].groupby("age_group"):
        if (d.D == 1).sum() < 20 or (d.D == 0).sum() < 20: continue
        agerows.append(dict(reform="PL2011", outcome=nm, age_group=g, **eff(d, y, XB)))

# ---------- sport: weightlifting (two reforms pooled) against powerlifting ----------
wl = []
for R in ["R18", "R25"]:
    r = RET[R]; r = r[(r.returned == 1) & (r.dL < 3)]; wl.append(eff(r, "down", XB + fdum(r)))
w = np.array([1 / e["se"] ** 2 for e in wl]); est_wl = (w * np.array([e["est"] for e in wl])).sum() / w.sum(); se_wl = np.sqrt(1 / w.sum())
e_pl = eff(pn, "down", XB)
rows += [dict(reform="sport", dimension="sport", group="weightlifting (2018 and 2025 pooled)", outcome="moving down", est=est_wl, se=se_wl),
         dict(reform="sport", dimension="sport", group="powerlifting (2011)", outcome="moving down", est=e_pl["est"], se=e_pl["se"], n1=e_pl["n1"], n0=e_pl["n0"])]
q, df, p = wald_equal([est_wl, e_pl["est"]], [se_wl, e_pl["se"]]); tests.append(dict(reform="sport", dimension="sport", groups=2, chi2=q, df=df, p=p))

sub = pd.DataFrame(rows); te = pd.DataFrame(tests)
te["q_bh"] = bh(te.p.values); m = len(te); o = np.argsort(te.p.values); holm = np.empty(m); prev = 0.0
for rank, i in enumerate(o): prev = max(prev, min(1.0, (m - rank) * te.p.values[i])); holm[i] = prev
te["p_holm"] = holm
age = pd.DataFrame(agerows)
sub.to_csv(os.path.join(TAB, "het_subgroups.csv"), index=False); te.to_csv(os.path.join(TAB, "het_tests.csv"), index=False); age.to_csv(os.path.join(TAB, "het_age_outcomes.csv"), index=False)
log = {"youth_athletes_near": {R: int(((RET[R].returned == 1) & (RET[R].dL < 3) & (RET[R].youth_base == 1)).sum()) for R in RET},
       "tests": int(len(te)), "min_q_bh": float(te.q_bh.min())}
json.dump(log, open(os.path.join(LOG, "heterogeneity.json"), "w"), indent=1)
print(sub.round(2).to_string(index=False)); print(te.round(4).to_string(index=False)); print(age.round(2).to_string(index=False)); print(log)
