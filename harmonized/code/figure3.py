# figure3.py: Figure 3 of the manuscript: bunching at removed, created and kept limits estimated against a
# counterfactual density (harmonized/results/h06_bunching_quarters.csv and h06_bunching.csv, from h06_bunching.py).
# Panels a and b: excess mass under the limits that the 2018 and 2025 weightlifting reforms removed and created, by quarter from each
# federation's switch (2025: harmonised masses; the series stops three quarters after the switch, because later quarters fall after the
# announcement of the 2026 limits). Panel c: four quarters before and after each switch (120 days after the 2026 switch) for limits
# removed, created and kept in 2026 and in powerlifting in 2011, and for USA Powerlifting, which kept the old classes in 2011.
import os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
for f in ["Regular", "Bold", "Italic", "BoldItalic"]: font_manager.fontManager.addfont(f"/usr/share/fonts/truetype/liberation/LiberationSans-{f}.ttf")
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
                     "legend.fontsize": 7, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42, "savefig.dpi": 400,
                     "xtick.direction": "out", "ytick.direction": "out"})
Q = pd.read_csv("harmonized/results/h06_bunching_quarters.csv"); B = pd.read_csv("harmonized/results/h06_bunching.csv")
COL = {"new": "#1f78b4", "removed": "#7f7f7f", "retained": "#d95f02"}
fig = plt.figure(figsize=(7.2, 5.0))
ax_a = fig.add_axes([0.085, 0.60, 0.39, 0.33]); ax_b = fig.add_axes([0.585, 0.60, 0.39, 0.33]); ax_c = fig.add_axes([0.31, 0.085, 0.665, 0.37])
for ax, (name, basis, lab, qmax, ttl) in zip([ax_a, ax_b], [("2018 weightlifting", "recorded", "a", 7, "2018 reform"),
                                                            ("2025 weightlifting", "harmonised", "b", 3, "2025 reform (harmonized masses)")]):
    for typ, off in [("removed", -0.12), ("new", 0.12)]:
        d = Q[(Q.reform == name) & (Q.basis == basis) & (Q.limits == typ) & Q.quarter.between(-8, qmax)].sort_values("quarter")
        ax.errorbar(d.quarter + off, d.b, yerr=[d.b - d.lo, d.hi - d.b], fmt="o", ms=2.8, lw=0.8, color=COL[typ],
                    label="limits removed" if typ == "removed" else "limits created")
    ax.axhline(0, color="#bbbbbb", lw=0.7, zorder=0); ax.axvline(-0.5, color="#555555", lw=0.6, ls=(0, (3, 2)))
    ax.set_xlabel("Quarter from the switch"); ax.set_xticks(range(-8, qmax + 1, 2)); ax.set_xlim(-8.6, qmax + 0.6)
    ax.set_title(ttl, loc="left")
    ax.text(-0.17, 1.07, lab, transform=ax.transAxes, fontweight="bold", fontsize=9)
ax_a.set_ylabel("Excess mass under the limits\n(share of the counterfactual)")
ax_a.legend(frameon=False, loc="upper left", handletextpad=0.3, borderaxespad=0.2)
rows = []
for name, short in [("2026 weightlifting", "WL 2026"), ("2011 powerlifting (IPF affiliates)", "PL 2011"),
                    ("2011 powerlifting, USA Powerlifting (old classes kept)", "USAPL 2011")]:
    for typ in (["removed", "new"] if short == "USAPL 2011" else ["removed", "new", "retained"]):
        for per in ["before", "after"]:
            d = B[(B.reform == name) & (B.basis == "recorded") & (B.limits == typ) & B.period.str.startswith(per) & ~B.period.str.contains(",")]
            if len(d): rows.append(dict(group=short, limits=typ, period=per, **d.iloc[0][["b", "lo", "hi"]].to_dict()))
R = pd.DataFrame(rows)
LAB = {("WL 2026", "removed"): "Weightlifting 2026, limits removed", ("WL 2026", "new"): "Weightlifting 2026, limits created",
       ("WL 2026", "retained"): "Weightlifting 2026, limits kept", ("PL 2011", "removed"): "Powerlifting 2011, limits removed",
       ("PL 2011", "new"): "Powerlifting 2011, limits created", ("PL 2011", "retained"): "Powerlifting 2011, limit kept (women's 52 kg)",
       ("USAPL 2011", "removed"): "USA Powerlifting 2011, old limits (still in force)", ("USAPL 2011", "new"): "USA Powerlifting 2011, new limits (not adopted)"}
y = 0; yt, yl = [], []
for gname in ["WL 2026", "PL 2011", "USAPL 2011"]:
    for typ in ["removed", "new", "retained"]:
        d = R[(R.group == gname) & (R.limits == typ)]
        if not len(d): continue
        col = COL["retained"] if (typ == "retained" or (gname == "USAPL 2011" and typ == "removed")) else COL[typ]
        for per, mk, dy in [("before", "o", 0.16), ("after", "s", -0.16)]:
            e = d[d.period == per].iloc[0]
            ax_c.errorbar(e.b, y + dy, xerr=[[e.b - e.lo], [e.hi - e.b]], fmt=mk, ms=3.0, lw=0.8, color=col, mfc="white" if per == "before" else col)
        yt.append(y); yl.append(LAB[(gname, typ)]); y -= 1
    y -= 0.5
ax_c.axvline(0, color="#bbbbbb", lw=0.7, zorder=0); ax_c.set_yticks(yt); ax_c.set_yticklabels(yl); ax_c.set_ylim(y + 0.9, 0.6)
ax_c.set_xlabel("Excess mass under the limits (share of the counterfactual)")
ax_c.set_title("Limits that a reform kept, or a federation did not adopt", loc="left")
ax_c.text(-0.43, 1.05, "c", transform=ax_c.transAxes, fontweight="bold", fontsize=9)
ax_c.plot([], [], "o", color="#444444", mfc="white", ms=3.0, label="four quarters before the switch")
ax_c.plot([], [], "s", color="#444444", ms=3.0, label="after the switch")
ax_c.legend(frameon=False, loc="upper right", handletextpad=0.3, borderaxespad=0.1)
os.makedirs("harmonized/work/fig_check", exist_ok=True); os.makedirs("harmonized/figures", exist_ok=True)
fig.savefig("harmonized/figures/Figure3.pdf"); fig.savefig("harmonized/work/fig_check/Figure3_check.png", dpi=300)
print("saved")
