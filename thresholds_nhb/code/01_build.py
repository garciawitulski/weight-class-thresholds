# 01_build.py: download OpenWeightlifting at the pinned commit, harmonise the federations' files, parse sex, division and
# class label, apply the cleaning and name-linkage rules, and classify each competition by the scale its labels use.
# Output: data/perf.csv.gz (one row per performance), data/events.csv.gz (one row per competition file),
#         tables/cleaning_flow.csv, tables/label_chronology.csv, logs/build.json
exec(open("thresholds_nhb/code/00_config.py").read())
import glob, subprocess

def git(*a): return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout.strip()
if not os.path.isdir(os.path.join(REPO, ".git")):
    os.makedirs(CACHE, exist_ok=True); git("clone", "--quiet", OWL_URL, REPO)
if git("-C", REPO, "rev-parse", "HEAD") != OWL_COMMIT:
    git("-C", REPO, "fetch", "--quiet", "origin"); git("-C", REPO, "checkout", "--quiet", OWL_COMMIT)
log = {"commit": git("-C", REPO, "log", "-1", "--format=%H %cI")}

# ---------- harmonise ----------
ren = {"meet": "event", "lifter": "lifter_name", "body_weight_(kg)": "bodyweight", "age_category": "category",
       "snatch_lift_1": "snatch_1", "snatch_lift_2": "snatch_2", "snatch_lift_3": "snatch_3",
       "c&j_lift_1": "cj_1", "c&j_lift_2": "cj_2", "c&j_lift_3": "cj_3", "best_c&j": "best_cj"}
FEDS = ["US", "IWF", "AUS", "UK", "FFH", "CH", "IRE"]          # Norway is left out: its body-mass field holds the class, not the weigh-in
frames = []
for f in FEDS:
    for x in sorted(glob.glob(os.path.join(REPO, "event_data", f, "*.csv"))):
        try: d = pd.read_csv(x, dtype=str, keep_default_na=False)
        except Exception as e: print("could not read", x, e); continue
        d = d.rename(columns=ren); d["fed"] = f; d["file"] = os.path.basename(x).replace(".csv", ""); frames.append(d)
owl = pd.concat(frames, ignore_index=True)
owl.to_csv(RAW, index=False, compression={"method": "gzip", "mtime": 0})          # fixed gzip timestamp: the file hash is reproducible
log["raw_rows"] = int(len(owl)); log["raw_sha256"] = sha256_file(RAW)
owl["date"] = pd.to_datetime(owl["date"], errors="coerce")
for c in ["bodyweight", "total", "best_snatch", "best_cj"]: owl[c] = pd.to_numeric(owl[c], errors="coerce")
owl["key"] = owl.lifter_name.map(norm_name)

# ---------- sex, division and class label ----------
lab = pd.Series(np.where(owl.fed == "AUS", owl.gender.astype(str), owl.category.astype(str)), index=owl.index)
low = lab.str.lower()
owl["sex"] = np.select([low.str.contains(r"women|female|girl"), low.str.contains(r"\bmen|\bmale|boy")], ["F", "M"], default="")
num = lab.str.extract(r"(\d+(?:\.\d+)?)\D*$")[0]
owl["lab_lim"] = pd.to_numeric(num, errors="coerce")
owl["lab_plus"] = lab.str.contains(r"(?:\+\s*\d+(?:\.\d+)?\s*(?:kg)?\s*$)|(?:\d\s*\+\s*(?:kg)?\s*$)|(?:>\s*\d+(?:\.\d+)?\s*(?:kg)?\s*$)", case=False, regex=True)
ev = owl.event.astype(str)
YOUTH_EV = r"youth|u17|u15|u13|u-17|u-15|school|kids|under 1[3-7]|children"
div = pd.Series("Open", index=owl.index)
us = owl.fed == "US"
div[us] = np.select([lab[us].str.match(r"Open (Men|Women)'s"), lab[us].str.startswith("Junior"), lab[us].str.contains("Masters")],
                    ["Open", "Junior", "Masters"], default="Excluded")                       # age groups and unlabelled divisions
iwf = owl.fed == "IWF"; div[iwf & ev.str.contains("junior", case=False)] = "Junior"
uk = owl.fed == "UK"
div[uk] = np.select([lab[uk].str.contains(r"Youth|Development|Boy|Girl"), lab[uk].str.contains("Masters"), lab[uk].str.contains("Junior")],
                    ["Excluded", "Masters", "Junior"], default="Open")
ffh = owl.fed == "FFH"
div[ffh] = np.select([lab[ffh].str.startswith("SEN"), lab[ffh].str.startswith("U20"), lab[ffh].str.match(r"[MW]\d")],
                     ["Open", "Junior", "Masters"], default="Excluded")                      # U13, U15 and U17 use youth scales
ce = owl.fed.isin(["CH", "IRE"])
div[ce] = np.select([low[ce].str.contains(r"yth|u1[0-7]"), low[ce].str.contains(r"\b[mw]\d{2}\b"), low[ce].str.contains(r"\bjr\b|u20")],
                    ["Excluded", "Masters", "Junior"], default="Open")
div[~us & ev.str.contains(YOUTH_EV, case=False, regex=True)] = "Excluded"
owl["div"] = div
def meet_type(e):
    e = str(e).lower()
    if re.search(r"national|american open|olympic trials|north american|world championships|pan american", e): return "national"
    return "local"
owl["meet_type"] = np.where(us, ev.map(meet_type), np.where(iwf, "international", "unclassified"))

# ---------- cleaning ----------
flow = []
def step(name, d0, d1):
    for f in FEDS: flow.append({"fed": f, "step": name, "n": int((d1.fed == f).sum()), "removed": int((d0.fed == f).sum() - (d1.fed == f).sum())})
r = owl.copy(); flow += [{"fed": f, "step": "Records in the repository", "n": int((r.fed == f).sum()), "removed": 0} for f in FEDS]
r0 = r; r = r[~r.duplicated(["fed", "file", "key", "category", "gender", "bodyweight", "snatch_1", "snatch_2", "snatch_3", "cj_1", "cj_2", "cj_3", "total"])]
step("Exact duplicate rows removed", r0, r)
r0 = r; r = r[(r.sex != "") & r.date.notna() & (r.date < DATA_END)]; step("Sex or date missing", r0, r)
r0 = r; r = r[r["div"] != "Excluded"]; step("Youth, age-group or unlabelled divisions (youth scales)", r0, r)
r0 = r; r = r[r.bodyweight.between(35, 250)]; step("Body mass missing, below 35 kg or above 250 kg", r0, r)
senior_ok = np.array([(l in SENIOR[s]) for l, s in zip(r.lab_lim, r.sex)])
r0 = r; r = r[(r.fed == "US") | senior_ok]; step("Class label outside the senior scales (federations other than the US)", r0, r)
r = r.rename(columns={"bodyweight": "bw", "total": "tot"})
r["pid"] = r.fed + "|" + r.sex + "|" + r.key
# the same performance published twice: same athlete key and date, body mass within 0.5 kg (keep Open, then Junior, then Masters)
r["pri"] = r["div"].map({"Open": 0, "Junior": 1, "Masters": 2}); r["fnum"] = pd.to_numeric(r.file, errors="coerce").fillna(0)
r = r.sort_values(["pid", "date", "bw", "pri", "fnum"]).reset_index(drop=True)
gsz = r.groupby(["pid", "date"]).bw.transform("size")
multi = r[gsz > 1]; drop = []
for (pid, dt), g in multi.groupby(["pid", "date"], sort=False):
    kept = []
    for i, w in zip(g.index, g.bw):
        if any(abs(w - r.at[j, "bw"]) <= 0.5 for j in kept): drop.append(i)
        else: kept.append(i)
r0 = r; r = r.drop(index=drop); step("Same performance published twice (same date, body mass within 0.5 kg)", r0, r)
# homonyms: two weigh-ins on the same day differing by more than 10%, or two or more records discordant with the trajectory
sd = r.groupby(["pid", "date"]).bw.agg(lambda x: np.log(x.max() / x.min()) if len(x) > 1 else 0.0)
hom1 = set(sd[sd > np.log(1.10)].index.get_level_values(0))
r = r.sort_values(["pid", "date", "fnum"]); lw = np.log(r.bw); g = r.groupby("pid")
d_prev = lw - np.log(g.bw.shift()); d_next = np.log(g.bw.shift(-1)) - lw
span = (g.date.shift(-1) - g.date.shift()).dt.days; prev_next = (np.log(g.bw.shift(-1)) - np.log(g.bw.shift())).abs()
discord = (d_prev.abs() > 0.15) & (d_next.abs() > 0.15) & (np.sign(d_prev) == -np.sign(d_next)) & (prev_next < 0.10) & (span <= 365)
nd = discord.groupby(r.pid).sum(); hom2 = set(nd[nd >= 2].index)
single = discord & r.pid.map(nd).eq(1)
r0 = r; r = r[~single]; step("Isolated record discordant with the athlete's trajectory", r0, r)
r0 = r; r = r[~r.pid.isin(hom1 | hom2)]; step("Name keys excluded as confirmed homonyms", r0, r)
flow += [{"fed": f, "step": "Athletes (sex and name keys) in the cleaned data", "n": int(r[r.fed == f].pid.nunique()), "removed": 0} for f in FEDS]
# person key across federations (used to cluster standard errors). The IWF and the French federation print "SURNAME Given", the
# others "Given Surname", so records are linked when they share sex, first given name and a surname token (union-find).
def person_candidates(name):
    toks = [(norm_name(t), t.isupper()) for t in re.split(r"\s+", str(name).strip())]; toks = [(t, u and len(t) > 1) for t, u in toks if t]
    if not toks: return []
    if toks[0][1] and not all(u for _, u in toks):                # surname first: leading upper-case run, then given names
        k = 0
        while k < len(toks) and toks[k][1]: k += 1
        return [(toks[k][0], t) for t, _ in toks[:k]]
    return [(toks[0][0], toks[-1][0] if len(toks) > 1 else "")]
nm = r[["sex", "key", "lifter_name"]].drop_duplicates(["sex", "key"]).reset_index(drop=True)
parent = list(range(len(nm)))
def find(i):
    while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
    return i
first_seen = {}
for i, (sx, nme) in enumerate(zip(nm.sex, nm.lifter_name)):
    for c in person_candidates(nme):
        k = (sx,) + c
        if k in first_seen: parent[find(i)] = find(first_seen[k])
        else: first_seen[k] = i
nm["xid"] = ["x%06d" % find(i) for i in range(len(nm))]
r = r.merge(nm[["sex", "key", "xid"]], on=["sex", "key"], how="left")
log_person = dict(name_keys=int(len(nm)), persons=int(nm.xid.nunique()), largest_cluster=int(nm.xid.value_counts().max()),
                  clusters_with_3_or_more_keys=int((nm.xid.value_counts() >= 3).sum()))
r["valid_total"] = (r.tot > 0).astype(int)

# ---------- scale used by each competition ----------
def valid_in(scale):
    out = np.zeros(len(r), bool)
    for s in ("M", "F"):
        lims = SCALES[scale][s]; m = (r.sex == s).values
        ok = np.where(r.lab_plus.values, r.lab_lim.values == lims[-1], np.isin(r.lab_lim.values, lims))
        out |= m & ok
    return out
has_lab = r.lab_lim.notna().values
for sc in SCALES: r["v_" + sc] = valid_in(sc) & has_lab
r["has_lab"] = has_lab
evt = r.groupby(["fed", "file"]).agg(date=("date", "min"), date_max=("date", "max"), event=("event", "first"), n=("pid", "size"), n_lab=("has_lab", "sum"),
                                     **{"n_" + sc: ("v_" + sc, "sum") for sc in SCALES}).reset_index()
for sc in SCALES: evt["sh_" + sc] = evt["n_" + sc] / evt.n_lab.clip(lower=1)
evt.to_csv(os.path.join(DATA, "events.csv.gz"), index=False)
r = r.merge(evt[["fed", "file"] + ["sh_" + sc for sc in SCALES]], on=["fed", "file"], how="left")
keep = ["fed", "pid", "xid", "key", "sex", "date", "file", "event", "meet_type", "div", "lab_lim", "lab_plus", "bw", "tot", "valid_total"] + ["sh_" + sc for sc in SCALES]
r[keep].to_csv(os.path.join(DATA, "perf.csv.gz"), index=False)
pd.DataFrame(flow).to_csv(os.path.join(TAB, "cleaning_flow.csv"), index=False)

# label chronology by federation and month: records whose label is valid in each scale (labels only; no body mass is used)
r["ym"] = r.date.dt.to_period("M").astype(str)
chron = r[r.date >= "2012-01-01"].groupby(["fed", "ym"]).agg(n=("pid", "size"), **{sc: ("v_" + sc, "sum") for sc in SCALES}).reset_index()
chron.to_csv(os.path.join(TAB, "label_chronology.csv"), index=False)
log.update(person_key=log_person, performances=int(len(r)), athletes=int(r.pid.nunique()), homonym_keys=len(hom1 | hom2),
           by_fed={f: {"performances": int((r.fed == f).sum()), "athletes": int(r[r.fed == f].pid.nunique()),
                       "first": str(r[r.fed == f].date.min().date()), "last": str(r[r.fed == f].date.max().date())} for f in FEDS})
json.dump(log, open(os.path.join(LOG, "build.json"), "w"), indent=1)
print(json.dumps(log, indent=1))
