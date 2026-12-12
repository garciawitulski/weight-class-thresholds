# figures.py: draws Figures 1, 2, 4 and 5 of the manuscript and the supplementary figures from the result tables of the harmonised
# run (harmonized/work/h_main/tables), with the drawing code of harmonized/code/figure_lib.py, which runs the drawing code of
# thresholds_nhb/code/15_figures.py and 15b_figures_supp.py (read, not modified). The only change from the frozen figures is that the
# tables, data and logs are read from the harmonised run. Figure 3 (bunching) is drawn by figure3.py.
# Font: Liberation Sans (glyph widths of Arial), from /usr/share/fonts/truetype/liberation unless another folder is given as the first
# argument. Outputs: harmonized/figures/Figure1.pdf, Figure2.pdf, Figure4.pdf, Figure5.pdf and harmonized/figures/supplement/*.pdf.
# Run from the root of the repository:  python3 harmonized/code/figures.py [font folder]
import os, sys, shutil, types
ROOT = os.getcwd()
H = os.path.join(ROOT, "harmonized", "work", "h_main")
OUT = os.path.join(ROOT, "harmonized", "work", "figures"); SUPP = os.path.join(OUT, "supp"); os.makedirs(SUPP, exist_ok=True)
FONTS = sys.argv[1] if len(sys.argv) > 1 else "/usr/share/fonts/truetype/liberation"
src = open(os.path.join(ROOT, "harmonized", "code", "figure_lib.py")).read()
override = ('TAB = "%s/tables"; DATA = "%s/data"; LOG = "%s/logs"' % (H, H, H))
old = '    src = src[:src.index("FUN = {")]'
assert src.count(old) == 1
src = src.replace(old, old + '\n    src = src.replace(\'exec(open("thresholds_nhb/code/00_config.py").read())\', \'exec(open("thresholds_nhb/code/00_config.py").read())\\n%s\', 1)' % override)
mod = types.ModuleType("figure_lib"); mod.__file__ = "figure_lib.py"
exec(compile(src, "figure_lib.py (tables of the harmonised run)", "exec"), mod.__dict__)
rep = mod.main(["--root", ROOT, "--out", OUT, "--supp-out", SUPP, "--fonts", FONTS, "--family", "Liberation Sans",
                "--no-tiff", "--scratch", os.path.join(ROOT, "harmonized", "work", "figure_scratch")])
# numbering of figure_lib.py -> numbering of the manuscript (its Figure3, powerlifting, is Figure 4 of the manuscript; its Figure4,
# heterogeneity and performance, is Supplementary Figure 10)
FIG = os.path.join(ROOT, "harmonized", "figures"); FIGS = os.path.join(FIG, "supplement"); os.makedirs(FIGS, exist_ok=True)
ren = {"Figure1": "Figure1", "Figure2": "Figure2", "Figure3": "Figure4", "Figure5": "Figure5"}
for a, b in ren.items(): shutil.copy(os.path.join(OUT, a + ".pdf"), os.path.join(FIG, b + ".pdf"))
shutil.copy(os.path.join(OUT, "Figure4.pdf"), os.path.join(FIGS, "SupplementaryFigure10.pdf"))
for f in os.listdir(SUPP):
    if f.endswith(".pdf"): shutil.copy(os.path.join(SUPP, f), os.path.join(FIGS, f))
print({k: v.get("width_mm") for k, v in rep.items()})
