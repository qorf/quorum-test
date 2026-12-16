# Mixed model references on the made-up data in this folder (see README.md).
# Adapted from ComputeShaders' Compute/References/MixedModels/example.R to read the made-up
# dropout_visits.csv and growth_over_time.csv here instead of published data, and to print
# every number at full precision.
# Each model is fitted twice: with lme4's default settings, to show it
# converges with no warning and no singular fit, and again with the
# optimizer's tolerances made much tighter, so the printed optimum is right
# to more places than the default stopping rule gives. The two agree to
# about four significant figures or better; the tests use the tight fit.
# Run from this folder: Rscript example.R
# Packages: lme4.

library(lme4)
options(digits = 12, warn = 1)

tight <- lmerControl(optimizer = "bobyqa",
    optCtrl = list(rhobeg = 0.01, rhoend = 1e-12, maxfun = 1e6))

fitBoth <- function(formula, data, REML) {
    default <- lmer(formula, data = data, REML = REML)
    cat("singular with the default settings:", isSingular(default), "\n")
    model <- lmer(formula, data = data, REML = REML, control = tight)
    cat("singular with tight tolerances:", isSingular(model), "\n")
    cat("largest change from the default fit, fixed effects:",
        max(abs(fixef(model) - fixef(default))), "\n")
    model
}

show <- function(model) {
    coefficients <- summary(model)$coefficients
    z <- coefficients[, "Estimate"] / coefficients[, "Std. Error"]
    # asymptotic normal p-values, as multcomp's cftest gives them
    print(cbind(coefficients[, 1:2], z = z, p = 2 * pnorm(-abs(z))), digits = 12)
    variances <- as.data.frame(VarCorr(model))
    print(variances, digits = 12)
    cat("logLik", format(as.numeric(logLik(model)), digits = 15),
        " AIC", format(AIC(model), digits = 15),
        " BIC", format(BIC(model), digits = 15),
        " deviance (REML criterion when REML)", format(as.numeric(-2 * logLik(model)), digits = 15),
        " nobs", nobs(model), " groups", ngrps(model), "\n\n")
}

# Repeated measures ANCOVA, in the layout of HSAUR3's "Beat the Blues".
btheb <- read.csv("dropout_visits.csv")
btheb$treatment <- factor(btheb$treatment, levels = c("TAU", "BtheB"))
btheb$length <- factor(btheb$length, levels = c("<6m", ">6m"))
intercepts <- fitBoth(bdi ~ bdi.pre + time + treatment + drug + length + (1 | subject), btheb, FALSE)
show(intercepts)
slopes <- fitBoth(bdi ~ bdi.pre + time + treatment + drug + length + (time | subject), btheb, FALSE)
show(slopes)
comparison <- anova(intercepts, slopes)
print(comparison, digits = 12)
cat("chi-squared", format(comparison$Chisq[2], digits = 15),
    " p", format(comparison[["Pr(>Chisq)"]][2], digits = 15), "\n\n")

# Linear mixed models, in the layout of geepack's dietox, by REML.
dietox <- read.csv("growth_over_time.csv")
show(fitBoth(Weight ~ Time + (1 | Pig), dietox, TRUE))
show(fitBoth(Weight ~ Time + (1 + Time | Pig), dietox, TRUE))
show(fitBoth(Weight ~ Time + (1 | Pig) + (0 + Time | Pig), dietox, TRUE))
