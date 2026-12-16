# Made-up data sets for the statistics design tests

**Every file in this folder is made up.** `make_data.py` generated every
value from numpy's seeded random generator (`numpy.random.default_rng`,
seed 20261210 plus the file's number in `SEEDS`), from distributions chosen
for each file. No value is copied from, transformed from or derived from any
published data set, and no mean, spread or count was taken from one. Made
2026-12-10.

Each file is named for what it is built to show, not after any published
data set (renamed 2026-12-11). Each keeps the columns, column types and
design of the file that DesignAgainstReferencesTest, ApaSummaryTest and
ResultSequenceTest read before (level names, group sizes, the subject and
time layout, and where values are missing), so the tests changed only their
paths and expected numbers. Identifier columns that held real names now hold
neutral ones (`Car01`, `Province01`, `Region01`); `collinear_series.csv`'s
`Year` runs 2001 to 2016.

Rebuild, in this folder:

```
python3 make_data.py
```

It is deterministic: the same files every run. (`MADEUP_SEEDS='{"paired_two_conditions": 7}'`
overrides seeds, which is how the seeds below were searched for; see
"Seeds".) The reference values computed from these files are in
`../DesignTests`.

Conventions, as before: the first line is the header; missing values are
empty cells; factors are text, with level names that would read as numbers
prefixed by a letter (D0.5, A0, G1, h1); repeated designs are long, with a
subject id column. Numbers are rounded to a sensible number of decimals for
their column.

## What each file is built to show

| File | Rows | Layout | Built to show |
|---|---|---|---|
| `paired_two_conditions.csv` | 20 | extra (1 decimal), group G1/G2, ID 1 to 10 in both groups | The same 10 people under G1 and G2, G2 higher: the paired test is clearly significant (p = .0002) but the two-group tests are not (Welch p = .069), so ApaSummaryTest's "did not differ significantly" and "significantly higher than 0.00" both hold. Ties in the values and in the paired differences (tie-corrected Wilcoxon and Mann-Whitney), one value of exactly 0 (dropped by the one-sample Wilcoxon test), roughly normal groups with similar spreads (Shapiro-Wilk and Levene don't reject). No missing data. |
| `cars.csv` | 32 | car (Car01 to Car32), mpg, cyl, disp, hp, drat, wt, qsec, vs, am (A0 19, A1 13), gear, carb | Imaginary cars: weight and power both lower mpg (regression on wt and hp, both p < .01; Pearson r = -.86); A1 cars lighter (two-sample tests and a two-group MANOVA on mpg, hp). One-decimal mpg gives ties (Spearman, Wilcoxon, Mann-Whitney); mpg roughly normal. |
| `two_groups_far_apart.csv` | 40 | id, group F/M (20 each), weight (3 decimals) | Two groups far apart; three decimals, so no ties in the values or in their distances from 75 (exact Wilcoxon and Mann-Whitney p-values). |
| `before_after.csv`, `before_after_long.csv` | 10, 20 | id, before, after (1 decimal); long: id, time (before, after), weight | A large gain with no tied or zero differences (exact signed-rank p). |
| `three_groups.csv` | 30 | weight (2 decimals), group ctrl/trt1/trt2 (10 each) | A moderate effect (ANOVA p = .006, trt2 highest, trt1 lowest) with roughly normal groups of similar spread (Levene p = .54), so the one-way ANOVA, Tukey, Games-Howell and pairwise t-tests all apply. |
| `six_unequal_groups.csv` | 71 | weight (integer), feed (horsebean 10, linseed 12, soybean 14, sunflower 12, meatmeal 11, casein 12) | Unequal group sizes and large differences: several Tukey p-values far below 1e-6 (where R's ptukey loses relative accuracy), similar spreads (Levene p = .46); a few ties. |
| `six_count_groups.csv` | 72 | count (integer), spray A to F (12 each) | Poisson counts, B, D, E high and A, C, F low: variances grow with the means (Levene p = .01, for Welch and Games-Howell), many ties (Kruskal-Wallis, Dunn, Nemenyi, Conover). |
| `two_factors_interaction.csv` | 60 | len (1 decimal), supp VC/OJ, dose D0.5/D1/D2 (10 per cell) | Dose raises len; OJ beats VC at the two low doses only: a significant supp x dose interaction (p = .003). VC's values are not normal by Shapiro-Wilk (p = .01), OJ's are. 54 residual df for the whole-model F. |
| `two_factors_counts.csv` | 54 | breaks (integer), wool A/B, tension L/M/H (9 per cell) | Tension matters and its effect differs by wool: a significant interaction. |
| `two_factors_unbalanced.csv` | 58 | id, gender, education_level, score (2 decimals); unbalanced cells (men 9, 9, 10; women 10, 10, 10) | An unbalanced two-way design (Type II sums of squares differ from Type I): a strong education effect, no gender effect, a significant interaction. |
| `three_factors_unbalanced.csv` | 71 | Sex, Risk, Drug, Cholesterol (2 decimals); cells of 5 to 7 | An unbalanced three-way design with **one** missing Cholesterol (one row is dropped): Risk significant (p = .0008), the rest small. (The earlier file had two missing; DeclaredTermsTest's description, "one row has no Cholesterol", asks for one.) |
| `three_times.csv` | 30 | id 1 to 10, time t1/t2/t3, score (2 decimals) | The score rises over time and its spread grows, so sphericity is rejected (Mauchly p = .035); repeated ANOVA and Friedman both significant. |
| `two_within_missing.csv` | 372 | Subject 1 to 93, Gender, Region, Education, DesireToKill (0 to 10 by halves), Disgustingness and Frighteningness (High/Low) | Two 2-level within factors, both significant, the interaction not. Five subjects have one missing rating (they are dropped, 88 left). Gender (1 subject), Region (1) and Education (2) also have missing values; they are not analysed. |
| `two_within.csv`, `one_within_two_levels.csv` | 352, 176 | made from `two_within_missing.csv` as before: the 88 complete subjects; then each subject's mean over Frighteningness | The two-within and one-within (2 levels, a paired t-test) cases. |
| `four_times_wide.csv`, `four_times.csv` | 9, 36 | Before, 1 week, 2 week, 3 week (1 decimal); long: id, time, score | 9 people at four times, rising (p = .0004; Friedman p = .002); a 3-contrast term in a 4-cell design, where the two Mauchly p variants differ. |
| `mixed_three_groups.csv` | 135 | id 1 to 45, group grp1/grp2/grp3 (15 each, by id), time t1/t2/t3, score (1 decimal) | A mixed design: the score falls over time, fastest in grp3 (a strong group x time interaction). |
| `mixed_unbalanced.csv` | 104 | Scores (2 decimals), Time T0 to T3, Group, Subject (Control 7, Therapy 9, Meditation 10, the earlier subject numbers) | An unbalanced mixed design with small effects (nothing significant at .05). |
| `two_between_one_within.csv` | 120 | id 1 to 60, gender and stress between (10 per cell), time t1/t2 | Two between factors and a 2-level within factor: stress significant, and a significant gender x stress x time interaction. |
| `two_between_two_within.csv` | 240 | id 1 to 16 (treatment control 5, A 4, B 7; gender), age (centred, 2 decimals), phase pre/post/fup, hour h1 to h5, value (integer 1 to 10) | Two between and two within factors: treatment helps after pre (treatment x phase significant), values peak mid-session (hour significant), the hours' spreads differ. hour is a 4-contrast term in a 15-cell design (the two Mauchly p variants differ; Huynh-Feldt's epsilon is above 1, which the test caps). |
| `one_between_two_within.csv` | 144 | id 1 to 24 (exercises no 1 to 12, yes 13 to 24), diet and time within, score (2 decimals) | Exercise lowers the score over time, more with the diet; time's spread grows, so sphericity for time is rejected (Mauchly p = .024); diet:time is a second Mauchly case. |
| `three_groups_four_measures.csv` | 150 | four measurements (1 decimal), Species setosa/versicolor/virginica (50 each) | Three imaginary species with different means and different covariance matrices: Box's M strongly significant, a MANOVA with s = 2 (where R and statsmodels use different Hotelling-Lawley F approximations), a 4-variable PCA. |
| `two_groups_three_measures.csv` | 36 | Condition Drug/Placebo (18 each), Fever (1 decimal), Pressure, Aches (integers) | Two groups with the same covariance (Box's M p = .54) and somewhat different means: a MANOVA with s = 1. |
| `bimodal_pairs.csv` | 272 | eruptions (3 decimals), waiting (integer) | Two kinds of eruption, short and long: waiting is bimodal (Shapiro-Wilk p ≈ 1e-10) and strongly related to eruption length (r = .90); ties for Spearman. |
| `skewed_with_missing.csv` | 153 | Ozone, Solar.R, Wind (1 decimal), Temp, Month 5 to 9, Day | Imaginary summer days: right-skewed ozone that rises with temperature; 37 Ozone and 7 Solar.R values missing, so correlation uses 116 complete pairs. |
| `five_predictors.csv` | 47 | province (Province01 to 47), Fertility, Agriculture, Examination, Education, Catholic (bimodal), Infant.Mortality | A five-predictor regression (R² = .67) and a 6-variable PCA. |
| `collinear_series.csv` | 16 | GNP.deflator, GNP, Unemployed, Armed.Forces, Population, Year (2001 to 2016), Employed | Series that all trend together: a badly conditioned regression (variance inflation factors up to about 9000, condition number about 9e7). |
| `one_dominant_component.csv` | 50 | state (Region01 to 50), Murder, Assault, UrbanPop, Rape | Three rates driven by one shared factor and an urban percentage: a PCA with one dominant component. |
| `three_category_counts.csv` | 592 | Hair, Eye, Sex, one row per imaginary student | Hair and eye colour strongly associated (blond with blue); sex weakly related to hair; unequal eye proportions (goodness of fit). |
| `small_expected_counts.csv` | 237 | the 12 columns as before (Sex, hand spans, handedness, Fold, Pulse, Clap, Exer, Smoke, Height, M.I, Age) | Exercise and smoking independent (p = .65) in a 3 x 4 table with 4 of 12 expected counts below 5 (ApaSummaryTest's warning), every pair of Smoke rows with all columns non-empty; most never smoke (goodness of fit). Missing as before: Sex 1, Wr.Hnd 1, NW.Hnd 1, W.Hnd 1, Pulse 45, Clap 1, Smoke 1, Height and M.I 28 (the same rows). `Exer` has a level named `None`: read it as text. |
| `two_by_two_table.csv` | 303 | the 14 integer-coded columns as before (age to target) | target depends on sex (p ≈ 3e-7) in a 2 x 2 table (Yates rows). |
| `paired_yes_no.csv`, `paired_yes_no_long.csv` | 80, 160 | subject, treatment_X, treatment_Y (True/False); long: subject, treatment X/Y, response | Y succeeds much more often than X among the discordant pairs (McNemar p ≈ 4e-5). |
| `paired_approval.csv`, `paired_approval_long.csv` | 1600, 3200 | id, survey1, survey2 (Approve/Disapprove); long: id, survey, opinion | Approval falls between two surveys (McNemar p ≈ 2e-4). |
| `three_days_yes_no.csv` | 60 | Subject 1 to 20, Time Monday/Wednesday/Friday, Energetic 0/1 | Energetic more often on Friday: Cochran's Q significant (p = .018), then pairwise McNemar tests. |
| `three_tasks_yes_no.csv` | 219 | participant 1 to 73, task Task1 to Task3, success 0/1 | Three tasks of increasing difficulty: Cochran's Q significant (p = .003). |

The long and derived files (`before_after_long`, `two_within`,
`one_within_two_levels`, `four_times`, `paired_yes_no_long`,
`paired_approval_long`) are written by `make_data.py` from the same
draws as their wide files, the same way the earlier `make_derived.py` made
them.

## Seeds

Most seeds are the first one tried. For the files whose test needs a
particular outcome, the seed was found by trying seeds in order until the
data showed it, and the parameters were chosen first, never fitted to the
outcome:

- `paired_two_conditions` (213): Welch p between .05 and .2, one-sample and paired p below
  .01, a zero, ties in the values and in the paired differences (and no
  differences that differ only by floating-point rounding), Welch df at least
  1.5 from 18, Shapiro-Wilk and Levene not rejecting, and no reported mean
  on a rounding boundary.
- `three_groups` (70): ANOVA p between .002 and .012, Levene and Shapiro-Wilk
  not rejecting, no reported value on a rounding boundary.
- `small_expected_counts` (1): independence p above .2, exactly 4 of 12 expected counts
  below 5, no empty cell.
- `three_days_yes_no` (2): Cochran's Q below .05.
- `two_factors_counts` (1), `two_factors_unbalanced` (11), `two_factors_interaction` (1): a significant
  interaction.
