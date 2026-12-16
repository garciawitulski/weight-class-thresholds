# Draw the manuscript and supplementary figures from the harmonized estimates.
# Figure 3 (bunching) is drawn separately by figure3.py.
import os
import shutil
import sys

ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, "harmonized", "code"))
import figure_lib

WORK = os.path.join(ROOT, "harmonized", "work")
OUT = os.path.join(WORK, "figures")
SUPP = os.path.join(OUT, "supp")
os.makedirs(SUPP, exist_ok=True)
args = ["--root", ROOT, "--out", OUT, "--supp-out", SUPP,
        "--no-tiff", "--scratch", os.path.join(WORK, "figure_scratch")]
if len(sys.argv) > 1:
    args.extend(["--fonts", sys.argv[1], "--family", "Liberation Sans"])
rep = figure_lib.main(args, analysis_dir=os.path.join(WORK, "h_main"))

# Match the numbering of the manuscript and online appendix.
FIG = os.path.join(ROOT, "harmonized", "figures"); FIGS = os.path.join(FIG, "supplement"); os.makedirs(FIGS, exist_ok=True)
ren = {"Figure1": "Figure1", "Figure2": "Figure2", "Figure3": "Figure4", "Figure5": "Figure5"}
for a, b in ren.items(): shutil.copy(os.path.join(OUT, a + ".pdf"), os.path.join(FIG, b + ".pdf"))
shutil.copy(os.path.join(OUT, "Figure4.pdf"), os.path.join(FIGS, "SupplementaryFigure10.pdf"))
for f in os.listdir(SUPP):
    if f.endswith(".pdf"): shutil.copy(os.path.join(SUPP, f), os.path.join(FIGS, f))
print({k: v.get("width_mm") for k, v in rep.items()})
