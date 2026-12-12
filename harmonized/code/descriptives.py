# descriptives.py: summary statistics of the reform and comparison cohorts (main Table 2).
# Reads the cohort files of the harmonised run (harmonized/work/h_main/data: 2025 masses without the costume, powerlifting with
# the kept 52 kg limit excluded; 2018 identical to the frozen files) and writes harmonized/tables/t2_descriptives.csv.
# Population: athletes whose baseline mass has a limit of the new set below and above it ("interior"), as in the analysis.
import os
import numpy as np, pandas as pd

ROOT = os.getcwd()
EP = os.path.join(ROOT, "harmonized", "work", "h_main", "data", "ep")
EP_PL = os.path.join(ROOT, "harmonized", "work", "h_main", "data", "pl", "ep")
OUT = os.path.join(ROOT, "harmonized", "tables", "t2_descriptives.csv")

PAIRS = {"R18": [("US_R18", "US_P2016_S18"), ("IWF_R18", "IWF_P2016_S18"), ("AUS_R18", "AUS_P2016_S18")],
         "R25": [("US_R25", "US_P2023_S25"), ("IWF_R25", "IWF_P2023_S25"), ("AUS_R25", "AUS_P2023_S25"),
                 ("UK_R25", "UK_P2023_S25"), ("FFH_R25", "FFH_P2023_S25")],
         "PL11": [("PL_IPF11_R2011_h120", "PL_IPF11_P2009_h120")]}


def read(eid):
    folder = EP_PL if eid.startswith("PL_") else EP
    return pd.read_csv(os.path.join(folder, eid + ".csv.gz"), low_memory=False)


def describe(a):
    i = a[a.edge == "interior"]
    r = i[i.returned == 1]
    near, far = r[r.dL < 3], r[r.dL >= 5]
    g = lambda d, c: 100 * d[c].mean() if c in d else np.nan
    return {
        "athletes": len(i), "female_pct": g(i, "female"),
        "mass_mean": i.w0.mean(), "mass_sd": i.w0.std(),
        "masters_pct": g(i, "masters"), "junior_pct": g(i, "junior"),
        "n_base_mean": i.n_base.mean(),
        "dL_mean": i.dL.mean(), "dL_sd": i.dL.std(),
        "near_pct": 100 * (i.dL < 3).mean(), "far_pct": 100 * (i.dL >= 5).mean(),
        "returned_pct": 100 * i.returned.mean(),
        "returners": len(r), "returners_near": len(near), "returners_far": len(far),
        "down_pct": g(r, "down"), "down_near_pct": g(near, "down"), "down_far_pct": g(far, "down"),
        "up_pct": g(r, "up_class"),
        "dmass_mean": r.dmass.mean(), "dmass_sd": r.dmass.std(),
        "at_new_pct": g(r, "at_new_limit"), "at_old_pct": g(r, "at_old_limit"),
    }


rows = []
for R, pairs in PAIRS.items():
    for k, role in ((0, "reform"), (1, "comparison")):
        a = pd.concat([read(p[k]) for p in pairs], ignore_index=True)
        rows.append(dict(reform=R, cohort=role, **describe(a)))
t2 = pd.DataFrame(rows)
t2.to_csv(OUT, index=False)
print(t2.round(2).T.to_string())
