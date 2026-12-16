# Made-up ANCOVA data

**Every file here is made up.** `make_data.R` draws each value from R's
random generator, `set.seed(20261210)`, with effects chosen in the script;
nothing is copied, transformed or derived from a published data set. The
files are named for their designs, not after any published data set; they
keep the columns and layout of the published files AncovaTest used to read
(`ComputeShaders' Compute/References/Ancova`: datarium's `anxiety` and `stress`,
pingouin's `ancova`), so the test changed only its paths and expected
numbers. Rerunning `make_data.R` (R 4.6.2) writes the same files.

| File | Columns and layout | Built to show |
|---|---|---|
| `one_way_covariate.csv` | id, group (grp1, grp2, grp3; 15 each), pretest, posttest (one decimal); 45 rows | One-way ANCOVA: posttest follows pretest closely (slope 0.8), and the groups differ after adjustment (grp2 1.0 and grp3 2.5 below grp1), so every pairwise comparison is significant. The slope is the same in every group, so the check of equal slopes passes (F(2, 39) = 1.42, p = .254). |
| `two_way_covariate.csv` | id, score (one decimal), treatment (yes, no), exercise (low, moderate, high), age (whole years, 45 to 75); 60 rows, 10 per cell | Two-way ANCOVA: score rises with age (0.5 a year, the same in every cell, so the slopes check passes); exercise lowers it; the treatment lowers it by 3 points and by 10 more with high exercise, so age, treatment, exercise and treatment × exercise are all significant. DeclaredTermsTest is to use it as well. |
| `two_covariates.csv` | Scores (whole), Income (one decimal), BMI (whole), Method (A and B 8 rows each, C and D 10 each); 36 rows | Scores rise with Income (0.25 a unit) and hardly with BMI; Method moves them a few points. With one factor, covariates and no interaction, Type II sums of squares are the same as pingouin's. |

## Reference values

- `reference.R` (R 4.6.2, car, emmeans, rstatix) computes everything
  AncovaTest checks, to 17 significant figures: the Type II tables (sums of
  squares, F, p, partial eta squared, residual sum of squares), the
  adjusted means and Bonferroni pairwise comparisons, the JARS-Quant
  descriptives and the 95% intervals on partial eta squared by Steiger's
  method. It joins `ComputeShaders' Compute/References/Ancova/example.R` and `jars_reference.R`,
  reading these files instead. Run from this folder: `Rscript reference.R`.
- `reference.py` runs pingouin's `ancova` on `two_covariates.csv`, as
  `ComputeShaders' Compute/References/Ancova/example.py` did; it agrees with `reference.R` to about
  13 significant figures. Run: `python3 reference.py`.

The test's APA phrases (for example "F(1, 41) = 341.36, MSE = 0.25, p <
.001, ηp² = .89, 95% CI [.82, .92]") are these values rounded to the places
APA style uses.
