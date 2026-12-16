# The values AncovaTest checks, computed in R on the made-up files here
# (README.md). Adapted from ComputeShaders' Compute/References/Ancova/example.R and jars_reference.R.
# Type II sums of squares (car's Anova; rstatix's anova_test gives the same),
# adjusted means and Bonferroni pairwise comparisons (emmeans), the
# JARS-Quant descriptives, and 95% intervals on partial eta squared by
# inverting the noncentral F distribution (Steiger, 2004).
# Run from this folder: Rscript reference.R
suppressPackageStartupMessages({ library(car); library(emmeans); library(rstatix) })
g <- function(x) sprintf("%.17g", x)
table2 <- function(fit) {
  a <- Anova(fit, type = 2)
  res <- a["Residuals", ]
  out <- data.frame(term = rownames(a), ss = g(a$`Sum Sq`), df = a$Df, F = g(a$`F value`), p = g(a$`Pr(>F)`),
                    pes = g(a$`Sum Sq` / (a$`Sum Sq` + res$`Sum Sq`)))
  print(out, row.names = FALSE)
  cat("residual SS", g(res$`Sum Sq`), "df", res$Df, "MSE", g(res$`Sum Sq` / res$Df), "\n")
  invisible(a)
}
ci <- function(F, d1, d2, conf = 0.95) {
  f <- function(l, p) pf(F, d1, d2, ncp = l) - p
  up <- F * d1 * 20 + 1000
  lo <- if (pf(F, d1, d2) < (1 + conf) / 2) 0 else uniroot(f, c(0, up), p = (1 + conf) / 2, tol = 1e-13)$root
  hi <- if (pf(F, d1, d2) < (1 - conf) / 2) 0 else uniroot(f, c(0, up), p = (1 - conf) / 2, tol = 1e-13)$root
  c(lo, hi) / (c(lo, hi) + d1 + d2 + 1)
}

cat("== ANXIETY: posttest ~ pretest + group\n")
d <- read.csv("one_way_covariate.csv"); d$group <- factor(d$group)
fit <- lm(posttest ~ pretest + group, data = d)
a <- table2(fit)
print(get_anova_table(anova_test(d, posttest ~ pretest + group)))
for (term in c("pretest", "group")) {
  cat(term, "95% CI on partial eta squared", g(ci(a[term, "F value"], a[term, "Df"], a["Residuals", "Df"])), "\n")
}
em <- emmeans(fit, ~ group)
s <- summary(em)
print(data.frame(group = s$group, emmean = g(s$emmean), se = g(s$SE), df = s$df, low = g(s$lower.CL), high = g(s$upper.CL)), row.names = FALSE)
pr <- summary(pairs(em, adjust = "none"))
pb <- summary(pairs(em, adjust = "bonferroni"))
print(data.frame(pair = pr$contrast, difference = g(pr$estimate), se = g(pr$SE), t = g(pr$t.ratio), p = g(pr$p.value),
                 bonferroni = g(pb$p.value)), row.names = FALSE)
print(emmeans_test(d, posttest ~ group, covariate = pretest, p.adjust.method = "bonferroni"))
for (lv in levels(d$group)) { x <- d$posttest[d$group == lv]; cat(lv, length(x), g(mean(x)), g(sd(x)), "\n") }
cat("pretest", g(mean(d$pretest)), g(sd(d$pretest)), "\n")
cat("rows", nrow(d), "complete", sum(complete.cases(d[, c("group", "pretest", "posttest")])), "\n")

cat("\n== ANXIETY_SLOPES: posttest ~ group * pretest\n")
slopes <- lm(posttest ~ group * pretest, data = d)
table2(slopes)
cat("nested F test of the added interaction:\n"); print(anova(fit, slopes))
cat("F", g(anova(fit, slopes)$F[2]), "p", g(anova(fit, slopes)$`Pr(>F)`[2]), "\n")

cat("\n== STRESS: score ~ age + treatment * exercise\n")
st <- read.csv("two_way_covariate.csv"); st$treatment <- factor(st$treatment); st$exercise <- factor(st$exercise)
table2(lm(score ~ age + treatment * exercise, data = st))
print(get_anova_table(anova_test(st, score ~ age + treatment * exercise)))
cat("\n== STRESS_SLOPES\n")
table2(lm(score ~ age + treatment + exercise + treatment:exercise + age:treatment + age:exercise + age:treatment:exercise, data = st))

cat("\n== PINGOUIN: Scores ~ Method + Income\n")
pg <- read.csv("two_covariates.csv"); pg$Method <- factor(pg$Method)
table2(lm(Scores ~ Method + Income, data = pg))
cat("\n== PINGOUIN_TWO: Scores ~ Method + Income + BMI\n")
table2(lm(Scores ~ Method + Income + BMI, data = pg))
