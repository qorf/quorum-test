"""MANCOVA references on the made-up data in this folder (see README.md).

Adapted from ComputeShaders' Compute/References/Mancova/example.py (statsmodels' multivariate
notebook) to read the made-up three_covariates.csv and five_covariates.csv here instead of
published data, and to print every number at full precision.
Run from this folder: python3 example.py
Packages: pandas, statsmodels.
"""
import pandas as pd

from statsmodels.multivariate.manova import MANOVA

pd.set_option("display.precision", 12)
pd.set_option("display.width", 200)

data_mvreg = pd.read_csv("three_covariates.csv")
formula = "locus_of_control + self_concept + motivation ~ read + write + science + prog"
manova = MANOVA.from_formula(formula, data=data_mvreg)
print(manova.mv_test().summary_frame.to_string(float_format=lambda v: "%.12g" % v))

# The equal-slopes MANCOVA of the Rohwer layout. With no interactions, each
# term tested against the full model is the Type II test car's Anova gives.
rohwer = pd.read_csv("five_covariates.csv")
formula = "SAT + PPVT + Raven ~ SES + n + s + ns + na + ss"
manova = MANOVA.from_formula(formula, data=rohwer)
frame = manova.mv_test().summary_frame
print(frame.xs("Pillai's trace", level=1).to_string(float_format=lambda v: "%.12g" % v))
