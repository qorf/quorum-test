# Checks the expected values of quorum-test's OneSidedInformationTest
# (SourceCode/Tests/Science/Tests/CompareMeansTests) with R. The data are
# the test's own small made-up data. Run: Rscript OneSidedInformation.R
signed <- function(d) {
    d <- d[d != 0]                       # zeros are dropped
    r <- rank(abs(d))                    # average ranks for ties
    ties <- table(r)
    cat("    used:", length(d), "\n")
    cat("    positive rank sum:", sum(r[d > 0]), "\n")
    cat("    negative rank sum:", sum(r[d < 0]), "\n")
    cat("    tie correction sum:", sum(ties^3 - ties), "\n")
}

cat("one-sample signed-rank against 0\n")
x <- c(1, 2, 2, 3, 5, 6, -1, -2)
signed(x)
cat("    wilcox.test V:", suppressWarnings(wilcox.test(x, mu = 0, exact = FALSE))$statistic, "\n")

cat("paired signed-rank, before minus after\n")
before <- c(5, 6, 7, 8); after <- c(3, 6, 9, 5)
signed(before - after)
cat("    wilcox.test V:", suppressWarnings(wilcox.test(before, after, paired = TRUE, exact = FALSE))$statistic, "\n")
cat("  after minus before\n")
signed(after - before)

cat("Mann-Whitney, A and B\n")
a <- c(1, 3, 5, 7); b <- c(2, 4, 6, 6)
r <- rank(c(a, b))
ra <- sum(r[1:4]); rb <- sum(r[5:8])
cat("    rank sums: A", ra, "B", rb, "\n")
cat("    U (rank sum - n(n + 1) / 2): A", ra - 4 * 5 / 2, "B", rb - 4 * 5 / 2, "\n")
cat("    wilcox.test W, A first:", suppressWarnings(wilcox.test(a, b, exact = FALSE))$statistic,
    " B first:", suppressWarnings(wilcox.test(b, a, exact = FALSE))$statistic, "\n")
ties <- table(r)
cat("    tie correction sum:", sum(ties^3 - ties), "\n")

cat("McNemar, before by after\n")
answers <- data.frame(before = c(rep("no", 3), rep("yes", 4), rep("no", 5), rep("yes", 2)),
                      after = c(rep("no", 3), rep("yes", 4), rep("yes", 5), rep("no", 2)))
tab <- table(before = answers$before, after = answers$after)
print(tab)
cat("    mcnemar.test without correction: chi-squared =", mcnemar.test(tab, correct = FALSE)$statistic, "\n")
