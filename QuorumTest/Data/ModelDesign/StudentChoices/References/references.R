# R's numbers for every StudentChoices example, as a last check of the
# system. Reads only ../Data/*.csv (imaginary data). Writes one file per
# example, <Family>/<Name>Example.txt, named as in the Quorum log, with each
# number at full precision (%.17g). Run from this folder:
#     Rscript references.R
#
# Where R offers more than one form of a test (a continuity correction, an
# exact p or a normal approximation, Type II or Type III sums of squares),
# the file gives each, labeled, since which one the system uses is part of
# what the comparison checks.

suppressMessages({
    library(car); library(afex); library(rstatix); library(emmeans); library(lme4)
    library(PMCMRplus); library(psych); library(heplots)
})
options(contrasts = c("contr.sum", "contr.poly"))
afex_options(include_aov = FALSE, es_aov = "pes", correction_aov = "none")

data <- function(name) read.csv(file.path("..", "Data", paste0(name, ".csv")), stringsAsFactors = TRUE)
g <- function(x) sprintf("%.17g", x)
lines <- character()
say <- function(...) lines <<- c(lines, paste0(...))
num <- function(label, x) say(label, " = ", paste(g(x), collapse = ", "))
write_example <- function(family, name) {
    dir.create(family, showWarnings = FALSE)
    writeLines(c(paste0("R ", R.version$major, ".", R.version$minor, ": ", name, "Example"), lines),
               file.path(family, paste0(name, "Example.txt")))
    lines <<- character()
}

# ---- shared pieces

shapiro_lines <- function(values, label = "all") {
    s <- shapiro.test(values)
    say("Shapiro-Wilk ", label, ": W = ", g(s$statistic), ", p = ", g(s$p.value))
}
shapiro_groups <- function(frame, output, group) {
    for (level in levels(frame[[group]])) shapiro_lines(frame[[output]][frame[[group]] == level], level)
}
variance_lines <- function(frame, output, group) {
    f <- as.formula(paste(output, "~", group))
    bf <- leveneTest(f, frame, center = median)
    lv <- leveneTest(f, frame, center = mean)
    say("Brown-Forsythe (center median): F = ", g(bf[1, 2]), ", df = ", bf[1, 1], ", df2 = ", bf[2, 1], ", p = ", g(bf[1, 3]))
    say("Levene (center mean): F = ", g(lv[1, 2]), ", df = ", lv[1, 1], ", df2 = ", lv[2, 1], ", p = ", g(lv[1, 3]))
}
pairs_lines <- function(label, frame) {
    say(label)
    for (i in seq_len(nrow(frame))) say("    pair ", frame[i, 1], " - ", frame[i, 2], ": ", paste(names(frame)[-(1:2)], "=", sapply(frame[i, -(1:2)], function(v) if (is.numeric(v)) g(v) else v), collapse = ", "))
}
anova_rows <- function(table, label) {
    say(label)
    for (r in rownames(table)) if (r != "Residuals" && r != "(Intercept)") say("    row ", r, ": ", paste(colnames(table), "=", g(unlist(table[r, ])), collapse = ", "))
}
afex_rows <- function(fit, label) {
    t <- fit$anova_table
    say(label, " (afex, uncorrected; partial eta squared)")
    for (r in rownames(t)) say("    row ", r, ": F = ", g(t[r, "F"]), ", df = ", g(t[r, "num Df"]), ", df error = ", g(t[r, "den Df"]),
                               ", p = ", g(t[r, "Pr(>F)"]), ", partial eta squared = ", g(t[r, "pes"]))
    s <- summary(fit)
    if (!is.null(s$sphericity.tests) && nrow(s$sphericity.tests) > 0) {
        for (r in rownames(s$sphericity.tests)) say("    Mauchly ", r, ": W = ", g(s$sphericity.tests[r, 1]), ", p = ", g(s$sphericity.tests[r, 2]))
        for (r in rownames(s$pval.adjustments)) say("    Greenhouse-Geisser ", r, ": epsilon = ", g(s$pval.adjustments[r, 1]), ", corrected p = ", g(s$pval.adjustments[r, 2]),
                                                     "; Huynh-Feldt epsilon = ", g(s$pval.adjustments[r, 3]))
    }
}
pes_table <- function(model, type) {
    a <- Anova(model, type = type)
    res <- a["Residuals", "Sum Sq"]
    a$pes <- a[, "Sum Sq"] / (a[, "Sum Sq"] + res)
    a
}
# The four multivariate statistics and their F approximations (as car and SAS give them).
heplots_tests <- function(eig, p, q, v) {
    s <- min(p, q); m <- 0.5 * (abs(p - q) - 1); n <- 0.5 * (v - p - 1)
    pillai <- sum(eig / (1 + eig))
    fp <- (2 * n + s + 1) / (2 * m + s + 1) * pillai / (s - pillai); d1p <- s * (2 * m + s + 1); d2p <- s * (2 * n + s + 1)
    wilks <- prod(1 / (1 + eig))
    r <- v - (p - q + 1) / 2; u <- (p * q - 2) / 4
    t <- if (p^2 + q^2 - 5 > 0) sqrt((p^2 * q^2 - 4) / (p^2 + q^2 - 5)) else 1
    d1w <- p * q; d2w <- r * t - 2 * u
    fw <- (1 - wilks^(1 / t)) / wilks^(1 / t) * d2w / d1w
    hl <- sum(eig)
    d1h <- s * (2 * m + s + 1); d2h <- 2 * (s * n + 1)
    fh <- d2h * hl / (s^2 * (2 * m + s + 1))
    roy <- max(eig); d1r <- max(p, q); d2r <- v - d1r + q
    fr <- roy * d2r / d1r
    list(Pillai = c(pillai, fp, d1p, d2p, pf(fp, d1p, d2p, lower.tail = FALSE)),
         Wilks = c(wilks, fw, d1w, d2w, pf(fw, d1w, d2w, lower.tail = FALSE)),
         `Hotelling-Lawley` = c(hl, fh, d1h, d2h, pf(fh, d1h, d2h, lower.tail = FALSE)),
         Roy = c(roy, fr, d1r, d2r, pf(fr, d1r, d2r, lower.tail = FALSE)))
}
mv_lines <- function(model, label, type = 3) {
    m <- Manova(model, type = type)
    say(label)
    for (term in names(m$SSP)) {
        if (term == "(Intercept)") next
        eig <- Re(eigen(solve(m$SSPE) %*% m$SSP[[term]], only.values = TRUE)$values)
        stats <- heplots_tests(eig, ncol(m$SSPE), m$df[term], m$error.df)
        for (s in names(stats)) say("    row ", term, ", ", s, " = ", g(stats[[s]][1]), ": F = ", g(stats[[s]][2]),
                                    ", df = ", g(stats[[s]][3]), ", df2 = ", g(stats[[s]][4]), ", p = ", g(stats[[s]][5]))
    }
}
cohens_d_two <- function(a, b) (mean(a) - mean(b)) / sqrt(((length(a) - 1) * var(a) + (length(b) - 1) * var(b)) / (length(a) + length(b) - 2))
wide <- function(frame, id, within, value) {
    w <- reshape(frame[, c(id, within, value)], idvar = id, timevar = within, direction = "wide")
    w[order(w[[id]]), ]
}
cochran_q <- function(m) {
    k <- ncol(m); cols <- colSums(m); rows <- rowSums(m); n <- sum(m)
    q <- (k - 1) * (k * sum(cols^2) - n^2) / (k * n - sum(rows^2))
    c(q, k - 1, pchisq(q, k - 1, lower.tail = FALSE))
}

# ---- Means

sleepHours <- data("SleepHours")
shapiro_lines(sleepHours$hours)
t1 <- t.test(sleepHours$hours, mu = 8)
say("one-sample t-test against 8: t = ", g(t1$statistic), ", df = ", g(t1$parameter), ", p = ", g(t1$p.value),
    ", mean difference = ", g(mean(sleepHours$hours) - 8), ", d = ", g((mean(sleepHours$hours) - 8) / sd(sleepHours$hours)))
write_example("Means", "CompareToValue")

w <- data("WaitTimes")
shapiro_lines(w$minutes)
t1 <- t.test(w$minutes, mu = 6)
say("one-sample t-test against 6: t = ", g(t1$statistic), ", df = ", g(t1$parameter), ", p = ", g(t1$p.value),
    ", mean difference = ", g(mean(w$minutes) - 6), ", d = ", g((mean(w$minutes) - 6) / sd(w$minutes)))
say("mean = ", g(mean(w$minutes)), ", median = ", g(median(w$minutes)))
write_example("Means", "CompareToValueSkewed")

tut <- data("TutoringScores")
two_means <- function(frame, output, group, equal) {
    lv <- levels(frame[[group]]); a <- frame[[output]][frame[[group]] == lv[1]]; b <- frame[[output]][frame[[group]] == lv[2]]
    shapiro_groups(frame, output, group)
    variance_lines(frame, output, group)
    tt <- t.test(a, b, var.equal = equal)
    say(if (equal) "Student's" else "Welch's", " t-test (", lv[1], " minus ", lv[2], "): t = ", g(tt$statistic), ", df = ", g(tt$parameter),
        ", p = ", g(tt$p.value), ", mean difference = ", g(mean(a) - mean(b)), ", d (pooled standard deviation) = ", g(cohens_d_two(a, b)))
}
two_means(tut, "score", "tutoring", FALSE); write_example("Means", "CompareTwoMeans")
two_means(tut, "score", "tutoring", TRUE); write_example("Means", "CompareTwoMeansEqualVariances")
two_means(data("TinySample"), "score", "group", FALSE); write_example("Means", "CompareTwoMeansTinySample")

pp <- data("PrePostStress")
pw <- wide(pp, "person", "time", "stress")
diffs <- pw$stress.After - pw$stress.Before
shapiro_lines(diffs, "differences (After minus Before)")
tt <- t.test(pw$stress.After, pw$stress.Before, paired = TRUE)
say("paired t-test (After minus Before): t = ", g(tt$statistic), ", df = ", g(tt$parameter), ", p = ", g(tt$p.value),
    ", mean difference = ", g(mean(diffs)), ", d (of the differences) = ", g(mean(diffs) / sd(diffs)))
write_example("Means", "CompareTwoRelatedMeans")

oneway <- function(frame, output, group) {
    shapiro_groups(frame, output, group)
    variance_lines(frame, output, group)
    model <- lm(as.formula(paste(output, "~", group)), frame)
    anova_rows(pes_table(model, 2), "one-way ANOVA (with partial eta squared)")
    tk <- TukeyHSD(aov(as.formula(paste(output, "~", group)), frame))[[1]]
    pairs <- do.call(rbind, strsplit(rownames(tk), "-"))
    pairs_lines("Tukey HSD (second minus first, as R names the pair)", data.frame(pairs[, 2], pairs[, 1], difference = tk[, 1], adjusted.p = tk[, 4]))
}
tm <- data("TeachingMethods")
oneway(tm, "score", "method"); write_example("Means", "CompareSeveralMeans")
uneven <- data("UnevenSpread")
shapiro_groups(uneven, "score", "section"); variance_lines(uneven, "score", "section")
wa <- oneway.test(score ~ section, uneven, var.equal = FALSE)
say("Welch's ANOVA: F = ", g(wa$statistic), ", df = ", g(wa$parameter[1]), ", df2 = ", g(wa$parameter[2]), ", p = ", g(wa$p.value))
gh <- games_howell_test(uneven, score ~ section)
pairs_lines("Games-Howell", data.frame(gh$group1, gh$group2, difference = gh$estimate, adjusted.p = gh$p.adj))
write_example("Means", "CompareSeveralMeansUnequalVariances")
oneway(uneven, "score", "section"); write_example("Means", "CompareSeveralMeansIgnoringSpread")

fb <- data("FeedbackStudy")
fit <- lm(score ~ feedback * timing, fb)
anova_rows(pes_table(fit, 3), "two-way ANOVA, Type III (balanced, so Types II and III agree)")
write_example("Means", "CompareMeansAcrossFactors")

rw <- data("RecallOverWeeks")
fit <- suppressMessages(aov_ez("person", "recall", rw, within = "week"))
afex_rows(fit, "repeated measures ANOVA")
rww <- wide(rw, "person", "week", "recall")
pt <- pairwise.t.test(rw$recall[order(rw$person, rw$week)], rw$week[order(rw$person, rw$week)], paired = TRUE, p.adjust.method = "bonferroni")
say("pairwise paired t-tests, Bonferroni: ", paste(capture.output(print(signif(pt$p.value, 17))), collapse = " | "))
rm_tukey <- function(divide_by_corrected) {
    s <- summary(aov(recall ~ week + Error(person / week), rw))[["Error: person:week"]][[1]]
    eps <- summary(suppressMessages(aov_ez("person", "recall", rw, within = "week")))$pval.adjustments[1, 1]
    dfe <- s["Residuals", "Df"]; sse <- s["Residuals", "Sum Sq"]
    mse <- if (divide_by_corrected) sse / (dfe * eps) else sse / dfe
    means <- tapply(rw$recall, rw$week, mean); weeks <- names(means); combos <- combn(4, 2)
    for (k in seq_len(ncol(combos))) {
        i <- combos[1, k]; j <- combos[2, k]; t <- (means[i] - means[j]) / sqrt(mse * 2 / 25)
        say("    pair ", weeks[i], " - ", weeks[j], ": difference = ", g(means[i] - means[j]), ", statistic = ", g(t),
            ", adjusted p = ", g(ptukey(sqrt(2) * abs(t), 4, dfe * eps, lower.tail = FALSE)))
    }
}
say("Tukey with the within-subjects error and Greenhouse-Geisser df, mean square = error SS / error df (the uncorrected df), as the library computes it since 2026-11-30:"); rm_tukey(FALSE)
say("before 2026-11-30, the library divided by the corrected df (mean square = error SS / (error df x epsilon)), 1/epsilon times too large:"); rm_tukey(TRUE)
write_example("Means", "CompareSeveralRelatedMeans")

tl <- data("TaskAndLighting")
afex_rows(suppressMessages(aov_ez("person", "errors", tl, within = c("task", "lighting"))), "two-way repeated measures ANOVA")
write_example("Means", "CompareRelatedMeansAcrossFactors")

pg <- data("PracticeByGroup")
afex_rows(suppressMessages(aov_ez("person", "score", pg, between = "group", within = "session")), "mixed ANOVA")
write_example("Means", "CompareMixedMeans")

# ---- Several outputs

to <- data("ThreeOutcomes")
box_lines <- function(model_frame, group) {
    b <- boxM(model_frame, group)
    say("Box's M: M (chi-squared approximation) = ", g(b$statistic), ", df = ", g(b$parameter), ", p = ", g(b$p.value))
}
box_lines(to[, c("reading", "writing", "speaking")], to$track)
mv_lines(lm(cbind(reading, writing, speaking) ~ track, to), "MANOVA by track (two groups: Hotelling's T-squared = (n - 2) x Hotelling-Lawley trace)")
write_example("Multivariate", "CompareTwoGroupsOfOutputs")
box_lines(to[, c("reading", "writing", "speaking")], to$program)
mv_lines(lm(cbind(reading, writing, speaking) ~ program, to), "one-way MANOVA")
write_example("Multivariate", "CompareMeansOfSeveralOutputs")
mv_lines(lm(cbind(reading, writing, speaking) ~ program * track, to), "two-way MANOVA, Type III (balanced)")
write_example("Multivariate", "CompareMeansOfSeveralOutputsAcrossFactors")

ot <- data("OutcomesOverTime")
ow <- merge(wide(ot, "person", "time", "accuracy"), wide(ot, "person", "time", "speed"), by = "person")
ow$group <- ot$group[match(ow$person, ot$person)]
d <- with(ow, cbind(a2 = accuracy.Time2 - accuracy.Time1, a3 = accuracy.Time3 - accuracy.Time1,
                    s2 = speed.Time2 - speed.Time1, s3 = speed.Time3 - speed.Time1))
say("doubly multivariate repeated measures: the time effect is the test that the four differences from Time1 (accuracy and speed, Time2 and Time3) are all zero")
mv_lines(lm(d ~ 1), "time (Hotelling's T-squared on the differences)")
fit <- lm(d ~ 1); m <- Manova(fit, type = 3)
eig <- Re(eigen(solve(m$SSPE) %*% m$SSP[["(Intercept)"]], only.values = TRUE)$values)
st <- heplots_tests(eig, 4, 1, m$error.df)
say("    row time, Pillai = ", g(st$Pillai[1]), ": F = ", g(st$Pillai[2]), ", df = ", g(st$Pillai[3]), ", df2 = ", g(st$Pillai[4]), ", p = ", g(st$Pillai[5]))
mmm <- summary(manova(cbind(accuracy, speed) ~ time + Error(person), ot))
for (test in c("Pillai", "Wilks", "Hotelling-Lawley", "Roy")) {
    st <- summary(manova(cbind(accuracy, speed) ~ time + Error(person), ot), test = test)[["Error: Within"]]$stats
    say("multivariate mixed-model approach (manova with Error(person); assumes multivariate sphericity), row time, ", test, " = ", g(st["time", 2]),
        ": F = ", g(st["time", 3]), ", df = ", g(st["time", 4]), ", df2 = ", g(st["time", 5]), ", p = ", g(st["time", 6]))
}
write_example("Multivariate", "CompareRelatedMeansOfSeveralOutputs")
fit <- lm(d ~ group, ow); m <- Manova(fit, type = 3)
for (term in c("(Intercept)", "group")) {
    eig <- Re(eigen(solve(m$SSPE) %*% m$SSP[[term]], only.values = TRUE)$values)
    st <- heplots_tests(eig, 4, m$df[term], m$error.df)
    label <- if (term == "(Intercept)") "time" else "group:time"
    for (s in names(st)) say("    row ", label, ", ", s, " = ", g(st[[s]][1]), ": F = ", g(st[[s]][2]), ", df = ", g(st[[s]][3]), ", df2 = ", g(st[[s]][4]), ", p = ", g(st[[s]][5]))
}
avg <- with(ow, cbind(accuracy = (accuracy.Time1 + accuracy.Time2 + accuracy.Time3) / 3, speed = (speed.Time1 + speed.Time2 + speed.Time3) / 3))
mv_lines(lm(avg ~ group, ow), "group (MANOVA of each person's averages)")
say("The system should choose no test (a multivariate mixed design). R's doubly multivariate numbers, for when the design is added:")
lines <- c(lines[length(lines)], lines[-length(lines)])
write_example("Choices", "NoTestMultivariateMixed")

# ---- Ranks

signed_rank_lines <- function(x, mu, label) {
    for (correct in c(TRUE, FALSE)) {
        wt <- suppressWarnings(wilcox.test(x, mu = mu, exact = FALSE, correct = correct))
        z <- qnorm(wt$p.value / 2) * sign(sum(sign(x - mu) * rank(abs(x - mu))))
        say(label, ", normal approximation", if (correct) " with" else " without", " continuity correction: V = ", g(wt$statistic), ", p = ", g(wt$p.value), ", |z| = ", g(abs(z)))
    }
    say("zeros (equal to the value, left out): ", sum(x == mu), "; n used = ", sum(x != mu))
}
sr <- data("SatisfactionRatings")
signed_rank_lines(sr$rating, 3, "one-sample Wilcoxon signed-rank against 3"); write_example("Ranks", "CompareRanksToValue")
signed_rank_lines(w$minutes, 6, "one-sample Wilcoxon signed-rank against 6"); write_example("Ranks", "CompareRanksToValueSkewed")
rank_sum_lines <- function(frame, output, group) {
    lv <- levels(frame[[group]]); a <- frame[[output]][frame[[group]] == lv[1]]; b <- frame[[output]][frame[[group]] == lv[2]]
    for (exact in c(TRUE, FALSE)) for (correct in c(TRUE, FALSE)) {
        if (exact && !correct) next
        wt <- suppressWarnings(wilcox.test(a, b, exact = exact, correct = correct))
        say("Mann-Whitney (", lv[1], " first), ", if (exact) "exact" else paste0("normal approximation", if (correct) " with" else " without", " continuity correction"),
            ": W = U = ", g(wt$statistic), ", p = ", g(wt$p.value))
    }
}
rank_sum_lines(tut, "score", "tutoring"); write_example("Ranks", "CompareTwoRankedMeans")
rank_sum_lines(data("TinySample"), "score", "group"); write_example("Ranks", "CompareTwoRankedMeansTinySample")
signed_rank_lines(diffs, 0, "paired Wilcoxon signed-rank (After minus Before)"); write_example("Ranks", "CompareTwoRelatedRankedMeans")
kw <- kruskal.test(rating ~ clinic, sr)
eps <- kw$statistic * (nrow(sr) + 1) / (nrow(sr)^2 - 1)
say("Kruskal-Wallis (tie-corrected): H = ", g(kw$statistic), ", df = ", g(kw$parameter), ", p = ", g(kw$p.value), ", epsilon squared = ", g(eps))
nem <- kwAllPairsNemenyiTest(rating ~ clinic, sr, dist = "Chisquare")
say("Nemenyi (chi-squared approximation with ties) p values: ", paste(capture.output(print(nem$p.value)), collapse = " | "))
write_example("Ranks", "CompareSeveralRankedMeans")
fr <- friedman.test(as.matrix(rww[, -1]))
say("Friedman: chi-squared = ", g(fr$statistic), ", df = ", g(fr$parameter), ", p = ", g(fr$p.value), ", Kendall's W = ", g(fr$statistic / (nrow(rww) * (ncol(rww) - 2))))
write_example("Ranks", "CompareSeveralRelatedRankedMeans")

# ---- Correlation and regression

sh <- data("StudyHabits")
cor_line <- function(x, y, method, label) {
    ct <- suppressWarnings(cor.test(x, y, method = method, exact = FALSE))
    say(label, ": coefficient = ", g(ct$estimate), ", statistic = ", g(ct$statistic), if (!is.null(ct$parameter)) paste0(", df = ", g(ct$parameter)) else "", ", p = ", g(ct$p.value))
}
cor_line(sh$hours, sh$exam, "pearson", "Pearson hours - exam"); write_example("Correlation", "Correlate")
vars <- c("hours", "sleep", "practiceTests", "exam")
for (i in 1:3) for (j in (i + 1):4) cor_line(sh[[vars[i]]], sh[[vars[j]]], "pearson", paste("Pearson", vars[i], "-", vars[j]))
write_example("Correlation", "CorrelateEachPair")
cor_line(sr$rating, sr$returns, "spearman", "Spearman rating - returns (t approximation, as cor.test without exact)")
write_example("Correlation", "CorrelateRanked")
cr <- data("CurvedRelation")
cor_line(cr$day, cr$size, "pearson", "Pearson day - size"); write_example("Correlation", "CorrelateCurved")
cor_line(cr$day, cr$size, "spearman", "Spearman day - size"); write_example("Correlation", "CorrelateCurvedRanked")
oo <- data("OneOutlier")
cor_line(oo$x, oo$y, "pearson", "Pearson x - y"); cor_line(oo$x[1:29], oo$y[1:29], "pearson", "Pearson x - y without the extreme point")
write_example("Correlation", "CorrelateWithOutlier")
cor_line(oo$x, oo$y, "spearman", "Spearman x - y"); write_example("Correlation", "CorrelateWithOutlierRanked")
reg <- summary(lm(exam ~ hours + sleep + practiceTests, sh))
say("regression: F = ", g(reg$fstatistic[1]), ", df = ", g(reg$fstatistic[2]), ", df2 = ", g(reg$fstatistic[3]),
    ", p = ", g(pf(reg$fstatistic[1], reg$fstatistic[2], reg$fstatistic[3], lower.tail = FALSE)),
    ", R squared = ", g(reg$r.squared), ", adjusted R squared = ", g(reg$adj.r.squared))
for (r in rownames(reg$coefficients)) say("    coefficient ", r, ": ", paste(c("estimate", "standard error", "t", "p"), "=", g(reg$coefficients[r, ]), collapse = ", "))
write_example("Correlation", "Regression")
cc <- data("CourseChoices")
chi_lines <- function(tab, label) {
    ch <- suppressWarnings(chisq.test(tab, correct = FALSE))
    v <- sqrt(ch$statistic / (sum(tab) * (min(dim(tab)) - 1)))
    say(label, ": chi-squared = ", g(ch$statistic), ", df = ", g(ch$parameter), ", p = ", g(ch$p.value), ", Cramer's V = ", g(v),
        ", smallest expected count = ", g(min(ch$expected)), ", cells expecting fewer than 5 = ", sum(ch$expected < 5), " of ", length(ch$expected))
}
chi_lines(table(cc$year, cc$major), "chi-squared test of independence, year by major")
write_example("Correlation", "CorrelateCategories")

# ---- Categories

gof <- chisq.test(table(cc$major))
say("goodness of fit (equal proportions): chi-squared = ", g(gof$statistic), ", df = ", g(gof$parameter), ", p = ", g(gof$p.value),
    ", counts = ", paste(names(table(cc$major)), table(cc$major), collapse = ", "))
write_example("Categories", "GoodnessOfFit")
chi_lines(table(cc$year, cc$major), "chi-squared test of independence, year by major")
pairwise_chi <- function(frame) {
    yrs <- levels(frame$year); combos <- combn(yrs, 2)
    for (k in seq_len(ncol(combos))) {
        sub <- droplevels(frame[frame$year %in% combos[, k], ])
        ch <- suppressWarnings(chisq.test(table(sub$year, sub$major), correct = FALSE))
        say("    pair ", combos[1, k], " - ", combos[2, k], ": chi-squared = ", g(ch$statistic), ", df = ", g(ch$parameter), ", p = ", g(ch$p.value),
            ", Bonferroni p = ", g(min(1, ch$p.value * ncol(combos))))
    }
}
say("pairwise chi-squared tests (no continuity correction):"); pairwise_chi(cc)
write_example("Categories", "CompareSeveralCategories")
sc <- data("SmallCourseChoices")
chi_lines(table(sc$year, sc$major), "chi-squared test of independence, year by major (24 students)")
write_example("Categories", "CompareSeveralCategoriesSmall")
sk <- data("SkillsCheck")
before <- sk[sk$time == "Before", ]; after <- sk[sk$time == "After", ]
before <- before[order(before$person), ]; after <- after[order(after$person), ]
mc_lines <- function(a, b, label) {
    tab <- table(a, b)
    for (correct in c(TRUE, FALSE)) {
        m <- mcnemar.test(tab, correct = correct)
        say(label, if (correct) " with" else " without", " continuity correction: chi-squared = ", g(m$statistic), ", df = ", g(m$parameter), ", p = ", g(m$p.value))
    }
    say("table (rows first, columns second): ", paste(capture.output(print(tab)), collapse = " | "))
}
mc_lines(factor(before$result, c("Fail", "Pass")), factor(after$result, c("Fail", "Pass")), "McNemar (Before by After)")
write_example("Categories", "CompareTwoRelatedCategories")
lmh <- c("Low", "Medium", "High")
mb <- mcnemar.test(table(factor(before$confidence, lmh), factor(after$confidence, lmh)))
say("McNemar-Bowker: chi-squared = ", g(mb$statistic), ", df = ", g(mb$parameter), ", p = ", g(mb$p.value))
say("table: ", paste(capture.output(print(table(factor(before$confidence, lmh), factor(after$confidence, lmh)))), collapse = " | "))
write_example("Categories", "CompareTwoRelatedCategoriesSeveralLevels")
pc <- data("PassFailCheckpoints")
pcw <- wide(pc, "person", "checkpoint", "result")
passes <- sapply(pcw[, -1], function(v) as.integer(v == "Pass"))
q <- cochran_q(passes)
say("Cochran's Q: Q = ", g(q[1]), ", df = ", g(q[2]), ", p = ", g(q[3]), ", pass counts = ", paste(colSums(passes), collapse = ", "))
pair_mcnemar <- function() {
    cols <- colnames(passes); combos <- combn(seq_along(cols), 2)
    for (k in seq_len(ncol(combos))) {
        a <- factor(passes[, combos[1, k]], 0:1); b <- factor(passes[, combos[2, k]], 0:1)
        for (correct in c(TRUE, FALSE)) {
            m <- mcnemar.test(table(a, b), correct = correct)
            say("    pair ", sub("result.", "", cols[combos[1, k]]), " - ", sub("result.", "", cols[combos[2, k]]), if (correct) " (corrected)" else " (uncorrected)",
                ": chi-squared = ", g(m$statistic), ", p = ", g(m$p.value), ", Bonferroni p = ", g(min(1, m$p.value * ncol(combos))))
        }
    }
}
say("pairwise McNemar tests:"); pair_mcnemar()
write_example("Categories", "CompareSeveralRelatedCategories")

# ---- Checks

shapiro_lines(sleepHours$hours); write_example("Checks", "CheckNormality")
shapiro_lines(w$minutes); write_example("Checks", "CheckNormalitySkewed")
shapiro_groups(tm, "score", "method"); write_example("Checks", "CheckNormalityByGroup")
variance_lines(uneven, "score", "section"); write_example("Checks", "CheckEqualVariances")
variance_lines(uneven, "score", "section"); write_example("Checks", "CheckEqualVariancesAroundMean")
mt <- mauchly.test(lm(as.matrix(rww[, -1]) ~ 1), X = ~1)
say("Mauchly: W = ", g(mt$statistic), ", p = ", g(mt$p.value))
afex_rows(suppressMessages(aov_ez("person", "recall", rw, within = "week")), "repeated measures ANOVA, for the epsilons")
write_example("Checks", "CheckSphericity")
box_lines(to[, c("reading", "writing", "speaking")], to$program); write_example("Checks", "CheckEqualCovariances")
pt2 <- data("PretestPosttest")
slopes <- function(output) {
    a <- pes_table(lm(as.formula(paste(output, "~ program * pretest")), pt2), 2)
    anova_rows(a, paste("slopes check for", output, "(Type II; the program:pretest row is the check)"))
}
slopes("posttest"); write_example("Checks", "CheckEqualSlopes")
slopes("retest"); write_example("Checks", "CheckUnequalSlopes")
mv_lines(lm(cbind(posttest, confidence) ~ program * pretest, pt2), "multivariate slopes check (Type II; the program:pretest row is the check)", type = 2)
write_example("Checks", "CheckEqualSlopesSeveralOutputs")

# ---- Pairwise

pm <- function(test, label) say(label, ": ", paste(capture.output(print(test$p.value)), collapse = " | "))
tk_pairs <- function(frame, output, group) {
    tk <- TukeyHSD(aov(as.formula(paste(output, "~", group)), frame))[[1]]
    pairs <- do.call(rbind, strsplit(rownames(tk), "-"))
    pairs_lines("Tukey HSD (difference is second minus first)", data.frame(pairs[, 2], pairs[, 1], difference = tk[, 1], adjusted.p = tk[, 4]))
}
tk_pairs(tm, "score", "method"); write_example("Pairwise", "CompareMeansPairwise")
em <- as.data.frame(pairs(emmeans(lm(score ~ method, tm), "method"), adjust = "bonferroni"))
pairs_lines("estimated marginal means, Bonferroni", data.frame(sub(" - .*", "", em$contrast), sub(".* - ", "", em$contrast), difference = em$estimate, t = em$t.ratio, adjusted.p = em$p.value))
write_example("Pairwise", "CompareMeansForChosenPairs")
unfitted_t <- function(frame, output, group, equal) {
    lv <- levels(frame[[group]]); combos <- combn(lv, 2)
    for (k in seq_len(ncol(combos))) {
        a <- frame[[output]][frame[[group]] == combos[1, k]]; b <- frame[[output]][frame[[group]] == combos[2, k]]
        tt <- t.test(a, b, var.equal = equal)
        say("    pair ", combos[1, k], " - ", combos[2, k], ": difference = ", g(mean(a) - mean(b)), ", t = ", g(tt$statistic), ", df = ", g(tt$parameter),
            ", p = ", g(tt$p.value), ", Bonferroni p = ", g(min(1, tt$p.value * ncol(combos))))
    }
}
say("pairwise Student's t-tests, each pair alone:"); unfitted_t(tm, "score", "method", TRUE)
pooled <- pairwise.t.test(tm$score, tm$method, p.adjust.method = "bonferroni", pool.sd = TRUE)
pm(pooled, "pairwise t-tests with the pooled standard deviation of all groups (pairwise.t.test's default), Bonferroni (p values)")
unadjusted <- pairwise.t.test(tm$score, tm$method, p.adjust.method = "none", pool.sd = TRUE)
pm(unadjusted, "the same, unadjusted (p values)")
write_example("Pairwise", "CompareMeansEachPairSeparately")
pairs_lines("Games-Howell", data.frame(gh$group1, gh$group2, difference = gh$estimate, adjusted.p = gh$p.adj)); write_example("Pairwise", "CompareMeansPairwiseUnequalVariances")
say("pairwise Welch's t-tests:"); unfitted_t(uneven, "score", "section", FALSE); write_example("Pairwise", "CompareMeansEachPairSeparatelyUnequalVariances")
paired_pairs <- function() {
    weeks <- colnames(rww)[-1]; combos <- combn(weeks, 2)
    for (k in seq_len(ncol(combos))) {
        tt <- t.test(rww[[combos[1, k]]], rww[[combos[2, k]]], paired = TRUE)
        say("    pair ", sub("recall.", "", combos[1, k]), " - ", sub("recall.", "", combos[2, k]), ": difference = ", g(mean(rww[[combos[1, k]]] - rww[[combos[2, k]]])),
            ", t = ", g(tt$statistic), ", p = ", g(tt$p.value), ", Bonferroni p = ", g(min(1, tt$p.value * ncol(combos))))
    }
}
say("pairwise paired t-tests:"); paired_pairs(); write_example("Pairwise", "CompareRelatedMeansEachPairSeparately")
pm(kwAllPairsNemenyiTest(rating ~ clinic, sr, dist = "Chisquare"), "Nemenyi, chi-squared approximation (p values)")
pm(kwAllPairsNemenyiTest(rating ~ clinic, sr, dist = "Tukey"), "Nemenyi, Tukey-Kramer approximation (p values)")
write_example("Pairwise", "CompareRankedMeansPairwise")
pm(kwAllPairsDunnTest(rating ~ clinic, sr, p.adjust.method = "bonferroni"), "Dunn, Bonferroni (p values)")
write_example("Pairwise", "CompareRankedMeansForChosenPairs")
pm(kwAllPairsConoverTest(rating ~ clinic, sr, p.adjust.method = "bonferroni"), "Conover-Iman, Bonferroni (p values)")
write_example("Pairwise", "CompareRankedMeansPairwiseBuiltOnSignificantTest")
pmw <- suppressWarnings(pairwise.wilcox.test(sr$rating, sr$clinic, p.adjust.method = "bonferroni", exact = FALSE))
pm(pmw, "pairwise Mann-Whitney, normal approximation with continuity correction, Bonferroni (p values)")
write_example("Pairwise", "CompareRankedMeansEachPairSeparately")
rwo <- rw[order(rw$person, rw$week), ]
pm(frdAllPairsNemenyiTest(rwo$recall, rwo$week, rwo$person), "Nemenyi for related samples (p values)")
write_example("Pairwise", "CompareRelatedRankedMeansPairwise")
friedman_pairs <- function(kind) {
    ranks <- t(apply(as.matrix(rww[, -1]), 1, rank)); n <- nrow(ranks); k <- ncol(ranks)
    combos <- combn(k, 2)
    for (c in seq_len(ncol(combos))) {
        i <- combos[1, c]; j <- combos[2, c]
        if (kind == "Dunn") {
            z <- (mean(ranks[, i]) - mean(ranks[, j])) / sqrt(k * (k + 1) / (6 * n)); p <- 2 * pnorm(-abs(z)); stat <- z
        } else {
            A <- sum(ranks^2); C <- n * k * (k + 1)^2 / 4; Rj <- colSums(ranks)
            T2 <- (k - 1) * (sum(Rj^2) - n * C) / (A - C)
            se <- sqrt(2 * (n * A - sum(Rj^2)) / ((n - 1) * (k - 1)))
            stat <- (Rj[i] - Rj[j]) / se; p <- 2 * pt(-abs(stat), (n - 1) * (k - 1))
        }
        say("    pair ", sub("recall.", "", colnames(rww)[i + 1]), " - ", sub("recall.", "", colnames(rww)[j + 1]), ": statistic = ", g(stat), ", p = ", g(p),
            ", Bonferroni p = ", g(min(1, p * ncol(combos))))
    }
}
say("Dunn for related samples, by formula (z = difference of mean ranks / sqrt(k(k + 1) / 6n)):"); friedman_pairs("Dunn")
write_example("Pairwise", "CompareRelatedRankedMeansForChosenPairs")
say("Conover for related samples, by formula (Conover 1999):"); friedman_pairs("Conover")
pm(frdAllPairsConoverTest(rwo$recall, rwo$week, rwo$person, p.adjust.method = "bonferroni"), "PMCMRplus frdAllPairsConoverTest, Bonferroni (p values; the library's comments say PMCMRplus differs)")
write_example("Pairwise", "CompareRelatedRankedMeansPairwiseBuiltOnSignificantTest")
pw2 <- suppressWarnings(pairwise.wilcox.test(rwo$recall, rwo$week, paired = TRUE, p.adjust.method = "bonferroni", exact = FALSE))
pm(pw2, "pairwise paired Wilcoxon, normal approximation with continuity correction, Bonferroni (p values)")
write_example("Pairwise", "CompareRelatedRankedMeansEachPairSeparately")
say("pairwise chi-squared tests (no continuity correction):"); pairwise_chi(cc); write_example("Pairwise", "CompareCategoriesPairwise")
say("pairwise McNemar tests:"); pair_mcnemar(); write_example("Pairwise", "CompareRelatedCategoriesPairwise")

# ---- Control variables and random effects

ancova <- function(output) {
    slopes(output)
    for (type in 2:3) anova_rows(pes_table(lm(as.formula(paste(output, "~ program + pretest")), pt2), type), paste0("ANCOVA, Type ", if (type == 2) "II" else "III"))
    em <- emmeans(lm(as.formula(paste(output, "~ program + pretest")), pt2), "program")
    say("adjusted means: ", paste(as.data.frame(em)$program, g(as.data.frame(em)$emmean), collapse = ", "))
    pr <- as.data.frame(pairs(em, adjust = "bonferroni"))
    pairs_lines("adjusted mean differences, Bonferroni", data.frame(sub(" - .*", "", pr$contrast), sub(".* - ", "", pr$contrast), difference = pr$estimate, t = pr$t.ratio, adjusted.p = pr$p.value))
}
ancova("posttest"); write_example("Models", "CompareMeansWithControl")
ancova("retest"); write_example("Models", "CompareMeansWithControlUnequalSlopes")
mv_lines(lm(cbind(posttest, confidence) ~ program * pretest, pt2), "multivariate slopes check (Type II)", type = 2)
mv_lines(lm(cbind(posttest, confidence) ~ program + pretest, pt2), "MANCOVA, Type II", type = 2)
mv_lines(lm(cbind(posttest, confidence) ~ program + pretest, pt2), "MANCOVA, Type III", type = 3)
write_example("Models", "CompareMeansOfSeveralOutputsWithControl")
fit <- suppressMessages(suppressWarnings(aov_car(score ~ group + experience + Error(person / session), pg, factorize = FALSE, type = 2)))
afex_rows(fit, "repeated measures ANCOVA (experience a covariate, factorize = FALSE, Type II)")
write_example("Models", "CompareSeveralRelatedMeansWithControl")
cs <- data("ClassroomScores")
mixed_lines <- function(formula, label) {
    for (reml in c(TRUE, FALSE)) {
        m <- lmer(formula, cs, REML = reml)
        vc <- as.data.frame(VarCorr(m))
        say(label, if (reml) " (REML)" else " (maximum likelihood)", ": log likelihood = ", g(as.numeric(logLik(m))),
            "; variances: ", paste(paste(vc$grp, vc$var1, vc$var2), "=", g(vc$vcov), collapse = ", "))
        co <- summary(m)$coefficients
        for (r in rownames(co)) say("    fixed ", r, ": estimate = ", g(co[r, "Estimate"]), ", standard error = ", g(co[r, "Std. Error"]), ", z = ", g(co[r, "t value"]), ", p (normal) = ", g(2 * pnorm(-abs(co[r, "t value"]))))
    }
}
mixed_lines(score ~ hours + (1 | classroom), "random intercepts"); write_example("Models", "MixedModel")
mixed_lines(score ~ hours + (1 + hours | classroom), "random intercepts and slopes, correlated")
mixed_lines(score ~ hours + (1 | classroom) + (0 + hours | classroom), "random intercepts and slopes, uncorrelated")
write_example("Models", "MixedModelRandomSlope")

# ---- Components

components <- function(items, label) {
    b <- cortest.bartlett(cor(items), nrow(items))
    say("Bartlett's test of sphericity: chi-squared = ", g(b$chisq), ", df = ", g(b$df), ", p = ", g(b$p.value))
    k <- KMO(items)
    say("Kaiser-Meyer-Olkin: overall = ", g(k$MSA), "; each item: ", paste(names(k$MSAi), g(k$MSAi), collapse = ", "))
    e <- eigen(cor(items))$values
    say("eigenvalues: ", paste(g(e), collapse = ", "))
    say("proportions of variance: ", paste(g(e / sum(e)), collapse = ", "))
    kept <- max(1, sum(e > 1))
    say("components with eigenvalue above 1: ", kept)
    if (kept > 1) {
        p <- principal(items, nfactors = kept, rotate = "varimax")
        say("varimax loadings: ", paste(capture.output(print(unclass(p$loadings))), collapse = " | "))
    }
}
components(data("SurveyItems")[, -1], "SurveyItems"); write_example("Components", "PrincipalComponentAnalysis")
components(data("UnrelatedItems")[, -1], "UnrelatedItems"); write_example("Components", "PrincipalComponentAnalysisUnrelated")

# ---- Choices

anova_rows(pes_table(lm(score ~ method, tm), 2), "one-way ANOVA alone (with partial eta squared)"); write_example("Choices", "TestAlone")
for (name in c("NoTestRankedFactorial", "NoTestCategoricalTwoInputs", "NoTestUnequalVariancesFactorial", "NoTestMixedInputs")) {
    say("No R numbers: the system should choose no test and give its reason.")
    write_example("Choices", name)
}
# ---- Reference levels, directional and expected-value hypotheses (RedesignAdoption.md, 2026-12-10)

tt_line <- function(label, r) say(label, ": t = ", g(r$statistic), ", df = ", g(r$parameter), ", p = ", g(r$p.value))
ta <- tut$score[tut$tutoring == "Tutored"]; tb <- tut$score[tut$tutoring == "Untutored"]
tt_line("Welch's t-test, Tutored minus Untutored, alternative greater", t.test(ta, tb, alternative = "greater"))
say("d (pooled standard deviation) = ", g(cohens_d_two(ta, tb)))
write_example("Means", "CompareTwoMeansGreater")
tt_line("Welch's t-test, Tutored minus Untutored, alternative greater, mu = 5", t.test(ta, tb, alternative = "greater", mu = 5))
sp <- sqrt((29 * var(ta) + 29 * var(tb)) / 58)
say("d against 5 = (difference - 5) / pooled SD = ", g((mean(ta) - mean(tb) - 5) / sp))
write_example("Means", "CompareTwoMeansExpectedDifference")
tt_line("paired t-test, After minus Before, alternative less", t.test(pw$stress.After, pw$stress.Before, paired = TRUE, alternative = "less"))
write_example("Means", "CompareTwoRelatedMeansLess")
tt_line("one-sample t-test against 8, alternative less", t.test(sleepHours$hours, mu = 8, alternative = "less"))
write_example("Means", "CompareToValueLess")
gx <- chisq.test(table(cc$major), p = c(0.4, 0.3, 0.15, 0.15))
say("goodness of fit against 0.4, 0.3, 0.15, 0.15 (Biology, Business, Education, Engineering): chi-squared = ", g(gx$statistic), ", df = ", g(gx$parameter), ", p = ", g(gx$p.value))
write_example("Categories", "GoodnessOfFitExpected")
# dummy (treatment) coding, as the system codes a reference level; the rest of this file uses sum-to-zero
saved_contrasts <- options(contrasts = c("contr.treatment", "contr.poly"))
pgr <- pg; pgr$group <- relevel(pgr$group, "SelfTaught")
for (reml in c(TRUE, FALSE)) {
    m <- lmer(score ~ group + (1 | person), pgr, REML = reml)
    co <- summary(m)$coefficients
    say("score ~ group + (1 | person), SelfTaught the reference", if (reml) " (REML)" else " (maximum likelihood)", ": log likelihood = ", g(as.numeric(logLik(m))))
    for (r in rownames(co)) say("    fixed ", r, ": estimate = ", g(co[r, "Estimate"]), ", standard error = ", g(co[r, "Std. Error"]), ", z = ", g(co[r, "t value"]))
}
options(saved_contrasts)
write_example("Models", "MixedModelReferenceLevel")
anova_rows(pes_table(lm(score ~ method, tm), 2), "one-way ANOVA (ExpectGreaterThan is ignored)")
write_example("Choices", "DirectionNotApplied")

cat("Wrote", length(list.files(".", pattern = "Example\\.txt$", recursive = TRUE)), "files\n")
