# 15b_figures_supp.py: supplementary figures (FigureS1 to FigureS4) from the result tables.
import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
try:
    _helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-figure-style/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
    exec(pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found").read_text(encoding="utf-8"))
except OSError:
    exec(open("thresholds_nhb/code/fig_fallback.py").read())          # same sizes and frame with plain matplotlib; no layout checks
exec(open("thresholds_nhb/code/00_config.py").read())
import json, matplotlib.pyplot as plt
from PIL import Image
apply_figure_style(sizes=(8, 7.5, 7))
C18, C25, C26, CPL, GREY, LGREY, INK = "#0072B2", "#D55E00", "#009E73", "#AA4499", "#7a7a7a", "#c9c9c9", "#222222"
T = lambda f: pd.read_csv(os.path.join(TAB, f))
scratch = pathlib.Path(os.environ.get("CS_WORKDIR", ".")).absolute() / ".cache"; scratch.mkdir(parents=True, exist_ok=True)
def finish(fig, name, final_w=7.2):
    path = os.path.join(FIG, name + ".png"); fig.savefig(path); fig.savefig(os.path.join(FIG, name + ".pdf"))
    found = render_check(fig, final_width_in=final_w, min_pt=6.5); findings = {k: [str(x) for x in v] for k, v in found.items() if v}
    saved_dpi = round(Image.open(path).info.get("dpi", (0,))[0], 1) or 400; saved_w = round(Image.open(path).size[0] / saved_dpi, 2)
    print(f"{name}: layout check: {saved_w} in wide (target {final_w} in);", f"found {findings}" if findings else "nothing found")
    im = Image.open(path); w = round(final_w * 100); im.resize((w, round(im.height * w / im.width))).save(scratch / f"{name}_whole.png"); plt.close(fig)

# Methods:
# 1. Weigh-ins of reform and comparison cohorts in 120-day periods around the switch; outcome: at or under the new lower limit.
# 2. Reform-by-period coefficients from regressions with athlete fixed effects and federation-by-period effects, for athletes 5% or
#    more over the limit (panel a) and for the difference between athletes within 3% and athletes 5% or more over it (panel b).
# 3. Reference: the four months before the switch; bars are 95% intervals with standard errors clustered by person.
def figS1():
    e1 = T("e1_event_study.csv"); fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True); fig.subplots_adjust(left=0.1, right=0.985, top=0.86, bottom=0.17, wspace=0.08)
    for ax, grp, ttl, let in [(axs[0], "far", "Athletes 5% or more over the limit", "a"), (axs[1], "near minus far", "Within 3% minus 5% or more", "b")]:
        for R, hz, col, off in [("R18", "18 months", C18, -0.35), ("R25", "120 days", C25, 0.35)]:
            d = e1[(e1.reform == R) & (e1.horizon == hz) & (e1.group == grp)].sort_values("period"); d = pd.concat([d, pd.DataFrame(dict(period=[-1], est=[0.0], se=[0.0]))]).sort_values("period")
            ax.errorbar(d.period * 4 + 2 + off, d.est, yerr=1.96 * d.se, color=col, marker="o", ms=3.5, lw=1.1, elinewidth=0.9, label=R.replace("R18", "2018").replace("R25", "2025"))
        ax.axhline(0, color=LGREY, lw=0.7, zorder=0); ax.axvline(0, color=GREY, lw=0.7, ls=(0, (2, 2)), zorder=0); ax.set_xticks([-24, -16, -8, 0, 8, 16]); ax.set_xlabel("Months from the switch"); ax.set_title(ttl, loc="left"); panel_letter(ax, let, dx=-0.13 if let == "a" else -0.04, dy=1.05)
    axs[0].set_ylabel("Reform minus comparison cohort:\nweigh-ins at or under the new limit\n(percentage points)"); axs[0].legend(loc="upper left")
    finish(fig, "FigureS1")

# Methods:
# 1. Athletes who competed within 120 days of 1 August 2026, grouped in deciles of the frozen prediction of each outcome (selected model).
# 2. Observed share against mean predicted probability in each decile; bars are 95% binomial intervals; the diagonal marks perfect calibration.
def figS2():
    v2 = T("v2_calibration.csv"); v1 = T("v1_metrics.csv"); TL = {"down": "Moved down", "loss2": "Lost 2% or more", "at_lo": "Within 1 kg under the limit below", "up_class": "Moved up (over the limit above)", "gain2": "Gained 2% or more", "at_up": "Within 1 kg under the limit above"}
    fig, axs = plt.subplots(2, 3, figsize=(7.2, 4.9)); fig.subplots_adjust(left=0.08, right=0.985, top=0.93, bottom=0.1, hspace=0.5, wspace=0.3)
    for ax, (t, ttl), let in zip(axs.ravel(), TL.items(), "abcdef"):
        d = v2[(v2.target == t) & (v2.model == "selected")]; dn = v2[(v2.target == t) & (v2.model == "no response")]; top = 100 * max(d.pred.max(), d.obs.max(), dn.pred.max(), dn.obs.max()) * 1.15
        ax.plot([0, top], [0, top], color=LGREY, lw=0.8, zorder=0); ax.errorbar(100 * dn.pred, 100 * dn.obs, yerr=196 * dn.se, color=GREY, marker="s", ms=2.8, lw=0, elinewidth=0.8, label="no-response benchmark")
        ax.errorbar(100 * d.pred, 100 * d.obs, yerr=196 * d.se, color=C26, marker="o", ms=3.4, lw=0, elinewidth=0.9, label="frozen prediction"); m = v1[(v1.target == t) & (v1.scope == "all federations") & (v1.model == "selected")].iloc[0]
        ax.text(0.97, 0.04, f"AUC {m.auc:.2f}\nslope {m.cal_slope:.2f}", transform=ax.transAxes, ha="right", va="bottom"); ax.set_xlim(-top * 0.03, top); ax.set_ylim(-top * 0.03, top); ax.set_title(ttl, loc="left"); panel_letter(ax, let, dx=-0.2, dy=1.06)
        if let in "def": ax.set_xlabel("Mean predicted probability (%)")
        if let in "ad": ax.set_ylabel("Observed share (%)")
    axs[0, 0].legend(loc="upper left")
    finish(fig, "FigureS2")

# Methods:
# 1. Athletes who competed within 120 days of 1 August 2026, by class of the 2026 scale that holds the baseline mass and sex.
# 2. Observed share competing at or under the limit below (95% binomial intervals), frozen prediction with its 95% prediction interval,
#    and the no-response benchmark. Filled class labels mark classes whose lower limit moved in 2026.
def figS3():
    v3 = T("v3_aggregates.csv"); d = v3[(v3.target == "down") & (v3.kind == "class")].reset_index(drop=True); x = np.arange(len(d)); se = np.sqrt(d.observed * (100 - d.observed) / d.n)
    fig, ax = plt.subplots(figsize=(7.2, 3.0)); fig.subplots_adjust(left=0.085, right=0.985, top=0.88, bottom=0.2)
    ax.bar(x, d.predicted, width=0.55, color=C26, alpha=0.3, lw=0, label="frozen prediction"); ax.vlines(x, d.pi_lo, d.pi_hi, color=C26, lw=5, alpha=0.3)
    ax.errorbar(x, d.observed, yerr=1.96 * se, color=INK, marker="o", ms=4, lw=0, elinewidth=1.0, label="observed"); ax.plot(x, d.no_response, "_", color=GREY, ms=14, mew=1.6, label="no-response benchmark")
    lab = [g.replace("F ", "women\n").replace("M ", "men\n").replace("-", "–") + f" kg\n{int(n):,}" for g, n in zip(d.group, d.n)]
    ax.set_xticks(x); ax.set_xticklabels(lab); ax.set_ylabel("Athletes competing at or under\nthe limit below (%)"); ax.set_ylim(0, 48); ax.legend(loc="upper right", ncol=3); ax.set_title("2026: predicted and observed moves down by class (number of returners under each class)", loc="left")
    finish(fig, "FigureS3")

# Methods:
# 1. All weigh-ins of each quarter around 1 January 2011 in federations that adopted the new powerlifting classes (panel a) and in
#    USA Powerlifting, which kept the old classes (panel b).
# 2. Ratio of the number within 1 kg under a limit to the number per kg in the bands 1 to 3 kg under and 0 to 2 kg over it,
#    for limits that exist only in the old scale and only in the new scale.
def figS4():
    pl5 = T("pl5_bunching_dynamics.csv"); fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True); fig.subplots_adjust(left=0.085, right=0.985, top=0.86, bottom=0.17, wspace=0.08)
    for ax, fed, ttl, let in [(axs[0], "IPF11", "Federations that adopted the 2011 classes", "a"), (axs[1], "USAPL", "USA Powerlifting (old classes kept)", "b")]:
        d = pl5[(pl5.fed == fed) & (pl5.who == "all")].sort_values("quarter"); ax.plot(d.quarter + 0.5, d.excess_old, color=GREY, lw=1.3, marker="o", ms=2.8, ls=(0, (4, 2)), label="limits of the old scale only"); ax.plot(d.quarter + 0.5, d.excess_new, color=CPL, lw=1.5, marker="o", ms=2.8, label="limits of the new scale only")
        ax.axhline(1, color=LGREY, lw=0.7, zorder=0); ax.axvline(0, color=GREY, lw=0.7, ls=(0, (2, 2)), zorder=0); ax.set_xlabel("Quarters from 1 January 2011"); ax.set_title(ttl, loc="left"); panel_letter(ax, let, dx=-0.11 if let == "a" else -0.04, dy=1.05)
    axs[0].set_ylabel("Excess ratio under a limit\n(1 = no excess)"); axs[0].set_ylim(0, 13); axs[1].legend(loc="upper left")
    finish(fig, "FigureS4")

for fn in (figS1, figS2, figS3, figS4): fn()
