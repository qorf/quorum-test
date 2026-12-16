# Made-up MANCOVA data

Every value in both CSV files here is made up. `make_data.R` draws them
from R's random number generator with `set.seed(20261210)` (R 4.6.2, MASS's
`mvrnorm`); none is copied, transformed or derived from a published data
set, and no mean, spread or correlation was taken from one. The files are
named for their designs, not after any published data set. Only the layout
matches the files `MancovaTest` read before (ComputeShaders' Compute/References/Mancova): the
column names and types, the level names and the group sizes.

Rerun with `Rscript make_data.R` from this folder; the same seed gives the
same files.

## three_covariates.csv

600 rows in the layout of statsmodels' `mvreg.csv`: three outputs
(locus_of_control, self_concept, motivation), three covariates (read,
write, science) and prog (academic 271 rows, general 138, vocational 191,
in a random order). Values are rounded to four places.

Built to show:

- outputs that are correlated with each other (their errors are drawn
  together, so the residuals correlate at about 0.23 to 0.32);
- a clear multivariate prog effect (Pillai's trace 0.162, p near 1e-19);
- covariates that are correlated with each other and with prog, with
  effects of different sizes: write matters (p 0.00036), read and science
  less so (p 0.14 and 0.24).

## five_covariates.csv

69 children in the layout of heplots' `Rohwer`: group 1 with SES Lo (37
rows, first), group 2 with SES Hi (32 rows), three outputs (SAT, PPVT,
Raven) and five tasks (n, s, ns, na, ss), all whole numbers of zero or
more.

Built to show the equal-slopes MANCOVA, cbind(SAT, PPVT, Raven) ~ SES + n +
s + ns + na + ss, with a clear SES effect (Pillai 0.352, p 8.6e-06), one
task that clearly matters (na, p 7.5e-06), one near the line (ns, p 0.070)
and three that don't (n, s, ss).

## The reference numbers

- `example.py` (statsmodels, from `python3
  example.py`) prints mv_test for both models at full precision. These are
  the numbers `MancovaTest` checks.
- `example.R` (car's Type II `Anova`) prints every statistic, F and p for
  both. It agrees with statsmodels to about eleven significant figures,
  except for one thing: for prog (2 degrees of freedom), car approximates
  the Hotelling-Lawley F on 6 and 1182 degrees of freedom (F 18.5636),
  where statsmodels uses 6 and 787.558 (F 18.5794). The test follows
  statsmodels there, as it did with the published numbers.
