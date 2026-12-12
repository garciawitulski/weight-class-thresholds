#!/usr/bin/env python3
# figure_lib.py: drawing code of the figures of the manuscript, redrawn from result tables with the drawing code of
# thresholds_nhb/code/15_figures.py and 15b_figures_supp.py, which are only read; every file this script writes goes to --out and
# --scratch. harmonized/code/figures.py runs it on the result tables of the harmonised run.
#
#   Figures drawn by this file (harmonized/code/figures.py gives each its number in the manuscript and supplement)
#     Figure1  design of the study: (a) schematic of a reform, (b) reforms analyzed, (c) event study of the 2018 and 2025 reforms
#              (panel a of fig3 of 15_figures.py, drawn with the reference period before the announcement for both reforms)
#     Figure2  body-mass response to the 2018 and 2025 reforms (fig2 of 15_figures.py)
#     Figure3  the 2011 powerlifting reform (fig6 of 15_figures.py)
#     Figure4  which athletes moved down, and performance near and far from a new limit
#     Figure5  check of the predictions on the 2026 reform (fig5 of 15_figures.py)
#   Supplementary figures
#     FigureS1 excess ratios under removed, created and kept limits, and the response by what is at stake (fig4 of 15_figures.py)
#     FigureS2 timing of the response and alternative designs (panels b and c of fig3 of 15_figures.py, relettered a and b)
#     FigureS3 weigh-ins recorded exactly at the limit of the class
#     SupplementaryFigure4 to SupplementaryFigure9: figS1 to figS4 of 15b_figures_supp.py, the schematic figS5 (FIG_S5 below) and
#              fig7 of 15_figures.py, with two labels put in American English (US_EDITS)
#
# Every figure is written as <name>.pdf (vector, TrueType fonts embedded), <name>.eps (vector, Type 42 fonts embedded) and
# <name>.tif (RGB, LZW, 1000 dpi by default), all at the same width (190 mm by default).
# Partial transparency is flattened against white before saving, because EPS has no transparency, so the three files match.
#
# Usage:
#   python3 figure_lib.py --root <folder that holds thresholds_nhb> --out <figure folder> --fonts <folder with the font files>
#                         [--family Arial] [--scratch <folder>] [--which main,supp] [--only Figure2,FigureS1] [--supp-out <folder>]
#                         [--no-tiff] [--manifest <json>]
# Supplementary figures are written as PDF only, to --supp-out if given.
# With --family Arial the folder must hold arial.ttf, arialbd.ttf, ariali.ttf and arialbi.ttf; a run may use
# --family "Liberation Sans", whose glyph widths are those of Arial, with the LiberationSans-*.ttf files.
import argparse, io, json, os, pathlib, sys


# The schematic figS5 (two predictions of the model of choice; the curves are not estimates), embedded here as source.
FIG_S5 = r'''
def figS5():
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.7)); fig.subplots_adjust(left=0.085, right=0.98, top=0.82, bottom=0.19, wspace=0.38)
    ax = axs[0]; x = np.linspace(0, 8, 200)
    ax.plot(x, 0.55 * np.exp(-x / 2.0), color=LOSE, lw=1.6); ax.plot(x, 0.34 * np.exp(-x / 4.2), color=GAIN, lw=1.6, ls=(0, (5, 1.5)))
    ax.text(1.45, 0.44, "lose mass to reach\na limit just below", color=INK, ha="left", va="center"); ax.text(2.9, 0.235, "gain mass towards\na limit above", color=INK, ha="left", va="center")
    ax.set_xlabel("Distance to the new limit (% of body mass)"); ax.set_ylabel("Share of athletes who adjust\n(schematic)"); ax.set_yticks([]); ax.set_xlim(0, 8); ax.set_ylim(0, 0.6)
    ax.set_title("Expected: fewer athletes adjust\nfrom farther away", loc="left"); panel_letter(ax, "a", dx=-0.16, dy=1.18)
    ax = axs[1]; t = np.linspace(-4, 6, 300)
    ax.plot(t, np.where(t < 0, 4.0, 1.0), color=INK, lw=1.5); ax.plot(t, np.where(t < 0, 4.0, 1 + 3 * np.exp(-np.clip(t, 0, None) / 2.5)), color=GREY, lw=1.3, ls=(0, (4, 2)))
    ax.text(0.8, 0.82, "excess gone at the\nfirst competition", color=INK, ha="left", va="top"); ax.text(2.4, 2.95, "slow decline if\nhabit mattered", color=GREY, ha="left", va="bottom")
    ax.set_xlabel("Quarters from the switch"); ax.set_ylabel("Excess under a removed\nlimit (schematic)"); ax.set_yticks([1]); ax.set_yticklabels(["none"]); ax.set_xlim(-4, 6); ax.set_ylim(-0.35, 4.6)
    ax.set_title("Expected: a removed limit loses\nits excess at once", loc="left"); panel_letter(ax, "b", dx=-0.2, dy=1.18)
    # Methods:
    # 1. Schematic illustrations of two predictions of the model of choice (Supplementary Note 1); the curves are not estimates.
    finish(fig, "FigureS5")
'''

FONT_FILES = {"Arial": ["arial.ttf", "arialbd.ttf", "ariali.ttf", "arialbi.ttf"],
              "Liberation Sans": ["LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf", "LiberationSans-Italic.ttf", "LiberationSans-BoldItalic.ttf"]}
MAIN = ["Figure1", "Figure2", "Figure3", "Figure4", "Figure5"]
SUPP = ["FigureS1", "FigureS2", "FigureS3", "SupplementaryFigure4", "SupplementaryFigure5", "SupplementaryFigure6", "SupplementaryFigure7",
        "SupplementaryFigure8", "SupplementaryFigure9"]
PAD = 0.03          # inches of white margin around the drawing
# Labels of the earlier supplementary figures put in American English (each must occur once in the code it edits).
US_EDITS = {"15b": [('ax.set_xlabel("Quarters from 1 January 2011")', 'ax.set_xlabel("Quarters from January 1, 2011")')],
            "15c": [(r'"gain mass towards\na limit above"', r'"gain mass toward\na limit above"')]}
# Edits that turn fig3 of 15_figures.py (three panels) into Supplementary Fig. 2 (two panels): name, size, positions of the two
# remaining panels, their letters, and a shorter label for the axis of the second.
S2_EDITS = [("def fig3():", "def jfigS2():"),
            ("fig = plt.figure(figsize=(7.2, 6.5))", "fig = plt.figure(figsize=(7.2, 7.0))"),
            ("ax = fig.add_axes([0.74, 0.07, 0.235, 0.86])", "ax = fig.add_axes([0.505, 0.405, 0.47, 0.54])"),
            ("HX = -1.27", "HX = -1.0"),
            ('panel_letter(ax, "b", dx=HX - 0.09, dy=1.012)', 'panel_letter(ax, "a", dx=HX - 0.045, dy=1.012)'),
            ("ax = fig.add_axes([0.11, 0.07, 0.27, 0.375])", "ax = fig.add_axes([0.105, 0.065, 0.87, 0.215])"),
            (r'ax.set_ylabel("Athletes within 3% over the limit\nwho moved down (%)")', r'ax.set_ylabel("Moved down, athletes within\n3% over the limit (%)")'),
            ('panel_letter(ax, "c", dx=-0.32, dy=1.03)', 'panel_letter(ax, "b", dx=-0.088, dy=1.05)'),
            ('finish(fig, "Figure3")', 'finish(fig, "FigureS2")')]


def setup(root, fonts, family, scratch):
    """Run the drawing code of the project in a namespace of its own, with the plain-matplotlib helpers, the given font and
    a finish() that hands the figure back instead of saving it. Returns the namespace."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    os.chdir(root)
    pathlib.Path(scratch).mkdir(parents=True, exist_ok=True)
    os.environ["CS_WORKDIR"] = str(pathlib.Path(scratch).absolute())          # 15_figures.py keeps its previews in $CS_WORKDIR/.cache
    for f in FONT_FILES[family]:
        font_manager.fontManager.addfont(os.path.join(fonts, f))
    src = pathlib.Path("thresholds_nhb/code/15_figures.py").read_text(encoding="utf-8")
    i0 = src.index("import glob as _glob"); i1 = src.index('exec(open("thresholds_nhb/code/00_config.py").read())')
    src = src[:i0] + 'import os, pathlib\nexec(open("thresholds_nhb/code/fig_fallback.py").read())\n' + src[i1:]
    src = src[:src.index("FUN = {")]                                           # no figure is drawn on loading
    G = {"__name__": "figures_namespace"}
    exec(compile(src, "15_figures.py (read by figure_lib.py)", "exec"), G)
    # FigureS2: fig3 of 15 without its panel a (the event study, drawn here as Figure 1c), with the other two panels
    # relettered and laid out again. The drawing code is taken from 15_figures.py and edited as text, so data and labels stay the same.
    i3 = src.index("def fig3():"); j3 = src.find("\ndef ", i3 + 10); f3 = src[i3:j3 if j3 > 0 else len(src)]
    f3 = f3[:f3.index("    ax = fig.add_axes([0.11, 0.585, 0.27, 0.345])")] + f3[f3.index("    ax = fig.add_axes([0.74, 0.07, 0.235, 0.86])"):]
    for old, new in S2_EDITS:
        assert f3.count(old) == 1, old
        f3 = f3.replace(old, new)
    exec(compile(f3, "15_figures.py (fig3 as two panels, edited by figure_lib.py)", "exec"), G)
    # earlier supplementary figures: figS1 to figS4 of 15b and the schematic figS5 (FIG_S5), with the labels of US_EDITS
    s15b = pathlib.Path("thresholds_nhb/code/15b_figures_supp.py").read_text(encoding="utf-8")
    s15b = s15b[s15b.index("def figS1():"):s15b.index("for fn in (figS1")]
    s15c = FIG_S5
    for key, code in [("15b", s15b), ("15c", s15c)]:
        for old, new in US_EDITS[key]:
            assert code.count(old) == 1, old
            code = code.replace(old, new)
        exec(compile(code, f"{key} (read by figure_lib.py)", "exec"), G)
    G["LOG"] = str(pathlib.Path(scratch, "logs")); os.makedirs(G["LOG"], exist_ok=True)   # fig2 writes a json there
    # fig7 (Supplementary Fig. 9) reads the fitted line of the simulations from the project's logs: copy it into the scratch logs
    pathlib.Path(G["LOG"], "simulations.json").write_bytes(pathlib.Path("thresholds_nhb/logs/simulations.json").read_bytes())
    G["FIG"] = str(pathlib.Path(scratch, "draft")); os.makedirs(G["FIG"], exist_ok=True)
    G["CAPTURED"] = {}
    def finish(fig, name, final_w=7.2):
        G["CAPTURED"]["fig"] = fig
    G["finish"] = finish
    matplotlib.rcParams.update({"font.family": "sans-serif", "font.sans-serif": [family], "mathtext.fontset": "custom", "mathtext.rm": family,
                                "mathtext.it": family + ":italic", "mathtext.bf": family + ":bold", "mathtext.sf": family, "axes.unicode_minus": True,
                                "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none", "savefig.bbox": "standard", "savefig.facecolor": "white"})
    exec(compile(NEW_FIGURES, "figure_lib.py (new figures)", "exec"), G)
    # every figsize requested by the drawing code is multiplied by G["SCALE"], so that the saved width can be set exactly
    G["SCALE"] = 1.0
    if not getattr(plt.figure, "_scaled_by_figure_lib", False):
        orig = plt.figure
        def figure(*a, **kw):
            if kw.get("figsize") is not None:
                kw["figsize"] = (kw["figsize"][0] * G["SCALE"], kw["figsize"][1] * G["SCALE"])
            return orig(*a, **kw)
        figure._scaled_by_figure_lib = True
        plt.figure = figure
    return G


# New drawing functions, executed inside the namespace of 15_figures.py (T, plt, mpl, colours and panel_letter come from there).
NEW_FIGURES = r'''
# Methods: Figure1
# 1. Panel a is a schematic, not data: the men's limits before 2018 (62, 69 and 77 kg) and from 2018 (61, 67, 73 and 81 kg), with two
#    invented athletes, A at 68.5 kg (1.5 kg, or 2.2% of body mass, over the new 67 kg limit) and B at 71.5 kg (1.5 kg, or 2.1%, under
#    the new 73 kg limit).
# 2. Panel b lists the four reforms analyzed and the role of each in the study.
# 3. Panel c: weigh-ins of the reform and comparison cohorts in 120-day periods from 24 months before to 4 months after the switch,
#    for athletes within 3% over the new lower limit; the outcome is 100 when a weigh-in is at or under that limit and 0 otherwise.
#    Points are reform-by-period coefficients of a regression with athlete-by-cohort and federation-by-period effects, with the last
#    period that ends before the announcement as reference (8 to 4 months before the switch in 2018, 12 to 8 months before in 2025),
#    drawn at zero; bars are 95% confidence intervals from standard errors clustered by person (table r6_event_study_reference).
def jfig1():
    r6 = T("r6_event_study_reference.csv")
    fig = plt.figure(figsize=(7.2, 4.68))
    ax = fig.add_axes([0.03, 0.61, 0.945, 0.31]); set_frame(ax, "none"); ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlim(53.3, 84.7); ax.set_ylim(-0.95, 1.4)
    ax.add_patch(mpl.patches.Rectangle((67, -0.5), 6, 0.5, facecolor="#ededed", edgecolor="none", zorder=0))
    ax.text(70, -0.25, "new 73 kg class", ha="center", va="center", color=GREY)
    ax.annotate("", xy=(84.6, 0), xytext=(58.6, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.9, shrinkA=0, shrinkB=0, mutation_scale=8))
    ax.text(84.6, 0.07, "body mass", ha="right", va="bottom", color=GREY)
    for L in [62, 69, 77]:
        ax.plot([L, L], [0, 0.95], color=GREY, ls=(0, (3, 2)), lw=1.0); ax.text(L, 1.0, f"{L} kg", ha="center", va="bottom", color=GREY)
    for L in [61, 67, 73, 81]:
        ax.plot([L, L], [-0.5, 0], color=INK, lw=1.6, solid_capstyle="butt"); ax.text(L, -0.57, f"{L} kg", ha="center", va="top", color=INK)
    ax.plot([53.5, 54.6], [1.07, 1.07], color=GREY, ls=(0, (3, 2)), lw=1.0); ax.text(54.9, 1.07, "limits until 2018", ha="left", va="center", color=GREY)
    ax.plot([53.5, 54.6], [-0.64, -0.64], color=INK, lw=1.6, solid_capstyle="butt"); ax.text(54.9, -0.64, "limits from 2018", ha="left", va="center", color=INK)
    for x0, x1, col, who, txt, ha, dx in [(68.5, 67.0, LOSE, "A", "−1.5 kg", "right", -0.3), (71.5, 73.0, GAIN, "B", "+1.5 kg", "left", 0.3)]:
        ax.annotate("", xy=(x1, 0.36), xytext=(x0, 0.36), arrowprops=dict(arrowstyle="-|>", color=col, lw=1.6, shrinkA=0, shrinkB=0))
        ax.plot([x0], [0.36], "o", color=col, ms=5.5, mec=INK, mew=0.5, zorder=4)
        ax.text(x0, 0.53, who, ha="center", va="bottom", color=INK, weight="bold")
        ax.text(x1 + dx, 0.36, txt, ha=ha, va="center", color=INK)
    ax.set_title("A reform moves the class limits", loc="left"); panel_letter(ax, "a", dx=-0.022, dy=1.05)
    ax = fig.add_axes([0.03, 0.0694, 0.37, 0.4594]); set_frame(ax, "none"); ax.set_xticks([]); ax.set_yticks([]); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    rows = [("2011", "Powerlifting", "Cross-sport replication", CPL),
            ("2018", "Weightlifting", "Quasi-experimental analysis\nand model development", C18),
            ("2025", "Weightlifting", "Quasi-experimental analysis\nand model development", C25),
            ("2026", "Weightlifting", "Out-of-sample validation", C26)]
    ys = [0.92, 0.66, 0.40, 0.14]
    ax.plot([0.035, 0.035], [ys[-1], ys[0]], color=LGREY, lw=1.0, zorder=0)
    for (yr, sp, role, col), y in zip(rows, ys):
        ax.plot([0.035], [y], "o", color=col, ms=6, zorder=2)
        ax.text(0.09, y, f"{yr}  {sp}", color=col, ha="left", va="center", weight="bold")
        ax.text(0.09, y - 0.065, role, color=INK, ha="left", va="top")
    ax.set_title("Reforms analyzed", loc="left"); panel_letter(ax, "b", dx=-0.06, dy=1.035)
    ax = fig.add_axes([0.6, 0.1175, 0.375, 0.4006])
    ax.axvspan(-8.6, 0, color=LGREY, alpha=0.28, lw=0, zorder=0); ax.text(-4.3, 39.0, "announced in\nthis window", color=GREY, ha="center", va="top")
    for R, ref, off in [("R18", -2, -0.35), ("R25", -3, 0.35)]:
        d = r6[(r6.reform == R) & (r6.reference == ref) & (r6.group == "near")]
        d = pd.concat([d[["period", "est", "se"]], pd.DataFrame(dict(period=[ref], est=[0.0], se=[0.0]))]).sort_values("period")
        eb(ax, d.period * 4 + 2, d.est, d.se, RCOL[R], RLAB[R], off=off)
    ax.axhline(0, color=LGREY, lw=0.7, zorder=0); ax.axvline(0, color=GREY, lw=0.7, ls=(0, (2, 2)), zorder=0); ax.text(0.6, 3.2, "switch", color=GREY, ha="left", va="bottom")
    ax.set_xlim(-25, 5); ax.set_xticks([-24, -20, -16, -12, -8, -4, 0, 4]); ax.set_ylim(-9, 40)
    ax.set_xlabel("Months from the switch"); ax.set_ylabel(f"Reform minus comparison cohort,\nweigh-ins at or under the\nnew limit ({PP})")
    ax.legend(loc="upper left"); ax.set_title("Small differences before the announcement,\na step at the switch", loc="left"); panel_letter(ax, "c", dx=-0.33, dy=1.105)
    finish(fig, "Figure1")

# Methods:
# 1. Panel a: effects on moving down among returners up to 3% above a new lower limit, reform cohort against the cohort built two
#    years earlier (augmented inverse-probability weighting, cross-fitting repeated over five splits), by subgroup; weightlifting
#    estimates pool the 2018 and 2025 reforms by inverse-variance weights; q values are Benjamini-Hochberg adjusted p values of the
#    test that the effects of a dimension are equal (sport: weightlifting against powerlifting), in a family of 18 tests.
# 2. Panel b: effects on the change in median performance between the year before and the 120 days after the switch, for athletes up
#    to 3% above a new lower limit and 5% or more above it, and their difference, each pooled over the two reforms.
# 3. Bars are 95% confidence intervals.
def jfig4():
    H = T("het_subgroups.csv"); Q = T("het_tests.csv"); NF = T("prf_nearfar.csv")
    fig = plt.figure(figsize=(7.2, 4.5))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.0, 1.0], height_ratios=[1.0, 0.36], left=0.255, right=0.975, top=0.925, bottom=0.1, wspace=0.62, hspace=0.42)
    hdr = lambda a_: mpl.transforms.blended_transform_factory(fig.transFigure, a_.transData)
    ax = fig.add_subplot(gs[:, 0])
    DIM = [("sex", "Sex", ["women", "men"]),
           ("age group", "Age group", ["youth (17 or younger)", "junior (under 20)", "open (senior)", "masters (35 or older)"]),
           ("competitive level", "Level", ["lower third", "middle third", "upper third"]),
           ("experience", "Experience", ["less than 1 year", "1 to 3 years", "3 years or more"]),
           ("body mass", "Body mass", ["lighter third", "middle third", "heavier third"])]
    y = 0; ticks, labs = [], []
    for dim, title, groups in DIM:
        q = Q[(Q.reform == "pooled") & (Q.dimension == dim)].q_bh.iloc[0]
        ax.text(0.012, y, f"{title}  (q = {q:.2f})" if q >= 0.01 else f"{title}  (q < 0.01)", ha="left", va="center", weight="bold", transform=hdr(ax), color=INK)
        y -= 1
        for g in groups:
            r = H[(H.reform == "pooled") & (H.dimension == dim) & (H.group == g)].iloc[0]
            ax.errorbar(r.est, y, xerr=1.96 * r.se, fmt="o", color=C18 if dim != "age group" or not g.startswith("youth") else LOSE, ms=3.5, capsize=0, elinewidth=1.0)
            ticks.append(y); labs.append(g); y -= 1
        y -= 0.35
    q = Q[Q.reform == "sport"].q_bh.iloc[0]
    ax.text(0.012, y, f"Sport  (q = {q:.2f})", ha="left", va="center", weight="bold", transform=hdr(ax), color=INK); y -= 1
    for g, lab, col in [("weightlifting (2018 and 2025 pooled)", "weightlifting, 2018 and 2025", C18), ("powerlifting (2011)", "powerlifting, 2011", CPL)]:
        r = H[(H.reform == "sport") & (H.group == g)].iloc[0]
        ax.errorbar(r.est, y, xerr=1.96 * r.se, fmt="s", color=col, ms=3.5, capsize=0, elinewidth=1.0); ticks.append(y); labs.append(lab); y -= 1
    ax.set_yticks(ticks); ax.set_yticklabels(labs); ax.set_ylim(y + 0.3, 1.0); ax.set_xlim(0, 50)
    ax.axvline(0, color=LGREY, lw=0.8); ax.tick_params(axis="y", length=0)
    ax.set_xlabel(f"Effect on moving down ({PP})")
    ax.set_title("Who moved down", loc="left"); ax.text(0.012, 0.972, "a", transform=fig.transFigure, weight="bold", fontsize=9, ha="left", va="center")
    ax = fig.add_subplot(gs[0, 1])
    OUT = [("dtot", "total"), ("dsn", "best snatch"), ("dcj", "best clean and jerk"), ("dsin", "Sinclair total")]
    for i, (o, lab) in enumerate(OUT):
        r = NF[(NF.reform == "pooled") & (NF.outcome == o)].iloc[0]
        ax.errorbar(r.near, i - 0.24, xerr=1.96 * r.near_se, fmt="o", color=LOSE, ms=3.5, capsize=0, elinewidth=1.0, label="near: up to 3% above a new limit" if i == 0 else None)
        ax.errorbar(r.far, i, xerr=1.96 * r.far_se, fmt="o", mfc="white", color=GREY, ms=3.5, capsize=0, elinewidth=1.0, label="far: 5% or more above a new limit" if i == 0 else None)
        ax.errorbar(r["diff"], i + 0.24, xerr=1.96 * r.diff_se, fmt="D", color=INK, ms=3.0, capsize=0, elinewidth=1.0, label="difference, near minus far" if i == 0 else None)
    ax.set_yticks(range(len(OUT))); ax.set_yticklabels([l for _, l in OUT]); ax.set_ylim(len(OUT) - 0.55, -0.5); ax.axvline(0, color=LGREY, lw=0.8, zorder=0)
    ax.set_xlim(-1.6, 1.6); ax.set_xlabel("Effect on the change in performance (%)"); ax.tick_params(axis="y", length=0)
    ax.set_title("Performance, near and far", loc="left"); panel_letter(ax, "b", dx=-0.55, dy=1.03)
    h, l = ax.get_legend_handles_labels()
    lx = fig.add_subplot(gs[1, 1]); lx.axis("off"); lx.legend(h, l, loc="upper left", bbox_to_anchor=(-0.55, 1.0), borderaxespad=0.0, handletextpad=0.4)
    finish(fig, "Figure4")


# Methods:
# 1. Share of weigh-ins within 0.3 kg over and 2 kg under the limit of the class entered that were recorded exactly at the limit,
#    by quarter (quarters with at least 80 such weigh-ins), at IWF events and in the United States and Australia, without the results
#    files that give the class limit as body mass.
# 2. Dashed lines: weigh-in in the competition costume with up to 250 g deducted from athletes over the limit (26 July 2023) and the
#    deduction of 250 g from every athlete (17 March 2025).
def jfigS3():
    A = T("aud_limit_records.csv")
    fig, ax = plt.subplots(figsize=(7.2, 3.0)); fig.subplots_adjust(left=0.09, right=0.975, top=0.88, bottom=0.15)
    for f, col, lab in [("IWF", INK, "IWF events"), ("US", C18, "United States"), ("AUS", C26, "Australia")]:
        d = A[A.fed == f].copy(); d["t"] = pd.PeriodIndex(d.quarter, freq="Q").to_timestamp() + pd.Timedelta(days=45)
        ax.plot(d.t, d.at_limit_pct, "-o", color=col, ms=2.4, lw=1.0, label=lab)
    for t, txt, ha, dt, yy in [("2023-07-26", "costume, up to\n250 g deducted", "right", -25, 37), ("2025-03-17", "250 g deducted\nfrom every athlete", "left", 25, 37)]:
        ax.axvline(pd.Timestamp(t), color=GREY, ls=(0, (3, 2)), lw=0.9); ax.text(pd.Timestamp(t) + pd.Timedelta(days=dt), yy, txt, color=GREY, va="top", ha=ha)
    ax.legend(loc="upper left", handletextpad=0.4, borderaxespad=0.2)
    ax.set_ylim(0, 40); ax.set_xlim(pd.Timestamp("2021-01-01"), pd.Timestamp("2027-03-31"))
    ax.set_ylabel("Weigh-ins exactly at\nthe limit (%)"); ax.set_xlabel("Quarter")
    ax.xaxis.set_major_locator(mpl.dates.YearLocator()); ax.xaxis.set_major_formatter(mpl.dates.DateFormatter("%Y"))
    ax.set_title("Weigh-ins recorded exactly at the limit of the class entered", loc="left")
    finish(fig, "FigureS3")
'''

BUILDERS = {"Figure1": "jfig1", "Figure2": "fig2", "Figure3": "fig6", "Figure4": "jfig4", "Figure5": "fig5",
            "FigureS1": "fig4", "FigureS2": "jfigS2", "FigureS3": "jfigS3", "SupplementaryFigure4": "figS1", "SupplementaryFigure5": "figS2",
            "SupplementaryFigure6": "figS3", "SupplementaryFigure7": "figS4", "SupplementaryFigure8": "figS5", "SupplementaryFigure9": "fig7"}


def draw(G, name, scale):
    import matplotlib.pyplot as plt
    G["SCALE"] = scale; G["CAPTURED"].clear()
    G[BUILDERS[name]]()
    return G["CAPTURED"]["fig"]


def tight(fig):
    fig.canvas.draw()
    return fig.get_tightbbox(fig.canvas.get_renderer())


def fit(G, name, width_in):
    """Draw the figure at the scale whose tight bounding box, plus the margin, is width_in inches wide; return it with that box."""
    import matplotlib.pyplot as plt
    from matplotlib.transforms import Bbox
    k = 1.0
    for _ in range(8):
        fig = draw(G, name, k); bb = tight(fig); w = bb.width + 2 * PAD
        if abs(w - width_in) < 0.002: break
        plt.close(fig); k *= width_in / w
    x0 = bb.x0 - PAD - (width_in - w) / 2
    return fig, Bbox.from_bounds(x0, bb.y0 - PAD, width_in, bb.height + 2 * PAD), k


def flatten_alpha(fig):
    """Replace every partly transparent colour by the opaque colour it shows on white, and give masked image cells the colour of
    their axes, so that PDF, EPS and TIFF look the same (EPS has no transparency)."""
    import numpy as np
    from matplotlib.colors import to_rgba
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    from matplotlib.collections import Collection
    from matplotlib.image import AxesImage
    from matplotlib.text import Text
    def blend(c, alpha=None):
        if c is None or (isinstance(c, str) and c.lower() == "none"): return c
        r, g, b, a = to_rgba(c, alpha)
        if a == 0 or a == 1: return (r, g, b, a)
        return (r * a + 1 - a, g * a + 1 - a, b * a + 1 - a, 1.0)
    def blend_array(arr):
        arr = np.array(arr, dtype=float, copy=True)
        if arr.size == 0: return arr
        part = (arr[:, 3] > 0) & (arr[:, 3] < 1)
        arr[part, :3] = arr[part, :3] * arr[part, 3:4] + 1 - arr[part, 3:4]; arr[part, 3] = 1.0
        return arr
    n = 0
    for o in fig.findobj():
        if isinstance(o, Line2D):
            al = o.get_alpha(); c, mfc, mec = o.get_color(), o.get_markerfacecolor(), o.get_markeredgecolor()
            cols = [to_rgba(x, al) for x in (c, mfc, mec) if not (isinstance(x, str) and x.lower() == "none")]
            if any(0 < x[3] < 1 for x in cols):
                o.set_alpha(None); o.set_color(blend(c, al)); o.set_markerfacecolor(blend(mfc, al)); o.set_markeredgecolor(blend(mec, al)); n += 1
        elif isinstance(o, Patch):
            fc, ec = o.get_facecolor(), o.get_edgecolor()
            if 0 < fc[3] < 1 or 0 < ec[3] < 1:
                o.set_alpha(None); o.set_facecolor(blend(fc)); o.set_edgecolor(blend(ec)); n += 1
        elif isinstance(o, Collection):
            fc, ec = o.get_facecolors(), o.get_edgecolors()
            if (len(fc) and ((fc[:, 3] > 0) & (fc[:, 3] < 1)).any()) or (len(ec) and ((ec[:, 3] > 0) & (ec[:, 3] < 1)).any()):
                o.set_alpha(None); o.set_facecolors(blend_array(fc)); o.set_edgecolors(blend_array(ec)); n += 1
        elif isinstance(o, AxesImage):
            o.set_cmap(o.get_cmap().with_extremes(bad=o.axes.get_facecolor())); o.changed()
        elif isinstance(o, Text):
            c = to_rgba(o.get_color(), o.get_alpha())
            if 0 < c[3] < 1: o.set_alpha(None); o.set_color(blend(c)); n += 1
    return n


def vectorize_images(fig):
    """Redraw each image (the heatmap of Figure 2c) as a mesh of vector cells with the same data, colour map, norm and zorder, so
    that PDF and EPS hold crisp cells instead of a raster resampled at the saving resolution; masked cells stay empty."""
    import numpy as np
    from matplotlib.image import AxesImage
    n = 0
    for im in [o for o in fig.findobj(AxesImage)]:
        ax = im.axes; A = im.get_array(); x0, x1, y0, y1 = im.get_extent(); ny, nx = A.shape[:2]
        xe = np.linspace(x0, x1, nx + 1); ye = np.linspace(y0, y1, ny + 1)
        if im.origin == "upper": A = A[::-1]
        ax.pcolormesh(xe, ye, A, cmap=im.get_cmap(), norm=im.norm, shading="flat", zorder=im.get_zorder(), edgecolors="face", linewidth=0.2)
        im.remove(); n += 1
    return n


def fonts_used(fig):
    from matplotlib.text import Text
    from matplotlib.font_manager import findfont
    return sorted({os.path.basename(findfont(t.get_fontproperties())) for t in fig.findobj(Text) if t.get_text().strip()})


def save(fig, bbox, out, name, tiff_dpi, preview, scratch, tiff=True, eps=True):
    from PIL import Image
    import matplotlib
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    meta = {"Title": name, "Creator": "matplotlib " + matplotlib.__version__}
    fig.savefig(out / f"{name}.pdf", bbox_inches=bbox, metadata=meta)
    files = [f"{name}.pdf"]
    if eps:
        fig.savefig(out / f"{name}.eps", format="eps", bbox_inches=bbox); files.append(f"{name}.eps")
    px = None
    if tiff:
        tmp = pathlib.Path(scratch, f"{name}_{tiff_dpi}dpi.png")
        fig.savefig(tmp, dpi=tiff_dpi, bbox_inches=bbox)
        im = Image.open(tmp); bg = Image.new("RGB", im.size, "white"); bg.paste(im, mask=im.getchannel("A") if im.mode == "RGBA" else None)
        bg.save(out / f"{name}.tif", compression="tiff_lzw", dpi=(tiff_dpi, tiff_dpi)); px = bg.size
        im.close(); bg.close(); tmp.unlink(); files.append(f"{name}.tif")
    fig.savefig(pathlib.Path(scratch, f"{name}_preview.png"), dpi=preview, bbox_inches=bbox)
    return files, px


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", required=True); ap.add_argument("--out", required=True); ap.add_argument("--fonts", required=True)
    ap.add_argument("--family", default="Arial", choices=sorted(FONT_FILES)); ap.add_argument("--scratch", default=None)
    ap.add_argument("--which", default="main,supp"); ap.add_argument("--width-mm", type=float, default=190.0)
    ap.add_argument("--tiff-dpi", type=int, default=1000); ap.add_argument("--preview-dpi", type=int, default=150)
    ap.add_argument("--no-tiff", action="store_true"); ap.add_argument("--manifest", default=None); ap.add_argument("--supp-out", default=None)
    ap.add_argument("--only", default=None, help="comma-separated figure names, e.g. Figure2,FigureS1")
    a = ap.parse_args(argv)
    out = str(pathlib.Path(a.out).absolute()); scratch = str(pathlib.Path(a.scratch or os.path.join(a.out, "..", "_figure_scratch")).absolute())
    fonts = str(pathlib.Path(a.fonts).absolute())
    supp_out = str(pathlib.Path(a.supp_out).absolute()) if a.supp_out else None      # resolved before setup() changes folder
    manifest = str(pathlib.Path(a.manifest).absolute()) if a.manifest else None
    G = setup(a.root, fonts, a.family, scratch)
    import matplotlib.pyplot as plt
    names = (MAIN if "main" in a.which else []) + (SUPP if "supp" in a.which else [])
    if a.only: names = [n for n in a.only.split(",") if n in MAIN + SUPP]
    report = {}
    for name in names:
        fig, bbox, k = fit(G, name, a.width_mm / 25.4)
        vectorize_images(fig)
        n = flatten_alpha(fig)
        supp = name in SUPP
        dest = supp_out if (supp and supp_out) else out
        files, px = save(fig, bbox, dest, name, a.tiff_dpi, a.preview_dpi, scratch, tiff=not (a.no_tiff or supp), eps=not supp)
        report[name] = dict(width_mm=round(bbox.width * 25.4, 2), height_mm=round(bbox.height * 25.4, 2), scale=round(k, 4), flattened=n,
                            fonts=fonts_used(fig), files=files, tiff_px=px)
        print(name, report[name], flush=True)
        plt.close(fig)
    if manifest:
        pathlib.Path(manifest).parent.mkdir(parents=True, exist_ok=True)
        old = json.load(open(manifest)) if os.path.exists(manifest) else {}
        old.update({k: {kk: (float(vv) if hasattr(vv, "dtype") else vv) for kk, vv in v.items()} for k, v in report.items()})
        json.dump(old, open(manifest, "w"), indent=1)
    return report


if __name__ == "__main__":
    main()
