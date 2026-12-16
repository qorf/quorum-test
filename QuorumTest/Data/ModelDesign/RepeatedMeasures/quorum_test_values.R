# The values RepeatedAncovaTest checks, computed in R on the made-up files
# here (README.md). Adapted from ComputeShaders' Compute/References/RepeatedMeasures/quorum_test_values.R.
# Each design is fitted with afex's aov_car with Type II tests (what Quorum
# computes), generalized eta squared with every factor manipulated (no
# observed factors). For each within-subject effect it also prints Mauchly's
# W and two p-values: R's (mauchly.test's w2 has 3p) and the form with p, the
# number of contrasts, throughout (Anderson 2003; what Quorum computes, and
# what the test expects), plus the Greenhouse-Geisser and Huynh-Feldt
# epsilons (Huynh-Feldt uncapped, as car prints it; Quorum caps it at 1) and
# car's corrected p-values, which use min(1, Huynh-Feldt epsilon).
# Values to 15 significant figures. Run from this folder: Rscript quorum_test_values.R
suppressMessages({library(afex); library(car)})
options(digits = 15, width = 220)
g <- function(x) sprintf("%.15g", x)

show <- function(label, fit) {
  cat("\n==", label, "\n")
  a <- anova(fit, correction = "none", es = "ges")
  print(data.frame(effect = rownames(a), dfn = a$`num Df`, dfd = a$`den Df`, F = g(a$F),
                   p = g(a$`Pr(>F)`), ges = g(a$ges)), row.names = FALSE)
  s <- suppressWarnings(summary(fit))
  if (nrow(s$sphericity.tests) > 0) {
    m <- fit$Anova
    out <- data.frame()
    for (eff in rownames(s$sphericity.tests)) {
      W <- s$sphericity.tests[eff, 1]
      P <- m$P[[eff]]; p <- ncol(P); n <- m$error.df
      rho <- 1 - (2 * p^2 + p + 2) / (6 * p * n)
      z <- -n * rho * log(W); df <- p * (p + 1) / 2 - 1
      w2 <- (p + 2) * (p - 1) * (p - 2) * (2 * p^3 + 6 * p^2 + 3 * p + 2) / (288 * p^2 * n^2 * rho^2)
      pa <- pchisq(z, df, lower.tail = FALSE) + w2 * (pchisq(z, df + 4, lower.tail = FALSE) - pchisq(z, df, lower.tail = FALSE))
      out <- rbind(out, data.frame(effect = eff, W = g(W), p_R = g(s$sphericity.tests[eff, 2]), p_contrasts = g(pa)))
    }
    print(out, row.names = FALSE)
    adj <- s$pval.adjustments
    print(data.frame(effect = rownames(adj), gg = g(adj[, 1]), gg_p = g(adj[, 2]),
                     hf = g(adj[, 3]), hf_p = g(adj[, 4])), row.names = FALSE)
  }
  # the same numbers as RepeatedAncovaTest's lines: Mauchly's p in the
  # Anderson form, and the Huynh-Feldt epsilon capped at 1
  cat("-- as the test's lines\n")
  for (i in seq_len(nrow(a))) {
    cat(sprintf('Effect(analysis, "%s", %d, %d, %s, %s, %s)\n', rownames(a)[i], round(a$`num Df`[i]), round(a$`den Df`[i]),
                g(a$F[i]), g(a$`Pr(>F)`[i]), g(a$ges[i])))
  }
  if (nrow(s$sphericity.tests) > 0) {
    for (i in seq_len(nrow(out))) {
      eff <- out$effect[i]
      cat(sprintf('Sphericity(analysis, "%s", %s, %s, %s, %s, %s, %s)\n', eff, out$W[i], out$p_contrasts[i],
                  g(adj[eff, 1]), g(adj[eff, 2]), g(min(1, adj[eff, 3])), g(adj[eff, 4])))
    }
  }
}

anx <- read.csv("one_between_one_within_long.csv"); anx$id <- factor(anx$id)
show("ANXIETY: group between, time within", aov_car(score ~ group + Error(id/time), data = anx, type = 2))
wl <- read.csv("one_between_two_within_long.csv"); wl$id <- factor(wl$id)
show("WEIGHTLOSS: exercises between, diet and time within", aov_car(score ~ exercises + Error(id/(diet * time)), data = wl, type = 2))
obk <- read.csv("two_between_two_within_long.csv"); obk$id <- factor(obk$id); obk$hour <- factor(obk$hour)
show("OBRIEN_KAISER, Type II: treatment and gender between, phase and hour within (unbalanced)",
     aov_car(value ~ treatment * gender + Error(id/(phase * hour)), data = obk, type = 2))
obk_age <- read.csv("two_between_two_within_long.csv"); obk_age$id <- factor(obk_age$id); obk_age$hour <- factor(obk_age$hour)
obk_age$treatment <- factor(obk_age$treatment); obk_age$gender <- factor(obk_age$gender); obk_age$phase <- factor(obk_age$phase)
show("COVARIATE: the same with age held constant, Type II (repeated measures ANCOVA)",
     suppressWarnings(aov_car(value ~ treatment * gender + age + Error(id/(phase * hour)), data = obk_age, factorize = FALSE, type = 2)))
