# ext_lib.py: helpers shared by the analyses added in the sports-science version (24_heterogeneity.py, 25_performance.py and
# 26_weighin_audit.py). Load methods.py first.
SPLITS = (7, 1, 2, 3, 11)

def aipw_med(d, y, xcols, seeds=SPLITS, **kw):
    """The AIPW estimator of methods.aipw_att repeated over several random cross-fitting splits. Returns the median estimate and a
    standard error that adds the variation across splits, sqrt(median_s[se_s^2 + (est_s - est)^2]) (Chernozhukov et al. 2018,
    section 3.4). The first split (seed 7) is the single split of the main analysis. Subgroups and performance outcomes use this
    version because a single split of a small cell can give an unstable propensity fit in one fold."""
    rs = [aipw_att(d, y, xcols, seed=s, **kw) for s in seeds]
    e = np.array([r["est"] for r in rs]); s = np.array([r["se"] for r in rs]); est = float(np.median(e))
    se = float(np.sqrt(np.median(s ** 2 + (e - est) ** 2)))
    out = dict(rs[0]); out.update(est=est, se=se, cf=out["y1"] - est, est_split7=rs[0]["est"], split_range=float(e.max() - e.min()))
    return out
