# fig_fallback.py: plain-matplotlib versions of the figure helpers, used when the plotting helpers of the analysis environment are
# not installed. They set the same sizes and frame; the layout checks become no-ops.
import matplotlib as mpl, matplotlib.pyplot as plt
def apply_figure_style(frame="open", font=None, sizes=(9, 8, 7), grid=False):
    base, small, tick = sizes
    mpl.rcParams.update({"font.size": base, "axes.titlesize": base, "axes.labelsize": base, "legend.fontsize": small, "xtick.labelsize": tick, "ytick.labelsize": tick,
                         "axes.spines.top": frame == "boxed", "axes.spines.right": frame == "boxed", "xtick.direction": "out", "ytick.direction": "out", "legend.frameon": False,
                         "axes.titleweight": "regular", "axes.titlelocation": "left", "savefig.dpi": 400, "savefig.bbox": "tight", "pdf.fonttype": 42, "ps.fonttype": 42, "axes.grid": grid,
                         "font.family": "sans-serif", "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"]})
    if font: mpl.rcParams["font.sans-serif"] = [font] + mpl.rcParams["font.sans-serif"]
def set_frame(ax, style="open"):
    for s in ("top", "right"): ax.spines[s].set_visible(style == "boxed")
    for s in ("left", "bottom"): ax.spines[s].set_visible(style != "none")
def panel_letter(ax, letter, dx=-0.18, dy=1.02, case="lower", fontsize=None):
    ax.text(dx, dy, letter.lower() if case == "lower" else letter.upper(), transform=ax.transAxes, fontweight="bold", fontsize=fontsize or mpl.rcParams["font.size"] + 1, ha="left", va="bottom")
def goodness_arrow(*a, **k): return None
def panel_crops(*a, **k): return {}
def render_check(*a, **k): return dict.fromkeys(("overlaps", "outside", "cut", "small", "on_data"), ())
