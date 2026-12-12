# h02_rerun_frozen.py: runs the frozen analysis scripts, unchanged, on the harmonised records of harmonized/work/h_main/ (the 2018 and
# powerlifting inputs are identical to the frozen ones; the 2025 inputs are on the body-mass basis of h01_harmonize.py).
# Usage: SCRIPTS = ["03_causal.py", ...]; exec(open("harmonized/code/h02_rerun_frozen.py").read())
import os, shutil, time
exec(open("harmonized/code/common.py").read())
W0 = os.path.join(WORK, "h_main")
for sub in ["pl", "raw"]:                                   # powerlifting inputs: copies, so that nothing can write into the frozen folder
    dst = os.path.join(W0, "data", sub)
    if not os.path.exists(dst): shutil.copytree(os.path.join(FROZEN, "data", sub), dst)
for s in SCRIPTS:
    t0 = time.time(); run_frozen(s, W0); print(f"=== {s} done in {time.time() - t0:.0f} s", flush=True)
