# Shared Matplotlib styles and export settings.
from pathlib import Path
from PIL import Image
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

CHECKS = {}


def finish(fig, name, final_w=7.2):
    """Save both formats and record the width of the exported PNG."""
    path = Path(FIG) / (name + ".png")
    fig.savefig(path)
    fig.savefig(path.with_suffix(".pdf"))
    plt.close(fig)
    with Image.open(path) as image:
        dpi = image.info.get("dpi", (400,))[0] or 400
        width = round(image.width / dpi, 2)
        CHECKS[name] = dict(width_in=width, target_width_in=final_w)
        preview = Path(".cache")
        preview.mkdir(exist_ok=True)
        w = round(final_w * 100)
        image.resize((w, round(image.height * w / image.width))).save(preview / f"{name}_whole.png")
    print(f"{name}: {width} in wide (target {final_w} in)")
