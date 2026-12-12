# h07c_pl_samemonths.py: diagnostic of the same-months powerlifting contrast, the federations that adopted the 2011 classes against
# USA Powerlifting, which kept the old classes, in the same months. Doubly robust estimate (AIPW, single cross-fitting split of the
# main analysis), difference in means and counts, on the frozen episode files (thresholds_nhb/data/pl/ep, read only) and on the
# harmonised ones (harmonized/work/h_main/data/pl/ep, written by h10_powerlifting.py), at 120 and 365 days.
# Output: harmonized/results/h07c_pl_samemonths_diag.csv
import os
exec(open("harmonized/code/common.py").read())
g = frozen_env(os.path.join(WORK, "h_main"), False)
aipw_att = g["aipw_att"]; XB = g["COV"] + ["dL", "dU"]                 # as in 11_powerlifting.py
def lpx(folder, i): return pd.read_csv(os.path.join(folder, "ep", i + ".csv.gz"), parse_dates=["switch"], low_memory=False)
rows = []
for lab, folder in [("frozen", os.path.join(FROZEN, "data", "pl")), ("revised", os.path.join(WORK, "h_main", "data", "pl"))]:
    for H in (120, 365):
        c = pd.concat([lpx(folder, f"PL_IPF11_R2011_h{H}").assign(D=1), lpx(folder, f"PL_USAPL_C2011_h{H}").assign(D=0)], ignore_index=True)
        c = c[(c.edge == "interior") & (c.returned == 1) & (c.dL < 3)]
        x = aipw_att(c, "down", XB)
        rows.append(dict(files=lab, H=H, n1=int((c.D == 1).sum()), n0=int((c.D == 0).sum()), y1=100 * c[c.D == 1].down.mean(), y0=100 * c[c.D == 0].down.mean(),
                         diff_means=100 * (c[c.D == 1].down.mean() - c[c.D == 0].down.mean()), aipw=100 * x["est"], se=100 * x["se"], cf=100 * x["cf"],
                         usapl_women_52=int(((c.D == 0) & (c.sex == "F") & ((c.L_lo == 52) | (c.L_up == 52))).sum())))
D = pd.DataFrame(rows); D.to_csv(os.path.join(RES, "h07c_pl_samemonths_diag.csv"), index=False); print(D.round(2).to_string(index=False))
