# 15_figures.py: main figures (Figure1 to Figure7) from the result tables. Usage inside a cell:
#   FIGS = ["1", "2", ...]  (optional; default all)   then exec this file.
# Revised after the internal review of the first draft (11 December 2026): one vocabulary with the text ("moved down", "set of limits", "excess
# ratio", "percentage points"), separate colours for the reform years and for losing or gaining mass, the event study referred to a
# period before the announcement, open markers wherever the weighted comparison group is small, and simple benchmarks in Fig. 5.
import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
try:
    _helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-figure-style/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
    exec(pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found").read_text(encoding="utf-8"))
except OSError:
    exec(open("thresholds_nhb/code/fig_fallback.py").read())          # same sizes and frame with plain matplotlib; no layout checks
exec(open("thresholds_nhb/code/00_config.py").read())
import json, matplotlib.pyplot as plt, matplotlib as mpl
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from PIL import Image
apply_figure_style(sizes=(8, 7.5, 7))
C18, C25, C26, CPL, GREY, LGREY, INK = "#0072B2", "#D55E00", "#009E73", "#AA4499", "#7a7a7a", "#c9c9c9", "#222222"
LOSE, GAIN = "#7B4A12", "#C9A66B"            # losing and gaining mass: dark and light of one hue that no reform year uses
RLAB = {"R18": "2018 reform", "R25": "2025 reform"}; RCOL = {"R18": C18, "R25": C25}
BL = ["0-1", "1-2", "2-3", "3-4", "4-5", "5-6", "6-8", "8+"]; BX = np.arange(len(BL)); BTICK = ["0–1", "1–2", "2–3", "3–4", "4–5", "5–6", "6–8", "8+"]
PP = "percentage points"
T = lambda f: pd.read_csv(os.path.join(TAB, f))
scratch = pathlib.Path(os.environ.get("CS_WORKDIR", ".")).absolute() / ".cache"; scratch.mkdir(parents=True, exist_ok=True)
CHECKS = {}
def finish(fig, name, final_w=7.2):
    path = os.path.join(FIG, name + ".png"); fig.savefig(path); fig.savefig(os.path.join(FIG, name + ".pdf"))
    found = render_check(fig, final_width_in=final_w, min_pt=6.5); findings = {k: [str(x) for x in v] for k, v in found.items() if v}
    saved_dpi = round(Image.open(path).info.get("dpi", (0,))[0], 1) or 400; saved_w = round(Image.open(path).size[0] / saved_dpi, 2)
    print(f"{name}: layout check: {saved_w} in wide (target {final_w} in);", f"found {findings}" if findings else "nothing found")
    CHECKS[name] = dict(width_in=saved_w, findings=findings)
    im = Image.open(path); w = round(final_w * 100); im.resize((w, round(im.height * w / im.width))).save(scratch / f"{name}_whole.png"); plt.close(fig)
def eb(ax, x, y, se, color, label=None, marker="o", ls="-", off=0.0, ms=3.5, lw=1.1, alpha=1.0, z=3):
    x = np.asarray(x, float) + off; ax.errorbar(x, y, yerr=1.96 * np.asarray(se, float), color=color, marker=marker, ms=ms, lw=lw, ls=ls, capsize=0, elinewidth=0.9, label=label, alpha=alpha, zorder=z)

# Methods:
# 1. Figure 1 is a schematic: the 2018 limits for men (old 62, 69, 77 kg; new 61, 67, 73, 81 kg) and two invented athletes.
# 2. The curves of panels b and c are illustrations of the framework's predictions, not estimates.
# 3. Panel d lists the reforms analysed and the role of each.
def fig1():
    fig = plt.figure(figsize=(7.2, 4.75)); gs = fig.add_gridspec(2, 3, height_ratios=[1.15, 1.0], hspace=0.66, wspace=0.5, left=0.085, right=0.92, top=0.935, bottom=0.105)
    ax = fig.add_subplot(gs[0, :]); set_frame(ax, "none"); ax.set_xlim(53.5, 84.5); ax.set_ylim(-2.1, 3.75); ax.set_yticks([]); ax.set_xticks([])
    ax.hlines(0, 59, 84, color=INK, lw=0.9)
    for L in [62, 69, 77]:
        ax.vlines(L, 0, 1.05, color=GREY, ls=(0, (3, 2)), lw=1.0); ax.text(L, 1.15, f"{L} kg", ha="center", va="bottom", color=GREY)
    for L in [61, 67, 73, 81]:
        ax.vlines(L, -0.55, 0, color=INK, lw=1.6); ax.text(L, -0.68, f"{L} kg", ha="center", va="top", color=INK)
    ax.text(53.7, 1.15, "limits until 2018", ha="left", va="bottom", color=GREY); ax.text(53.7, -0.68, "limits from 2018", ha="left", va="top", color=INK)
    for x0, x1, col in [(68.5, 67.0, LOSE), (71.5, 73.0, GAIN)]:
        ax.annotate("", xy=(x1, 0.3), xytext=(x0, 0.3), arrowprops=dict(arrowstyle="-|>", color=col, lw=1.6, shrinkA=0, shrinkB=0)); ax.plot([x0], [0.3], "o", color=col, ms=5.5, mec=INK, mew=0.5, zorder=4)
    ax.text(68.5, 0.62, "A", ha="center", va="bottom", color=INK, weight="bold"); ax.text(71.5, 0.62, "B", ha="center", va="bottom", color=INK, weight="bold")
    ax.text(69.7, 2.02, "Athlete A weighs 68.5 kg, 0.5 kg under the old 69 kg limit.\nThe new 67 kg limit is 1.5 kg below. By losing 1.5 kg,\nA would be the heaviest athlete of the lighter class.", ha="right", va="bottom", color=INK)
    ax.text(70.3, 2.02, "Athlete B weighs 71.5 kg, 5.5 kg under the old 77 kg limit.\nThe new 73 kg limit is 1.5 kg above. By gaining 1.5 kg,\nB would be as heavy as the class allows.", ha="left", va="bottom", color=INK)
    ax.text(84.3, -2.05, "If both adjust, both weigh in at a limit and their mean mass does not change.", ha="right", va="bottom", color=INK, style="italic")
    ax.set_title("A reform moves the limits of the weight classes", loc="left"); panel_letter(ax, "a", dx=-0.035, dy=1.05)
    ax = fig.add_subplot(gs[1, 0]); x = np.linspace(0, 8, 200)
    ax.plot(x, 0.55 * np.exp(-x / 2.0), color=LOSE, lw=1.6); ax.plot(x, 0.34 * np.exp(-x / 4.2), color=GAIN, lw=1.6, ls=(0, (5, 1.5)))
    ax.text(1.45, 0.44, "lose mass to reach\na limit just below", color=INK, ha="left", va="center"); ax.text(2.9, 0.235, "gain mass towards\na limit above", color=INK, ha="left", va="center")
    ax.set_xlabel("Distance to the new limit (% of body mass)"); ax.set_ylabel("Share of athletes who adjust\n(schematic)"); ax.set_yticks([]); ax.set_xlim(0, 8); ax.set_ylim(0, 0.6)
    ax.set_title("Prediction: fewer athletes\nadjust from farther away", loc="left"); panel_letter(ax, "b", dx=-0.16, dy=1.2)
    ax = fig.add_subplot(gs[1, 1]); t = np.linspace(-4, 6, 300)
    ax.plot(t, np.where(t < 0, 4.0, 1.0), color=INK, lw=1.5); ax.plot(t, np.where(t < 0, 4.0, 1 + 3 * np.exp(-np.clip(t, 0, None) / 2.5)), color=GREY, lw=1.3, ls=(0, (4, 2)))
    ax.text(0.8, 0.82, "excess gone at the\nfirst competition", color=INK, ha="left", va="top"); ax.text(2.4, 2.95, "slow decline if\nhabit mattered", color=GREY, ha="left", va="bottom")
    ax.set_xlabel("Quarters from the switch"); ax.set_ylabel("Excess under a removed\nlimit (schematic)"); ax.set_yticks([1]); ax.set_yticklabels(["none"]); ax.set_xlim(-4, 6); ax.set_ylim(-0.35, 4.6)
    ax.set_title("Prediction: a removed limit\nloses its excess at once", loc="left"); panel_letter(ax, "c", dx=-0.24, dy=1.2)
    ax = fig.add_subplot(gs[1, 2]); set_frame(ax, "none"); ax.set_xticks([]); ax.set_yticks([]); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    rows = [("2011", "Powerlifting", "replication; model transfer", CPL), ("2018", "Weightlifting", "response; model training", C18), ("2025", "Weightlifting", "response; model training", C25), ("2026", "Weightlifting", "blinded test of models", C26)]
    for i, (yr, sp, role, col) in enumerate(rows):
        y = 0.9 - i * 0.25; ax.plot([0.05], [y], "o", color=col, ms=6); ax.text(0.13, y + 0.04, f"{yr}  {sp}", color=col, ha="left", va="center", weight="bold"); ax.text(0.13, y - 0.065, role, color=INK, ha="left", va="center")
    ax.plot([0.05, 0.05], [0.9, 0.9 - 3 * 0.25], color=LGREY, lw=1, zorder=0)
    ax.set_title("Four reforms and\ntheir roles", loc="left"); panel_letter(ax, "d", dx=-0.06, dy=1.2)
    finish(fig, "Figure1")

# Methods:
# 1. Reform cohorts (athletes active in the year before each switch) are compared with cohorts built the same way two years earlier.
# 2. Effects are augmented inverse-probability-weighted estimates among athletes who competed within 120 days; bars are 95% intervals
#    from athlete-level sampling.
# 3. Panel a: effect on moving down (median follow-up mass at or under the new limit below the baseline mass) by distance bin
#    (weightlifting 2018 and 2025, powerlifting 2011).
# 4. Panel b: effect on weighing in within 1 kg under a new limit, for athletes over it and for athletes under it; cells in which
#    the weighted comparison group has an effective size below 60 are not drawn.
# 5. Panel c: effect on moving down by the two distances, both reforms pooled (differences in means within cells; cells with fewer
#    than 60 athletes per cohort are blank).
# 6. Panel d: unadjusted shares of athletes who lost or gained 2% or more of body mass, reform and comparison cohorts, by reform.
def fig2():
    c4 = T("c4_distance.csv"); m1 = T("m1_asymmetry.csv"); m4 = T("m4_surface.csv"); pl2 = T("pl2_distance.csv"); m6 = T("m6_reorganisation.csv")
    fig, axs = plt.subplots(2, 2, figsize=(7.2, 5.6)); fig.subplots_adjust(left=0.095, right=0.975, top=0.94, bottom=0.085, hspace=0.52, wspace=0.34)
    ax = axs[0, 0]
    for R, off in [("R18", -0.15), ("R25", 0.0)]:
        d = c4[(c4.reform == R) & (c4.outcome == "down")].set_index("group").reindex(BL); eb(ax, BX, d.est, d.se, RCOL[R], "weightlifting " + RLAB[R][:4], off=off)
    d = pl2[pl2.horizon == 120].set_index("bin").reindex(BL); eb(ax, BX, d.est, d.se, CPL, "powerlifting 2011", marker="s", off=0.15)
    ax.axhline(0, color=LGREY, lw=0.7, zorder=0); ax.set_xticks(BX); ax.set_xticklabels(BTICK); ax.set_xlabel("Distance over the new limit below (% of body mass)")
    ax.set_ylabel(f"Effect on moving down\n({PP})"); ax.legend(loc="upper right"); ax.set_title("Athletes just over a new limit move down a class", loc="left"); panel_letter(ax, "a")
    ax = axs[0, 1]; o = "within 1 kg of the limit, admissible side"
    for R, off in [("R18", -0.12), ("R25", 0.12)]:
        for side, ls, mk in [("limit below (requires losing mass)", "-", "o"), ("limit above (requires gaining mass)", (0, (4, 2)), "^")]:
            d = m1[(m1.reform == R) & (m1.outcome == o) & (m1.side == side)].set_index("bin").reindex(BL); ok = (d.ess0 >= 60).values
            eb(ax, BX[ok], d.est[ok], d.se[ok], RCOL[R], marker=mk, ls=ls, off=off + (0.04 if "above" in side else -0.04))
    ax.axhline(0, color=LGREY, lw=0.7, zorder=0); ax.set_xticks(BX); ax.set_xticklabels(BTICK); ax.set_xlabel("Distance to the new limit (% of body mass)"); ax.set_ylim(-12, 72)
    hd = [Line2D([], [], color=C18, marker="o", ms=3.5, lw=1.1, label="2018"), Line2D([], [], color=C25, marker="o", ms=3.5, lw=1.1, label="2025"),
          Line2D([], [], color=GREY, marker="o", ms=3.5, lw=1.1, label="athletes over the limit (must lose mass)"), Line2D([], [], color=GREY, marker="^", ms=3.5, lw=1.1, ls=(0, (4, 2)), label="athletes under the limit (must gain mass)")]
    ax.set_ylabel(f"Effect on weighing in within\n1 kg under the limit\n({PP})"); ax.legend(handles=hd, loc="upper right", handlelength=2.4, ncol=1); ax.set_title("Ending just under a new limit, from either side", loc="left"); panel_letter(ax, "b", dx=-0.27)
    ax = axs[1, 0]; d = m4[(m4.reform == "both") & (m4.outcome == "down")]; G = ["0-2", "2-4", "4-6", "6+"]; M = d.pivot_table(index="dL", columns="dU", values="est").reindex(index=G, columns=G)
    ax.imshow(np.ma.masked_invalid(M.values), cmap="YlOrBr", vmin=0, vmax=35, aspect="auto", origin="lower"); ax.set_facecolor("#efefef")
    for i in range(4):
        for j in range(4):
            v = M.values[i, j]; ax.text(j, i, "too few" if np.isnan(v) else f"{v:.0f}", ha="center", va="center", color=(GREY if np.isnan(v) else ("white" if v > 22 else INK)))
    GT = ["0–2", "2–4", "4–6", "6+"]; ax.set_xticks(range(4)); ax.set_xticklabels(GT); ax.set_yticks(range(4)); ax.set_yticklabels(GT); ax.tick_params(length=0)
    ax.set_xlabel("Distance under the limit above (% of body mass)"); ax.set_ylabel("Distance over the limit below\n(% of body mass)"); set_frame(ax, "none")
    ax.set_title(f"Effect on moving down by the two\ndistances ({PP})", loc="left"); panel_letter(ax, "c", dy=1.1)
    ax = axs[1, 1]; rows = [("lost 2% or more", "lost 2% or more"), ("gained 2% or more", "gained 2% or more")]; y = 0; yt = []; yl = []; rec = {}
    for lab, key in rows:
        ax.text(8.6, y + 0.62, lab, ha="left", va="center", color=INK, style="italic")
        for R in ["R18", "R25"]:
            r = m6[(m6.reform == R) & (m6.outcome == key)].iloc[0]; ax.plot([r.y0, r.y1], [y, y], color=RCOL[R], lw=1.4, zorder=2)
            ax.plot([r.y0], [y], "o", color=RCOL[R], mfc="white", ms=5, zorder=3); ax.plot([r.y1], [y], "o", color=RCOL[R], ms=5, zorder=3)
            ax.text(r.y1 + 1.0, y, f"{r.y1:.0f}", ha="left", va="center", color=RCOL[R]); ax.text(r.y0 - 1.0, y, f"{r.y0:.0f}", ha="right", va="center", color=RCOL[R])
            yt.append(y); yl.append(RLAB[R][:4]); rec[f"{R}_{key}"] = dict(reform=float(r.y1), comparison=float(r.y0), n_reform=int(r.n1), n_comparison=int(r.n0)); y -= 1
        y -= 0.9
    hd = [Line2D([], [], color=INK, marker="o", mfc="white", ms=5, lw=0, label="comparison cohort (two years earlier)"), Line2D([], [], color=INK, marker="o", ms=5, lw=0, label="reform cohort")]
    ax.set_yticks(yt); ax.set_yticklabels(yl); ax.tick_params(axis="y", length=0); ax.set_xlim(8, 44); ax.set_ylim(y + 0.35, 2.6); ax.set_xlabel("Athletes (%)"); ax.legend(handles=hd, loc="upper right", ncol=1)
    ax.set_title("Athletes who changed mass by 2% or more", loc="left"); panel_letter(ax, "d", dx=-0.16)
    for R in ["R18", "R25"]:
        r = m6[(m6.reform == R) & (m6.outcome == "mean change of mass (%)")].iloc[0]; rec[f"{R}_mean_change"] = dict(reform=float(r.y1), comparison=float(r.y0))
    json.dump(rec, open(os.path.join(LOG, "figure2_panel_d.json"), "w"), indent=1)
    finish(fig, "Figure2")

# Methods:
# 1. Panel a: weigh-ins of reform and comparison cohorts in 120-day periods around the switch; outcome: at or under the new lower limit.
# 2. Coefficients are reform-by-period terms from a regression with athlete fixed effects and federation-by-period effects (athletes
#    within 3% over the limit). The reference is the last period that ends before the announcement of the reform (8 to 4 months before
#    the switch in 2018, 12 to 8 months before in 2025); bars are 95% intervals, standard errors clustered by person.
# 3. Panel b: effect on moving down for athletes within 3% over the new limit, by design; each estimate with its 95% interval from
#    athlete-level sampling. Open marker: the weighted comparison group has an effective size below 60.
# 4. Panel c: share of athletes within 3% over the assigned limit who moved down within 120 days, by federation and year.
def fig3():
    r6 = T("r6_event_study_reference.csv"); r6b = T("r6b_event_study_long.csv"); c4e = T("c4_episodes.csv"); e3 = T("e3_staggered.csv"); e4 = T("e4_anticipation.csv"); e5p = T("e5_placebo_effects.csv"); e5 = T("e5_placebo_years.csv"); pl1 = T("pl1_estimates.csv")
    fig = plt.figure(figsize=(7.2, 6.5))
    ax = fig.add_axes([0.11, 0.585, 0.27, 0.345])
    ax.axvspan(-8.6, 0, color=LGREY, alpha=0.28, lw=0, zorder=0); ax.text(-4.3, 39.0, "announced in\nthis window", color=GREY, ha="center", va="top")
    for R, d, ref, off in [("R18", r6b[r6b.group == "near"], -2, -0.35), ("R25", r6[(r6.reform == "R25") & (r6.reference == -3) & (r6.group == "near")], -3, 0.35)]:
        d = pd.concat([d[["period", "est", "se"]], pd.DataFrame(dict(period=[ref], est=[0.0], se=[0.0]))]).sort_values("period"); eb(ax, d.period * 4 + 2, d.est, d.se, RCOL[R], RLAB[R][:4], off=off)
    ax.axhline(0, color=LGREY, lw=0.7, zorder=0); ax.axvline(0, color=GREY, lw=0.7, ls=(0, (2, 2)), zorder=0); ax.text(0.6, 3.2, "switch", color=GREY, ha="left", va="bottom")
    ax.set_xticks([-24, -16, -8, 0, 8, 16]); ax.set_ylim(-9, 40); ax.set_xlabel("Months from the switch"); ax.set_ylabel(f"Reform minus comparison: weigh-ins\nat or under the new limit ({PP})")
    ax.legend(loc="lower right"); ax.set_title("No trend before the announcement,\na step at the switch", loc="left"); panel_letter(ax, "a", dx=-0.32, dy=1.1)
    ax = fig.add_axes([0.74, 0.07, 0.235, 0.86]); rows = []
    FN = {"US": "United States", "IWF": "International events", "AUS": "Australia", "UK": "United Kingdom", "FFH": "France"}
    rows.append(("h", "Reform cohort against the cohort two years earlier"))
    for R in ["R18", "R25"]:
        for _, r in c4e[(c4e.reform == R) & (c4e.group == "near (<3%)")].iterrows(): rows.append(("e", f"{FN[r.fed]}, {'2018' if R == 'R18' else '2025'}", r.est, r.se, RCOL[R], "o", r.ess0 < 60))
    if os.path.exists(os.path.join(TAB, "v6_causal_2026.csv")):
        v6 = T("v6_causal_2026.csv"); r = v6[(v6.scope == "all") & (v6.group == "near (<3%)")]
        nf = v6[v6.scope != "all"].scope.nunique(); NW = {2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six"}
        if len(r): rows.append(("e", f"{NW[nf]} federations, 2026", r.est.iloc[0], r.se.iloc[0], C26, "o", False))
    r = pl1[(pl1.design == "reform cohort against two years earlier") & (pl1.horizon == 120) & (pl1.group == "near (<3%)") & (pl1.outcome == "down")].iloc[0]; rows.append(("e", "Powerlifting, 2011", r.est, r.se, CPL, "s", False))
    rows.append(("h", "Same months: switched against not yet switched"))
    for _, r in e3[(e3.group == "near (<3%)") & e3.estimator.str.startswith("same months")].iterrows():
        lab = {"Australia": "Australia, Jan–Apr 2025", "United Kingdom": "United Kingdom, Apr–Aug 2025", "United States": "United States and international, Jun–Aug 2025"}[[k for k in ["Australia", "United Kingdom", "United States"] if r.design.startswith(k)][0]]
        rows.append(("e", lab, r.est, r.se, C25, "o", False))
    r = pl1[(pl1.design.str.startswith("same months")) & (pl1.horizon == 120) & (pl1.group == "near (<3%)")].iloc[0]; rows.append(("e", "Powerlifting adopters, 2011", r.est, r.se, CPL, "s", False))
    rows.append(("h", "New limits public but not in force for these athletes"))
    for w, lab in [("United States, Jan-Apr 2025", "United States, Jan–Apr 2025"), ("France, Jan-Apr 2025", "France, Jan–Apr 2025"), ("France, Apr-Aug 2025", "France, Apr–Aug 2025"), ("France, Jun-Aug 2025", "France, Jun–Aug 2025")]:
        r = e4[(e4.window == w) & (e4.group == "near (<3%)") & (e4.outcome == "down")].iloc[0]; rows.append(("e", lab, r.est, r.se, GREY, "o", False))
    r = pl1[(pl1.design.str.startswith("USA Powerlifting")) & (pl1.horizon == 120)].iloc[0]; rows.append(("e", "USA Powerlifting, 2011 (kept the old classes)", r.est, r.se, GREY, "s", False))
    rows.append(("h", "Years without a reform")); rows.append(("p", f"{len(e5p)} contrasts, weightlifting", e5p.est.values))
    r = pl1[(pl1.design.str.startswith("placebo")) & (pl1.horizon == 120)].iloc[0]; rows.append(("e", "Powerlifting, 2010 against 2008", r.est, r.se, GREY, "s", False))
    y = 0; yt = []; yl = []; HX = -1.27
    for row in rows:
        if row[0] == "h": y -= 0.5; ax.text(HX, y, row[1], transform=ax.get_yaxis_transform(), ha="left", va="center", weight="bold", color=INK); y -= 1
        else:
            ax.plot([0, 0], [y - 0.5, y + 0.5], color=LGREY, lw=0.8, zorder=0)
            if row[0] == "e": ax.errorbar([row[2]], [y], xerr=[1.96 * row[3]], color=row[4], marker=row[5], ms=4, lw=0, elinewidth=1.1, capsize=0, mfc=("white" if row[6] else row[4]))
            else: rng = np.random.default_rng(1); ax.plot(row[2], y + rng.uniform(-0.22, 0.22, len(row[2])), "o", color=GREY, ms=2.6, alpha=0.75, mew=0)
            yt.append(y); yl.append(row[1]); y -= 1
    ax.set_yticks(yt); ax.set_yticklabels(yl); ax.set_ylim(y + 0.4, 0.3); ax.tick_params(axis="y", length=0); ax.set_xlim(-20, 70); ax.set_xticks([-20, 0, 20, 40, 60])
    ax.set_xlabel(f"Effect on moving down, athletes\nwithin 3% over the new limit\n({PP})"); ax.spines["left"].set_visible(False)
    ax.set_title("The response appears only where the limits are in force", loc="left", x=HX); panel_letter(ax, "b", dx=HX - 0.09, dy=1.012)
    ax = fig.add_axes([0.11, 0.07, 0.27, 0.375])
    for (sc, fed), g in e5.groupby(["scale", "fed"]):
        g = g.sort_values("year"); ax.plot(g.year, g.near, color=LGREY, lw=0.9, zorder=1); pl = g[g.kind == "no reform"]; rf = g[g.kind == "reform"]
        ax.plot(pl.year, pl.near, "o", color=GREY, ms=2.6, zorder=2); ax.plot(rf.year, rf.near, "o", color=C18 if sc == "S18" else C25, ms=5, zorder=3)
    ax.text(2017.5, 52, "2018 reform", color=C18, ha="right", va="center"); ax.text(2024.3, 67, "2025 reform", color=C25, ha="right", va="center"); ax.text(2009.6, 31, "years without\na reform", color=GREY, ha="left", va="center")
    ax.set_xlabel("Year of the cohort (one line per federation)"); ax.set_ylabel("Athletes within 3% over the limit\nwho moved down (%)"); ax.set_xlim(2009.3, 2025.7); ax.set_ylim(0, 72); ax.set_xticks([2010, 2014, 2018, 2022])
    ax.set_title("Reform years stand apart", loc="left"); panel_letter(ax, "c", dx=-0.32, dy=1.03)
    finish(fig, "Figure3")

# Methods:
# 1. Panels a to d: all weigh-ins of each quarter around the switch; ratio of the number within 1 kg under a limit to the number
#    per kg in the bands 1 to 3 kg under and 0 to 2 kg over it (1 means no excess), for limits removed and limits created by each reform
#    (in 2026 also for the limits that the reform kept).
# 2. The 2025 series stops three quarters after the switch: later quarters overlap the 2026 reform, which removed seven 2025 limits.
# 3. Thin lines: athletes whose first record is after the switch (new athletes), limits created only.
# 4. Panel e: effect on moving down, athletes within 3% over the new limit, by group (95% intervals from athlete-level sampling);
#    open markers: the weighted comparison group has an effective size below 60.
def fig4():
    m7 = T("m7_bunching_pooled.csv"); mw = T("m7_bunching_who.csv"); pl5 = T("pl5_bunching_dynamics.csv"); m5 = T("m5_incentives.csv"); v7 = T("v7_bunching_2026.csv")
    fig = plt.figure(figsize=(7.2, 5.3)); gs = fig.add_gridspec(2, 4, height_ratios=[1, 1.05], hspace=0.72, wspace=0.12, left=0.09, right=0.975, top=0.915, bottom=0.165)
    series = [("Weightlifting, 2018", m7[m7.reform == "R18"], mw[(mw.reform == "R18") & (mw.who == "entrants")], C18, None, 5), ("Weightlifting, 2025", m7[m7.reform == "R25"], mw[(mw.reform == "R25") & (mw.who == "entrants")], C25, None, 2),
              ("Weightlifting, 2026", v7[v7.who == "all"], v7[v7.who == "entrants"], C26, v7[v7.who == "all"], 5),
              ("Powerlifting, 2011", pl5[(pl5.fed == "IPF11") & (pl5.who == "all")], pl5[(pl5.fed == "IPF11") & (pl5.who == "entrants") & (pl5.quarter >= 0)], CPL, None, 5)]
    for j, (ttl, d, ent, col, kept, qmax) in enumerate(series):
        ax = fig.add_subplot(gs[0, j]); d = d[(d.quarter >= -8) & (d.quarter <= qmax)].sort_values("quarter"); ent = ent[(ent.quarter >= 0) & (ent.quarter <= qmax)].sort_values("quarter")
        ax.plot(d.quarter + 0.5, d.excess_old, color=GREY, lw=1.3, marker="o", ms=2.6, ls=(0, (4, 2))); ax.plot(d.quarter + 0.5, d.excess_new, color=col, lw=1.5, marker="o", ms=2.6)
        ax.plot(ent.quarter + 0.5, ent.excess_new, color=col, lw=0.8, marker="o", ms=1.8, alpha=0.7)
        if kept is not None:
            k = kept.sort_values("quarter"); ax.plot(k.quarter + 0.5, k.excess_kept, color=INK, lw=1.0, marker="s", ms=2.2, ls=(0, (1, 1.5))); ax.text(-8.0, 5.0, "limits kept\nin 2026\n(dotted)", color=INK, ha="left", va="center")
        ax.axhline(1, color=LGREY, lw=0.7, zorder=0); ax.axvline(0, color=GREY, lw=0.7, ls=(0, (2, 2)), zorder=0); ax.set_ylim(0, 6.6); ax.set_xlim(-8.4, 6.4); ax.set_xticks([-8, -4, 0, 4])
        ax.set_title(ttl, loc="left", pad=9); ax.set_xlabel("Quarters from the switch")
        if j == 0:
            ax.set_ylabel("Excess ratio under a limit\n(1 = no excess)"); ax.text(-8.0, 6.45, "limits\nremoved", color=GREY, ha="left", va="top"); ax.text(6.0, 6.45, "limits\ncreated", color=col, ha="right", va="top"); ax.text(6.0, 1.6, "new athletes", color=col, ha="right", va="top", alpha=0.85)
        else: ax.set_yticklabels([])
        panel_letter(ax, "abcd"[j], dx=-0.27 if j == 0 else -0.07, dy=1.2)
    ax = fig.add_subplot(gs[1, :]); groups = [("level (percentile of best total in old class)", ["lower third", "middle third", "upper third"], "Level within\nthe old class"),
                                              ("places gained by moving to the lighter class", ["small gain of places", "medium", "large gain of places"], "Places gained in\nthe lighter class"),
                                              ("type of meeting at baseline (United States)", ["local meets only", "competed in a national meet"], "Competitions\nentered (US)"),
                                              ("Olympic status of the lighter class", ["lighter class not on the programme", "lighter class on the Tokyo programme"], "Lighter class\nOlympic (2018)"), ("sex", ["F", "M"], "Sex")]
    x = 0; xt = []; xl = []; LAB = {"lower third": "lower\nthird", "middle third": "middle\nthird", "upper third": "upper\nthird", "small gain of places": "small", "medium": "medium", "large gain of places": "large",
                                    "local meets only": "local\nonly", "competed in a national meet": "national", "lighter class not on the programme": "no", "lighter class on the Tokyo programme": "yes", "F": "women", "M": "men"}
    for split, levels, ttl in groups:
        x0 = x
        for lv in levels:
            for R, off in [("R18", -0.14), ("R25", 0.14)]:
                r = m5[(m5.reform == R) & (m5.split == split) & (m5.level == lv)]
                if len(r): ax.errorbar([x + off], [r.est.iloc[0]], yerr=[1.96 * r.se.iloc[0]], color=RCOL[R], marker="o", ms=3.8, lw=0, elinewidth=1.0, mfc=("white" if r.ess0.iloc[0] < 60 else RCOL[R]))
            xt.append(x); xl.append(LAB[lv]); x += 1
        ax.text((x0 + x - 1) / 2, 77, ttl, ha="center", va="top", color=INK); x += 0.7
    ax.set_xticks(xt); ax.set_xticklabels(xl); ax.set_ylim(0, 79); ax.set_yticks([0, 20, 40, 60]); ax.set_xlim(-0.6, x - 1.1); ax.set_ylabel(f"Effect on moving down\n({PP})")
    hd = [Line2D([], [], color=C18, marker="o", ms=3.8, lw=0, label="2018"), Line2D([], [], color=C25, marker="o", ms=3.8, lw=0, label="2025"), Line2D([], [], color=GREY, marker="o", mfc="white", ms=3.8, lw=0, label="few comparable athletes in the comparison cohort")]
    ax.legend(handles=hd, loc="upper center", ncol=3, bbox_to_anchor=(0.5, -0.2))
    ax.set_title("Response by measures of what is at stake, and by sex (exploratory)", loc="left"); panel_letter(ax, "e", dx=-0.07, dy=1.08)
    finish(fig, "Figure4")

# Methods:
# 1. Models were trained on the 2018 and 2025 reforms and on years with stable limits and frozen on 11 December 2026, before any
#    outcome dated from 1 August 2026 had been examined.
# 2. Panel a: share of 2026 returners who moved down, by distance bin, where the limit below moved and where it was kept; points observed
#    (95% binomial intervals), solid lines predicted, bands 95% prediction intervals, dashed lines the no-response benchmark.
# 3. Panel b: observed share against mean predicted probability by tenth of athletes ordered by prediction (primary outcome).
# 4. Panel c: observed and predicted shares by federation (Switzerland and Ireland contributed no training data).
# 5. Panel d: Brier skill of the selected model of each outcome against the no-response benchmark (95% bootstrap intervals), the base
#    rate and the frozen distance-only model, in per cent of the squared error of each reference.
def fig5():
    v3 = T("v3_aggregates.csv"); v2 = T("v2_calibration.csv"); v1b = T("v1_skill.csv"); v1 = T("v1_metrics.csv")
    fig, axs = plt.subplots(2, 2, figsize=(7.2, 5.8)); fig.subplots_adjust(left=0.09, right=0.975, top=0.94, bottom=0.085, hspace=0.5, wspace=0.38)
    ax = axs[0, 0]; d0 = v3[v3.target == "down"]
    for kind, col, lab, off in [("distance bin, limit new", C26, "limit below moved", -0.08), ("distance bin, limit unchanged", INK, "limit below kept", 0.08)]:
        d = d0[d0.kind == kind].set_index("group").reindex(BL); se = np.sqrt(d.observed * (100 - d.observed) / d.n)
        ax.fill_between(BX + off, d.pi_lo, d.pi_hi, color=col, alpha=0.13, lw=0); ax.plot(BX + off, d.predicted, color=col, lw=1.3); ax.plot(BX + off, d.no_response, color=col, lw=1.0, ls=(0, (4, 2)), alpha=0.75)
        ax.errorbar(BX + off, d.observed, yerr=1.96 * se, color=col, marker="o", ms=3.8, lw=0, elinewidth=1.0)
    hd = [Line2D([], [], color=C26, marker="o", ms=3.8, lw=0, label="observed, limit below moved"), Line2D([], [], color=INK, marker="o", ms=3.8, lw=0, label="observed, limit below kept"),
          Line2D([], [], color=GREY, lw=1.3, label="frozen prediction"), Patch(color=GREY, alpha=0.25, lw=0, label="95% prediction interval"), Line2D([], [], color=GREY, lw=1.0, ls=(0, (4, 2)), label="no-response benchmark")]
    ax.set_xticks(BX); ax.set_xticklabels(BTICK); ax.set_xlabel("Distance over the limit below (% of body mass)"); ax.set_ylim(-2, 92)
    ax.set_ylabel("Athletes who moved down (%)"); ax.legend(handles=hd, loc="upper right"); ax.set_title("2026: predicted and observed moves down", loc="left"); panel_letter(ax, "a")
    ax = axs[0, 1]; d = v2[(v2.target == "down") & (v2.model == "selected")]; dn = v2[(v2.target == "down") & (v2.model == "no response")]
    ax.plot([0, 80], [0, 80], color=LGREY, lw=0.8, zorder=0); ax.text(50, 54.5, "perfect agreement", color=GREY, rotation=38, rotation_mode="anchor", ha="center", va="bottom")
    ax.errorbar(100 * dn.pred, 100 * dn.obs, yerr=196 * dn.se, color=GREY, marker="s", ms=3.2, lw=0, elinewidth=0.9, label="no-response benchmark")
    ax.errorbar(100 * d.pred, 100 * d.obs, yerr=196 * d.se, color=C26, marker="o", ms=4, lw=0, elinewidth=1.0, label="frozen prediction")
    ax.set_xlabel("Mean predicted probability, by tenth of athletes (%)"); ax.set_ylabel("Observed share (%)"); ax.set_xlim(-2, 80); ax.set_ylim(-2, 80); ax.legend(loc="upper left")
    m = v1[(v1.target == "down") & (v1.scope == "all federations") & (v1.model == "selected")].iloc[0]
    ax.text(78, 2, f"AUC {m.auc:.2f}\ncalibration slope {m.cal_slope:.2f}\nobserved minus predicted {m.citl:+.1f} points", ha="right", va="bottom", color=INK)
    ax.set_title("Predicted probabilities against observed shares", loc="left"); panel_letter(ax, "b")
    ax = axs[1, 0]; d = d0[d0.kind == "federation"].set_index("group").reindex(["US", "IWF", "AUS", "UK", "CH", "IRE"]); x = np.arange(len(d)); se = np.sqrt(d.observed * (100 - d.observed) / d.n)
    ax.bar(x, d.predicted, width=0.55, color=C26, alpha=0.3, lw=0, label="prediction"); ax.vlines(x, d.pi_lo, d.pi_hi, color=C26, lw=5, alpha=0.3, label="95% prediction interval")
    ax.errorbar(x, d.observed, yerr=1.96 * se, color=INK, marker="o", ms=4, lw=0, elinewidth=1.0, label="observed"); ax.plot(x, d.no_response, "_", color=GREY, ms=14, mew=1.6, label="no-response benchmark")
    ax.set_xticks(x); ax.set_xticklabels([f"{n}\n{int(k):,}" for n, k in zip(["United\nStates", "Inter-\nnational", "Australia\n", "United\nKingdom", "Switzer-\nland*", "Ireland*\n"], d.n)])
    ax.set_ylabel("Athletes who moved down (%)"); ax.legend(loc="upper left", ncol=2, columnspacing=1.0); ax.set_ylim(0, max(60, float(d.pi_hi.max()) + 32))
    ax.set_title("By federation (*no training data)", loc="left"); panel_letter(ax, "c")
    ax = axs[1, 1]; TL = {"down": "moved down", "loss2": "lost 2% or more", "at_lo": "just under limit below", "up_class": "moved up", "gain2": "gained 2% or more", "at_up": "just under limit above"}
    d = v1b[v1b.against == "no response"].set_index("target").reindex(list(TL)); y = np.arange(len(d))[::-1].astype(float)
    ax.errorbar(100 * d.skill, y + 0.22, xerr=[100 * (d.skill - d.skill_lo), 100 * (d.skill_hi - d.skill)], color=C26, marker="o", ms=4, lw=0, elinewidth=1.1, label="no-response benchmark")
    db = v1b[v1b.against == "base rate"].set_index("target").reindex(list(TL)); ax.plot(100 * db.skill, y, "D", color=GREY, ms=3.2, label="base rate")
    dd = v1b[v1b.against == "distance only"].set_index("target").reindex(list(TL)); ax.plot(100 * dd.skill, y - 0.22, "^", color=INK, ms=3.6, label="distance-only model")
    ax.axvline(0, color=LGREY, lw=0.8, zorder=0); ax.set_yticks(y); ax.set_yticklabels(list(TL.values())); ax.tick_params(axis="y", length=0); ax.set_ylim(-3.9, 5.6); ax.set_xlim(-3, 33)
    ax.set_xlabel("Squared error removed by the selected model (%)"); ax.legend(loc="lower right", title="relative to", alignment="left"); ax.set_title("Skill for six outcomes", loc="left"); panel_letter(ax, "d", dx=-0.42)
    finish(fig, "Figure5")

# Methods:
# 1. The models trained on weightlifting were applied to the 2011 powerlifting cohort without refitting or recalibration; one
#    covariate was standardised within powerlifting and one indicator redefined (Methods).
# 2. Panel a: effect of the 2011 reform by design (95% intervals from athlete-level sampling). Panel b: observed and predicted share
#    who moved down by distance bin, with the no-response benchmark. Panel c: observed against predicted by tenth of athletes.
def fig6():
    pl1 = T("pl1_estimates.csv"); pd_ = T("pl4_by_distance.csv"); pc = T("pl4_calibration.csv"); pt = T("pl4_transport.csv")
    fig = plt.figure(figsize=(7.2, 3.1))
    ax = fig.add_axes([0.215, 0.235, 0.155, 0.6]); rows = [("Reform cohort against\ntwo years earlier", "reform cohort against two years earlier", CPL), ("Adopters against USA\nPowerlifting, same months", "same months", CPL), ("USA Powerlifting,\nold classes kept", "USA Powerlifting", GREY), ("Year without a reform:\n2010 against 2008", "placebo", GREY)]
    for i, (lab, key, col) in enumerate(rows):
        r = pl1[pl1.design.str.startswith(key) & (pl1.horizon == 120) & (pl1.group == "near (<3%)") & (pl1.outcome == "down")].iloc[0]; ax.errorbar([r.est], [-i], xerr=[1.96 * r.se], color=col, marker="s", ms=4, lw=0, elinewidth=1.1)
    ax.axvline(0, color=LGREY, lw=0.8, zorder=0); ax.set_yticks([0, -1, -2, -3]); ax.set_yticklabels([r[0] for r in rows]); ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False); ax.set_ylim(-3.5, 0.5); ax.set_xlim(-15, 45); ax.set_xticks([0, 20, 40])
    ax.set_xlabel(f"Effect on moving down,\nathletes within 3% over the\nnew limit ({PP})"); ax.set_title("The 2011 reform in powerlifting", loc="left", x=-1.05); panel_letter(ax, "a", dx=-1.17, dy=1.06)
    ax = fig.add_axes([0.46, 0.235, 0.26, 0.6]); d = pd_[(pd_.horizon == 120) & (pd_.target == "down")].set_index("bin").reindex(BL); se = np.sqrt(d.observed * (100 - d.observed) / d.n)
    ax.plot(BX, d.predicted, color=CPL, lw=1.4, label="weightlifting model"); ax.plot(BX, d.no_response, color=GREY, lw=1.1, ls=(0, (4, 2)), label="no-response benchmark")
    ax.errorbar(BX, d.observed, yerr=1.96 * se, color=INK, marker="o", ms=3.6, lw=0, elinewidth=1.0, label="observed")
    ax.set_xticks(BX); ax.set_xticklabels(BTICK); ax.set_xlabel("Distance over the new limit below\n(% of body mass)"); ax.set_ylabel("Athletes who moved down (%)"); ax.set_ylim(-2, 76); ax.legend(loc="upper right"); ax.set_title("Weightlifting model applied\nwithout refitting", loc="left"); panel_letter(ax, "b", dx=-0.3, dy=1.16)
    ax = fig.add_axes([0.805, 0.235, 0.17, 0.6]); d = pc[(pc.horizon == 120) & (pc.target == "down")]; se = np.sqrt(d.obs * (1 - d.obs) / d.n); ax.plot([0, 70], [0, 70], color=LGREY, lw=0.8, zorder=0)
    ax.errorbar(100 * d.pred, 100 * d.obs, yerr=196 * se, color=CPL, marker="o", ms=3.8, lw=0, elinewidth=1.0); m = pt[(pt.horizon == 120) & (pt.target == "down") & (pt.scope == "all") & (pt.model == "selected")].iloc[0]
    ax.text(69, 0, f"AUC {m.auc:.2f}\nslope {m.cal_slope:.2f}", ha="right", va="bottom"); ax.set_xlim(-3, 72); ax.set_ylim(-3, 72); ax.set_xticks([0, 20, 40, 60]); ax.set_yticks([0, 20, 40, 60]); ax.set_xlabel("Predicted probability, by\ntenth of athletes (%)"); ax.set_ylabel("Observed share (%)")
    ax.set_title("Predicted against\nobserved", loc="left"); panel_letter(ax, "c", dx=-0.42, dy=1.16)
    finish(fig, "Figure6")

# Methods:
# 1. Population: athletes active in the year before 1 August 2026 under the 2025 limits; each alternative set replaces those limits.
# 2. The frozen models give predicted responses at 120 days conditional on competing again; they are averaged over the athletes of the
#    baseline year. Bars are predictions in excess of the prediction for keeping the 2025 limits (95% intervals from 30 bootstrap refits).
# 3. Hatched bars: sets in which more than 20% of athletes would face a shift of the limits or a class width outside the training data.
# 4. Panel b: predicted moves down against the share of athletes within 3% over a new limit, one point per set of limits; the line is
#    the least-squares fit through the sets within the range of the training data.
def fig7():
    s1 = T("s1_simulations.csv"); base = "2025 scale kept (no reform)"; P = s1.pivot_table(index="scenario", columns="measure", values="value"); I = s1.pivot_table(index="scenario", columns="measure", values="induced")
    Ilo = s1.pivot_table(index="scenario", columns="measure", values="induced_lo"); Ihi = s1.pivot_table(index="scenario", columns="measure", values="induced_hi")
    NAME = {"2026 scale as adopted": "2026 limits as adopted", "return to the 2018 scale": "return to the 2018 limits", "Olympic classes only (Los Angeles 2028)": "2028 Olympic classes only", "every limit 3 kg lower": "every limit 3 kg lower",
            "every limit 2 kg lower": "every limit 2 kg lower", "every limit 1 kg lower": "every limit 1 kg lower", "every limit 1 kg higher": "every limit 1 kg higher", "every limit 2 kg higher": "every limit 2 kg higher", "every limit 3 kg higher": "every limit 3 kg higher",
            "one limit removed (men 71, women 58)": "one limit removed (71 kg, 58 kg)", "one limit added (men 75, women 66)": "one limit added (75 kg, 66 kg)", "equal relative spacing, seven limits": "seven limits at equal percentage steps",
            "equal relative spacing, nine limits": "nine limits at equal percentage steps"}
    order = [s for s in NAME if s in P.index]
    fig = plt.figure(figsize=(7.2, 4.3)); ax = fig.add_axes([0.33, 0.215, 0.3, 0.695]); y = np.arange(len(order))[::-1]; h = 0.36
    for k, (meas, col, lab) in enumerate([("loss2", LOSE, "lose 2% or more"), ("gain2", GAIN, "gain 2% or more")]):
        v = I.loc[order, meas].values; lo = Ilo.loc[order, meas].values; hi = Ihi.loc[order, meas].values; oor = P.loc[order, "out_of_range"].values > 20
        bars = ax.barh(y + (h / 2 if k == 0 else -h / 2), v, height=h, color=col, lw=0, label=lab)
        for b_, o_ in zip(bars, oor):
            if o_: b_.set_hatch("////"); b_.set_edgecolor("white"); b_.set_linewidth(0)
        ax.errorbar(v, y + (h / 2 if k == 0 else -h / 2), xerr=[v - lo, hi - v], color=INK, lw=0, elinewidth=0.8)
    ax.barh([np.nan], [np.nan], color=GREY, hatch="////", edgecolor="white", lw=0, label="outside the range of past reforms")
    ax.axvline(0, color=INK, lw=0.7); ax.set_yticks(y); ax.set_yticklabels([NAME[s] for s in order]); ax.tick_params(axis="y", length=0); ax.set_xlim(-1.5, 12.5); ax.set_ylim(-0.7, len(order) - 0.3)
    ax.set_xlabel(f"Predicted additional athletes changing mass,\nrelative to keeping the 2025 limits ({PP})"); ax.legend(loc="upper right", bbox_to_anchor=(1.15, -0.2), ncol=3, columnspacing=1.2)
    ax.set_title("Thirteen alternative sets of limits (model predictions)", loc="left", x=-0.95); panel_letter(ax, "a", dx=-1.02, dy=1.03)
    ax = fig.add_axes([0.745, 0.215, 0.23, 0.695]); d = pd.DataFrame(dict(x=P.within3_over_new_limit, y=I.down, oor=P.out_of_range)).drop(index=base)
    sim = json.load(open(os.path.join(LOG, "simulations.json"))); xx = np.linspace(0, 50, 20); ax.plot(xx, sim["intercept"] + sim["slope"] * xx, color=C26, lw=1.0, zorder=1)
    ok = d[d.oor <= 20]; ax.plot(ok.x, ok.y, "o", color=C26, ms=4.5, label="within past range", zorder=3); bad = d[d.oor > 20]; ax.plot(bad.x, bad.y, "o", mfc="white", color=GREY, ms=4.5, label="outside past range", zorder=3)
    j = d.loc["2026 scale as adopted"]; ax.annotate("2026 limits\nas adopted", xy=(j.x, j.y), xytext=(j.x - 17, j.y + 3.6), color=INK, arrowprops=dict(arrowstyle="-", color=GREY, lw=0.6, shrinkB=3), ha="left", va="bottom")
    ax.text(0.04, 0.97, f"slope {sim['slope']:.2f}, intercept {sim['intercept']:.1f}\n(r = {sim['r']:.2f})", transform=ax.transAxes, ha="left", va="top", color=C26)
    ax.set_xlabel("Athletes within 3% over\na new limit (%)"); ax.set_ylabel(f"Predicted additional moves down\n({PP})"); ax.set_xlim(-2.5, 50); ax.set_ylim(-2.5, 21); ax.legend(loc="lower right", handletextpad=0.3, borderaxespad=0.2)
    ax.set_title("Athletes just over a new\nlimit and predicted moves", loc="left"); panel_letter(ax, "b", dx=-0.33, dy=1.1)
    finish(fig, "Figure7")

FUN = {"1": fig1, "2": fig2, "3": fig3, "4": fig4, "5": fig5, "6": fig6, "7": fig7}
for k in globals().get("FIGS", list(FUN)): FUN[k]()
json.dump(CHECKS, open(os.path.join(LOG, f"figure_checks_{'_'.join(globals().get('FIGS', list(FUN)))}.json"), "w"), indent=1)
