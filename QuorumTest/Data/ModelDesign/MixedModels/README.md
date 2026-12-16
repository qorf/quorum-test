# Made-up mixed model data

Every value in both CSV files here is made up. `make_data.R` draws them
from R's random number generator (R 4.6.2, with MASS's `mvrnorm`), with
`set.seed(20261211)` for dropout_visits.csv and `set.seed(20261212)` for
growth_over_time.csv; none is copied, transformed or derived from a published data
set, and no mean, spread or correlation was taken from one. The files are
named for their designs, not after any published data set. Only the layout
matches the files `MixedModelTest` read before (ComputeShaders' Compute/References/MixedModels):
the column names and types, the level names, the numbers of
subjects, pigs and rows, and which visits are missing.

Rerun with `Rscript make_data.R` from this folder; the same seeds give the
same files.

## dropout_visits.csv

280 rows from 97 subjects in the long layout of HSAUR3's Beat the Blues
data: subject, drug (No, Yes), length (<6m, >6m), treatment (TAU, BtheB),
bdi.pre, time (2, 3, 5 or 8 months) and bdi. Subjects drop out and don't
come back: 24 come only at 2 months, 15 at 2 and 3, 6 at 2, 3 and 5, and 52
at all four; rows for missed visits aren't in the file. The number of
subjects in each treatment, drug and length combination is the same as in
the old layout, given out to subjects at random. bdi.pre and bdi are whole
numbers (bdi written as 7.0 and so on), bdi never below zero.

Built to show, by maximum likelihood:

- a random intercept for each subject (variance about 33) and a random
  slope for time (variance about 0.38, correlated about -0.34 with the
  intercept), neither near zero, so lme4 fits both models with no warning
  and no singular fit;
- a covariate that matters a great deal (bdi.pre, p about 6e-21, below the
  test's 1e-15 line), a clear time effect (p about 1.3e-06), and fixed
  effects from clear to unclear (drug p 0.00058, length 0.047, treatment
  0.11);
- a likelihood ratio test of the two models on 2 degrees of freedom
  (chi-squared 1.677, p 0.432): the slope is real in the data, but too
  small to show with 97 subjects.

## growth_over_time.csv

861 rows from 72 pigs in the layout of geepack's dietox: Pig (5101 to
5172), Evit (Evit000, Evit100, Evit200), Cu (Cu000, Cu035, Cu175), Litter
(1 to 21), Start, Weight, Feed and Time (1 to 12). 69 pigs are weighed at
every time, three miss time 12. Eight pigs get each Evit and Cu
combination. Start is a pig's weight at time 1; Feed is the feed eaten so
far, empty at time 1. Only Pig, Time and Weight are used by the test.

Built to show, by REML: weight growing in a line with a random intercept
(variance about 20) and a random slope for Time (variance about 0.33) for
each pig, correlated (about 0.23), so the correlated and uncorrelated
random-slope models give different answers, and the random-intercept model
alone leaves a larger residual variance. lme4 fits all three with no
warning and no singular fit.

## The reference numbers

- `example.R` (lme4) fits every model twice: with lme4's default settings,
  which converge with no warning and no singular fit, and with bobyqa's
  tolerances made tight (rhoend 1e-12). The two agree to about five
  significant figures; `MixedModelTest` uses the tight fits. Normal
  p-values are 2 * pnorm(-|z|), as multcomp's cftest gives them.
- `example.py` (statsmodels MixedLM, from
  `python3 example.py`) checks them. It agrees
  with the tight lme4 fits on the fixed effects to 5e-05 or better, the
  log-likelihoods and REML criteria to about 1e-6, the likelihood ratio
  chi-squared to about 1e-7, and the variances to about one part in ten
  thousand (lme4's tight fit reaches the slightly higher likelihood each
  time). One difference is by design, not by optimizer: for the
  maximum-likelihood BtheB models statsmodels takes the fixed effects'
  standard errors from the full information matrix, variances included,
  so they are up to about 0.07% larger than lme4's (drug 1.48367 against
  1.48267). The test uses lme4's, as it did before.
