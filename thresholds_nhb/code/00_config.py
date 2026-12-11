# 00_config.py: shared settings of the Nature Human Behaviour project "Predicting behavioural adaptation to shifting
# institutional thresholds". Independent of the earlier manuscripts (categorias_v2/), which are left untouched.
# Every script runs from the results/ folder:  exec(open("thresholds_nhb/code/<script>.py").read())
import os, re, json, hashlib, unicodedata, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")

W = os.environ.get("CS_WORKDIR", "..")
CACHE = os.path.join(W, ".cache/owl_nhb")                       # raw inputs (git clone and harmonised file), never part of the results
REPO = os.path.join(CACHE, "repo")
RAW = os.path.join(CACHE, "owl_harmonized.csv.gz")
OWL_URL = "https://github.com/euanwm/OpenWeightlifting.git"
OWL_COMMIT = "46bff62fcb2ee25e3c6a8446d143feb723d50081"         # 6 Dec 2026; still the head of the repository on 11 Dec 2026
P = "thresholds_nhb"
DATA, TAB, FIG, LOG, DOC = [os.path.join(P, d) for d in ("data", "tables", "figures", "logs", "docs")]
for _d in (DATA, TAB, FIG, LOG, DOC): os.makedirs(_d, exist_ok=True)

# ---- senior and junior bodyweight scales: upper limits of each class in kg; the heaviest class is open above the last limit ----
SCALES = {
    "S98pre": {"M": [56, 62, 69, 77, 85, 94, 105], "F": [48, 53, 58, 63, 69, 75]},                 # 1998 scale; women +75 until the end of 2016
    "S98":    {"M": [56, 62, 69, 77, 85, 94, 105], "F": [48, 53, 58, 63, 69, 75, 90]},             # women's 90 kg class from 2017
    "S18":    {"M": [55, 61, 67, 73, 81, 89, 96, 102, 109], "F": [45, 49, 55, 59, 64, 71, 76, 81, 87]},
    "S25":    {"M": [60, 65, 71, 79, 88, 94, 110], "F": [48, 53, 58, 63, 69, 77, 86]},             # men's 98 kg replaced by 94 kg on 8 May 2025, before entry into force
    "S26":    {"M": [60, 65, 70, 75, 85, 95, 110], "F": [49, 53, 57, 61, 69, 77, 86]},
}
SENIOR = {s: sorted(set(l for sc in SCALES.values() for l in sc[s])) for s in ("M", "F")}
# Olympic classes announced together with each scale (upper limits; the open top class is Olympic in every programme listed)
OLYMPIC = {"S18": {"M": [61, 67, 73, 81, 96, 109], "F": [49, 55, 59, 64, 76, 87]},          # Tokyo 2020 programme, announced 5 Jul 2018
           "S26": {"M": [65, 75, 85, 95, 110], "F": [53, 61, 69, 77, 86]}}                  # Los Angeles 2028 programme, announced 3 Nov 2025

# ---- reforms: announcement by the IWF and the date from which each federation applied the new scale ----
# switch = official effective date where a federation document states it, otherwise the first competition run under the new scale
# (see docs/reform_dates.md for sources). Competitions are classified by the scale their category labels use (01_build.py), so
# competitions held after the switch under the outgoing scale are excluded from follow-up, and vice versa for the baseline.
REFORMS = {
    "R18": dict(old="S98", new="S18", announce="2018-07-05",
                switch={"US": "2018-08-01", "IWF": "2018-11-01", "AUS": "2018-09-01"}),
    "R25": dict(old="S18", new="S25", announce="2024-12-20",
                switch={"US": "2025-06-01", "IWF": "2025-06-01", "AUS": "2025-01-01", "UK": "2025-04-14", "FFH": "2025-09-01"}),
    "R26": dict(old="S25", new="S26", announce="2025-11-03",
                switch={"US": "2026-08-01", "IWF": "2026-08-01", "AUS": "2026-08-01", "UK": "2026-08-01", "CH": "2026-08-01", "IRE": "2026-08-01"}),
}
FED_NAME = {"US": "United States", "IWF": "IWF international events", "AUS": "Australia", "UK": "United Kingdom", "FFH": "France",
            "CH": "Switzerland", "IRE": "Ireland"}
H_DAYS = 120          # common follow-up after each switch (the 2026 data end 120 days after 1 August 2026)
BASE_DAYS = 365       # baseline window before each switch
DATA_END = "2026-11-29"   # day after the last US record in the repository version used

def norm_name(s):
    """Linkage key: accents removed, case folded, punctuation to spaces, spaces collapsed."""
    s = unicodedata.normalize("NFKD", str(s))
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).casefold()
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def limits_around(w, lims):
    """Lower and upper limits of a scale around body mass w. A mass equal to a limit fits that class, so the lower limit is the
    largest limit strictly below w and the upper limit the smallest limit >= w (NaN in the lightest class or the open top class)."""
    below = [L for L in lims if L < w]; above = [L for L in lims if L >= w]
    return (max(below) if below else np.nan), (min(above) if above else np.nan)

def sha256_file(path, n=16):
    """Hash of the file content; gzip files are hashed after decompression, so the hash does not depend on the gzip header."""
    import gzip
    h = hashlib.sha256(); op = gzip.open if str(path).endswith(".gz") else open
    with op(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()[:n]

# Blinding of the validation period: every script before the model freeze works on records dated before the 2026 switch.
# Only 08_validate_2026.py sets UNBLIND = True before loading the library.
BLIND_FROM = "2026-08-01"
