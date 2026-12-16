# Makes up the two MANCOVA data sets in this folder (see README.md).
# Every measured value comes from R's random number generator with the seed
# below; no value, mean, spread or correlation is taken from any published
# data set. Only the layout (file names, columns, level names, group sizes)
# matches the files the tests used to read.
# Run from this folder: Rscript make_data.R
# Packages: MASS (mvrnorm), which comes with R.

library(MASS)
set.seed(20261210)

# three_covariates.csv: 600 rows, prog academic 271, general 138, vocational 191.
# Three outputs that are correlated with each other, three covariates that
# are correlated with each other and with prog, a clear multivariate prog
# effect, and covariates that each matter a little.
prog <- sample(rep(c("academic", "general", "vocational"), c(271, 138, 191)))
covariateCorrelation <- matrix(0.55, 3, 3)
diag(covariateCorrelation) <- 1
scores <- mvrnorm(600, mu = c(0, 0, 0), Sigma = 64 * covariateCorrelation)
shift <- c(academic = 4, general = 0, vocational = -3)[prog]
read <- round(50 + shift + scores[, 1], 4)
write <- round(51 + shift + scores[, 2], 4)
science <- round(49 + 0.8 * shift + scores[, 3], 4)
errorCovariance <- matrix(c(
    0.60, 0.20, 0.15,
    0.20, 0.50, 0.10,
    0.15, 0.10, 0.45), 3, 3)
errors <- mvrnorm(600, mu = c(0, 0, 0), Sigma = errorCovariance)
progLocus <- c(academic = 0.15, general = 0, vocational = -0.20)[prog]
progSelf <- c(academic = -0.05, general = 0, vocational = 0.10)[prog]
progMotivation <- c(academic = 0.35, general = 0, vocational = -0.15)[prog]
locus_of_control <- round(-1.6 + 0.012 * read + 0.010 * write + 0.006 * science + progLocus + errors[, 1], 4)
self_concept <- round(-0.3 + 0.002 * read + 0.009 * write - 0.004 * science + progSelf + errors[, 2], 4)
motivation <- round(-0.7 + 0.004 * read + 0.011 * write + 0.002 * science + progMotivation + errors[, 3], 4)
mvreg <- data.frame(locus_of_control, self_concept, motivation, read, write, science, prog)
write.csv(mvreg, "three_covariates.csv", row.names = FALSE, quote = FALSE)

# five_covariates.csv: 69 children, group 1 = SES Lo (37 rows, first), group 2 =
# SES Hi (32 rows), whole-number scores. Three outputs (SAT, PPVT, Raven),
# five tasks as covariates (n, s, ns, na, ss); SES and two of the tasks
# (ns, na) carry most of the effect, the other three little.
ses <- rep(c("Lo", "Hi"), c(37, 32))
group <- ifelse(ses == "Lo", 1, 2)
taskCorrelation <- matrix(0.3, 5, 5)
diag(taskCorrelation) <- 1
tasks <- mvrnorm(69, mu = rep(0, 5), Sigma = taskCorrelation)
whole <- function(values, lowest) pmax(lowest, round(values))
n <- whole(3 + 2.5 * tasks[, 1], 0)
s <- whole(6 + 4 * tasks[, 2], 0)
ns <- whole(15 + 5 * tasks[, 3], 0)
na <- whole(24 + 6 * tasks[, 4], 0)
ss <- whole(20 + 5 * tasks[, 5], 0)
hi <- ifelse(ses == "Hi", 1, 0)
outputErrors <- mvrnorm(69, mu = c(0, 0, 0), Sigma = matrix(c(
    300, 40, 10,
    40, 150, 8,
    10, 8, 9), 3, 3))
SAT <- whole(10 + 4 * hi + 0.3 * n + 0.2 * s - 1.0 * ns + 1.4 * na + 0.2 * ss + outputErrors[, 1], 0)
PPVT <- whole(40 + 14 * hi + 0.2 * n + 0.4 * s - 0.3 * ns + 0.7 * na + 0.1 * ss + outputErrors[, 2], 0)
Raven <- whole(9 + 1.5 * hi + 0.05 * n + 0.1 * s + 0.15 * ns + 0.08 * na + 0.03 * ss + outputErrors[, 3], 0)
rohwer <- data.frame(group, SES = ses, SAT, PPVT, Raven, n, s, ns, na, ss)
write.csv(rohwer, "five_covariates.csv", row.names = FALSE, quote = FALSE)
