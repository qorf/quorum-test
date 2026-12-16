"""Nemenyi's and Conover-Iman's pairwise tests after Kruskal-Wallis, by formula,
the same formulas as rank_pairwise.R (see its comments). Writes py_rank_values.csv.
Run from this folder: python3 rank_pairwise.py"""
import csv, itertools, math
from collections import Counter
from scipy.stats import rankdata, kruskal, chi2, t as tdist

rows = []
cases = {"six_count_groups": ("six_count_groups.csv", "count", "spray"), "six_unequal_groups": ("six_unequal_groups.csv", "weight", "feed")}
for case, (name, ycol, gcol) in cases.items():
    with open("../Datasets/" + name, newline="") as f:
        data = list(csv.DictReader(f))
    y = [float(r[ycol]) for r in data]; g = [r[gcol] for r in data]
    r = rankdata(y); N = len(y); levels = sorted(set(g)); k = len(levels)
    R = {a: sum(x for x, b in zip(r, g) if b == a) / g.count(a) for a in levels}
    n = {a: g.count(a) for a in levels}
    T = sum(c ** 3 - c for c in Counter(y).values()); C = 1 - T / (N ** 3 - N)
    H = kruskal(*[[v for v, b in zip(y, g) if b == a] for a in levels]).statistic
    S2 = (sum(x * x for x in r) - N * (N + 1) ** 2 / 4) / (N - 1)
    m = k * (k - 1) // 2
    for a, b in itertools.combinations(levels, 2):
        pair = a + "-" + b; d = R[a] - R[b]; w = 1 / n[a] + 1 / n[b]
        x2 = d * d / (N * (N + 1) / 12 * w) / C
        rows += [("nemenyi", case, "chi2:" + pair, repr(float(x2))), ("nemenyi", case, "p:" + pair, repr(float(chi2.sf(x2, k - 1))))]
        t = d / math.sqrt(S2 * (N - 1 - H) / (N - k) * w); p = 2 * tdist.sf(abs(t), N - k)
        rows += [("conover", case, "t:" + pair, repr(float(t))), ("conover", case, "p:" + pair, repr(float(p))),
                 ("conover", case, "p_bonferroni:" + pair, repr(float(min(1.0, p * m))))]
with open("py_rank_values.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["route", "case", "quantity", "value", "note"])
    for row in rows:
        w.writerow(list(row) + [""])
print(len(rows), "rows")
