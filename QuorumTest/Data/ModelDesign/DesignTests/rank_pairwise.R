# Nemenyi's and Conover-Iman's pairwise tests after Kruskal-Wallis, by formula
# (PMCMRplus isn't installed). Writes r_rank_values.csv: route,case,quantity,value,note.
#
# Nemenyi, chi-squared approximation with the tie correction (Sachs 1997, the
# form PMCMRplus's kwAllPairsNemenyiTest(dist = "Chisquare") uses):
#   x2 = (Ri - Rj)^2 / (N (N + 1) / 12 (1/ni + 1/nj)) / C,  C = 1 - T / (N^3 - N),
#   T = sum over tied groups of t^3 - t;  p = P(chi-squared with k - 1 df > x2).
# Conover-Iman (Conover 1999; PMCMRplus's kwAllPairsConoverTest):
#   S2 = (sum of r^2 - N (N + 1)^2 / 4) / (N - 1),  H the tie-corrected Kruskal-Wallis statistic,
#   t = (Ri - Rj) / sqrt(S2 (N - 1 - H) / (N - k) (1/ni + 1/nj)),  df N - k, two-sided p,
#   and p times the number of pairs (at most 1) for Bonferroni.
# Pairs are A-B with A < B in code-point order; signed values are mean rank of A minus B.
Sys.setlocale("LC_COLLATE", "C")
rows <- list()
add <- function(route, cs, q, v, note = "") rows[[length(rows) + 1]] <<- data.frame(route = route, case = cs, quantity = q, value = sprintf("%.17g", v), note = note)
cases <- list(six_count_groups = c("six_count_groups.csv", "count", "spray"), six_unequal_groups = c("six_unequal_groups.csv", "weight", "feed"))
for (cs in names(cases)) {
  d <- read.csv(file.path("..", "Datasets", cases[[cs]][1]))
  y <- d[[cases[[cs]][2]]]; g <- as.character(d[[cases[[cs]][3]]])
  r <- rank(y); N <- length(y); lv <- sort(unique(g)); k <- length(lv)
  Rm <- tapply(r, g, mean)[lv]; n <- table(g)[lv]
  tt <- table(y); Tsum <- sum(tt^3 - tt); C <- 1 - Tsum / (N^3 - N)
  H <- kruskal.test(y, factor(g))$statistic
  S2 <- (sum(r^2) - N * (N + 1)^2 / 4) / (N - 1)
  m <- k * (k - 1) / 2
  for (i in 1:(k - 1)) for (j in (i + 1):k) {
    nm <- paste0(lv[i], "-", lv[j]); d0 <- Rm[[i]] - Rm[[j]]; w <- 1 / n[[i]] + 1 / n[[j]]
    x2 <- d0^2 / (N * (N + 1) / 12 * w) / C
    add("nemenyi", cs, paste0("chi2:", nm), x2); add("nemenyi", cs, paste0("p:", nm), pchisq(x2, k - 1, lower.tail = FALSE))
    t <- d0 / sqrt(S2 * (N - 1 - H) / (N - k) * w); p <- 2 * pt(-abs(t), N - k)
    add("conover", cs, paste0("t:", nm), t); add("conover", cs, paste0("p:", nm), p); add("conover", cs, paste0("p_bonferroni:", nm), min(1, p * m))
  }
}
write.csv(do.call(rbind, rows), "r_rank_values.csv", row.names = FALSE)
cat(length(rows), "rows\n")
