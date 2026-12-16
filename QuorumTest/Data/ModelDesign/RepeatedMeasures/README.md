# Made-up repeated measures data

**Every file here is made up.** `make_data.R` draws each value from R's
random generator, `set.seed(61210)`, with effects chosen in the script;
nothing is copied, transformed or derived from a published data set. The
files are named for their designs, not after any published data set; they
keep the columns, quoting and layout of the published files
RepeatedAncovaTest used to read (`ComputeShaders' Compute/References/RepeatedMeasures`: datarium's
`anxiety` and `weightloss`, afex's `obk.long`), so the test changed only
its paths and expected numbers. Rerunning `make_data.R` (R 4.6.2) writes the
same files.

Every subject gets a level of their own (a random intercept) and a trend
over time of their own (a random slope), so the variances of the
differences between times are unequal and the sphericity corrections have
something to correct.

| File | Columns and layout | Built to show |
|---|---|---|
| `one_between_one_within_long.csv` | id (1 to 45), group (grp1, grp2, grp3; 15 subjects each, between), time (t1, t2, t3, within), score (one decimal); one row per measurement, by time and then id | A mixed design with one factor each way: every group starts near 18; grp1 stays level, grp2 falls 1 point a time and grp3 2, so group, time and group × time are all significant. Mauchly's test is not significant (p = .060); the epsilons are 0.886 and 0.922. |
| `one_between_two_within_long.csv` | id (1 to 24), diet (no, yes, within), exercises (no for ids 1 to 12, yes for 13 to 24, between), time (t1, t2, t3, within), score (two decimals); by time, diet and id | One factor between and two within: weight lost grows over time with exercise and hardly without; the diet adds to it only with exercise, most at t3. Sphericity is clearly violated for time (Mauchly's W 0.308, p < .001; Greenhouse-Geisser ε 0.591), and not for diet × time. |
| `two_between_two_within_long.csv` | id (1 to 16), treatment (control 5, A 4, B 7), gender (M, F), age, phase (pre, post, fup), hour (1 to 5), value (whole numbers, 1 to 10); 15 rows a subject, by id, phase and hour | Two factors between, unbalanced (cells of 2 to 4 subjects, as in obk.long), and two within, so Type II and Type III differ. Values rise after treatment A and B (phase and treatment × phase significant) and peak at hour 3 (hour significant). For the phase × hour stratum car's Huynh-Feldt epsilon is above 1 (1.097, and 1.165 with age), so the test checks the cap at 1. age is whole years drawn from 18 to 34, centered on the 16 subjects' mean; older subjects score higher (age significant in the repeated measures ANCOVA, p = .026). The script also gives older subjects a small extra gain after pre, which this draw does not detect (age × phase p = .41). |

## Reference values

- `quorum_test_values.R` (R 4.6.2, afex 1.5.1, car 3.1.5), adapted from
  `ComputeShaders' Compute/References/RepeatedMeasures/quorum_test_values.R`, fits each design
  with `aov_car(..., type = 2)` and prints F, p, generalized eta squared
  (nothing observed), Mauchly's W with R's p and the p that uses the number
  of contrasts throughout (what Quorum computes), and the
  Greenhouse-Geisser and Huynh-Feldt epsilons and p-values, to 15
  significant figures. It also prints each route's lines as
  RepeatedAncovaTest writes them (Huynh-Feldt epsilon capped at 1). Run
  from this folder: `Rscript quorum_test_values.R`.
- `rm_ancova_check.py`, adapted from
  `ComputeShaders' Compute/References/RepeatedMeasures/rm_ancova_check.py`, recomputes the
  repeated measures ANCOVA (`two_between_two_within_long.csv` with age) in NumPy by the
  multivariate approach, sharing no code with afex or car. Its Type II F
  and p agree with `quorum_test_values.R` to about 14 significant figures.
  Run: `python3 rm_ancova_check.py`.
