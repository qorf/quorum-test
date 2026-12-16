"""Reference values for the statistics design tests, computed in Python.

Reads ONLY the CSV files in ../Datasets, so the numbers come from exactly the
data the Quorum tests load. Writes py_values.csv, then merges it with
r_values.csv (written by references.R, run first) into expected.csv:

    route,case,quantity,r,python,note

Run from this folder:
    Rscript references.R
    python3 references.py
"""
import itertools
import math
import os
import warnings

import numpy as np
import pandas as pd
import pingouin as pg
import scipy
import scipy.stats as st
import statsmodels
import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.multivariate.manova import MANOVA
from statsmodels.stats.anova import anova_lm
from statsmodels.stats.contingency_tables import mcnemar as sm_mcnemar
from statsmodels.stats.contingency_tables import cochrans_q as sm_cochrans_q

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "Datasets")


def D(name):
    # keep_default_na=False plus na_values=[""] keeps text such as "None" (survey Exer) as text
    return pd.read_csv(os.path.join(DATA, name + ".csv"), keep_default_na=False, na_values=[""])


ROWS = []


def add(route, case, quantity, value, note=""):
    if value is None or (isinstance(value, float) and math.isnan(value)):
        v = ""
    else:
        v = repr(float(value))
    ROWS.append((route, case, quantity, v, note))


def pairname(a, b):
    s = sorted([str(a), str(b)])
    return s[0] + "-" + s[1]


def lv(x):
    return sorted(pd.unique(pd.Series(x).dropna().astype(str)))


def hasties(x):
    x = np.asarray(x)
    return len(np.unique(x)) < len(x)


# ------------------------------------------------------------------ data
sleep, mtcars, gw = D("paired_two_conditions"), D("cars"), D("two_groups_far_apart")
plant, chick, insect = D("three_groups"), D("six_unequal_groups"), D("six_count_groups")
tooth, warp, job, a3 = D("two_factors_interaction"), D("two_factors_counts"), D("two_factors_unbalanced"), D("three_factors_unbalanced")
iris, multi, faith, airq = D("three_groups_four_measures"), D("two_groups_three_measures"), D("bimodal_pairs"), D("skewed_with_missing")
swiss, longley, usa, hec, survey = D("five_predictors"), D("collinear_series"), D("one_dominant_component"), D("three_category_counts"), D("small_expected_counts")
mice2, selfe, rma, rmw, rmwl = D("before_after"), D("three_times"), D("two_within_missing"), D("four_times_wide"), D("four_times")
anx, mau, perf, wl, obk = D("mixed_three_groups"), D("mixed_unbalanced"), D("two_between_one_within"), D("one_between_two_within"), D("two_between_two_within")
chi2i, mcn, mcp, coch, task = D("two_by_two_table"), D("paired_yes_no"), D("paired_approval"), D("three_days_yes_no"), D("three_tasks_yes_no")


# ------------------------------------------------------------------ helpers for signed-rank and rank-sum
def signed_rank(d, route, case, nt):
    d = np.asarray(d, float)
    nz = d[d != 0]
    n = len(nz)
    zeros = bool(np.any(d == 0))
    ties = hasties(np.abs(nz))
    r = st.rankdata(np.abs(nz))
    V = r[nz > 0].sum()
    note = "%s; n=%d nonzero of %d; %s; %s" % (nt, n, len(d), "zeros dropped" if zeros else "no zeros",
                                               "ties in |d|, tie-corrected variance" if ties else "no ties")
    add(route, case, "V", V, note)
    if not ties and not zeros:
        add(route, case, "p_exact", st.wilcoxon(d, method="exact").pvalue, note)
    else:
        add(route, case, "p_exact", None, "empty: ties or zeros, no exact distribution")
    p0 = st.wilcoxon(d, zero_method="wilcox", correction=False, method="approx")
    p1 = st.wilcoxon(d, zero_method="wilcox", correction=True, method="approx")
    _, cnt = np.unique(r, return_counts=True)
    sig = math.sqrt(n * (n + 1) * (2 * n + 1) / 24 - np.sum(cnt ** 3 - cnt) / 48)
    add(route, case, "p_normal", p0.pvalue, note)
    add(route, case, "p_normal_cc", p1.pvalue, note)
    add(route, case, "z", (V - n * (n + 1) / 4) / sig, note + "; z from V, no continuity correction")


# ------------------------------------------------------------------ 1, 2 one sample
for case, x, mu in [("paired_two_conditions", sleep.extra, 0.0), ("cars", mtcars.mpg, 20.0), ("two_groups_far_apart", gw.weight, 75.0)]:
    x = np.asarray(x, float)
    t = st.ttest_1samp(x, mu)
    add("one_sample_t", case, "mean", x.mean())
    add("one_sample_t", case, "t", t.statistic)
    add("one_sample_t", case, "df", t.df)
    add("one_sample_t", case, "p", t.pvalue)
    signed_rank(x - mu, "one_sample_wilcoxon", case, "mu=%g" % mu)

# ------------------------------------------------------------------ 3, 11 two samples
for case, df, y, g in [("paired_two_conditions", sleep, "extra", "group"), ("cars", mtcars, "mpg", "am"), ("two_groups_far_apart", gw, "weight", "group")]:
    L = lv(df[g])
    x1 = df.loc[df[g] == L[0], y].to_numpy(float)
    x2 = df.loc[df[g] == L[1], y].to_numpy(float)
    nt = "first group %s, second %s (t = first minus second)" % (L[0], L[1])
    s = st.ttest_ind(x1, x2, equal_var=True)
    w = st.ttest_ind(x1, x2, equal_var=False)
    add("two_sample_t", case, "t_student", s.statistic, nt)
    add("two_sample_t", case, "df_student", s.df, nt)
    add("two_sample_t", case, "p_student", s.pvalue, nt)
    add("two_sample_t", case, "t_welch", w.statistic, nt)
    add("two_sample_t", case, "df_welch", w.df, nt)
    add("two_sample_t", case, "p_welch", w.pvalue, nt)
    allv = np.concatenate([x1, x2])
    ties = hasties(allv)
    n1, n2 = len(x1), len(x2)
    N = n1 + n2
    nm = "first group %s; %s" % (L[0], "ties, tie-corrected variance" if ties else "no ties")
    m0 = st.mannwhitneyu(x1, x2, use_continuity=False, method="asymptotic")
    m1 = st.mannwhitneyu(x1, x2, use_continuity=True, method="asymptotic")
    add("mann_whitney", case, "W", m0.statistic, nm + "; R's W equals scipy's U of the first group")
    add("mann_whitney", case, "U", m0.statistic, nm)
    if not ties:
        add("mann_whitney", case, "p_exact", st.mannwhitneyu(x1, x2, method="exact").pvalue, nm)
    else:
        add("mann_whitney", case, "p_exact", None, "empty: ties, no exact distribution")
    _, cnt = np.unique(st.rankdata(allv), return_counts=True)
    sig = math.sqrt(n1 * n2 / 12 * ((N + 1) - np.sum(cnt ** 3 - cnt) / (N * (N - 1))))
    add("mann_whitney", case, "p_normal", m0.pvalue, nm)
    add("mann_whitney", case, "p_normal_cc", m1.pvalue, nm)
    add("mann_whitney", case, "z", (m0.statistic - n1 * n2 / 2) / sig, nm + "; z from U, no continuity correction")

# ------------------------------------------------------------------ 4, 13 paired
sl = sleep.sort_values(["ID", "group"])
pairs = [("paired_two_conditions", sl.loc[sl.group == "G1"].sort_values("ID").extra.to_numpy(float),
          sl.loc[sl.group == "G2"].sort_values("ID").extra.to_numpy(float), "G1 minus G2, paired by ID"),
         ("before_after", mice2.before.to_numpy(float), mice2.after.to_numpy(float), "before minus after")]
for case, a, b, nt in pairs:
    t = st.ttest_rel(a, b)
    add("paired_t", case, "t", t.statistic, nt)
    add("paired_t", case, "df", t.df, nt)
    add("paired_t", case, "p", t.pvalue, nt)
    add("paired_t", case, "mean_difference", np.mean(a - b), nt)
    signed_rank(a - b, "wilcoxon_signed_rank", case, nt)

# ------------------------------------------------------------------ 5, 6, 12, 25, 28-31 one factor
for case, df, y, g in [("three_groups", plant, "weight", "group"), ("six_unequal_groups", chick, "weight", "feed"),
                       ("six_count_groups", insect, "count", "spray")]:
    L = lv(df[g])
    groups = [df.loc[df[g] == l, y].to_numpy(float) for l in L]
    yy = df[y].to_numpy(float)
    N, k = len(yy), len(L)
    f = st.f_oneway(*groups)
    ssb = sum(len(x) * (x.mean() - yy.mean()) ** 2 for x in groups)
    sst = np.sum((yy - yy.mean()) ** 2)
    add("one_way_anova", case, "F", f.statistic)
    add("one_way_anova", case, "df", k - 1)
    add("one_way_anova", case, "dferror", N - k)
    add("one_way_anova", case, "p", f.pvalue)
    add("one_way_anova", case, "eta_squared", ssb / sst)
    w = pg.welch_anova(data=df, dv=y, between=g)
    add("welch_anova", case, "F", w["F"].iloc[0], "pingouin welch_anova")
    add("welch_anova", case, "df1", w["ddof1"].iloc[0])
    add("welch_anova", case, "df2", w["ddof2"].iloc[0])
    add("welch_anova", case, "p", w["p_unc"].iloc[0] if "p_unc" in w else w["p-unc"].iloc[0])
    kw = st.kruskal(*groups)
    add("kruskal_wallis", case, "H", kw.statistic, "tie corrected")
    add("kruskal_wallis", case, "df", k - 1)
    add("kruskal_wallis", case, "p", kw.pvalue)
    lm_ = st.levene(*groups, center="median")
    lmn = st.levene(*groups, center="mean")
    add("levene", case, "F", lm_.statistic, "median-centered (Brown-Forsythe)")
    add("levene", case, "df1", k - 1)
    add("levene", case, "df2", N - k)
    add("levene", case, "p", lm_.pvalue, "median-centered")
    add("levene", case, "F_mean", lmn.statistic, "mean-centered")
    add("levene", case, "p_mean", lmn.pvalue, "mean-centered")
    tk = st.tukey_hsd(*groups)
    means = {l: x.mean() for l, x in zip(L, groups)}
    for i, j in itertools.combinations(range(k), 2):
        add("tukey", case, "diff:" + pairname(L[i], L[j]), means[L[i]] - means[L[j]], "diff:A-B = mean(A) - mean(B)")
        add("tukey", case, "p:" + pairname(L[i], L[j]), tk.pvalue[i, j], "scipy tukey_hsd")
    if case in ("three_groups", "six_count_groups"):
        gh = pg.pairwise_gameshowell(data=df, dv=y, between=g)
        for _, r in gh.iterrows():
            add("games_howell", case, "p:" + pairname(r["A"], r["B"]), r["pval"], "pingouin pairwise_gameshowell")
    if case in ("three_groups", "six_unequal_groups"):
        m = k * (k - 1) / 2
        sp2 = sum((len(x) - 1) * x.var(ddof=1) for x in groups) / (N - k)
        for i, j in itertools.combinations(range(k), 2):
            xi, xj = groups[i], groups[j]
            t = (xi.mean() - xj.mean()) / math.sqrt(sp2 * (1 / len(xi) + 1 / len(xj)))
            pp = min(1.0, 2 * st.t.sf(abs(t), N - k) * m)
            pu = min(1.0, st.ttest_ind(xi, xj, equal_var=False).pvalue * m)
            add("pairwise_t_bonferroni", case, "p_pooled:" + pairname(L[i], L[j]), pp, "pooled SD, df = N - k, Bonferroni (formula)")
            add("pairwise_t_bonferroni", case, "p_unpooled:" + pairname(L[i], L[j]), pu, "Welch t per pair, Bonferroni")
    if case in ("six_count_groups", "six_unequal_groups"):
        m = k * (k - 1) / 2
        rk = st.rankdata(yy)
        _, cnt = np.unique(rk, return_counts=True)
        Ctie = np.sum(cnt ** 3 - cnt) / (12 * (N - 1))
        gl = df[g].astype(str).to_numpy()
        mr = {l: rk[gl == l].mean() for l in L}
        nn = {l: np.sum(gl == l) for l in L}
        for i, j in itertools.combinations(range(k), 2):
            a, b = L[i], L[j]
            z = (mr[a] - mr[b]) / math.sqrt((N * (N + 1) / 12 - Ctie) * (1 / nn[a] + 1 / nn[b]))
            p = 2 * st.norm.sf(abs(z))
            add("dunn", case, "z:" + pairname(a, b), z, "z:A-B = (mean rank A - mean rank B)/se, tie corrected (formula)")
            add("dunn", case, "p:" + pairname(a, b), p, "unadjusted")
            add("dunn", case, "p_bonferroni:" + pairname(a, b), min(1.0, p * m))

# ------------------------------------------------------------------ 7 factorial Type II (statsmodels)
for case, df, dv, fs in [("two_factors_interaction", tooth, "len", ["supp", "dose"]), ("two_factors_counts", warp, "breaks", ["wool", "tension"]),
                         ("two_factors_unbalanced", job, "score", ["gender", "education_level"]),
                         ("three_factors_unbalanced", a3, "Cholesterol", ["Sex", "Risk", "Drug"])]:
    d = df.dropna(subset=[dv] + fs)
    note = "%d rows with missing %s dropped" % (len(df) - len(d), dv) if len(d) < len(df) else ""
    fit = smf.ols(dv + " ~ " + " * ".join("C(%s)" % f for f in fs), data=d).fit()
    a = anova_lm(fit, typ=2)
    for idx in a.index:
        if idx == "Residual":
            continue
        src = idx.replace("C(", "").replace(")", "")
        add("factorial_anova", case, "F:" + src, a.loc[idx, "F"], note)
        add("factorial_anova", case, "df:" + src, a.loc[idx, "df"], note)
        add("factorial_anova", case, "dferror:" + src, a.loc["Residual", "df"], note)
        add("factorial_anova", case, "p:" + src, a.loc[idx, "PR(>F)"], note)
        add("factorial_anova", case, "ss:" + src, a.loc[idx, "sum_sq"], note)
    add("factorial_anova", case, "ss_residual", a.loc["Residual", "sum_sq"], note)


# ------------------------------------------------------------------ 8, 9, 26 repeated measures by formula (NumPy)
def mauchly_p(W, n, pp, p):
    rho = 1 - (2 * pp ** 2 + pp + 2) / (6 * pp * n)
    z = -n * rho * math.log(W)
    f = pp * (pp + 1) / 2 - 1

    def w2(pc):
        return (pp + 2) * (pp - 1) * (pp - 2) * (2 * pp ** 3 + 6 * pp ** 2 + 3 * pc + 2) / (288 * (n * pp * rho) ** 2)
    P1, P2 = st.chi2.sf(z, f), st.chi2.sf(z, f + 4)
    return dict(chi2=z, df=f, p_r=P1 + w2(p) * (P2 - P1), p_contrasts=P1 + w2(pp) * (P2 - P1))


def orth_contrasts(L):
    """Orthonormal basis of the contrasts among L levels (columns orthogonal to the ones vector)."""
    M = np.eye(L) - 1.0 / L
    q, _ = np.linalg.qr(M[:, :L - 1])
    return q


def proj(X):
    return X @ np.linalg.pinv(X)


def rm_np(df, dv, sid, between, within):
    """Univariate repeated-measures ANOVA by the multivariate (SSP matrix) route, Type II for
    the between-subject terms, as car::Anova does: intercept SSP = N * ybar ybar'."""
    df = df.copy()
    for c in between + within:
        df[c] = df[c].astype(str)
    df[sid] = df[sid].astype(str)
    wl_ = {w: lv(df[w]) for w in within}
    cells = list(itertools.product(*[wl_[w] for w in within]))
    agg = df.groupby([sid] + within)[dv].mean()
    subs = sorted(pd.unique(df[sid]))
    Y = np.array([[agg.loc[tuple([s] + list(c))] for c in cells] for s in subs])
    first = df.groupby(sid)[between].first().loc[subs] if between else None
    N, c = Y.shape
    bterms = [t for r in range(1, len(between) + 1) for t in itertools.combinations(between, r)]

    def X_of(terms):
        cols = [np.ones(N)]
        for t in terms:
            key = first[list(t)].astype(str).agg("|".join, axis=1).to_numpy()
            for v in sorted(set(key)):
                cols.append((key == v).astype(float))
        return np.column_stack(cols)
    Xf = X_of(bterms)
    Hf = proj(Xf)
    E = Y.T @ (np.eye(N) - Hf) @ Y
    dfE = N - np.linalg.matrix_rank(Xf)
    ybar = Y.mean(axis=0)
    SSP = {(): (N * np.outer(ybar, ybar), 1)}
    for t in bterms:
        red = [u for u in bterms if not set(t) <= set(u)]
        Xr, Xt = X_of(red), X_of(red + [t])
        SSP[t] = (Y.T @ (proj(Xt) - proj(Xr)) @ Y, np.linalg.matrix_rank(Xt) - np.linalg.matrix_rank(Xr))
    wsubs = [w for r in range(0, len(within) + 1) for w in itertools.combinations(within, r)]

    def P_of(ws):
        P = np.ones((1, 1))
        for w in within:
            Lw = len(wl_[w])
            P = np.kron(P, orth_contrasts(Lw) if w in ws else np.ones((Lw, 1)) / math.sqrt(Lw))
        return P
    errSS = {ws: np.trace(P_of(ws).T @ E @ P_of(ws)) for ws in wsubs}
    total_err = sum(errSS.values())
    out = {}
    for ws in wsubs:
        P = P_of(ws)
        q = P.shape[1]
        U = P.T @ E @ P
        for bt in [()] + bterms:
            if not bt and not ws:
                continue
            H, dfb = SSP[bt]
            ss = np.trace(P.T @ H @ P)
            df1, df2 = dfb * q, dfE * q
            F = (ss / df1) / (errSS[ws] / df2)
            r = dict(F=F, df=df1, dferror=df2, p=st.f.sf(F, df1, df2), ges=ss / (ss + total_err), ss=ss)
            if q >= 2:
                W = np.linalg.det(U) / (np.trace(U) / q) ** q
                m = mauchly_p(W, dfE, q, c)
                gg = np.trace(U) ** 2 / (q * np.trace(U @ U))
                hf = ((dfE + 1) * q * gg - 2) / (q * (dfE - q * gg))
                r.update(W=W, chi2=m["chi2"], mdf=m["df"], p_r=m["p_r"], p_contrasts=m["p_contrasts"], gg=gg,
                         gg_p=st.f.sf(F, gg * df1, gg * df2), hf=hf,
                         hf_p=st.f.sf(F, min(1, hf) * df1, min(1, hf) * df2), q=q, c=c, edf=dfE)
            out[":".join(list(bt) + list(ws))] = r
    return out


def rm_route(route, case, df, dv, sid, between, within, note="", pg_res=None):
    res = rm_np(df, dv, sid, between, within)
    for src, r in res.items():
        within_part = [w for w in src.split(":") if w in within]
        ext = note
        for q in ["F", "df", "dferror", "p", "ges"]:
            add(route, case, q + ":" + src, r[q], ext)
        if not within_part:
            continue
        if "W" not in r:
            for q in ["mauchly_W", "mauchly_p_r", "mauchly_p_contrasts", "gg", "gg_p", "hf", "hf_p"]:
                add(route, case, q + ":" + src, None, "empty: within part has 2 levels, sphericity holds trivially (epsilon 1)")
            continue
        nt = (note + "; " if note else "") + "Mauchly n = error df %d, %d contrasts, %d within cells" % (r["edf"], r["q"], r["c"])
        add(route, case, "mauchly_W:" + src, r["W"], nt)
        add(route, case, "mauchly_p_r:" + src, r["p_r"], nt + "; R/car second-order term uses the within cell count")
        add(route, case, "mauchly_p_contrasts:" + src, r["p_contrasts"], nt + "; second-order term uses the contrast count throughout")
        add(route, case, "gg:" + src, r["gg"], nt)
        add(route, case, "gg_p:" + src, r["gg_p"], nt)
        add(route, case, "hf:" + src, r["hf"], nt + "; uncapped, R's (Lecoutre) formula with n = error df")
        add(route, case, "hf_p:" + src, r["hf_p"], nt + "; df scaled by min(1, hf)")
    return res


bad = rma.loc[rma.DesireToKill.isna(), "Subject"].unique()
rmac = rma.loc[~rma.Subject.isin(bad)].copy()
nrm = "%d subjects with a missing DesireToKill dropped (%d left)" % (len(bad), rmac.Subject.nunique())
rmd = rmac.groupby(["Subject", "Disgustingness"], as_index=False)["DesireToKill"].mean()
RM = {}
RM["three_times"] = rm_route("repeated_anova", "three_times", selfe, "score", "id", [], ["time"])
RM["one_within_two_levels"] = rm_route("repeated_anova", "one_within_two_levels", rmd, "DesireToKill", "Subject", [], ["Disgustingness"],
                                  nrm + " ; mean over Frighteningness per subject")
RM["two_within"] = rm_route("repeated_anova", "two_within", rmac, "DesireToKill", "Subject", [],
                                     ["Disgustingness", "Frighteningness"], nrm)
RM["four_times_wide"] = rm_route("repeated_anova", "four_times_wide", rmwl, "score", "id", [], ["time"], "9 people at four times")
RM["mixed_three_groups"] = rm_route("mixed_anova", "mixed_three_groups", anx, "score", "id", ["group"], ["time"])
RM["mixed_unbalanced"] = rm_route("mixed_anova", "mixed_unbalanced", mau, "Scores", "Subject", ["Group"], ["Time"])
RM["two_between_one_within"] = rm_route("mixed_anova", "two_between_one_within", perf, "score", "id", ["gender", "stress"], ["time"])
RM["two_between_two_within"] = rm_route("mixed_anova", "two_between_two_within", obk, "value", "id", ["treatment", "gender"], ["phase", "hour"])


def mau_route(case, res, src, note):
    r = res[src]
    for q, k in [("W", "W"), ("chi2", "chi2"), ("df", "mdf"), ("p_r", "p_r"), ("p_contrasts", "p_contrasts"), ("gg", "gg"), ("hf", "hf")]:
        add("mauchly", case, q, r[k], note + "; n = error df %d" % r["edf"] + ("; uncapped" if q == "hf" else ""))


wlres = rm_np(wl, "score", "id", ["exercises"], ["diet", "time"])
mau_route("three_times", RM["three_times"], "time", "time")
mau_route("one_between_two_within", wlres, "time", "time, with exercises between and diet also within (6 within cells)")
mau_route("one_between_two_within_diet_time", wlres, "diet:time", "diet:time, with exercises between (6 within cells)")
mau_route("mixed_three_groups", RM["mixed_three_groups"], "time", "time, group between")
mau_route("two_between_two_within_hour", RM["two_between_two_within"], "hour", "hour, treatment and gender between, phase also within (15 within cells)")
mau_route("two_between_two_within_phase_hour", RM["two_between_two_within"], "phase:hour", "phase:hour, treatment and gender between (15 within cells)")

# pingouin cross-checks of the NumPy repeated-measures values (recorded in the notes)
PG = {}


def pgcol(t, *names):
    for n in names:
        if n in t.columns:
            return n
    return None


def pg_check(case, t, srcmap):
    """t: pingouin table; srcmap: pingouin Source -> our source name."""
    for _, row in t.iterrows():
        src = srcmap.get(row["Source"])
        if src is None:
            continue
        vals = {"F": row.get("F"), "p": row[pgcol(t, "p_unc", "p-unc")], "ges": row[pgcol(t, "ng2", "ges")]}
        if pgcol(t, "eps") and not pd.isna(row.get("eps")):
            vals["gg"] = row["eps"]
        if pgcol(t, "p_GG_corr", "p-GG-corr") and not pd.isna(row.get(pgcol(t, "p_GG_corr", "p-GG-corr"))):
            vals["gg_p"] = row[pgcol(t, "p_GG_corr", "p-GG-corr")]
        if pgcol(t, "W_spher", "W-spher") and not pd.isna(row.get(pgcol(t, "W_spher", "W-spher"))):
            vals["mauchly_W"] = row[pgcol(t, "W_spher", "W-spher")]
            vals["pingouin_p_spher"] = row[pgcol(t, "p_spher", "p-spher")]
        PG[(case, src)] = vals


pg_check("three_times", pg.rm_anova(data=selfe, dv="score", within="time", subject="id", correction=True, effsize="ng2"), {"time": "time"})
pg_check("one_within_two_levels", pg.rm_anova(data=rmd, dv="DesireToKill", within="Disgustingness", subject="Subject", effsize="ng2"),
         {"Disgustingness": "Disgustingness"})
pg_check("two_within", pg.rm_anova(data=rmac, dv="DesireToKill", within=["Disgustingness", "Frighteningness"], subject="Subject",
                                            effsize="ng2"),
         {"Disgustingness": "Disgustingness", "Frighteningness": "Frighteningness",
          "Disgustingness * Frighteningness": "Disgustingness:Frighteningness"})
pg_check("four_times_wide", pg.rm_anova(data=rmwl, dv="score", within="time", subject="id", correction=True, effsize="ng2"), {"time": "time"})
pg_check("mixed_three_groups", pg.mixed_anova(data=anx, dv="score", within="time", subject="id", between="group", correction=True, effsize="ng2"),
         {"group": "group", "time": "time", "Interaction": "group:time"})
pg_check("mixed_unbalanced", pg.mixed_anova(data=mau, dv="Scores", within="Time", subject="Subject", between="Group",
                                                  correction=True, effsize="ng2"),
         {"Group": "Group", "Time": "Time", "Interaction": "Group:Time"})


def rel(a, b):
    a, b = float(a), float(b)
    if a == b:
        return 0.0
    return abs(a - b) / max(abs(a), abs(b), 1e-300)


PG_NOTES = {}
for (case, src), vals in PG.items():
    route = "repeated_anova" if case in ("three_times", "one_within_two_levels", "two_within", "four_times_wide") else "mixed_anova"
    for q, v in vals.items():
        if q == "pingouin_p_spher":
            continue
        ours = RM[case][src].get("W" if q == "mauchly_W" else q)
        if ours is None:
            continue
        PG_NOTES[(route, case, q + ":" + src)] = (float(v), rel(v, ours))
    if "pingouin_p_spher" in vals:
        PG_NOTES[(route, case, "pingouin_p_spher:" + src)] = (float(vals["pingouin_p_spher"]), None)

# ------------------------------------------------------------------ 10 MANOVA (statsmodels)
names = {"pillai": "Pillai's trace", "wilks": "Wilks' lambda", "hotelling_lawley": "Hotelling-Lawley trace", "roy": "Roy's greatest root"}
for case, df, ys, g in [("three_groups_four_measures", iris, ["Sepal.Length", "Sepal.Width", "Petal.Length", "Petal.Width"], "Species"),
                        ("two_groups_three_measures", multi, ["Fever", "Pressure", "Aches"], "Condition"), ("cars", mtcars, ["mpg", "hp"], "am")]:
    d = df.rename(columns={y: "y%d" % i for i, y in enumerate(ys)})
    mv = MANOVA.from_formula(" + ".join("y%d" % i for i in range(len(ys))) + " ~ C(%s)" % g, data=d).mv_test()
    s = mv.results["C(%s)" % g]["stat"]
    for q, nm in names.items():
        nt = "Roy: statsmodels' F is an upper bound, F = theta*dendf/numdf with numdf = max(p, q)" if q == "roy" else ""
        add("manova", case, q + ":statistic", s.loc[nm, "Value"], nt)
        add("manova", case, q + ":F", s.loc[nm, "F Value"], nt)
        add("manova", case, q + ":numdf", s.loc[nm, "Num DF"], nt)
        add("manova", case, q + ":dendf", s.loc[nm, "Den DF"], nt)
        add("manova", case, q + ":p", s.loc[nm, "Pr > F"], nt)
    # Hotelling-Lawley under both approximations: Pillai-Samson by formula, McKeon from statsmodels
    U = s.loc[names["hotelling_lawley"], "Value"]
    p_, q_ = len(ys), d[g].nunique() - 1
    v_ = len(d) - q_ - 1
    m_, n_, s_ = 0.5 * (abs(p_ - q_) - 1), 0.5 * (v_ - p_ - 1), min(p_, q_)
    tmp1, tmp2 = 2 * m_ + s_ + 1, 2 * (s_ * n_ + 1)
    Fps = tmp2 * U / s_ / s_ / tmp1
    add("manova", case, "hotelling_lawley:F_pillai_samson", Fps, "Pillai-Samson by formula (R's choice)")
    add("manova", case, "hotelling_lawley:dendf_pillai_samson", tmp2, "Pillai-Samson by formula")
    add("manova", case, "hotelling_lawley:p_pillai_samson", st.f.sf(Fps, s_ * tmp1, tmp2), "Pillai-Samson by formula")
    if n_ > 0:
        add("manova", case, "hotelling_lawley:F_mckeon", s.loc[names["hotelling_lawley"], "F Value"], "statsmodels (McKeon 1974)")
        add("manova", case, "hotelling_lawley:numdf_mckeon", s.loc[names["hotelling_lawley"], "Num DF"], "statsmodels (McKeon 1974)")
        add("manova", case, "hotelling_lawley:dendf_mckeon", s.loc[names["hotelling_lawley"], "Den DF"], "statsmodels (McKeon 1974)")
        add("manova", case, "hotelling_lawley:p_mckeon", s.loc[names["hotelling_lawley"], "Pr > F"], "statsmodels (McKeon 1974)")

# ------------------------------------------------------------------ 14 Friedman
for case, df in [("three_times", selfe), ("four_times_wide", rmwl)]:
    w = df.pivot(index="id", columns="time", values="score")
    f = st.friedmanchisquare(*[w[c].to_numpy(float) for c in w.columns])
    add("friedman", case, "chi2", f.statistic, "tie corrected")
    add("friedman", case, "df", w.shape[1] - 1)
    add("friedman", case, "p", f.pvalue)

# ------------------------------------------------------------------ 15, 16 correlation
for case, x, y in [("cars", mtcars.mpg, mtcars.wt), ("bimodal_pairs", faith.eruptions, faith.waiting), ("skewed_with_missing", airq.Ozone, airq.Temp)]:
    ok = x.notna() & y.notna()
    x, y = x[ok].to_numpy(float), y[ok].to_numpy(float)
    n = len(x)
    nt = "complete pairs only (%d of %d)" % (ok.sum(), len(ok)) if not ok.all() else ""
    r = st.pearsonr(x, y)
    t = r.statistic * math.sqrt((n - 2) / (1 - r.statistic ** 2))
    add("pearson", case, "r", r.statistic, nt)
    add("pearson", case, "t", t, nt + ("; " if nt else "") + "t by formula")
    add("pearson", case, "df", n - 2, nt)
    add("pearson", case, "p", r.pvalue, nt)
    add("pearson", case, "n", n, nt)
    ties = hasties(x) or hasties(y)
    s = st.spearmanr(x, y)
    add("spearman", case, "rho", s.statistic, nt)
    if ties:
        add("spearman", case, "p", s.pvalue, nt + ("; " if nt else "") + "R used the t approximation (ties), as scipy does")
    else:
        add("spearman", case, "p", None, "empty: R used the exact/Edgeworth AS 89 p, which scipy does not offer")
    add("spearman", case, "p_asymptotic", s.pvalue, "scipy spearmanr, t approximation, df = n - 2")

# ------------------------------------------------------------------ 17 regression
for case, df, fml in [("cars", mtcars, "mpg ~ wt + hp"),
                      ("five_predictors", swiss, "Fertility ~ Agriculture + Examination + Education + Catholic + Q('Infant.Mortality')"),
                      ("collinear_series", longley, "Employed ~ Q('GNP.deflator') + GNP + Unemployed + Q('Armed.Forces') + Population + Year")]:
    fit = smf.ols(fml, data=df).fit()
    add("regression", case, "F", fit.fvalue)
    add("regression", case, "df1", fit.df_model)
    add("regression", case, "df2", fit.df_resid)
    add("regression", case, "p", fit.f_pvalue)
    add("regression", case, "r2", fit.rsquared)
    add("regression", case, "adj_r2", fit.rsquared_adj)
    for tm in fit.params.index:
        nm = tm.replace("Q('", "").replace("')", "")
        add("regression", case, "coef:" + nm, fit.params[tm])
        add("regression", case, "se:" + nm, fit.bse[tm])
        add("regression", case, "t:" + nm, fit.tvalues[tm])
        add("regression", case, "p:" + nm, fit.pvalues[tm])


# ------------------------------------------------------------------ 18, 19, 22, 32 contingency tables
def ct(df, a, b):
    d = df.dropna(subset=[a, b])
    return pd.crosstab(d[a].astype(str), d[b].astype(str))


tabs = {"small_expected_counts": (ct(survey, "Smoke", "Exer"), "Smoke by Exer, complete cases"),
        "three_category_counts": (ct(hec, "Hair", "Eye"), "Hair by Eye"),
        "two_by_two_table": (ct(chi2i, "sex", "target"), "sex by target")}
for case, (tb, nt) in tabs.items():
    c0 = st.chi2_contingency(tb.to_numpy(), correction=False)
    add("chisq_independence", case, "chi2", c0.statistic, nt)
    add("chisq_independence", case, "df", c0.dof, nt)
    add("chisq_independence", case, "p", c0.pvalue, nt)
    if tb.shape == (2, 2):
        c1 = st.chi2_contingency(tb.to_numpy(), correction=True)
        add("chisq_independence", case, "chi2_yates", c1.statistic, nt)
        add("chisq_independence", case, "p_yates", c1.pvalue, nt)
    add("chisq_independence", case, "cramers_v", st.contingency.association(tb.to_numpy(), method="cramer", correction=False),
        "no bias correction")
for case, x, nt in [("small_expected_counts", survey.Smoke.dropna(), "Smoke, 1 missing dropped, equal proportions"),
                    ("three_category_counts", hec.Eye, "Eye, equal proportions")]:
    c0 = st.chisquare(x.value_counts().sort_index().to_numpy())
    add("chisq_goodness_of_fit", case, "chi2", c0.statistic, nt)
    add("chisq_goodness_of_fit", case, "df", x.nunique() - 1, nt)
    add("chisq_goodness_of_fit", case, "p", c0.pvalue, nt)
for case, tb, nt in [("small_expected_counts", ct(survey, "Sex", "Smoke"), "Sex by Smoke, complete cases"), ("three_category_counts", ct(hec, "Hair", "Sex"), "Hair by Sex")]:
    c0 = st.chi2_contingency(tb.to_numpy(), correction=False)
    add("cramers_v", case, "v", st.contingency.association(tb.to_numpy(), method="cramer", correction=False), nt + "; no Yates, no bias correction")
    add("cramers_v", case, "chi2", c0.statistic, nt)
    add("cramers_v", case, "df", c0.dof, nt)
    add("cramers_v", case, "p", c0.pvalue, nt)
for case in ("small_expected_counts", "three_category_counts"):
    tb = tabs[case][0]
    L = list(tb.index)
    prs = list(itertools.combinations(L, 2))
    m = len(prs)
    for a, b in prs:
        sub = tb.loc[[a, b]]
        sub = sub.loc[:, sub.sum(axis=0) > 0]
        nt = "rows %s and %s of the table; %d pairs for Bonferroni" % (a, b, m)
        c0 = st.chi2_contingency(sub.to_numpy(), correction=False)
        add("pairwise_chisq", case, "chi2:" + pairname(a, b), c0.statistic, nt)
        add("pairwise_chisq", case, "p:" + pairname(a, b), c0.pvalue, nt)
        add("pairwise_chisq", case, "p_bonferroni:" + pairname(a, b), min(1.0, c0.pvalue * m), nt)

# ------------------------------------------------------------------ 20 McNemar (statsmodels)
for case, tb, nt in [("paired_yes_no", ct(mcn, "treatment_X", "treatment_Y"), "treatment_X by treatment_Y"),
                     ("paired_approval", ct(mcp, "survey1", "survey2"), "survey1 by survey2")]:
    t = tb.to_numpy()
    m0 = sm_mcnemar(t, exact=False, correction=False)
    m1 = sm_mcnemar(t, exact=False, correction=True)
    me = sm_mcnemar(t, exact=True)
    add("mcnemar", case, "chi2", m0.statistic, nt)
    add("mcnemar", case, "chi2_cc", m1.statistic, nt)
    add("mcnemar", case, "p", m0.pvalue, nt)
    add("mcnemar", case, "p_cc", m1.pvalue, nt)
    add("mcnemar", case, "p_exact", me.pvalue, nt + "; binomial test on the discordant pairs")

# ------------------------------------------------------------------ 21 Cochran's Q (pingouin)
for case, df, dv, w, s, nt in [("three_days_yes_no", coch, "Energetic", "Time", "Subject", "Energetic by Time"),
                               ("three_tasks_yes_no", task, "success", "task", "participant", "success by task")]:
    q = pg.cochran(data=df, dv=dv, within=w, subject=s)
    add("cochran_q", case, "Q", q["Q"].iloc[0], nt)
    add("cochran_q", case, "df", q["dof"].iloc[0], nt)
    add("cochran_q", case, "p", q[pgcol(q, "p_unc", "p-unc")].iloc[0], nt)

# ------------------------------------------------------------------ 23 PCA, KMO, Bartlett (by formula)
for case, X in [("one_dominant_component", usa[["Murder", "Assault", "UrbanPop", "Rape"]]), ("three_groups_four_measures", iris.iloc[:, :4]), ("five_predictors", swiss.iloc[:, 1:])]:
    X = X.to_numpy(float)
    n, p = X.shape
    R = np.corrcoef(X, rowvar=False)
    ev = np.sort(np.linalg.eigvalsh(R))[::-1]
    for i in range(p):
        add("pca", case, "eigenvalue:%d" % (i + 1), ev[i], "correlation matrix")
        add("pca", case, "proportion:%d" % (i + 1), ev[i] / p)
    bc = -(n - 1 - (2 * p + 5) / 6) * math.log(np.linalg.det(R))
    bdf = p * (p - 1) / 2
    add("pca", case, "bartlett_chi2", bc, "Bartlett's sphericity test by formula")
    add("pca", case, "bartlett_df", bdf)
    add("pca", case, "bartlett_p", st.chi2.sf(bc, bdf))
    Ri = np.linalg.inv(R)
    P = -Ri / np.sqrt(np.outer(np.diag(Ri), np.diag(Ri)))
    off = ~np.eye(p, dtype=bool)
    add("pca", case, "kmo", np.sum(R[off] ** 2) / (np.sum(R[off] ** 2) + np.sum(P[off] ** 2)), "overall KMO by formula")

# ------------------------------------------------------------------ 24 Shapiro-Wilk
for case, x in [("bimodal_pairs", faith.waiting), ("cars", mtcars.mpg)]:
    s = st.shapiro(x.to_numpy(float))
    add("shapiro", case, "W", s.statistic)
    add("shapiro", case, "p", s.pvalue)
for case, df, y, g in [("three_groups", plant, "weight", "group"), ("two_factors_interaction", tooth, "len", "supp")]:
    for l in lv(df[g]):
        s = st.shapiro(df.loc[df[g] == l, y].to_numpy(float))
        add("shapiro", case, "W:" + l, s.statistic)
        add("shapiro", case, "p:" + l, s.pvalue)


# ------------------------------------------------------------------ 27 Box's M (pingouin for chi2; M and F by formula)
def boxm(case, df, ys, g):
    Y = df[ys].to_numpy(float)
    gl = df[g].astype(str).to_numpy()
    L = lv(gl)
    p, k, N = Y.shape[1], len(L), len(Y)
    ni = np.array([np.sum(gl == l) for l in L])
    Si = [np.cov(Y[gl == l], rowvar=False) for l in L]
    Sp = sum((n - 1) * S for S, n in zip(Si, ni)) / (N - k)
    M = (N - k) * math.log(np.linalg.det(Sp)) - sum((n - 1) * math.log(np.linalg.det(S)) for S, n in zip(Si, ni))
    c1 = (np.sum(1 / (ni - 1)) - 1 / (N - k)) * (2 * p ** 2 + 3 * p - 1) / (6 * (p + 1) * (k - 1))
    df1 = p * (p + 1) * (k - 1) / 2
    c2 = (np.sum(1 / (ni - 1) ** 2) - 1 / (N - k) ** 2) * (p - 1) * (p + 2) / (6 * (k - 1))
    df2 = (df1 + 2) / abs(c2 - c1 ** 2)
    if c2 > c1 ** 2:
        b = df1 / (1 - c1 - df1 / df2)
        F = M / b
    else:
        b = df2 / (1 - c1 + 2 / df2)
        F = df2 * M / (df1 * (b - M))
    bm = pg.box_m(df, dvs=ys, group=g)
    nt = "Box (1949); chi2/df/p from pingouin box_m, M and F by formula"
    add("box_m", case, "M", M, nt)
    add("box_m", case, "chi2", bm["Chi2"].iloc[0], nt)
    add("box_m", case, "df", bm["df"].iloc[0], nt)
    add("box_m", case, "p", bm["pval"].iloc[0], nt)
    add("box_m", case, "F", F, nt + "; F approximation")
    add("box_m", case, "F_df1", df1, nt)
    add("box_m", case, "F_df2", df2, nt)
    add("box_m", case, "F_p", st.f.sf(F, df1, df2), nt)


boxm("three_groups_four_measures", iris, ["Sepal.Length", "Sepal.Width", "Petal.Length", "Petal.Width"], "Species")
boxm("two_groups_three_measures", multi, ["Fever", "Pressure", "Aches"], "Condition")

# ------------------------------------------------------------------ write and merge
py = pd.DataFrame(ROWS, columns=["route", "case", "quantity", "value", "note"])
py.to_csv(os.path.join(HERE, "py_values.csv"), index=False)
print("wrote py_values.csv:", len(py), "values")

r = pd.read_csv(os.path.join(HERE, "r_values.csv"), dtype=str, keep_default_na=False)
key = ["route", "case", "quantity"]
dup_r = r.duplicated(key).sum()
dup_p = py.duplicated(key).sum()
assert dup_r == 0 and dup_p == 0, (dup_r, dup_p)
m = r.merge(py, on=key, how="outer", suffixes=("_r", "_py"), indicator=True)
m = m.fillna("")


def merged_note(row):
    nr, npy = row["note_r"], row["note_py"]
    parts = []
    if nr:
        parts.append(nr)
    if npy and npy != nr:
        parts.append("Python: " + npy)
    if row["_merge"] == "left_only":
        parts.append("no Python value computed")
    if row["_merge"] == "right_only":
        parts.append("no R value computed")
    k = (row["route"], row["case"], row["quantity"])
    if k in PG_NOTES:
        v, d = PG_NOTES[k]
        parts.append("pingouin gives %r (relative difference %.1e from the Python value)" % (v, d))
    q = row["quantity"]
    if q.startswith("mauchly_p_r:"):
        k2 = (row["route"], row["case"], "pingouin_p_spher:" + q.split(":", 1)[1])
        if k2 in PG_NOTES:
            pv = PG_NOTES[k2][0]
            parts.append("pingouin's sphericity p %r (relative difference %.1e; pingouin 0.7 follows R and uses the level count in the second-order term)"
                         % (pv, rel(pv, row["value_py"])))
    return "; ".join(parts)


PTUKEY = ("DISAGREEMENT: R's ptukey upper tail is accurate only to about 1e-11 absolute (about 1e-10 at non-integer df), "
          "so small p-values differ in relative terms and R gives 0 below about 1e-11. scipy's studentized_range.sf "
          "agrees within 3e-14 absolute with a separate cancellation-free integration (see README); trust the Python value")
EXPLAIN = {
    "tukey": PTUKEY,
    "games_howell": PTUKEY,
    "manova:hotelling_lawley": ("DISAGREEMENT: different published F approximations for Hotelling-Lawley when s > 1: R's summary.manova "
                                "uses Pillai-Samson (df2 = 2(sn+1)), statsmodels uses McKeon (1974). Both are given as matched pairs "
                                "in hotelling_lawley:*_pillai_samson and hotelling_lawley:*_mckeon"),
}


def explain(row):
    note = merged_note(row)
    if row["value_r"] and row["value_py"] and rel(row["value_r"], row["value_py"]) > 1e-9:
        key = row["route"] if row["route"] != "manova" else "manova:" + row["quantity"].split(":")[0]
        if key in EXPLAIN:
            note = EXPLAIN[key] + ("; " + note if note else "")
        else:
            note = "DISAGREEMENT (unexplained)" + ("; " + note if note else "")
    return note


m["note"] = m.apply(explain, axis=1)
m = m.rename(columns={"value_r": "r", "value_py": "python"})
order = {k: i for i, k in enumerate(dict.fromkeys(list(r.route)))}
m["_o"] = m.route.map(order).fillna(999)
m = m.sort_values(["_o", "case", "quantity"], kind="stable")
m[["route", "case", "quantity", "r", "python", "note"]].to_csv(os.path.join(HERE, "expected.csv"), index=False)
print("wrote expected.csv:", len(m), "rows;", (m._merge != "both").sum(), "unmatched")

# disagreement summary for the README
dis = []
for _, row in m.iterrows():
    if row["r"] and row["python"]:
        d = rel(row["r"], row["python"])
        if d > 1e-9:
            dis.append((d, row["route"], row["case"], row["quantity"], row["r"], row["python"]))
    elif bool(row["r"]) != bool(row["python"]):
        dis.append((float("nan"), row["route"], row["case"], row["quantity"], row["r"], row["python"]))
pd.DataFrame(dis, columns=["rel", "route", "case", "quantity", "r", "python"]).to_csv(os.path.join(HERE, "disagreements.csv"), index=False)
print("disagreements > 1e-9 or one-sided:", len(dis))
print("numpy", np.__version__, "scipy", scipy.__version__, "statsmodels", statsmodels.__version__, "pingouin", pg.__version__,
      "pandas", pd.__version__)
