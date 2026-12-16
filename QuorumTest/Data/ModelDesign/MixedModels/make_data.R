# Makes up the two mixed model data sets in this folder (see README.md).
# Every measured value comes from R's random number generator with the seeds
# below (one for each file); no value, mean, spread or correlation is taken
# from any published data set. Only the layout (file names, columns, level
# names, numbers of subjects and rows, which visits are missing) matches the
# files the tests used to read.
# Run from this folder: Rscript make_data.R
# Packages: MASS (mvrnorm), which comes with R.

library(MASS)
set.seed(20261211)

# dropout_visits.csv: 97 subjects, visits at months 2, 3, 5 and 8, 280 rows.
# Subjects drop out and don't come back: 24 come only at 2 months, 15 at 2
# and 3, 6 at 2, 3 and 5, and 52 at all four. Rows for missed visits aren't
# in the file. Each subject has treatment (TAU, BtheB), drug (No, Yes) and
# length (<6m, >6m), with the same number of subjects in each combination
# as the layout the test read before, given out at random.
cells <- expand.grid(drug = c("No", "Yes"), treatment = c("BtheB", "TAU"), length = c("<6m", ">6m"),
    stringsAsFactors = FALSE)
cellSizes <- c(9, 17, 14, 6, 13, 13, 19, 6)
subjects <- cells[sample(rep(seq_len(nrow(cells)), cellSizes)), ]
subjects$subject <- seq_len(97)
subjects$visits <- sample(rep(1:4, c(24, 15, 6, 52)))
subjects$bdi.pre <- pmin(55, pmax(3, round(rnorm(97, 24, 10))))
# a random intercept and a random slope for time, correlated
subjectEffects <- mvrnorm(97, mu = c(0, 0), Sigma = matrix(c(40, -1.2, -1.2, 0.5), 2, 2))
times <- c(2, 3, 5, 8)
rows <- NULL
for (visit in 1:4) {
    here <- subjects[subjects$visits >= visit, ]
    effects <- subjectEffects[here$subject, , drop = FALSE]
    time <- times[visit]
    bdi <- 3 + 0.72 * here$bdi.pre - 0.75 * time - 2.0 * (here$treatment == "BtheB") -
        2.5 * (here$drug == "Yes") + 0.4 * (here$length == ">6m") +
        effects[, 1] + effects[, 2] * time + rnorm(nrow(here), 0, 5)
    rows <- rbind(rows, data.frame(subject = here$subject, drug = here$drug, length = here$length,
        treatment = here$treatment, bdi.pre = here$bdi.pre, time = time,
        bdi = sprintf("%.1f", pmax(0, round(bdi)))))
}
write.csv(rows, "dropout_visits.csv", row.names = FALSE, quote = FALSE)

# growth_over_time.csv: 72 pigs, weighed at times 1 to 12, 861 rows (three pigs miss
# their last weighing). Each pig has Evit (Evit000, Evit100, Evit200) and Cu
# (Cu000, Cu035, Cu175), eight pigs in each of the nine combinations, and a
# Litter (1 to 21, three or four pigs each). Start is the weight at time 1;
# Feed is the feed eaten so far, empty at time 1. Weight grows in a line
# with a random intercept and a random slope for each pig, correlated.
# A seed of its own, so growth_over_time.csv doesn't depend on the draws above.
set.seed(20261212)
pigs <- data.frame(Pig = 5101:5172)
diet <- expand.grid(Evit = c("Evit000", "Evit100", "Evit200"), Cu = c("Cu000", "Cu035", "Cu175"),
    stringsAsFactors = FALSE)
diet <- diet[sample(rep(1:9, 8)), ]
pigs$Evit <- diet$Evit
pigs$Cu <- diet$Cu
pigs$Litter <- sort(sample(c(rep(1:21, 3), sample(1:21, 9))))
pigEffects <- mvrnorm(72, mu = c(0, 0), Sigma = matrix(c(18, 1.2, 1.2, 0.4), 2, 2))
pigs$last <- 12
pigs$last[sample(72, 3)] <- 11
rows <- NULL
for (i in 1:72) {
    time <- 1:pigs$last[i]
    weight <- 16 + pigEffects[i, 1] + (7 + pigEffects[i, 2]) * time + rnorm(length(time), 0, 2.5)
    weight <- round(weight, 2)
    gain <- c(NA, diff(weight))
    feed <- round(cumsum(c(0, pmax(0.5, 2.6 * gain[-1] + rnorm(length(time) - 1, 0, 1.5)))), 2)
    rows <- rbind(rows, data.frame(Pig = pigs$Pig[i], Evit = pigs$Evit[i], Cu = pigs$Cu[i],
        Litter = pigs$Litter[i], Start = weight[1], Weight = weight,
        Feed = c(NA, feed[-1]), Time = time))
}
write.csv(rows, "growth_over_time.csv", row.names = FALSE, quote = FALSE, na = "")
