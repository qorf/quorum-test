"""Mixed model references on the made-up data in this folder (see README.md).

Adapted from ComputeShaders' Compute/References/MixedModels/example.py (statsmodels' MixedLM
notebook) to read the made-up growth_over_time.csv here instead of published data,
and to print every number at full precision. It also fits the two
dropout_visits.csv models by maximum likelihood, as a check on example.R.
statsmodels' default optimizer stops short on some of these, so each model
is first fitted with an optimizer that reaches the minimum (Powell, or
conjugate gradients where Powell ignores the uncorrelated structure) and
then polished with L-BFGS from there.
Run from this folder: python3 example.py
Packages: numpy, pandas, statsmodels.
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

np.set_printoptions(precision=12)


def fit(model, first, **options):
    start = model.fit(method=[first], maxiter=20000, **options)
    return model.fit(start_params=start.params_object, method=["lbfgs"], **options)


def show(result, label):
    print(label)
    print("fixed effects", dict(result.fe_params))
    print("standard errors", dict(result.bse_fe))
    print("p-values", dict(result.pvalues[: len(result.fe_params)]))
    print("random effects covariance\n", result.cov_re.values)
    print("residual variance", result.scale)
    print("log-likelihood", repr(result.llf), " -2 log-likelihood", repr(-2 * result.llf))
    print("converged", result.converged)
    print()


data = pd.read_csv("growth_over_time.csv")

# random intercept
md = smf.mixedlm("Weight ~ Time", data, groups=data["Pig"])
show(fit(md, "powell"), "dietox, random intercept (REML)")

# random intercept and slope
md = smf.mixedlm("Weight ~ Time", data, groups=data["Pig"], re_formula="~Time")
show(fit(md, "powell"), "dietox, correlated random intercept and slope (REML)")

# random intercept and slope, uncorrelated
free = sm.regression.mixed_linear_model.MixedLMParams.from_components(np.ones(2), np.eye(2))
show(fit(md, "cg", free=free), "dietox, uncorrelated random intercept and slope (REML)")

btheb = pd.read_csv("dropout_visits.csv")
btheb["treatment"] = pd.Categorical(btheb["treatment"], ["TAU", "BtheB"])
btheb["length"] = pd.Categorical(btheb["length"], ["<6m", ">6m"])
btheb = btheb.rename(columns={"bdi.pre": "bdi_pre"})
formula = "bdi ~ bdi_pre + time + treatment + drug + length"
smaller = fit(smf.mixedlm(formula, btheb, groups=btheb["subject"]), "powell", reml=False)
show(smaller, "btheb, random intercept (maximum likelihood)")
larger = fit(smf.mixedlm(formula, btheb, groups=btheb["subject"], re_formula="~time"), "powell", reml=False)
show(larger, "btheb, random intercept and slope (maximum likelihood)")
print("likelihood ratio chi-squared", repr(2 * (larger.llf - smaller.llf)))
