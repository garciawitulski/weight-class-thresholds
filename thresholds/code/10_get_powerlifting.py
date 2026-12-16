# 10_get_powerlifting.py: input file of the powerlifting analysis. OpenPowerlifting publishes one bulk file that is replaced at each
# update, so the version used (5 December 2026, file openpowerlifting-2026-12-05-80016dd6.csv) cannot be downloaded again later.
# The replication package therefore carries the filtered extract (data/raw/ipf_2006_2013.csv.gz, public-domain data): rows whose
# ParentFederation is the IPF and whose date lies between 1 January 2006 and 30 June 2013, with the 17 columns listed below, except that
# each athlete's name is replaced by an anonymous key (L000001, L000002, ... in the alphabetical order of the names), so that the
# shared file carries no names; the key plays the role of the name in 11_powerlifting.py.
# This script puts that extract where 11_powerlifting.py reads it. If the extract is absent it rebuilds one from a bulk file found in
# the cache folder, or downloads the current bulk file (which may differ from the version used).
exec(open("thresholds/code/00_config.py").read())
import glob, shutil, zipfile, urllib.request
OPL = CACHE.replace("owl_thresholds", "opl"); os.makedirs(OPL, exist_ok=True); dst = os.path.join(OPL, "ipf_2006_2013.csv.gz"); pkg = os.path.join(DATA, "raw", "ipf_2006_2013.csv.gz")
COLS = ["Name", "Sex", "Event", "Equipment", "Age", "AgeClass", "Division", "BodyweightKg", "WeightClassKg", "TotalKg", "Place", "Tested", "Federation", "ParentFederation", "Date", "MeetCountry", "MeetName"]
if os.path.exists(pkg):
    if not os.path.exists(dst) or sha256_file(dst) != sha256_file(pkg): shutil.copyfile(pkg, dst)
    print("powerlifting extract of the package in place:", sha256_file(dst))
else:
    bulk = sorted(glob.glob(os.path.join(OPL, "openpowerlifting-*", "openpowerlifting-*.csv")))
    if not bulk:
        z = os.path.join(OPL, "opl.zip"); urllib.request.urlretrieve("https://openpowerlifting.gitlab.io/opl-csv/files/openpowerlifting-latest.zip", z); zipfile.ZipFile(z).extractall(OPL)
        bulk = sorted(glob.glob(os.path.join(OPL, "openpowerlifting-*", "openpowerlifting-*.csv"))); print("downloaded the current bulk file; it may differ from the version of 5 December 2026")
    r = pd.read_csv(bulk[-1], usecols=COLS, low_memory=False); r = r[(r.ParentFederation == "IPF") & (r.Date >= "2006-01-01") & (r.Date <= "2013-06-30")].copy(); r["year"] = r.Date.str[:4].astype(int)
    key = {n: f"L{i:06d}" for i, n in enumerate(sorted(r.Name.astype(str).unique()), 1)}; r.insert(0, "lifter", r.Name.astype(str).map(key))
    r[["lifter"] + COLS[1:] + ["year"]].to_csv(dst, index=False, compression={"method": "gzip", "mtime": 0}); print("extract rebuilt from", os.path.basename(bulk[-1]), len(r), "rows", sha256_file(dst))
