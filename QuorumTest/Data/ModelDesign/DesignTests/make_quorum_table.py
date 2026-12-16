"""Writes expected_for_quorum.csv from expected.csv for DesignAgainstReferencesTest.

The same rows without the free-text note (whose commas and quotes the test
needn't parse): route,case,quantity,r,python,disagree, where disagree is 1
for the rows whose note starts "DISAGREEMENT:" and 0 otherwise. Empty r or
python cells stay empty. Run from this folder after references.py.
"""
import csv

with open("expected.csv", newline="") as f:
    rows = list(csv.DictReader(f))
for r in rows:
    for k in ("route", "case", "quantity"):
        assert "," not in r[k] and '"' not in r[k], r
with open("expected_for_quorum.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["route", "case", "quantity", "r", "python", "disagree"])
    for r in rows:
        w.writerow([r["route"], r["case"], r["quantity"], r["r"], r["python"],
                    1 if r["note"].startswith("DISAGREEMENT:") else 0])
    r_rank = {(x["route"], x["case"], x["quantity"]): x["value"] for x in csv.DictReader(open("r_rank_values.csv", newline=""))}
    py_rank = {(x["route"], x["case"], x["quantity"]): x["value"] for x in csv.DictReader(open("py_rank_values.csv", newline=""))}
    assert r_rank.keys() == py_rank.keys()
    for key in r_rank:
        a, b = float(r_rank[key]), float(py_rank[key])
        assert abs(a - b) <= 1e-9 * max(abs(b), 1e-300), (key, a, b)
        w.writerow(list(key) + [r_rank[key], py_rank[key], 0])
print(len(rows) + len(r_rank), "rows")
