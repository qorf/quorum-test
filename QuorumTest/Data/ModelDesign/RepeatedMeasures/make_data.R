# Makes the made-up repeated measures data sets in this folder (README.md
# here). Every value is drawn from R's seeded generator with effects chosen
# here; nothing comes from a published data set. Each subject gets its own
# level (a random intercept) and its own trend over time (a random slope),
# so the variances of the differences between times are unequal and the
# sphericity corrections have something to correct.
# Run from this folder: Rscript make_data.R
set.seed(61210)

# one_between_one_within_long.csv: 45 subjects (ids 1 to 45), 15 in each group (grp1, grp2,
# grp3, between subjects), a score at t1, t2 and t3 (within), to one decimal.
# Every group starts near 18; grp1 stays level, grp2 falls 1 point a time and
# grp3 2 points a time: a group effect, a time effect and an interaction.
n <- 45
group <- rep(c("grp1", "grp2", "grp3"), each = 15)
level <- rnorm(n, sd = 1.5)
trend <- rnorm(n, sd = 0.4)
drop <- c(grp1 = 0, grp2 = -1, grp3 = -2)[group]
rows <- list()
for (k in 1:3) {
  score <- round(18 + level + (k - 1) * (drop + trend) + rnorm(n, sd = 0.5), 1)
  rows[[k]] <- data.frame(id = as.character(1:n), group = group, time = paste0("t", k), score = score)
}
write.csv(do.call(rbind, rows), "one_between_one_within_long.csv", row.names = FALSE)

# one_between_two_within_long.csv: 24 subjects (ids 1 to 24), exercises no for ids 1 to 12
# and yes for 13 to 24 (between), each measured on both diets (no, yes) at t1,
# t2 and t3 (within), to two decimals. Weight lost grows over time with
# exercise and hardly without it; the diet adds to it only with exercise, and
# most at t3 (a three-way interaction).
n <- 24
exercises <- rep(c("no", "yes"), each = 12)
level <- rnorm(n, sd = 1)
trend <- rnorm(n, sd = 0.35)
rows <- list()
for (k in 1:3) {
  for (diet in c("no", "yes")) {
    withExercise <- exercises == "yes"
    timeEffect <- (k - 1) * ifelse(withExercise, 1.2, 0.2)
    dietEffect <- ifelse(diet == "yes" & withExercise, 0.8 + ifelse(k == 3, 1.0, 0), 0)
    score <- round(11 + level + (k - 1) * trend + timeEffect + dietEffect + rnorm(n, sd = 0.8), 2)
    rows[[length(rows) + 1]] <- data.frame(id = as.character(1:n), diet = diet, exercises = exercises,
                                           time = paste0("t", k), score = score)
  }
}
write.csv(do.call(rbind, rows), "one_between_two_within_long.csv", row.names = FALSE)

# two_between_two_within_long.csv: 16 subjects (ids 1 to 16) in an unbalanced treatment (control,
# A, B) by gender (M, F) design: control 3 M and 2 F, A 2 M and 2 F, B 3 M and
# 4 F. Each subject has an age, whole years drawn from 18 to 34 and then
# centered on the mean of the 16 (a covariate), and a whole-number value from
# 1 to 10 at every phase (pre, post, fup) and hour (1 to 5), all within.
# Values rise after treatment A and B (more for B), peak at hour 3, and
# older subjects score a little higher and gain a little more after the
# pre phase (an age by phase relation for the covariate route).
treatment <- c(rep("control", 5), rep("A", 4), rep("B", 7))
gender <- c("M", "M", "M", "F", "F", "M", "M", "F", "F", "M", "M", "M", "F", "F", "F", "F")
years <- sample(18:34, 16, replace = TRUE)
age <- years - mean(years)
level <- rnorm(16, sd = 1)
gain <- rnorm(16, sd = 0.5)
phases <- c("pre", "post", "fup")
hourEffect <- c(0, 0.8, 1.5, 0.8, 0)
rows <- list()
for (s in 1:16) {
  for (k in 1:3) {
    after <- k > 1
    treatmentEffect <- if (after) c(control = 0, A = 1.5, B = 2.5)[[treatment[s]]] else 0
    ageEffect <- 0.08 * age[s] + if (after) 0.06 * age[s] else 0
    value <- round(4 + level[s] + (if (after) gain[s] else 0) + treatmentEffect + ageEffect + hourEffect + rnorm(5, sd = 1))
    value <- pmin(10, pmax(1, value))
    rows[[length(rows) + 1]] <- data.frame(id = as.character(s), treatment = treatment[s], gender = gender[s],
                                           age = age[s], phase = phases[k], hour = as.character(1:5), value = value)
  }
}
write.csv(do.call(rbind, rows), "two_between_two_within_long.csv", row.names = FALSE)
