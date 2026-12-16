"""An independent check of the COVARIATE route (the repeated measures ANCOVA
on the made-up two_between_two_within_long.csv here, age held constant): the multivariate
approach to repeated measures written out in NumPy, sharing no code with
afex or car. Adapted from ComputeShaders' Compute/References/RepeatedMeasures/rm_ancova_check.py.
Each subject's 15 scores (3 phases x 5 hours) are transformed by orthonormal
within-subject contrasts; the between-subjects model (sum-to-zero contrasts
for treatment and gender, age as is) is fitted by least squares; the
univariate F (sphericity assumed) is (trace H / (q p)) / (trace E / (v p))
for a term with q degrees of freedom, p contrasts and v residual degrees of
freedom. The Type III table comes first; the Type II table, what
RepeatedAncovaTest checks, last. Run from this folder:
    python3 rm_ancova_check.py
"""
import itertools, numpy as np, pandas as pd
from scipy import stats
d = pd.read_csv("two_between_two_within_long.csv")
d["cell"] = d["phase"] + "_" + d["hour"].astype(str)
phases = ["pre", "post", "fup"]; hours = [1, 2, 3, 4, 5]
order = [f"{p}_{h}" for p in phases for h in hours]
wide = d.pivot_table(index="id", columns="cell", values="value")[order]
subj = d.groupby("id").first().loc[wide.index]
Y = wide.values
def sum_contrast(levels, values):
    k = len(levels); cols = []
    for j in range(k - 1):
        cols.append(np.where(values == levels[j], 1.0, np.where(values == levels[-1], -1.0, 0.0)))
    return np.column_stack(cols)
tr = sum_contrast(["control", "A", "B"], subj["treatment"].values)
ge = sum_contrast(["F", "M"], subj["gender"].values)
age = subj["age"].values.astype(float)[:, None]
blocks = {"(Intercept)": np.ones((len(subj), 1)), "treatment": tr, "gender": ge, "age": age,
          "treatment:gender": np.column_stack([tr[:, i] * ge[:, 0] for i in range(tr.shape[1])])}
X = np.column_stack(list(blocks.values()))
names = []; [names.extend([k] * v.shape[1]) for k, v in blocks.items()]
names = np.array(names)
def helmert_orthonormal(k):
    M = np.zeros((k, k - 1))
    for j in range(1, k):
        M[:j, j - 1] = 1; M[j, j - 1] = -j
    return M / np.linalg.norm(M, axis=0)
P, Hh = helmert_orthonormal(3), helmert_orthonormal(5)
within = {"(Intercept)": np.kron(np.ones((3, 1)) / np.sqrt(3), np.ones((5, 1)) / np.sqrt(5)),
          "phase": np.kron(P, np.ones((5, 1)) / np.sqrt(5)),
          "hour": np.kron(np.ones((3, 1)) / np.sqrt(3), Hh), "phase:hour": np.kron(P, Hh)}
XtXi = np.linalg.inv(X.T @ X); v = len(subj) - X.shape[1]
for wname, C in within.items():
    Z = Y @ C; B = XtXi @ X.T @ Z; R = Z - X @ B; E = R.T @ R; p = C.shape[1]
    for bname in blocks:
        L = np.eye(X.shape[1])[names == bname]; q = L.shape[0]
        LB = L @ B; H = LB.T @ np.linalg.inv(L @ XtXi @ L.T) @ LB
        F = (np.trace(H) / (q * p)) / (np.trace(E) / (v * p))
        term = bname if wname == "(Intercept)" else (wname if bname == "(Intercept)" else f"{bname}:{wname}")
        print(f"{term:30s} F({q*p}, {v*p}) = {F:.15g}  p = {stats.f.sf(F, q*p, v*p):.15g}")

# Type II (what Compute's RepeatedMeasuresModel computes): each term is tested
# against the model of every term that doesn't contain it, with and without
# the term; the intercept's base model is empty. The results don't depend on
# where age is centered. Matches afex's aov_car(..., type = 2).
print("\nType II")
contains = lambda a, b: a != b and (b == "(Intercept)" or set(b.split(":")) <= set(a.split(":")))
def rss(cols, Z):
    if not cols: return Z.T @ Z
    Xb = np.column_stack(cols); Bb = np.linalg.lstsq(Xb, Z, rcond=None)[0]; Rb = Z - Xb @ Bb; return Rb.T @ Rb
for wname, C in within.items():
    Z = Y @ C; E = rss(list(blocks.values()), Z); p = C.shape[1]
    for bname, b in blocks.items():
        if wname == "(Intercept)" and bname == "(Intercept)": continue
        base = [blocks[o] for o in blocks if o != bname and not contains(o, bname)]
        H = rss(base, Z) - rss(base + [b], Z); q = b.shape[1]
        F = (np.trace(H) / (q * p)) / (np.trace(E) / (v * p))
        term = bname if wname == "(Intercept)" else (wname if bname == "(Intercept)" else f"{bname}:{wname}")
        print(f"{term:30s} F({q*p}, {v*p}) = {F:.15g}  p = {stats.f.sf(F, q*p, v*p):.15g}")
