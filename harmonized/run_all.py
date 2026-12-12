# run_all.py: reproduces the harmonised analysis, its result files, tables and figures. Run from the root of the repository, after the
# frozen analysis (python3 thresholds_nhb/code/run_all.py), which writes the data and tables that the harmonised analysis reads:
#     python3 harmonized/run_all.py                 all steps, in order
#     python3 harmonized/run_all.py ext h01 h12     selected steps (by the label that opens each line of STEPS)
# Each step runs in its own Python process, so no state passes between steps. The step "ext" runs the frozen extension scripts
# 23 to 26 and 16c on the frozen data (they write thresholds_nhb/data/lifts.csv.gz and the aud_, het_ and prf_ tables that the
# harmonised steps read or copy). The other steps write only under harmonized/.
import os, subprocess, sys, time
assert os.path.isdir("thresholds_nhb") and os.path.isdir("harmonized"), "run from the root of the repository"
EXT = ["23_lifts.py", "24_heterogeneity.py", "25_performance.py", "26_weighin_audit.py", "16c_tables_ext.py"]
STEPS = [
    ("ext", None, None),
    ("h01", "h01_harmonize.py", None),                                    # weigh-ins on a common basis, episodes rebuilt
    ("h02", "h02_rerun_frozen.py", 'SCRIPTS = ["03_causal.py", "04_eventstudy.py", "05_mechanisms.py", "13_revision.py"]'),
    ("h07", "h07_performance_audit.py", None),                            # performance (25_performance.py on the harmonised records)
    ("h10", "h10_powerlifting.py", None),                                 # powerlifting without the kept 52 kg limit; heterogeneity
    ("h09", "h09_supp_tables.py", None),                                  # 2026 validation tables and LaTeX tables of the harmonised run
    ("h03", "h03_harmonization_variants.py", None),
    ("h04", "h04_identification.py", None),
    ("h05", "h05_selection.py", None),
    ("h06", "h06_bunching.py", None),
    ("h07b", "h07b_pl52.py", None),
    ("h07c", "h07c_pl_samemonths.py", None),
    ("h07d", "h07d_cleaning.py", None),
    ("h08", "h08_prediction.py", None),
    ("h11", "h11_limitfiles.py", None),
    ("h12", "h12_selection_distribution.py", None),
    ("h13", "h13_rr_preannouncement.py", None),
    ("h14", "h14_samemonths_dependence.py", None),
    ("h15", "h15_windows_2026announcement.py", None),
    ("h16", "h16_counts.py", None),                                       # counts of performances, athletes and persons
    ("tables", "descriptives.py", None),
    ("tables", "tables_main.py", None),
    ("tables", "tables_supplement.py", None),
    ("figures", "figure3.py", None),
    ("figures", "figures.py", None),
]
sel = sys.argv[1:]
for label, script, pre in STEPS:
    if sel and label not in sel: continue
    jobs = [("thresholds_nhb/code/" + e, None) for e in EXT] if label == "ext" else [("harmonized/code/" + script, pre)]
    for path, pre_ in jobs:
        code = (pre_ + "\n" if pre_ else "") + f"exec(open({path!r}).read())"
        t = time.time(); r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
        print(f"{path}: {'ok' if r.returncode == 0 else 'FAILED'} in {time.time() - t:.0f} s", flush=True)
        if r.returncode != 0: print(r.stdout[-1500:], r.stderr[-3000:]); sys.exit(1)
