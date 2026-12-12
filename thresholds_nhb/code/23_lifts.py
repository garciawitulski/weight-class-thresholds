# 23_lifts.py: lifts, attempts and the Sinclair total of every cleaned weightlifting performance, taken from the harmonised
# OpenWeightlifting file and attached to data/perf.csv.gz.
# Output: data/lifts.csv.gz (one row per row of perf.csv.gz, in the same order), logs/lifts.json
# Attempts are coded as in OpenWeightlifting: a positive weight is a successful lift, a negative weight a failed one and 0 an
# attempt not taken. The Sinclair coefficient uses the constants of the 2021-2024 Olympiad for every year (men A = 0.722762521,
# b = 193.609 kg; women A = 0.787004341, b = 153.757 kg), so that changes within an athlete reflect the total and body mass only.
exec(open("thresholds_nhb/code/00_config.py").read())
SINCLAIR = {"M": (0.722762521, 193.609), "F": (0.787004341, 153.757)}

def sinclair_coef(bw, sex):
    A = np.where(sex == "F", SINCLAIR["F"][0], SINCLAIR["M"][0]); b = np.where(sex == "F", SINCLAIR["F"][1], SINCLAIR["M"][1])
    x = np.log10(np.asarray(bw, float) / b)
    return np.where(np.asarray(bw, float) < b, 10 ** (A * x ** 2), 1.0)

raw = pd.read_csv(RAW, dtype=str, keep_default_na=False, low_memory=False)
raw["key"] = raw.lifter_name.map(norm_name)
for c in ["bodyweight", "total", "best_snatch", "best_cj", "snatch_1", "snatch_2", "snatch_3", "cj_1", "cj_2", "cj_3"]:
    raw[c] = pd.to_numeric(raw[c], errors="coerce")
raw["bw_r"] = raw.bodyweight.round(2); raw["tot_r"] = raw.total.fillna(0).round(1)
SN = ["snatch_1", "snatch_2", "snatch_3"]; CJ = ["cj_1", "cj_2", "cj_3"]
raw["sn_made"] = (raw[SN] > 0).sum(1); raw["sn_att"] = (raw[SN] != 0).sum(1)
raw["cj_made"] = (raw[CJ] > 0).sum(1); raw["cj_att"] = (raw[CJ] != 0).sum(1)
keep = ["fed", "file", "key", "bw_r", "tot_r", "best_snatch", "best_cj", "sn_made", "sn_att", "cj_made", "cj_att"]
rk = raw[keep].drop_duplicates(["fed", "file", "key", "bw_r", "tot_r"])

perf = pd.read_csv(os.path.join(DATA, "perf.csv.gz"), parse_dates=["date"], dtype={"file": str}, low_memory=False)
perf["bw_r"] = perf.bw.round(2); perf["tot_r"] = perf.tot.fillna(0).round(1)
x = perf[["pid", "date", "fed", "file", "key", "sex", "bw", "tot", "bw_r", "tot_r"]].merge(rk, on=["fed", "file", "key", "bw_r", "tot_r"], how="left")
assert len(x) == len(perf)
x["matched"] = x.best_snatch.notna().astype(int)
x["sn"] = x.best_snatch.where(x.best_snatch > 0); x["cj"] = x.best_cj.where(x.best_cj > 0)
x["made"] = x.sn_made + x.cj_made; x["att"] = x.sn_att + x.cj_att
x["coef"] = sinclair_coef(x.bw, x.sex.values); x["sinclair"] = np.where(x.tot > 0, x.tot * x.coef, np.nan)
x["allo"] = np.where(x.tot > 0, x.tot / x.bw ** (2 / 3), np.nan)            # allometric scaling with exponent 2/3
out = x[["pid", "date", "matched", "sn", "cj", "sn_made", "sn_att", "cj_made", "cj_att", "made", "att", "coef", "sinclair", "allo"]]
out.to_csv(os.path.join(DATA, "lifts.csv.gz"), index=False, compression={"method": "gzip", "mtime": 0})
log = dict(rows=int(len(out)), matched=int(out.matched.sum()), matched_share=round(float(out.matched.mean()), 4),
           with_attempts=int((out.att > 0).sum()), sinclair_constants=SINCLAIR)
json.dump(log, open(os.path.join(LOG, "lifts.json"), "w"), indent=1); print(log)
