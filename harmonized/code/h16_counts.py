# h16_counts.py: counts of performances, athletes and persons in the cleaned records, as reported in the description of the data.
# Weightlifting: read from the build record of the main analysis (thresholds_nhb/logs/build.json), where an athlete is a combination of
# federation, sex and name key and a person is a cluster of name keys joined by the linkage of records across federations.
# Powerlifting: counted in the cleaned performances written by thresholds_nhb/code/11_powerlifting.py (data/pl/perf_pl.csv.gz), where an
# athlete (pid) is a combination of federation group (federations that adopted the 2011 classes, or USA Powerlifting), sex and anonymous
# name key, and a person (xid) is a combination of sex and name key.
# Run from the root of the repository after the main analysis. Writes harmonized/results/h16_counts.json.
import json, os
import pandas as pd

build = json.load(open("thresholds_nhb/logs/build.json"))
pl = pd.read_csv("thresholds_nhb/data/pl/perf_pl.csv.gz", usecols=["fed", "pid", "xid"], low_memory=False)
groups = pl.groupby("xid")["fed"].nunique()
out = {
    "weightlifting": {
        "source": "thresholds_nhb/logs/build.json",
        "performances": int(build["performances"]),
        "athletes_federation_sex_name_key": int(build["athletes"]),
        "name_keys": int(build["person_key"]["name_keys"]),
        "persons_after_linkage": int(build["person_key"]["persons"]),
    },
    "powerlifting": {
        "source": "thresholds_nhb/data/pl/perf_pl.csv.gz",
        "performances": int(len(pl)),
        "athletes_federation_group_sex_name_key": int(pl["pid"].nunique()),
        "persons_sex_name_key": int(pl["xid"].nunique()),
        "persons_in_both_federation_groups": int((groups > 1).sum()),
    },
}
os.makedirs("harmonized/results", exist_ok=True)
json.dump(out, open("harmonized/results/h16_counts.json", "w"), indent=1)
print(json.dumps(out, indent=1))
