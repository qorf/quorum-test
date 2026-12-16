# MANCOVA references on the made-up data in this folder (see README.md).
# Adapted from ComputeShaders' Compute/References/Mancova/example.R to read the made-up three_covariates.csv
# and five_covariates.csv here instead of published data, and to print every number
# at full precision.
# Run from this folder: Rscript example.R
# Packages: car.

library(car)
options(digits = 12)

tests <- c("Wilks", "Pillai", "Hotelling-Lawley", "Roy")
show <- function(model) {
    analysis <- Anova(model, type = "II")
    for (term in analysis$terms) {
        for (test in tests) {
            # car's own functions for each statistic and its F approximation
            row <- summary(analysis, test = test, univariate = FALSE)$multivariate.tests[[term]]
            eig <- Re(eigen(qr.coef(qr(row$SSPE), row$SSPH), symmetric = FALSE)$values)
            fun <- switch(test, "Wilks" = car:::Wilks, "Pillai" = car:::Pillai,
                "Hotelling-Lawley" = car:::HL, "Roy" = car:::Roy)
            f <- fun(eig, row$df, row$df.residual)
            p <- pf(f[2], f[3], f[4], lower.tail = FALSE)
            cat(sprintf("%-8s %-17s %.12g  F %.12g  df %.12g, %.12g  p %.12g\n",
                term, test, f[1], f[2], f[3], f[4], p))
        }
    }
}

mvreg <- read.csv("three_covariates.csv")
show(lm(cbind(locus_of_control, self_concept, motivation) ~ read + write + science + prog, data = mvreg))

# equal slopes (the MANCOVA)
rohwer <- read.csv("five_covariates.csv")
show(lm(cbind(SAT, PPVT, Raven) ~ SES + n + s + ns + na + ss, data = rohwer))
