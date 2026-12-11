# 02_episodes.py: builds every episode with common definitions (12-month baseline before the switch, 120-day follow-up).
#   reform cohorts            2018 and 2025, each federation with data (follow-up outcomes included)
#   comparison cohorts        the same construction in years without a reform, assigned the same new limits ("pseudo")
#   not-yet-treated controls  federations that had not yet switched in 2025, over the same calendar window ("control")
#   2026 reform cohorts       BASELINE FEATURES ONLY; follow-up outcomes are added by 08_validate_2026.py after the model freeze
# Output: data/episodes.csv (registry), data/ep/<id>.csv.gz (athlete level), data/panel/<id>.csv.gz (weigh-ins, selected episodes)
exec(open("thresholds_nhb/code/00_config.py").read())
exec(open("thresholds_nhb/code/nhb_lib.py").read())
os.makedirs(os.path.join(DATA, "ep"), exist_ok=True); os.makedirs(os.path.join(DATA, "panel"), exist_ok=True)
perf = load_perf()
reg = []

def make(eid, fed, S, old, new, mode, role, H=H_DAYS, outcomes=True, with_panel=False, long=False, base_end=None):
    a = build_cohort(perf, fed, S, old, new, mode, tag=eid, base_end=base_end)
    if len(a) == 0: return
    if outcomes:
        a = add_outcomes(a, perf, H)
        if long:                                                     # 18-month follow-up (2018 reform and its comparison cohorts)
            b = add_outcomes(a[[c for c in a.columns if c not in ("n_post", "w1", "w1_first", "first_post", "sd_post", "returned", "down", "up_class", "dmass",
                                                                    "loss2", "gain2", "down_first", "any_down", "share_below", "at_new_limit", "at_old_limit", "days_to_first")]], perf, 540)
            for c in ["returned", "down", "up_class", "dmass", "loss2", "gain2", "any_down", "n_post", "w1", "at_new_limit", "at_old_limit", "sd_post"]: a[c + "_18m"] = b[c].values
    a.to_csv(os.path.join(DATA, "ep", eid + ".csv.gz"), index=False)
    if with_panel: panel(a, perf).to_csv(os.path.join(DATA, "panel", eid + ".csv.gz"), index=False)
    reg.append(dict(id=eid, fed=fed, switch=str(pd.Timestamp(S).date()), old=old, new=new, mode=mode, role=role, H=H, outcomes=int(outcomes),
                    cohort=len(a), interior=int((a.edge == "interior").sum()),
                    returners=int(((a.edge == "interior") & (a.returned == 1)).sum()) if outcomes else -1))

def shift_year(date, year):
    d = pd.Timestamp(date); return pd.Timestamp(year=year, month=d.month, day=d.day)

# ---------- reform cohorts 2018 and 2025 ----------
sw18 = dict(REFORMS["R18"]["switch"], UK="2018-10-01")              # UK 2018: used only to train the predictive model (no earlier comparison data)
for fed, S in sw18.items(): make(f"{fed}_R18", fed, S, "S98", "S18", "real", "reform", with_panel=True, long=(fed != "UK"))
for fed, S in REFORMS["R25"]["switch"].items(): make(f"{fed}_R25", fed, S, "S18", "S25", "real", "reform", with_panel=True)

# ---------- comparison cohorts in years without a reform (same calendar day, same new limits) ----------
PLACEBO_YEARS = {
    ("S18", "US"): range(2013, 2018), ("S18", "IWF"): range(2010, 2018), ("S18", "AUS"): range(2013, 2018),
    # the 2025 scale shares five women's limits (48, 53, 58, 63, 69) and the men's 94 with the pre-2018 scale, so years before
    # 2018 are not placebo years for it; placebo years for the 2025 limits are those under the 2018 scale, outside 2020-2021
    ("S25", "US"): [2019, 2022, 2023, 2024], ("S25", "IWF"): [2019, 2022, 2023, 2024],
    ("S25", "AUS"): [2022, 2023, 2024], ("S25", "UK"): [2022, 2023, 2024], ("S25", "FFH"): [2022, 2023, 2024],
}
for (new, fed), years in PLACEBO_YEARS.items():
    S_real = sw18[fed] if new == "S18" else REFORMS["R25"]["switch"][fed]; yr_real = pd.Timestamp(S_real).year
    for y in years:
        S = shift_year(S_real, y); old = scale_in_force(fed, S - pd.Timedelta(days=1))
        main = (yr_real - y == 2); second = (new == "S18" and yr_real - y == 4)
        make(f"{fed}_P{y}_{new}", fed, S, old, new, "pseudo", "comparison (two years earlier)" if main else "placebo year",
             with_panel=(main or second), long=(new == "S18" and y in (2014, 2016)))
# two years before the 2026 switch, with the 2026 limits (cohorts under the 2018 scale; used for the no-reform benchmark)
for fed in ["US", "IWF", "AUS", "UK"]:
    make(f"{fed}_P2024_S26", fed, "2024-08-01", "S18", "S26", "pseudo", "placebo year")

# ---------- not-yet-treated federations in 2025 (same calendar window as the federation that switched) ----------
CONTROLS = [("AUS", "US", 120), ("AUS", "FFH", 120), ("UK", "FFH", 120), ("US", "FFH", 92), ("IWF", "FFH", 92)]
for treated, ctrl, H in CONTROLS:
    S = REFORMS["R25"]["switch"][treated]
    make(f"{ctrl}_C{S.replace('-', '')}_S25", ctrl, S, "S18", "S25", "control", f"not-yet-treated control for {treated}", H=H)
    if H != H_DAYS: make(f"{treated}_R25_h{H}", treated, S, "S18", "S25", "real", f"reform, {H}-day follow-up", H=H)
    S23 = shift_year(S, 2023)                                         # the same federations and calendar window two years earlier
    make(f"{ctrl}_P{str(S23.date()).replace('-', '')}_S25_h{H}", ctrl, S23, "S18", "S25", "pseudo", f"control two years earlier ({treated} window)", H=H)
    if H != H_DAYS: make(f"{treated}_P2023_S25_h{H}", treated, S23, "S18", "S25", "pseudo", f"comparison two years earlier, {H}-day follow-up", H=H)

# ---------- sensitivity: baseline closed at the announcement of the reform ----------
for R, new, old in [("R18", "S18", "S98"), ("R25", "S25", "S18")]:
    ann = pd.Timestamp(REFORMS[R]["announce"])
    for fed, S in (sw18 if R == "R18" else REFORMS[R]["switch"]).items():
        if fed == "UK" and R == "R18": continue
        make(f"{fed}_{R}_preann", fed, S, old, new, "real", "reform, baseline before announcement", base_end=ann)
        S2 = shift_year(S, pd.Timestamp(S).year - 2); ann2 = S2 - (pd.Timestamp(S) - ann)
        make(f"{fed}_P{S2.year}_{new}_preann", fed, S2, scale_in_force(fed, S2 - pd.Timedelta(days=1)), new, "pseudo", "comparison, baseline before announcement", base_end=ann2)

# ---------- years with a stable scale: the limits in force are also the limits assigned (regime "limit unchanged") ----------
# pseudo-switch on 1 August, the calendar day of the 2026 switch; used to train the prediction model on limits that did not move
STABLE = {"S98": {"US": range(2014, 2018), "IWF": range(2014, 2018), "AUS": range(2014, 2018)},
          "S18": {"US": [2019, 2022, 2023, 2024], "IWF": [2019, 2022, 2023, 2024], "AUS": [2019, 2022, 2023, 2024], "UK": [2019, 2022, 2023, 2024], "FFH": [2022, 2023, 2024]}}
for sc, d in STABLE.items():
    for fed, years in d.items():
        for y in years:
            old_sc = "S98pre" if (sc == "S98" and y < 2017) else sc
            make(f"{fed}_T{y}_{sc}", fed, f"{y}-08-01", old_sc, sc if not (sc == "S98" and y < 2017) else "S98pre", "pseudo", "stable scale")

# ---------- 2026 reform: baseline features only ----------
for fed, S in REFORMS["R26"]["switch"].items():
    make(f"{fed}_R26_features", fed, S, "S25", "S26", "real", "reform 2026 (features only)", outcomes=False)

reg = pd.DataFrame(reg); reg.to_csv(os.path.join(DATA, "episodes.csv"), index=False)
reg = reg.drop_duplicates("id")
print(reg[reg.role.str.contains("control|92|announcement")].to_string(index=False))
print("episodes:", len(reg))
