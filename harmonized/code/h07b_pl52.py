# h07b_pl52.py: audit of the women's 52 kg limit, which the IPF kept in 2011, in the published (frozen) powerlifting estimates.
# h07_performance_audit.py ran this check while h10_powerlifting.py was rewriting the harmonised episode files, so its 52 kg rows
# read the revised files; this script repeats the check on the frozen episode files (thresholds_nhb/data/pl/ep, read only), which are
# the files behind the published estimate. Output: harmonized/results/h07_powerlifting52.csv (replaces the rows written by h07).
import os
exec(open("harmonized/code/common.py").read())
g = frozen_env(os.path.join(WORK, "h_main"), False)
aipw_att = g["aipw_att"]; XB = g["COV"] + ["dL", "dU"]                 # as in 11_powerlifting.py
def lp(i): return pd.read_csv(os.path.join(FROZEN, "data", "pl", "ep", i + ".csv.gz"), parse_dates=["switch"], low_memory=False)
A = []
for H in (120, 365):
    a = pd.concat([lp(f"PL_IPF11_R2011_h{H}").assign(D=1), lp(f"PL_IPF11_P2009_h{H}").assign(D=0)], ignore_index=True)
    a = a[(a.edge == "interior") & (a.returned == 1)]
    kept_any = (a.L_lo == 52) | (a.L_up == 52)
    kept_any &= (a.sex == "F")
    n = a[a.dL < 3]; kept_lo = (n.sex == "F") & (n.L_lo == 52); kept_n = kept_any.loc[n.index]
    for nm, d in [("all near athletes (published estimate)", n), ("lower limit changed (excludes the kept 52 kg as lower limit)", n[~kept_lo]),
                  ("neither limit is the kept 52 kg (main analysis)", n[~kept_n]), ("lower limit kept (women's 52 kg)", n[kept_lo])]:
        n1, n0 = int((d.D == 1).sum()), int((d.D == 0).sum())
        if n1 < 20 or n0 < 20:
            A.append(dict(horizon=H, sample=nm, n1=n1, n0=n0, y1=100 * d[d.D == 1].down.mean(), y0=100 * d[d.D == 0].down.mean())); continue
        x = aipw_att(d, "down", XB); A.append(dict(horizon=H, sample=nm, est=100 * x["est"], se=100 * x["se"], y1=100 * x["y1"], cf=100 * x["cf"], n1=x["n1"], n0=x["n0"]))
    A.append(dict(horizon=H, sample="interior returners with the kept 52 kg as lower or upper limit", n1=int((kept_any & (a.D == 1)).sum()), n0=int((kept_any & (a.D == 0)).sum())))
out = pd.DataFrame(A); out.to_csv(os.path.join(RES, "h07_powerlifting52.csv"), index=False)
pd.set_option("display.width", 220); print(out.round(2).to_string(index=False))
