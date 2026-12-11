# run_all.py: reproduces every result table, figure and document of the project from the public repositories.
# Run from the folder that contains thresholds_nhb/ :
#     python3 thresholds_nhb/code/run_all.py                 all steps, in order
#     python3 thresholds_nhb/code/run_all.py 03 04 16        selected steps (by the number that opens the script name)
# Each script runs in its own Python process, so no state passes between steps. Only 08_validate_2026.py and 08b_dynamics_2026.py
# read records dated on or after 1 August 2026 (08c_limit_shift_2026.py and 08d_posthoc_2026.py read the validation file that the first of them writes). 07_freeze.py rewrites logs/freeze.json with a new time stamp; the hash of the frozen
# predictions that it reports must equal the one in docs/prediction_protocol.md.
import subprocess, sys, time
STEPS = ["01_build", "02_episodes", "03_causal", "04_eventstudy", "05_mechanisms", "06_predict_dev", "07_freeze", "07b_freeze_boot", "08_validate_2026", "08b_dynamics_2026", "08c_limit_shift_2026",
         "08d_posthoc_2026",
         "09_simulations", "10_get_powerlifting", "11_powerlifting", "12_powerlifting_transport", "13_revision", "15_figures", "15b_figures_supp", "16_tables", "20_number_audit", "21_claims_check"]
sel = [s for s in STEPS if not sys.argv[1:] or s.split("_")[0] in sys.argv[1:]]
import os
for s in sel:
    if not os.path.exists(f"thresholds_nhb/code/{s}.py"): print(f"{s}: not in this copy, skipped"); continue
    t = time.time(); r = subprocess.run([sys.executable, "-c", f"exec(open('thresholds_nhb/code/{s}.py').read())"], capture_output=True, text=True)
    print(f"{s}: {'ok' if r.returncode == 0 else 'FAILED'} in {time.time() - t:.0f} s", flush=True)
    if r.returncode != 0: print(r.stdout[-1500:], r.stderr[-3000:]); sys.exit(1)
if os.path.exists("thresholds_nhb/code/19_build_docs.py"): print("documents: python3 thresholds_nhb/code/19_build_docs.py (needs pandoc and pdflatex)")
