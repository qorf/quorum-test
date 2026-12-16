# Makes the made-up ANCOVA data sets in this folder (README.md here). Every
# value is drawn from R's seeded generator with effects chosen here; nothing
# comes from a published data set. Run from this folder: Rscript make_data.R
set.seed(20261210)

# one_way_covariate.csv: 45 people in three groups of 15 (grp1, grp2, grp3), a pretest
# score (the covariate) and a posttest score (the output), to one decimal.
# posttest follows pretest closely (slope 0.8 in every group, so the slopes
# are equal by construction), and the groups differ after adjustment:
# grp2 sits 1.0 below grp1 and grp3 2.5 below grp1.
group <- rep(c("grp1", "grp2", "grp3"), each = 15)
pretest <- round(rnorm(45, mean = 20, sd = 2), 1)
shift <- c(grp1 = 0, grp2 = -1.0, grp3 = -2.5)[group]
posttest <- round(4 + 0.8 * pretest + shift + rnorm(45, sd = 0.5), 1)
write.csv(data.frame(id = 1:45, group = group, pretest = pretest, posttest = posttest),
          "one_way_covariate.csv", row.names = FALSE, quote = FALSE)

# two_way_covariate.csv: 60 people, 10 in each treatment (yes, no) by exercise (low,
# moderate, high) cell, a whole-number age (the covariate) and a stress score
# (the output), to one decimal. score rises with age (0.5 a year, the same in
# every cell, so the slopes are equal by construction); exercise lowers it;
# the treatment lowers it by 3 points, and by 10 more with high exercise (an
# interaction).
treatment <- rep(c("yes", "no"), each = 30)
exercise <- rep(rep(c("low", "moderate", "high"), each = 10), 2)
age <- sample(45:75, 60, replace = TRUE)
exerciseEffect <- c(low = 0, moderate = -3, high = -8)[exercise]
treatmentEffect <- ifelse(treatment == "yes", -3, 0) + ifelse(treatment == "yes" & exercise == "high", -10, 0)
score <- round(65 + 0.5 * age + exerciseEffect + treatmentEffect + rnorm(60, sd = 3.5), 1)
write.csv(data.frame(id = 1:60, score = score, treatment = treatment, exercise = exercise, age = age),
          "two_way_covariate.csv", row.names = FALSE, quote = FALSE)

# two_covariates.csv: 36 rows, Method A and B with 8 each, C and D with 10
# each; Income (the first covariate, one decimal), BMI (the second, whole
# numbers) and Scores (the output, whole numbers). Scores rise with Income
# (0.25 a unit), hardly at all with BMI, and Method moves them a few points.
Method <- rep(c("A", "B", "C", "D"), times = c(8, 8, 10, 10))
Income <- round(runif(36, 15, 110), 1)
BMI <- sample(18:32, 36, replace = TRUE)
methodEffect <- c(A = 0, B = 4, C = 9, D = 6)[Method]
Scores <- round(5 + 0.25 * Income + 0.15 * BMI + methodEffect + rnorm(36, sd = 7))
write.csv(data.frame(Scores = Scores, Income = Income, BMI = BMI, Method = Method),
          "two_covariates.csv", row.names = FALSE, quote = FALSE)
