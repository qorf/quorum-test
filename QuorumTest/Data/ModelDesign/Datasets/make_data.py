"""Writes every CSV file in this folder. Every value is made up.

Each file is generated from numpy's default_rng with its own seed (SEEDS
below), from distributions chosen here, so it shows what its test needs (a
significant effect, ties, a non-normal sample, unequal variances, an
interaction, and so on; README.md says what each file is built to show).
Only the layout follows the earlier test files: the file name, the columns,
the level names, the group sizes, the subject and time layout and where
values are missing. No value is copied from, or derived from, any published
data set.

Run from this folder:  python3 make_data.py
"""
import csv
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

# one seed per file; the long and derived forms come from the same draw
SEEDS = {
    "paired_two_conditions": 213, "cars": 102, "two_groups_far_apart": 103, "before_after": 104, "three_groups": 70,
    "six_unequal_groups": 106, "six_count_groups": 107, "two_factors_interaction": 1, "two_factors_counts": 1,
    "two_factors_unbalanced": 11, "three_factors_unbalanced": 111, "three_times": 112, "two_within_missing": 113,
    "four_times_wide": 114, "mixed_three_groups": 115, "mixed_unbalanced": 116, "two_between_one_within": 117,
    "two_between_two_within": 118, "one_between_two_within": 119, "three_groups_four_measures": 120, "two_groups_three_measures": 121, "bimodal_pairs": 122,
    "skewed_with_missing": 123, "five_predictors": 124, "collinear_series": 125, "one_dominant_component": 126, "three_category_counts": 127,
    "small_expected_counts": 1, "two_by_two_table": 129, "paired_yes_no": 130, "paired_approval": 131,
    "three_days_yes_no": 2, "three_tasks_yes_no": 133,
}


# (a search for seeds can override them: MADEUP_SEEDS='{"paired_two_conditions": 7}')
SEEDS.update(__import__("json").loads(os.environ.get("MADEUP_SEEDS", "{}")))


def rng(name):
    return np.random.default_rng(20261210 + SEEDS[name])


def write(name, header, rows):
    with open(os.path.join(HERE, name + ".csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def f(x, d):
    """x rounded to d decimals, as text ('' for missing)."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return ""
    if d == 0:
        return str(int(round(x)))
    return "%.*f" % (d, round(float(x), d) + 0.0)  # + 0.0: never "-0.0"


def g(x):
    """a half-point score as text: 10, 9.5"""
    return ("%g" % x) if x is not None else ""


# ------------------------------------------------------------------ sleep
# 10 people, each measured under G1 and G2 (paired by ID); G2 is higher. The
# person effect is large (and larger under G2, so the spreads differ), so the
# paired test is clearly significant while the two-group tests are not. One
# decimal gives ties, and one value of exactly 0 (dropped by Wilcoxon's test).
r = rng("paired_two_conditions")
person = r.normal(1.2, 1.9, 10)
g1 = np.round(person + r.normal(0, 0.5, 10), 1)
g2 = np.round(1.4 * person + 1.9 + r.normal(0, 0.7, 10), 1)
write("paired_two_conditions", ["extra", "group", "ID"],
      [[f(v, 1), "G1", i + 1] for i, v in enumerate(g1)] + [[f(v, 1), "G2", i + 1] for i, v in enumerate(g2)])

# ------------------------------------------------------------------ mtcars
# 32 imaginary cars: weight and power both lower the fuel economy; the A1 cars
# are lighter. One-decimal mpg gives ties.
r = rng("cars")
am = np.array(["A0"] * 19 + ["A1"] * 13); r.shuffle(am)
cyl = np.where(am == "A1", r.choice([4, 6, 8], 32, p=[0.6, 0.25, 0.15]), r.choice([4, 6, 8], 32, p=[0.15, 0.25, 0.6]))
base_wt = {4: 2.6, 6: 3.3, 8: 4.1}; base_hp = {4: 70, 6: 110, 8: 170}
wt = np.array([base_wt[c] for c in cyl]) + r.normal(0, 0.35, 32) - 0.3 * (am == "A1")
hp = np.array([base_hp[c] for c in cyl]) + r.normal(0, 28, 32)
mpg = 44.0 - 4.6 * wt - 0.04 * hp + r.normal(0, 2.6, 32)
disp = 38 * cyl + 18 * wt + r.normal(0, 25, 32)
drat = 4.4 - 0.3 * wt + 0.25 * (am == "A1") + r.normal(0, 0.25, 32)
qsec = 19.8 - 0.012 * (hp - 120) + r.normal(0, 0.8, 32)
vs = ((cyl == 4) | ((cyl == 6) & (r.random(32) < 0.5))).astype(int)
gear = np.where(am == "A1", r.choice([4, 5], 32, p=[0.65, 0.35]), r.choice([3, 4], 32, p=[0.75, 0.25]))
carb = r.choice([1, 2, 3, 4, 6, 8], 32, p=[0.22, 0.32, 0.1, 0.3, 0.03, 0.03])
write("cars", ["car", "mpg", "cyl", "disp", "hp", "drat", "wt", "qsec", "vs", "am", "gear", "carb"],
      [["Car%02d" % (i + 1), f(mpg[i], 1), cyl[i], f(disp[i], 1), f(hp[i], 0), f(drat[i], 2), f(wt[i], 3),
        f(qsec[i], 2), vs[i], am[i], gear[i], carb[i]] for i in range(32)])

# ------------------------------------------------------------------ genderweight
# 20 F and 20 M weights far apart; three decimals, so no ties (exact p-values).
r = rng("two_groups_far_apart")
wf = r.normal(58, 6, 20); wm = r.normal(79, 7, 20)
write("two_groups_far_apart", ["id", "group", "weight"],
      [[i + 1, "F", f(v, 3)] for i, v in enumerate(wf)] + [[i + 21, "M", f(v, 3)] for i, v in enumerate(wm)])

# ------------------------------------------------------------------ mice2
# 10 mice weighed before and after; a large gain, no tied or zero differences.
r = rng("before_after")
before = r.normal(150, 10, 10); after = before + r.normal(120, 30, 10)
write("before_after", ["id", "before", "after"], [[i + 1, f(before[i], 1), f(after[i], 1)] for i in range(10)])
write("before_after_long", ["id", "time", "weight"],
      [[i + 1, "before", f(before[i], 1)] for i in range(10)] + [[i + 1, "after", f(after[i], 1)] for i in range(10)])

# ------------------------------------------------------------------ plantgrowth
# three groups of 10; a moderate effect (trt2 highest, trt1 lowest), roughly normal.
r = rng("three_groups")
pg = {"ctrl": r.normal(6.2, 0.5, 10), "trt1": r.normal(5.7, 0.65, 10), "trt2": r.normal(6.7, 0.45, 10)}
write("three_groups", ["weight", "group"], [[f(v, 2), k] for k in pg for v in pg[k]])

# ------------------------------------------------------------------ chickwts
# six feeds, unequal sizes, large differences (some Tukey p-values far below 1e-6); integers.
r = rng("six_unequal_groups")
feeds = [("horsebean", 10, 410, 50), ("linseed", 12, 470, 60), ("soybean", 14, 520, 55),
         ("sunflower", 12, 600, 50), ("meatmeal", 11, 545, 70), ("casein", 12, 580, 65)]
write("six_unequal_groups", ["weight", "feed"], [[f(v, 0), name] for name, n, m, s in feeds for v in r.normal(m, s, n)])

# ------------------------------------------------------------------ insectsprays
# six sprays of 12 counts: B, D, E high, A, C, F low; Poisson counts, so the
# variances differ with the means, and there are many ties.
r = rng("six_count_groups")
lam = {"A": 1.6, "B": 10.0, "C": 3.6, "D": 9.0, "E": 11.5, "F": 2.6}
write("six_count_groups", ["count", "spray"], [[int(v), s] for s in lam for v in r.poisson(lam[s], 12)])

# ------------------------------------------------------------------ toothgrowth
# supp x dose, 10 per cell; dose raises len, OJ beats VC at the low doses only (an interaction).
r = rng("two_factors_interaction")
means = {("VC", "D0.5"): 10.0, ("VC", "D1"): 14.0, ("VC", "D2"): 21.0,
         ("OJ", "D0.5"): 15.0, ("OJ", "D1"): 19.0, ("OJ", "D2"): 21.5}
rows = []
for supp in ["VC", "OJ"]:
    for dose in ["D0.5", "D1", "D2"]:
        sd = 2.4 if supp == "VC" else 3.4
        rows += [[f(v, 1), supp, dose] for v in r.normal(means[(supp, dose)], sd, 10)]
write("two_factors_interaction", ["len", "supp", "dose"], rows)

# ------------------------------------------------------------------ warpbreaks
# wool x tension, 9 per cell; tension matters, and its effect differs by wool.
r = rng("two_factors_counts")
means = {("A", "L"): 36, ("A", "M"): 30, ("A", "H"): 21, ("B", "L"): 25, ("B", "M"): 31, ("B", "H"): 22}
rows = []
for wool in ["A", "B"]:
    for t in ["L", "M", "H"]:
        rows += [[max(5, int(round(v))), wool, t] for v in r.normal(means[(wool, t)], 7, 9)]
write("two_factors_counts", ["breaks", "wool", "tension"], rows)

# ------------------------------------------------------------------ jobsatisfaction
# gender x education_level, unbalanced (9, 9, 10 men; 10, 10, 10 women); a
# strong education effect, no gender effect, and an interaction.
r = rng("two_factors_unbalanced")
cells = [("male", "school", 9, 4.1), ("male", "college", 9, 5.9), ("male", "university", 10, 7.2),
         ("female", "school", 10, 4.6), ("female", "college", 10, 5.5), ("female", "university", 10, 7.9)]
rows = []; i = 1
for gender, edu, n, m in cells:
    for v in r.normal(m, 0.7, n):
        rows.append([i, gender, edu, f(v, 2)]); i += 1
write("two_factors_unbalanced", ["id", "gender", "education_level", "score"], rows)

# ------------------------------------------------------------------ anova3_unbalanced
# Sex x Risk x Drug, unbalanced cells (5 to 7), one missing Cholesterol. Risk
# has a clear effect, Sex a small one, Drug and the interactions little.
r = rng("three_factors_unbalanced")
cells = [("M", "Low", "A", 6), ("M", "Low", "B", 6), ("M", "Low", "C", 5), ("M", "High", "A", 5),
         ("M", "High", "B", 6), ("M", "High", "C", 5), ("F", "Low", "A", 7), ("F", "Low", "B", 7),
         ("F", "Low", "C", 7), ("F", "High", "A", 5), ("F", "High", "B", 6), ("F", "High", "C", 6)]
rows = []
for sex, risk, drug, n in cells:
    m = 4.6 + 0.9 * (risk == "High") + 0.3 * (sex == "M") + {"A": 0.0, "B": 0.15, "C": -0.1}[drug] \
        + 0.25 * ((sex == "F") & (drug == "C"))
    rows += [[sex, risk, drug, f(v, 2)] for v in r.normal(m, 0.85, n)]
rows[int(r.integers(len(rows)))][3] = ""
write("three_factors_unbalanced", ["Sex", "Risk", "Drug", "Cholesterol"], rows)

# ------------------------------------------------------------------ selfesteem
# 10 people at t1, t2, t3; the score rises, and its spread grows over time
# (unequal variances of the differences, for the sphericity check).
r = rng("three_times")
person = r.normal(0, 0.7, 10)
sc = {t: person * k + m + r.normal(0, s, 10)
      for t, m, s, k in [("t1", 5.5, 0.5, 1.0), ("t2", 6.4, 0.8, 1.0), ("t3", 8.6, 1.4, 1.6)]}
write("three_times", ["id", "time", "score"], [[i + 1, t, f(sc[t][i], 2)] for t in sc for i in range(10)])

# ------------------------------------------------------------------ rm_anova
# 93 subjects rate their desire to kill an insect (0 to 10 by halves) in four
# within cells: Disgustingness x Frighteningness. Both matter, the interaction
# little. Five subjects have one missing rating (they are dropped, 88 left);
# Gender, Region and Education (not analysed) have missing values too.
r = rng("two_within_missing")
ns = 93
gender = r.choice(["Female", "Male"], ns, p=[0.65, 0.35]).astype(object)
region = r.choice(["North", "Europe", "Other", "South", "Austral"], ns, p=[0.8, 0.1, 0.05, 0.03, 0.02]).astype(object)
edu = r.choice(["some", "less", "high", "college", "advance", "partial"], ns, p=[0.45, 0.25, 0.15, 0.07, 0.04, 0.04]).astype(object)
gender[r.choice(ns, 1, replace=False)] = None
region[r.choice(ns, 1, replace=False)] = None
edu[r.choice(ns, 2, replace=False)] = None
person = r.normal(0, 1.8, ns)
cellsdf = [("High", "High", 6.2), ("High", "Low", 4.4), ("Low", "High", 5.5), ("Low", "Low", 3.6)]
vals = np.array([[np.clip(np.round(2 * (person[s] + m + r.normal(0, 1.4))) / 2, 0, 10) for _, _, m in cellsdf]
                 for s in range(ns)], dtype=object)
for s in r.choice(ns, 5, replace=False):
    vals[s, int(r.integers(4))] = None
rows = []
for s in range(ns):
    for c, (d, fr, _) in enumerate(cellsdf):
        rows.append([s + 1, gender[s] or "", region[s] or "", edu[s] or "", g(vals[s, c]), d, fr])
write("two_within_missing", ["Subject", "Gender", "Region", "Education", "DesireToKill", "Disgustingness", "Frighteningness"], rows)
# the long forms the tests read (as the earlier make_derived.py made them)
missing = {row[0] for row in rows if row[4] == ""}
complete = [row for row in rows if row[0] not in missing]
write("two_within", ["Subject", "Disgustingness", "Frighteningness", "DesireToKill"],
      [[row[0], row[5], row[6], row[4]] for row in complete])
sums = {}
for row in complete:
    sums.setdefault((row[0], row[5]), []).append(float(row[4]))
write("one_within_two_levels", ["Subject", "Disgustingness", "DesireToKill"],
      [[s, d, repr(sum(v) / len(v))] for (s, d), v in sums.items()])

# ------------------------------------------------------------------ rm_anova_wide
# 9 people at four times (Before, 1 week, 2 week, 3 week); the score rises; one decimal (ties).
r = rng("four_times_wide")
person = r.normal(0, 0.6, 9)
times = [("Before", 5.0, 0.45), ("1 week", 5.3, 1.1), ("2 week", 6.4, 0.8), ("3 week", 6.6, 0.7)]
w = {t: person + m + r.normal(0, s, 9) for t, m, s in times}
write("four_times_wide", [t for t, _, _ in times], [[f(w[t][i], 1) for t, _, _ in times] for i in range(9)])
write("four_times", ["id", "time", "score"], [[i + 1, t, f(w[t][i], 1)] for t, _, _ in times for i in range(9)])

# ------------------------------------------------------------------ anxiety
# 45 people in three exercise groups (15 each) at t1, t2, t3: the score falls
# over time, fastest in grp3 (a strong group x time interaction).
r = rng("mixed_three_groups")
person = r.normal(0, 1.5, 45)
gm = {"grp1": (14.5, 14.3, 14.4), "grp2": (14.6, 13.8, 13.1), "grp3": (14.8, 13.0, 11.2)}
grp = ["grp1"] * 15 + ["grp2"] * 15 + ["grp3"] * 15
rows = []
for k, t in enumerate(["t1", "t2", "t3"]):
    for i in range(45):
        rows.append([i + 1, grp[i], t, f(person[i] + gm[grp[i]][k] + r.normal(0, 0.55), 1)])
write("mixed_three_groups", ["id", "group", "time", "score"], rows)

# ------------------------------------------------------------------ mixed_anova_unbalanced
# 26 subjects in three unbalanced groups (Control 7, Therapy 9, Meditation 10) at T0 to T3; small effects.
r = rng("mixed_unbalanced")
subjects = [(s, "Control") for s in [0, 1, 5, 6, 7, 8, 9]] + [(s, "Therapy") for s in range(10, 19)] + \
           [(s, "Meditation") for s in range(20, 30)]
person = r.normal(0, 0.8, len(subjects))
gm = {"Control": (8.0, 8.1, 7.9, 8.0), "Therapy": (8.0, 8.2, 8.5, 8.6), "Meditation": (8.1, 8.5, 8.8, 9.2)}
rows = []
for k, t in enumerate(["T0", "T1", "T2", "T3"]):
    for j, (s, grp_) in enumerate(subjects):
        rows.append([f(person[j] + gm[grp_][k] + r.normal(0, 1.0), 2), t, grp_, s])
write("mixed_unbalanced", ["Scores", "Time", "Group", "Subject"], rows)

# ------------------------------------------------------------------ performance
# 60 people, gender x stress between (10 per cell), t1 and t2 within; stress
# lowers the score, and its change over time differs by gender and stress.
r = rng("two_between_one_within")
layout = [("male", "low"), ("male", "moderate"), ("male", "high"), ("female", "low"), ("female", "moderate"), ("female", "high")]
cm = {("male", "low"): (7.7, 7.9), ("male", "moderate"): (7.4, 7.2), ("male", "high"): (6.9, 6.6),
      ("female", "low"): (7.8, 7.5), ("female", "moderate"): (7.3, 7.6), ("female", "high"): (6.6, 6.9)}
who = [c for c in layout for _ in range(10)]
person = r.normal(0, 0.35, 60)
rows = []
for k, t in enumerate(["t1", "t2"]):
    for i in range(60):
        rows.append([i + 1, who[i][0], who[i][1], t, f(person[i] + cm[who[i]][k] + r.normal(0, 0.3), 2)])
write("two_between_one_within", ["id", "gender", "stress", "time", "score"], rows)

# ------------------------------------------------------------------ obk_long
# 16 subjects, treatment (control 5, A 4, B 7) and gender between, phase
# (pre, post, fup) and hour (h1 to h5) within; integer values. Treatment
# helps after the pre phase, values peak mid-session, and the hours' spread
# differs (for the sphericity checks of hour and phase:hour).
r = rng("two_between_two_within")
subj = [("control", "M")] * 3 + [("control", "F")] * 2 + [("A", "M")] * 2 + [("A", "F")] * 2 + \
       [("B", "M")] * 3 + [("B", "F")] * 4
ages = r.normal(31, 5, 16).round()
age = ages - ages.mean()
person = r.normal(0, 1.2, 16)
gain = {"control": (0, 0.3, 0.2), "A": (0, 1.8, 2.4), "B": (0, 2.6, 3.3)}
hours = (0.0, 0.8, 1.6, 1.0, 0.2)
hsd = (0.6, 0.9, 1.3, 1.0, 0.7)
rows = []
for i, (tr, sex) in enumerate(subj):
    for k, ph in enumerate(["pre", "post", "fup"]):
        for h in range(5):
            v = 3.8 + person[i] + 0.5 * (sex == "F") + gain[tr][k] + hours[h] + r.normal(0, hsd[h])
            rows.append([i + 1, tr, sex, f(age[i], 2), ph, "h%d" % (h + 1), int(np.clip(np.round(v), 1, 10))])
write("two_between_two_within", ["id", "treatment", "gender", "age", "phase", "hour", "value"], rows)

# ------------------------------------------------------------------ weightloss
# 24 people, exercises between (no 1 to 12, yes 13 to 24), diet and time within;
# exercise lowers the score over time, more so with the diet (a three-way interaction).
r = rng("one_between_two_within")
person = r.normal(0, 0.9, 24)
cm = {("no", "no"): (20.0, 20.1, 19.9), ("yes", "no"): (20.1, 20.0, 20.3),
      ("no", "yes"): (20.0, 21.6, 23.3), ("yes", "yes"): (20.2, 23.2, 25.9)}
tsd = (0.9, 1.1, 1.5)
rows = []
for k, t in enumerate(["t1", "t2", "t3"]):
    for diet in ["no", "yes"]:
        for ex in ["no", "yes"]:
            ids = range(0, 12) if ex == "no" else range(12, 24)
            for i in ids:
                rows.append([i + 1, diet, ex, t, f(person[i] + cm[(diet, ex)][k] + r.normal(0, tsd[k]), 2)])
write("one_between_two_within", ["id", "diet", "exercises", "time", "score"], rows)

# ------------------------------------------------------------------ iris
# three imaginary species of 50 flowers, four correlated measurements each,
# with different means and different covariance matrices (Box's M significant).
r = rng("three_groups_four_measures")
spec = {
    "setosa": ([4.7, 3.2, 1.8, 0.4], [0.30, 0.32, 0.16, 0.10], 0.55),
    "versicolor": ([5.5, 2.6, 3.7, 1.1], [0.42, 0.28, 0.40, 0.18], 0.6),
    "virginica": ([6.4, 2.9, 5.1, 1.8], [0.60, 0.30, 0.52, 0.27], 0.45),
}
rows = []
for name, (m, s, rho) in spec.items():
    C = np.full((4, 4), rho); np.fill_diagonal(C, 1.0)
    C[1, 2] = C[2, 1] = C[1, 3] = C[3, 1] = rho / 2
    X = r.multivariate_normal(m, np.outer(s, s) * C, 50)
    rows += [[f(max(0.1, v), 1) for v in x] + [name] for x in X]
write("three_groups_four_measures", ["Sepal.Length", "Sepal.Width", "Petal.Length", "Petal.Width", "Species"], rows)

# ------------------------------------------------------------------ multivariate
# Drug and Placebo, 18 each: Fever, Pressure and Aches, somewhat lower under Drug,
# with the same covariance in both (Box's M not significant).
r = rng("two_groups_three_measures")
C = np.array([[0.8 ** 2, 0.8 * 6 * 0.3, 0.8 * 3 * 0.2], [0.8 * 6 * 0.3, 36, 6 * 3 * 0.3], [0.8 * 3 * 0.2, 6 * 3 * 0.3, 9]])
rows = []
for cond, m in [("Drug", [37.6, 68, 9]), ("Placebo", [38.2, 72, 11])]:
    for x in r.multivariate_normal(m, C, 18):
        rows.append([cond, f(x[0], 1), f(x[1], 0), f(x[2], 0)])
write("two_groups_three_measures", ["Condition", "Fever", "Pressure", "Aches"], rows)

# ------------------------------------------------------------------ faithful
# 272 imaginary eruptions of two kinds, short and long: waiting time is
# bimodal (not normal) and strongly related to eruption length.
r = rng("bimodal_pairs")
short = r.random(272) < 0.45
er = np.where(short, r.normal(2.5, 0.3, 272), r.normal(4.6, 0.4, 272))
wa = np.where(short, 62 + 4 * (er - 2.5) + r.normal(0, 5.5, 272), 88 + 5 * (er - 4.6) + r.normal(0, 5.5, 272))
write("bimodal_pairs", ["eruptions", "waiting"], [[f(er[i], 3), f(wa[i], 0)] for i in range(272)])

# ------------------------------------------------------------------ airquality
# 153 imaginary summer days (months 5 to 9): ozone rises with temperature and
# falls with wind, right-skewed; 37 Ozone and 7 Solar.R values missing.
r = rng("skewed_with_missing")
days = [(m, d) for m, n in [(5, 31), (6, 30), (7, 31), (8, 31), (9, 30)] for d in range(1, n + 1)]
N = len(days)
season = np.array([np.sin(np.pi * (k + 10) / (N + 20)) for k in range(N)])
temp = np.round(62 + 22 * season + r.normal(0, 5.5, N))
wind = np.clip(r.gamma(6, 1.65, N) - 0.15 * (temp - 75), 1.5, None)
solar = np.clip(np.round(r.normal(190, 85, N)), 7, 335)
ozone = np.clip(np.round(np.exp(3.3 + 0.055 * (temp - 77) - 0.04 * (wind - 10) + r.normal(0, 0.45, N))), 1, None)
oz = ozone.astype(object); oz[r.choice(N, 37, replace=False)] = None
so = solar.astype(object); so[r.choice(N, 7, replace=False)] = None
write("skewed_with_missing", ["Ozone", "Solar.R", "Wind", "Temp", "Month", "Day"],
      [[f(oz[i], 0) if oz[i] is not None else "", f(so[i], 0) if so[i] is not None else "", f(wind[i], 1),
        f(temp[i], 0), days[i][0], days[i][1]] for i in range(N)])

# ------------------------------------------------------------------ swiss
# 47 imaginary provinces: fertility and five social measures; Catholic is
# bimodal, education and examination go together.
r = rng("five_predictors")
n = 47
agri = np.clip(r.normal(52, 22, n), 1.5, 90)
edu = np.clip(np.round(np.exp(r.normal(2.2, 0.6, n)) - 0.04 * (agri - 50)), 1, 55)
exam = np.clip(np.round(6 + 0.6 * edu - 0.08 * (agri - 50) + r.normal(0, 4, n)), 2, 40)
cath = np.where(r.random(n) < 0.55, r.uniform(2, 15, n), r.uniform(85, 100, n))
im = r.normal(19.5, 2.8, n)
fert = 64 - 0.15 * agri - 0.3 * exam - 0.75 * edu + 0.09 * cath + 1.1 * (im - 19.5) + r.normal(0, 6.5, n) + 15
write("five_predictors", ["province", "Fertility", "Agriculture", "Examination", "Education", "Catholic", "Infant.Mortality"],
      [["Province%02d" % (i + 1), f(fert[i], 1), f(agri[i], 1), f(exam[i], 0), f(edu[i], 0), f(cath[i], 2), f(im[i], 1)]
       for i in range(n)])

# ------------------------------------------------------------------ longley
# 16 imaginary years of economic series that all trend together, so the
# regression on six of them is badly conditioned (strong collinearity).
r = rng("collinear_series")
t = np.arange(16)
defl = 92 + 2.1 * t + r.normal(0, 0.9, 16)
gnp = 260 + 17 * t + 0.4 * t ** 2 + r.normal(0, 5, 16)
unemp = 320 + 9 * t + r.normal(0, 70, 16)
armed = 240 + 7 * t + r.normal(0, 45, 16) + 80 * ((t >= 4) & (t <= 7))
pop = 108 + 1.7 * t + r.normal(0, 0.25, 16)
emp = 58 + 0.031 * gnp - 0.012 * unemp - 0.006 * armed + 0.05 * (pop - 120) + r.normal(0, 0.3, 16)
write("collinear_series", ["GNP.deflator", "GNP", "Unemployed", "Armed.Forces", "Population", "Year", "Employed"],
      [[f(defl[i], 1), f(gnp[i], 3), f(unemp[i], 1), f(armed[i], 1), f(pop[i], 3), 2001 + i, f(emp[i], 3)] for i in range(16)])

# ------------------------------------------------------------------ usarrests
# 50 imaginary regions: three crime rates driven by one shared factor, and an
# urban percentage that relates mostly to one of them.
r = rng("one_dominant_component")
n = 50
crime = r.normal(0, 1, n)
urban = np.clip(np.round(55 + 15 * r.normal(0, 1, n)), 20, 95)
murder = np.clip(11 + 3.8 * crime + r.normal(0, 1.8, n), 0.8, None)
assault = np.clip(np.round(230 + 70 * crime + r.normal(0, 35, n)), 40, None)
rape = np.clip(30 + 7 * crime + 0.25 * (urban - 55) + r.normal(0, 4, n), 6, None)
write("one_dominant_component", ["state", "Murder", "Assault", "UrbanPop", "Rape"],
      [["Region%02d" % (i + 1), f(murder[i], 1), f(assault[i], 0), f(urban[i], 0), f(rape[i], 1)] for i in range(n)])

# ------------------------------------------------------------------ haireyecolor
# 592 imaginary students: hair and eye colour strongly associated (blond with
# blue), sex weakly associated with hair colour.
r = rng("three_category_counts")
hairs = ["Black", "Blond", "Brown", "Red"]; eyes = ["Blue", "Brown", "Green", "Hazel"]
ph = [0.3, 0.25, 0.3, 0.15]
pe = {"Black": [0.15, 0.5, 0.1, 0.25], "Blond": [0.6, 0.1, 0.2, 0.1],
      "Brown": [0.25, 0.35, 0.15, 0.25], "Red": [0.2, 0.25, 0.3, 0.25]}
pf = {"Black": 0.42, "Blond": 0.58, "Brown": 0.5, "Red": 0.5}
rows = []
for _ in range(592):
    h = hairs[r.choice(4, p=ph)]
    rows.append([h, eyes[r.choice(4, p=pe[h])], "Female" if r.random() < pf[h] else "Male"])
rows.sort()
write("three_category_counts", ["Hair", "Eye", "Sex"], rows)

# ------------------------------------------------------------------ survey
# 237 imaginary students. Exercise and smoking independent (a small table with
# several expected counts below 5); most never smoke. Missing: Sex 1, Wr.Hnd 1,
# NW.Hnd 1, W.Hnd 1, Pulse 45, Clap 1, Smoke 1, Height and M.I 28 (the same rows).
r = rng("small_expected_counts")
n = 237
sex = r.choice(["Female", "Male"], n).astype(object)
wr = np.where(sex == "Male", r.normal(19.6, 1.5, n), r.normal(17.6, 1.4, n))
nw = wr + r.normal(-0.1, 0.7, n)
whnd = r.choice(["Right", "Left"], n, p=[0.91, 0.09]).astype(object)
fold = r.choice(["R on L", "L on R", "Neither"], n, p=[0.5, 0.42, 0.08]).astype(object)
pulse = np.round(r.normal(73, 11, n)).astype(object)
clap = r.choice(["Right", "Neither", "Left"], n, p=[0.62, 0.22, 0.16]).astype(object)
exer = r.choice(["Freq", "Some", "None"], n, p=[0.4, 0.45, 0.15]).astype(object)
smoke = r.choice(["Never", "Occas", "Regul", "Heavy"], n, p=[0.74, 0.1, 0.1, 0.06]).astype(object)
height = np.where(sex == "Male", r.normal(178, 7.5, n), r.normal(166, 6.5, n)).astype(object)
mi = r.choice(["Metric", "Imperial"], n, p=[0.67, 0.33]).astype(object)
age = (16.75 + r.gamma(1.4, 3.0, n)).astype(object)
wr = wr.astype(object); nw = nw.astype(object)
for col, k in [(sex, 1), (wr, 1), (nw, 1), (whnd, 1), (pulse, 45), (clap, 1), (smoke, 1)]:
    col[r.choice(n, k, replace=False)] = None
hidx = r.choice(n, 28, replace=False); height[hidx] = None; mi[hidx] = None


def t_(v, d=None):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return ""
    return v if d is None else f(v, d)


write("small_expected_counts", ["Sex", "Wr.Hnd", "NW.Hnd", "W.Hnd", "Fold", "Pulse", "Clap", "Exer", "Smoke", "Height", "M.I", "Age"],
      [[t_(sex[i]), t_(wr[i], 1), t_(nw[i], 1), t_(whnd[i]), fold[i], t_(pulse[i], 0), t_(clap[i]), exer[i],
        t_(smoke[i]), t_(height[i], 2), t_(mi[i]), f(age[i], 3)] for i in range(n)])

# ------------------------------------------------------------------ chi2_independence
# 303 imaginary patients, 14 attributes coded as integers; target depends on sex.
r = rng("two_by_two_table")
n = 303
sx = (r.random(n) < 0.66).astype(int)
target = (r.random(n) < np.where(sx == 1, 0.44, 0.74)).astype(int)
age = np.round(r.normal(54, 9, n)).clip(29, 77)
cols = {
    "age": age, "sex": sx, "cp": r.choice(4, n, p=[0.46, 0.17, 0.29, 0.08]),
    "trestbps": np.round(r.normal(131, 17, n)).clip(94, 200), "chol": np.round(r.normal(245, 50, n)).clip(126, 560),
    "fbs": (r.random(n) < 0.15).astype(int), "restecg": r.choice(3, n, p=[0.49, 0.49, 0.02]),
    "thalach": np.round(r.normal(150, 22, n) + 12 * target).clip(71, 202), "exang": (r.random(n) < np.where(target == 1, 0.15, 0.5)).astype(int),
    "oldpeak": np.round(np.clip(r.gamma(1.0, 1.0, n) * (1.4 - 0.6 * target), 0, 6.2), 1),
    "slope": r.choice(3, n, p=[0.07, 0.46, 0.47]), "ca": r.choice(5, n, p=[0.58, 0.21, 0.12, 0.07, 0.02]),
    "thal": r.choice(4, n, p=[0.01, 0.06, 0.55, 0.38]), "target": target,
}
names = ["age", "sex", "cp", "trestbps", "chol", "fbs", "restecg", "thalach", "exang", "oldpeak", "slope", "ca", "thal", "target"]
write("two_by_two_table", names, [[f(cols[c][i], 1) if c == "oldpeak" else int(cols[c][i]) for c in names] for i in range(n)])

# ------------------------------------------------------------------ chi2_mcnemar
# 80 imaginary subjects try two treatments, X and Y; Y succeeds far more often
# (many more X-no/Y-yes pairs than X-yes/Y-no).
r = rng("paired_yes_no")
X = r.random(80) < 0.3
Y = r.random(80) < np.where(X, 0.75, 0.55)
write("paired_yes_no", ["subject", "treatment_X", "treatment_Y"], [[i + 1, str(bool(X[i])), str(bool(Y[i]))] for i in range(80)])
write("paired_yes_no_long", ["subject", "treatment", "response"],
      [row for i in range(80) for row in ([i + 1, "X", str(bool(X[i]))], [i + 1, "Y", str(bool(Y[i]))])])

# ------------------------------------------------------------------ mcnemar_performance
# 1600 imaginary voters asked twice whether they approve; approval drops between surveys.
r = rng("paired_approval")
s1 = r.random(1600) < 0.58
s2 = r.random(1600) < np.where(s1, 0.85, 0.12)
lab = lambda b: "Approve" if b else "Disapprove"
write("paired_approval", ["id", "survey1", "survey2"], [[i + 1, lab(s1[i]), lab(s2[i])] for i in range(1600)])
write("paired_approval_long", ["id", "survey", "opinion"],
      [row for i in range(1600) for row in ([i + 1, "survey1", lab(s1[i])], [i + 1, "survey2", lab(s2[i])])])

# ------------------------------------------------------------------ cochran
# 20 imaginary subjects, energetic (1) or not (0) on three days; more often on Friday.
r = rng("three_days_yes_no")
pz = r.normal(0, 0.8, 20)
pday = {"Monday": -0.5, "Wednesday": 0.0, "Friday": 0.9}
write("three_days_yes_no", ["Subject", "Time", "Energetic"],
      [[i + 1, d, int(r.random() < 1 / (1 + np.exp(-(pz[i] + pday[d]))))] for d in pday for i in range(20)])

# ------------------------------------------------------------------ taskachievment
# 73 imaginary participants try three tasks of increasing difficulty: success (1) or failure (0).
r = rng("three_tasks_yes_no")
pz = r.normal(0, 0.9, 73)
ptask = {"Task1": 0.6, "Task2": -0.1, "Task3": -1.3}
write("three_tasks_yes_no", ["participant", "task", "success"],
      [[i + 1, t, int(r.random() < 1 / (1 + np.exp(-(pz[i] + ptask[t]))))] for t in ptask for i in range(73)])

print("wrote", len(SEEDS), "data sets and their long forms")
