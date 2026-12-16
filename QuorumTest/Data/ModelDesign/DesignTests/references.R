# Reference values for the statistics design tests, computed in R.
# Reads ONLY the CSV files in ../Datasets, so the numbers come from exactly the
# data the Quorum tests load. Writes r_values.csv (route,case,quantity,value,note).
# Run from this folder: Rscript references.R   (then python3 references.py)
suppressMessages({library(car); library(afex); library(rstatix)})
options(warn = 1)

D <- function(name) read.csv(file.path("..", "Datasets", paste0(name, ".csv")),
                             stringsAsFactors = TRUE, na.strings = "", check.names = FALSE)

rows <- list()
add <- function(route, case, quantity, value, note = "") {
  v <- if (is.null(value) || length(value) == 0 || is.na(value)) "" else sprintf("%.17g", as.numeric(value))
  rows[[length(rows) + 1]] <<- data.frame(route = route, case = case, quantity = quantity,
                                          value = v, note = note, stringsAsFactors = FALSE)
}
# Pair label with the two names in C-locale order, and whether a and b were swapped.
pairname <- function(a, b) { s <- sort(c(a, b), method = "radix"); paste0(s[1], "-", s[2]) }
swapped  <- function(a, b) sort(c(a, b), method = "radix")[1] != a
lv <- function(f) sort(levels(factor(f)), method = "radix")
hasties <- function(x) any(duplicated(x))

# ------------------------------------------------------------------ data
sleep <- D("paired_two_conditions"); mtcars <- D("cars"); gw <- D("two_groups_far_apart")
plant <- D("three_groups"); chick <- D("six_unequal_groups"); insect <- D("six_count_groups")
tooth <- D("two_factors_interaction"); warp <- D("two_factors_counts"); job <- D("two_factors_unbalanced")
a3 <- D("three_factors_unbalanced"); iris <- D("three_groups_four_measures"); multi <- D("two_groups_three_measures")
faith <- D("bimodal_pairs"); airq <- D("skewed_with_missing"); swiss <- D("five_predictors"); longley <- D("collinear_series")
usa <- D("one_dominant_component"); hec <- D("three_category_counts"); survey <- D("small_expected_counts"); mice2 <- D("before_after")
selfe <- D("three_times"); rma <- D("two_within_missing"); rmw <- D("four_times_wide"); rmwl <- D("four_times")
anx <- D("mixed_three_groups"); mau <- D("mixed_unbalanced"); perf <- D("two_between_one_within"); wl <- D("one_between_two_within")
chi2i <- D("two_by_two_table"); mcn <- D("paired_yes_no"); mcp <- D("paired_approval")
coch <- D("three_days_yes_no"); task <- D("three_tasks_yes_no")

# ------------------------------------------------------------------ 1, 2 one sample
one <- list(paired_two_conditions = list(sleep$extra, 0), cars = list(mtcars$mpg, 20), two_groups_far_apart = list(gw$weight, 75))
for (cs in names(one)) {
  x <- one[[cs]][[1]]; mu <- one[[cs]][[2]]
  tt <- t.test(x, mu = mu)
  add("one_sample_t", cs, "mean", mean(x))
  add("one_sample_t", cs, "t", tt$statistic); add("one_sample_t", cs, "df", tt$parameter)
  add("one_sample_t", cs, "p", tt$p.value)
  d <- x - mu; nz <- d[d != 0]; n <- length(nz)
  ties <- hasties(abs(nz)); zeros <- any(d == 0)
  note <- sprintf("mu=%g; n=%d nonzero of %d; %s; %s", mu, n, length(d),
                  if (zeros) "zeros dropped (Wilcoxon's method)" else "no zeros",
                  if (ties) "ties in |d|, tie-corrected variance" else "no ties")
  w0 <- suppressWarnings(wilcox.test(x, mu = mu, exact = FALSE, correct = FALSE))
  w1 <- suppressWarnings(wilcox.test(x, mu = mu, exact = FALSE, correct = TRUE))
  add("one_sample_wilcoxon", cs, "V", w0$statistic, note)
  if (!ties && !zeros) add("one_sample_wilcoxon", cs, "p_exact", wilcox.test(x, mu = mu, exact = TRUE)$p.value, note)
  else add("one_sample_wilcoxon", cs, "p_exact", NA, "empty: ties or zeros, no exact distribution")
  r <- rank(abs(nz)); tt3 <- table(r)
  sig <- sqrt(n * (n + 1) * (2 * n + 1) / 24 - sum(tt3^3 - tt3) / 48)
  add("one_sample_wilcoxon", cs, "p_normal", w0$p.value, note)
  add("one_sample_wilcoxon", cs, "p_normal_cc", w1$p.value, note)
  add("one_sample_wilcoxon", cs, "z", (w0$statistic - n * (n + 1) / 4) / sig, paste(note, "; z from V, no continuity correction"))
}

# ------------------------------------------------------------------ 3, 11 two samples
two <- list(paired_two_conditions = list(sleep, "extra", "group"), cars = list(mtcars, "mpg", "am"),
            two_groups_far_apart = list(gw, "weight", "group"))
for (cs in names(two)) {
  df <- two[[cs]][[1]]; y <- df[[two[[cs]][[2]]]]; g <- factor(df[[two[[cs]][[3]]]])
  L <- lv(g); x1 <- y[g == L[1]]; x2 <- y[g == L[2]]
  nt <- sprintf("first group %s, second %s (t = first minus second)", L[1], L[2])
  s <- t.test(x1, x2, var.equal = TRUE); w <- t.test(x1, x2, var.equal = FALSE)
  add("two_sample_t", cs, "t_student", s$statistic, nt); add("two_sample_t", cs, "df_student", s$parameter, nt)
  add("two_sample_t", cs, "p_student", s$p.value, nt); add("two_sample_t", cs, "t_welch", w$statistic, nt)
  add("two_sample_t", cs, "df_welch", w$parameter, nt); add("two_sample_t", cs, "p_welch", w$p.value, nt)
  ties <- hasties(c(x1, x2)); n1 <- length(x1); n2 <- length(x2); N <- n1 + n2
  nm <- sprintf("first group %s; %s", L[1], if (ties) "ties, tie-corrected variance" else "no ties")
  m0 <- suppressWarnings(wilcox.test(x1, x2, exact = FALSE, correct = FALSE))
  m1 <- suppressWarnings(wilcox.test(x1, x2, exact = FALSE, correct = TRUE))
  add("mann_whitney", cs, "W", m0$statistic, nm); add("mann_whitney", cs, "U", m0$statistic, paste(nm, "; U of the first group equals R's W"))
  if (!ties) add("mann_whitney", cs, "p_exact", wilcox.test(x1, x2, exact = TRUE)$p.value, nm)
  else add("mann_whitney", cs, "p_exact", NA, "empty: ties, no exact distribution")
  tb <- table(rank(c(x1, x2)))
  sig <- sqrt(n1 * n2 / 12 * ((N + 1) - sum(tb^3 - tb) / (N * (N - 1))))
  add("mann_whitney", cs, "p_normal", m0$p.value, nm); add("mann_whitney", cs, "p_normal_cc", m1$p.value, nm)
  add("mann_whitney", cs, "z", (m0$statistic - n1 * n2 / 2) / sig, paste(nm, "; z from W, no continuity correction"))
}

# ------------------------------------------------------------------ 4, 13 paired
sl <- sleep[order(sleep$ID), ]
pairs <- list(paired_two_conditions = list(sl$extra[sl$group == "G1"], sl$extra[sl$group == "G2"], "G1 minus G2, paired by ID"),
              before_after = list(mice2$before, mice2$after, "before minus after"))
for (cs in names(pairs)) {
  a <- pairs[[cs]][[1]]; b <- pairs[[cs]][[2]]; nt <- pairs[[cs]][[3]]
  tt <- t.test(a, b, paired = TRUE)
  add("paired_t", cs, "t", tt$statistic, nt); add("paired_t", cs, "df", tt$parameter, nt)
  add("paired_t", cs, "p", tt$p.value, nt); add("paired_t", cs, "mean_difference", mean(a - b), nt)
  d <- a - b; nz <- d[d != 0]; n <- length(nz); ties <- hasties(abs(nz)); zeros <- any(d == 0)
  note <- sprintf("%s; n=%d nonzero of %d; %s; %s", nt, n, length(d), if (zeros) "zeros dropped" else "no zeros",
                  if (ties) "ties in |d|, tie-corrected variance" else "no ties")
  w0 <- suppressWarnings(wilcox.test(a, b, paired = TRUE, exact = FALSE, correct = FALSE))
  w1 <- suppressWarnings(wilcox.test(a, b, paired = TRUE, exact = FALSE, correct = TRUE))
  add("wilcoxon_signed_rank", cs, "V", w0$statistic, note)
  if (!ties && !zeros) add("wilcoxon_signed_rank", cs, "p_exact", wilcox.test(a, b, paired = TRUE, exact = TRUE)$p.value, note)
  else add("wilcoxon_signed_rank", cs, "p_exact", NA, "empty: ties or zeros, no exact distribution")
  tb <- table(rank(abs(nz)))
  sig <- sqrt(n * (n + 1) * (2 * n + 1) / 24 - sum(tb^3 - tb) / 48)
  add("wilcoxon_signed_rank", cs, "p_normal", w0$p.value, note)
  add("wilcoxon_signed_rank", cs, "p_normal_cc", w1$p.value, note)
  add("wilcoxon_signed_rank", cs, "z", (w0$statistic - n * (n + 1) / 4) / sig, paste(note, "; no continuity correction"))
}

# ------------------------------------------------------------------ 5, 6, 12, 24-25, 28-31 one factor
ow <- list(three_groups = list(plant, "weight", "group"), six_unequal_groups = list(chick, "weight", "feed"),
           six_count_groups = list(insect, "count", "spray"))
for (cs in names(ow)) {
  df <- ow[[cs]][[1]]; y <- df[[ow[[cs]][[2]]]]; g <- factor(df[[ow[[cs]][[3]]]])
  a <- anova(lm(y ~ g))
  add("one_way_anova", cs, "F", a$`F value`[1]); add("one_way_anova", cs, "df", a$Df[1])
  add("one_way_anova", cs, "dferror", a$Df[2]); add("one_way_anova", cs, "p", a$`Pr(>F)`[1])
  add("one_way_anova", cs, "eta_squared", a$`Sum Sq`[1] / sum(a$`Sum Sq`))
  w <- oneway.test(y ~ g, var.equal = FALSE)
  add("welch_anova", cs, "F", w$statistic); add("welch_anova", cs, "df1", w$parameter[1])
  add("welch_anova", cs, "df2", w$parameter[2]); add("welch_anova", cs, "p", w$p.value)
  k <- kruskal.test(y ~ g)
  add("kruskal_wallis", cs, "H", k$statistic, "tie corrected"); add("kruskal_wallis", cs, "df", k$parameter)
  add("kruskal_wallis", cs, "p", k$p.value)
  lm_ <- leveneTest(y ~ g, center = median); lmn <- leveneTest(y ~ g, center = mean)
  add("levene", cs, "F", lm_$`F value`[1], "median-centered (Brown-Forsythe)"); add("levene", cs, "df1", lm_$Df[1])
  add("levene", cs, "df2", lm_$Df[2]); add("levene", cs, "p", lm_$`Pr(>F)`[1], "median-centered")
  add("levene", cs, "F_mean", lmn$`F value`[1], "mean-centered"); add("levene", cs, "p_mean", lmn$`Pr(>F)`[1], "mean-centered")
  tk <- TukeyHSD(aov(y ~ g))$g
  for (r in rownames(tk)) {
    p2 <- strsplit(r, "-")[[1]]  # "B-A" means mean(B) - mean(A)
    if (length(p2) != 2) stop("level name with '-': ", r)
    sgn <- if (swapped(p2[1], p2[2])) -1 else 1
    add("tukey", cs, paste0("diff:", pairname(p2[1], p2[2])), sgn * tk[r, "diff"], "diff:A-B = mean(A) - mean(B)")
    add("tukey", cs, paste0("p:", pairname(p2[1], p2[2])), tk[r, "p adj"])
  }
  if (cs %in% c("three_groups", "six_count_groups")) {
    gh <- games_howell_test(data.frame(y = y, g = g), y ~ g)
    for (i in seq_len(nrow(gh))) add("games_howell", cs, paste0("p:", pairname(gh$group1[i], gh$group2[i])), gh$p.adj[i])
  }
  if (cs %in% c("three_groups", "six_unequal_groups")) {
    pp <- pairwise.t.test(y, g, p.adjust.method = "bonferroni", pool.sd = TRUE)$p.value
    pu <- pairwise.t.test(y, g, p.adjust.method = "bonferroni", pool.sd = FALSE)$p.value
    for (i in rownames(pp)) for (j in colnames(pp)) if (!is.na(pp[i, j])) {
      add("pairwise_t_bonferroni", cs, paste0("p_pooled:", pairname(i, j)), pp[i, j], "pooled SD, df = N - k, Bonferroni")
      add("pairwise_t_bonferroni", cs, paste0("p_unpooled:", pairname(i, j)), pu[i, j], "Welch t per pair, Bonferroni")
    }
  }
  if (cs %in% c("six_count_groups", "six_unequal_groups")) {
    dn <- dunn_test(data.frame(y = y, g = g), y ~ g, p.adjust.method = "bonferroni")
    mr <- tapply(rank(y), g, mean)
    for (i in seq_len(nrow(dn))) {
      a1 <- dn$group1[i]; b1 <- dn$group2[i]; s <- sort(c(a1, b1), method = "radix")
      z <- sign(mr[s[1]] - mr[s[2]]) * abs(dn$statistic[i])
      add("dunn", cs, paste0("z:", pairname(a1, b1)), z, "z:A-B = (mean rank A - mean rank B)/se, tie corrected")
      add("dunn", cs, paste0("p:", pairname(a1, b1)), dn$p[i], "unadjusted")
      add("dunn", cs, paste0("p_bonferroni:", pairname(a1, b1)), dn$p.adj[i])
    }
  }
}

# ------------------------------------------------------------------ 7 factorial Type II
fac <- list(two_factors_interaction = list(tooth, "len", c("supp", "dose")), two_factors_counts = list(warp, "breaks", c("wool", "tension")),
            two_factors_unbalanced = list(job, "score", c("gender", "education_level")),
            three_factors_unbalanced = list(a3, "Cholesterol", c("Sex", "Risk", "Drug")))
for (cs in names(fac)) {
  df <- fac[[cs]][[1]]; dv <- fac[[cs]][[2]]; fs <- fac[[cs]][[3]]
  df <- df[complete.cases(df[, c(dv, fs)]), ]
  note <- if (nrow(df) < nrow(fac[[cs]][[1]])) sprintf("%d rows with missing %s dropped", nrow(fac[[cs]][[1]]) - nrow(df), dv) else ""
  fml <- as.formula(paste(dv, "~", paste(fs, collapse = "*")))
  a <- Anova(lm(fml, data = df), type = 2)
  res <- "Residuals"
  for (src in setdiff(rownames(a), res)) {
    add("factorial_anova", cs, paste0("F:", src), a[src, "F value"], note)
    add("factorial_anova", cs, paste0("df:", src), a[src, "Df"], note)
    add("factorial_anova", cs, paste0("dferror:", src), a[res, "Df"], note)
    add("factorial_anova", cs, paste0("p:", src), a[src, "Pr(>F)"], note)
    add("factorial_anova", cs, paste0("ss:", src), a[src, "Sum Sq"], note)
  }
  add("factorial_anova", cs, "ss_residual", a[res, "Sum Sq"], note)
}

# ------------------------------------------------------------------ 8, 9, 26 repeated measures (afex, car)
mauchly_p <- function(W, n, pp, p) {
  rho <- 1 - (2 * pp^2 + pp + 2) / (6 * pp * n)
  z <- -n * rho * log(W); f <- pp * (pp + 1) / 2 - 1
  w2 <- function(pc) (pp + 2) * (pp - 1) * (pp - 2) * (2 * pp^3 + 6 * pp^2 + 3 * pc + 2) / (288 * (n * pp * rho)^2)
  P1 <- pchisq(z, f, lower.tail = FALSE); P2 <- pchisq(z, f + 4, lower.tail = FALSE)
  c(chi2 = z, df = f, p_r = P1 + w2(p) * (P2 - P1), p_contrasts = P1 + w2(pp) * (P2 - P1))
}
rm_case <- function(route, cs, df, dv, id, between, within, note = "") {
  df[[id]] <- factor(df[[id]])
  rhs <- if (length(between)) paste(between, collapse = "*") else "1"
  fml <- as.formula(sprintf("%s ~ %s + Error(%s/(%s))", dv, rhs, id, paste(within, collapse = "*")))
  a <- suppressMessages(aov_car(fml, data = df, type = 2))
  s <- summary(a$Anova, multivariate = FALSE)
  u <- s$univariate.tests; ges <- suppressMessages(anova(a, es = "ges", correction = "none"))
  nlev <- sapply(within, function(w) nlevels(factor(df[[w]])))
  pcells <- prod(nlev); edf <- a$Anova$error.df
  out <- list()
  for (src in setdiff(rownames(u), "(Intercept)")) {
    add(route, cs, paste0("F:", src), u[src, "F value"], note)
    add(route, cs, paste0("df:", src), u[src, "num Df"], note)
    add(route, cs, paste0("dferror:", src), u[src, "den Df"], note)
    add(route, cs, paste0("p:", src), u[src, "Pr(>F)"], note)
    add(route, cs, paste0("ges:", src), ges[src, "ges"], note)
    wf <- intersect(strsplit(src, ":")[[1]], within)
    if (length(wf) == 0) next
    pp <- prod(nlev[wf] - 1)
    if (pp < 2) {
      for (q in c("mauchly_W", "mauchly_p_r", "mauchly_p_contrasts", "gg", "gg_p", "hf", "hf_p"))
        add(route, cs, paste0(q, ":", src), NA, "empty: within part has 2 levels, sphericity holds trivially (epsilon 1)")
      next
    }
    W <- s$sphericity.tests[src, "Test statistic"]; pr <- s$sphericity.tests[src, "p-value"]
    m <- mauchly_p(W, edf, pp, pcells)
    if (abs(m["p_r"] - pr) > 1e-12 * max(1, pr)) stop("Mauchly formula does not reproduce car for ", cs, " ", src)
    adj <- s$pval.adjustments
    nt <- paste0(note, if (nchar(note)) "; " else "", sprintf("Mauchly n = error df %d, %d contrasts, %d within cells", edf, pp, pcells))
    add(route, cs, paste0("mauchly_W:", src), W, nt)
    add(route, cs, paste0("mauchly_p_r:", src), pr, paste0(nt, "; R/car second-order term uses the within cell count"))
    add(route, cs, paste0("mauchly_p_contrasts:", src), m["p_contrasts"], paste0(nt, "; second-order term uses the contrast count throughout"))
    add(route, cs, paste0("gg:", src), adj[src, "GG eps"], nt)
    add(route, cs, paste0("gg_p:", src), adj[src, "Pr(>F[GG])"], nt)
    add(route, cs, paste0("hf:", src), adj[src, "HF eps"], paste0(nt, "; uncapped, R's (Lecoutre) formula with n = error df"))
    add(route, cs, paste0("hf_p:", src), adj[src, "Pr(>F[HF])"], paste0(nt, "; df scaled by min(1, hf)"))
    out[[src]] <- c(W = W, m, gg = adj[src, "GG eps"], hf = adj[src, "HF eps"], edf = edf)
  }
  invisible(out)
}
# rm_anova: subjects with any missing DesireToKill dropped, then mean over the other within factor.
rmac <- rma[!(rma$Subject %in% rma$Subject[is.na(rma$DesireToKill)]), ]
nrm <- sprintf("%d subjects with a missing DesireToKill dropped (%d left)", length(unique(rma$Subject)) - length(unique(rmac$Subject)), length(unique(rmac$Subject)))
rmd <- aggregate(DesireToKill ~ Subject + Disgustingness, data = rmac, FUN = mean)
rm_case("repeated_anova", "three_times", selfe, "score", "id", character(0), "time")
rm_case("repeated_anova", "one_within_two_levels", rmd, "DesireToKill", "Subject", character(0), "Disgustingness",
        paste(nrm, "; mean over Frighteningness per subject"))
rm_case("repeated_anova", "two_within", rmac, "DesireToKill", "Subject", character(0),
        c("Disgustingness", "Frighteningness"), nrm)
rm_case("repeated_anova", "four_times_wide", rmwl, "score", "id", character(0), "time", "9 people at four times")
rm_case("mixed_anova", "mixed_three_groups", anx, "score", "id", "group", "time")
rm_case("mixed_anova", "mixed_unbalanced", mau, "Scores", "Subject", "Group", "Time")
rm_case("mixed_anova", "two_between_one_within", perf, "score", "id", c("gender", "stress"), "time")
obk <- D("two_between_two_within")
rm_case("mixed_anova", "two_between_two_within", obk, "value", "id", c("treatment", "gender"), c("phase", "hour"))

mau_route <- function(cs, res, src, note) {
  r <- res[[src]]
  for (q in c("W", "chi2", "df", "p_r", "p_contrasts", "gg", "hf"))
    add("mauchly", cs, q, r[q], paste0(note, sprintf("; n = error df %d", r["edf"]),
                                       if (q == "hf") "; uncapped" else ""))
}
mau_route("three_times", rm_case("tmp", "x", selfe, "score", "id", character(0), "time"), "time", "time")
mau_route("one_between_two_within", rm_case("tmp", "x", wl, "score", "id", "exercises", c("diet", "time")), "time",
          "time, with exercises between and diet also within (6 within cells)")
mau_route("one_between_two_within_diet_time", rm_case("tmp", "x", wl, "score", "id", "exercises", c("diet", "time")), "diet:time",
          "diet:time, with exercises between (6 within cells)")
mau_route("mixed_three_groups", rm_case("tmp", "x", anx, "score", "id", "group", "time"), "time", "time, group between")
obkres <- rm_case("tmp", "x", obk, "value", "id", c("treatment", "gender"), c("phase", "hour"))
mau_route("two_between_two_within_hour", obkres, "hour", "hour, treatment and gender between, phase also within (15 within cells)")
mau_route("two_between_two_within_phase_hour", obkres, "phase:hour", "phase:hour, treatment and gender between (15 within cells)")
rows <- rows[!vapply(rows, function(r) r$route == "tmp", TRUE)]

# ------------------------------------------------------------------ 10 MANOVA
man <- list(three_groups_four_measures = list(iris, c("Sepal.Length", "Sepal.Width", "Petal.Length", "Petal.Width"), "Species"),
            two_groups_three_measures = list(multi, c("Fever", "Pressure", "Aches"), "Condition"),
            cars = list(mtcars, c("mpg", "hp"), "am"))
tests <- c(Pillai = "pillai", Wilks = "wilks", "Hotelling-Lawley" = "hotelling_lawley", Roy = "roy")
for (cs in names(man)) {
  df <- man[[cs]][[1]]; Y <- as.matrix(df[, man[[cs]][[2]]]); g <- factor(df[[man[[cs]][[3]]]])
  fit <- manova(Y ~ g)
  for (t in names(tests)) {
    s <- summary(fit, test = t)$stats
    nt <- if (t == "Roy") "Roy: R's F is an upper bound, F = theta*dendf/numdf with numdf = max(p, q)" else ""
    q <- tests[[t]]
    add("manova", cs, paste0(q, ":statistic"), s[1, 2], nt); add("manova", cs, paste0(q, ":F"), s[1, 3], nt)
    add("manova", cs, paste0(q, ":numdf"), s[1, 4], nt); add("manova", cs, paste0(q, ":dendf"), s[1, 5], nt)
    add("manova", cs, paste0(q, ":p"), s[1, 6], nt)
  }
  # Hotelling-Lawley under both published F approximations, so each has a matched pair:
  # Pillai-Samson (R's summary.manova) and McKeon (1974) (statsmodels when n > 0; here by formula).
  s <- summary(fit, test = "Hotelling-Lawley")$stats
  U <- s[1, 2]; p <- ncol(Y); q <- s[1, 1]; v <- s[2, 1]
  m <- 0.5 * (abs(p - q) - 1); n <- 0.5 * (v - p - 1); ss <- min(p, q)
  add("manova", cs, "hotelling_lawley:F_pillai_samson", s[1, 3], "R summary.manova's approximation, df2 = 2(sn+1)")
  add("manova", cs, "hotelling_lawley:dendf_pillai_samson", s[1, 5], "R summary.manova's approximation")
  add("manova", cs, "hotelling_lawley:p_pillai_samson", s[1, 6], "R summary.manova's approximation")
  if (n > 0) {
    b <- (p + 2 * n) * (q + 2 * n) / (2 * (2 * n + 1) * (n - 1)); df1 <- p * q
    df2 <- 4 + (p * q + 2) / (b - 1); cc <- (df2 - 2) / (2 * n); F <- df2 / df1 * U / cc
    add("manova", cs, "hotelling_lawley:F_mckeon", F, "McKeon (1974) by formula")
    add("manova", cs, "hotelling_lawley:numdf_mckeon", df1, "McKeon (1974) by formula")
    add("manova", cs, "hotelling_lawley:dendf_mckeon", df2, "McKeon (1974) by formula")
    add("manova", cs, "hotelling_lawley:p_mckeon", pf(F, df1, df2, lower.tail = FALSE), "McKeon (1974) by formula")
  }
}

# ------------------------------------------------------------------ 14 Friedman
fr <- function(cs, df, dv, id, w) {
  m <- xtabs(as.formula(paste(dv, "~", id, "+", w)), data = df)
  f <- friedman.test(unclass(m))
  add("friedman", cs, "chi2", f$statistic, "tie corrected"); add("friedman", cs, "df", f$parameter)
  add("friedman", cs, "p", f$p.value)
}
fr("three_times", selfe, "score", "id", "time")
fr("four_times_wide", rmwl, "score", "id", "time")

# ------------------------------------------------------------------ 15, 16 correlation
cor_cases <- list(cars = list(mtcars$mpg, mtcars$wt), bimodal_pairs = list(faith$eruptions, faith$waiting),
                  skewed_with_missing = list(airq$Ozone, airq$Temp))
for (cs in names(cor_cases)) {
  x <- cor_cases[[cs]][[1]]; y <- cor_cases[[cs]][[2]]; ok <- complete.cases(x, y); x <- x[ok]; y <- y[ok]
  nt <- if (!all(ok)) sprintf("complete pairs only (%d of %d)", sum(ok), length(ok)) else ""
  ct <- cor.test(x, y)
  add("pearson", cs, "r", ct$estimate, nt); add("pearson", cs, "t", ct$statistic, nt)
  add("pearson", cs, "df", ct$parameter, nt); add("pearson", cs, "p", ct$p.value, nt); add("pearson", cs, "n", length(x), nt)
  ties <- hasties(x) || hasties(y)
  sp <- suppressWarnings(cor.test(x, y, method = "spearman"))
  rho <- unname(sp$estimate); n <- length(x); tt <- rho * sqrt((n - 2) / (1 - rho^2))
  used <- if (ties || n >= 1290) "R used the asymptotic t approximation (ties present)" else "R used the exact/Edgeworth AS 89 p"
  add("spearman", cs, "rho", rho, nt)
  add("spearman", cs, "p", sp$p.value, paste0(nt, if (nchar(nt)) "; " else "", "R's own p: ", used))
  add("spearman", cs, "p_asymptotic", 2 * pt(-abs(tt), n - 2), "t approximation, df = n - 2")
}

# ------------------------------------------------------------------ 17 regression
regs <- list(cars = list(mtcars, mpg ~ wt + hp),
             five_predictors = list(swiss, Fertility ~ Agriculture + Examination + Education + Catholic + Infant.Mortality),
             collinear_series = list(longley, Employed ~ GNP.deflator + GNP + Unemployed + Armed.Forces + Population + Year))
for (cs in names(regs)) {
  s <- summary(lm(regs[[cs]][[2]], data = regs[[cs]][[1]]))
  f <- s$fstatistic
  add("regression", cs, "F", f[1]); add("regression", cs, "df1", f[2]); add("regression", cs, "df2", f[3])
  add("regression", cs, "p", pf(f[1], f[2], f[3], lower.tail = FALSE))
  add("regression", cs, "r2", s$r.squared); add("regression", cs, "adj_r2", s$adj.r.squared)
  co <- s$coefficients
  for (tm in rownames(co)) {
    nm <- if (tm == "(Intercept)") "Intercept" else tm
    add("regression", cs, paste0("coef:", nm), co[tm, 1]); add("regression", cs, paste0("se:", nm), co[tm, 2])
    add("regression", cs, paste0("t:", nm), co[tm, 3]); add("regression", cs, paste0("p:", nm), co[tm, 4])
  }
}

# ------------------------------------------------------------------ 18, 19, 22, 32 contingency tables
sv <- survey[complete.cases(survey[, c("Smoke", "Exer")]), ]
chi2i$sex <- factor(chi2i$sex); chi2i$target <- factor(chi2i$target)
ctab <- list(small_expected_counts = list(table(sv$Smoke, sv$Exer), "Smoke by Exer, complete cases"),
             three_category_counts = list(table(hec$Hair, hec$Eye), "Hair by Eye"),
             two_by_two_table = list(table(chi2i$sex, chi2i$target), "sex by target"))
for (cs in names(ctab)) {
  tb <- ctab[[cs]][[1]]; nt <- ctab[[cs]][[2]]
  c0 <- suppressWarnings(chisq.test(tb, correct = FALSE))
  add("chisq_independence", cs, "chi2", c0$statistic, nt); add("chisq_independence", cs, "df", c0$parameter, nt)
  add("chisq_independence", cs, "p", c0$p.value, nt)
  if (all(dim(tb) == 2)) {
    c1 <- chisq.test(tb, correct = TRUE)
    add("chisq_independence", cs, "chi2_yates", c1$statistic, nt); add("chisq_independence", cs, "p_yates", c1$p.value, nt)
  }
  add("chisq_independence", cs, "cramers_v", sqrt(c0$statistic / (sum(tb) * (min(dim(tb)) - 1))), "no bias correction")
}
gof <- list(small_expected_counts = list(table(survey$Smoke), "Smoke, 1 missing dropped, equal proportions"),
            three_category_counts = list(table(hec$Eye), "Eye, equal proportions"))
for (cs in names(gof)) {
  c0 <- chisq.test(gof[[cs]][[1]])
  add("chisq_goodness_of_fit", cs, "chi2", c0$statistic, gof[[cs]][[2]])
  add("chisq_goodness_of_fit", cs, "df", c0$parameter, gof[[cs]][[2]])
  add("chisq_goodness_of_fit", cs, "p", c0$p.value, gof[[cs]][[2]])
}
sv2 <- survey[complete.cases(survey[, c("Sex", "Smoke")]), ]
cv <- list(small_expected_counts = list(table(sv2$Sex, sv2$Smoke), "Sex by Smoke, complete cases"),
           three_category_counts = list(table(hec$Hair, hec$Sex), "Hair by Sex"))
for (cs in names(cv)) {
  tb <- cv[[cs]][[1]]; c0 <- suppressWarnings(chisq.test(tb, correct = FALSE))
  add("cramers_v", cs, "v", sqrt(c0$statistic / (sum(tb) * (min(dim(tb)) - 1))), paste(cv[[cs]][[2]], "; no Yates, no bias correction"))
  add("cramers_v", cs, "chi2", c0$statistic, cv[[cs]][[2]]); add("cramers_v", cs, "df", c0$parameter, cv[[cs]][[2]])
  add("cramers_v", cs, "p", c0$p.value, cv[[cs]][[2]])
}
pc <- list(small_expected_counts = ctab$small_expected_counts[[1]], three_category_counts = ctab$three_category_counts[[1]])
for (cs in names(pc)) {
  tb <- pc[[cs]]; L <- rownames(tb); prs <- combn(L, 2); m <- ncol(prs)
  for (k in seq_len(m)) {
    sub <- tb[prs[, k], , drop = FALSE]; sub <- sub[, colSums(sub) > 0, drop = FALSE]
    nt <- sprintf("rows %s and %s of the table; %d pairs for Bonferroni", prs[1, k], prs[2, k], m)
    if (ncol(sub) < ncol(tb)) nt <- paste(nt, "; empty columns dropped")
    c0 <- suppressWarnings(chisq.test(sub, correct = FALSE)); nm <- pairname(prs[1, k], prs[2, k])
    add("pairwise_chisq", cs, paste0("chi2:", nm), c0$statistic, nt)
    add("pairwise_chisq", cs, paste0("p:", nm), c0$p.value, nt)
    add("pairwise_chisq", cs, paste0("p_bonferroni:", nm), min(1, c0$p.value * m), nt)
    if (all(dim(sub) == 2)) {
      c1 <- chisq.test(sub, correct = TRUE)
      add("pairwise_chisq", cs, paste0("chi2_yates:", nm), c1$statistic, nt)
      add("pairwise_chisq", cs, paste0("p_yates:", nm), c1$p.value, nt)
    }
  }
}

# ------------------------------------------------------------------ 20 McNemar
mc <- list(paired_yes_no = list(table(mcn$treatment_X, mcn$treatment_Y), "treatment_X by treatment_Y"),
           paired_approval = list(table(mcp$survey1, mcp$survey2), "survey1 by survey2"))
for (cs in names(mc)) {
  tb <- mc[[cs]][[1]]; nt <- mc[[cs]][[2]]; b <- tb[1, 2]; cc <- tb[2, 1]
  m0 <- mcnemar.test(tb, correct = FALSE); m1 <- mcnemar.test(tb, correct = TRUE)
  add("mcnemar", cs, "chi2", m0$statistic, nt); add("mcnemar", cs, "chi2_cc", m1$statistic, nt)
  add("mcnemar", cs, "p", m0$p.value, nt); add("mcnemar", cs, "p_cc", m1$p.value, nt)
  add("mcnemar", cs, "p_exact", binom.test(b, b + cc, 0.5)$p.value, paste(nt, "; binomial test on the discordant pairs"))
}

# ------------------------------------------------------------------ 21 Cochran's Q
cq <- function(cs, df, dv, id, w, nt) {
  df[[id]] <- factor(df[[id]]); df[[w]] <- factor(df[[w]])
  r <- cochran_qtest(df, as.formula(paste(dv, "~", w, "|", id)))
  add("cochran_q", cs, "Q", r$statistic, nt); add("cochran_q", cs, "df", r$df, nt); add("cochran_q", cs, "p", r$p, nt)
}
cq("three_days_yes_no", coch, "Energetic", "Subject", "Time", "Energetic by Time")
cq("three_tasks_yes_no", task, "success", "participant", "task", "success by task")

# ------------------------------------------------------------------ 23 PCA, KMO, Bartlett (by formula)
pca <- list(one_dominant_component = usa[, c("Murder", "Assault", "UrbanPop", "Rape")],
            three_groups_four_measures = iris[, 1:4], five_predictors = swiss[, -1])
for (cs in names(pca)) {
  X <- as.matrix(pca[[cs]]); R <- cor(X); n <- nrow(X); p <- ncol(X)
  ev <- eigen(R, symmetric = TRUE, only.values = TRUE)$values
  for (i in seq_len(p)) {
    add("pca", cs, paste0("eigenvalue:", i), ev[i], "correlation matrix")
    add("pca", cs, paste0("proportion:", i), ev[i] / p)
  }
  bc <- -(n - 1 - (2 * p + 5) / 6) * log(det(R)); bdf <- p * (p - 1) / 2
  add("pca", cs, "bartlett_chi2", bc, "Bartlett's sphericity test by formula (psych not installed)")
  add("pca", cs, "bartlett_df", bdf); add("pca", cs, "bartlett_p", pchisq(bc, bdf, lower.tail = FALSE))
  Ri <- solve(R); P <- -Ri / sqrt(outer(diag(Ri), diag(Ri))); off <- row(R) != col(R)
  add("pca", cs, "kmo", sum(R[off]^2) / (sum(R[off]^2) + sum(P[off]^2)), "overall KMO by formula (psych not installed)")
}

# ------------------------------------------------------------------ 24 Shapiro-Wilk
sw <- function(cs, x, g = NULL) {
  if (is.null(g)) { s <- shapiro.test(x); add("shapiro", cs, "W", s$statistic); add("shapiro", cs, "p", s$p.value); return() }
  for (l in lv(g)) { s <- shapiro.test(x[g == l]); add("shapiro", cs, paste0("W:", l), s$statistic); add("shapiro", cs, paste0("p:", l), s$p.value) }
}
sw("bimodal_pairs", faith$waiting); sw("cars", mtcars$mpg)
sw("three_groups", plant$weight, plant$group); sw("two_factors_interaction", tooth$len, tooth$supp)

# ------------------------------------------------------------------ 27 Box's M (by formula)
boxm <- function(cs, Y, g) {
  g <- factor(g); Y <- as.matrix(Y); p <- ncol(Y); k <- nlevels(g); N <- nrow(Y)
  ni <- table(g); Si <- lapply(levels(g), function(l) cov(Y[g == l, , drop = FALSE]))
  Sp <- Reduce(`+`, Map(function(S, n) (n - 1) * S, Si, ni)) / (N - k)
  M <- (N - k) * log(det(Sp)) - sum(mapply(function(S, n) (n - 1) * log(det(S)), Si, ni))
  c1 <- (sum(1 / (ni - 1)) - 1 / (N - k)) * (2 * p^2 + 3 * p - 1) / (6 * (p + 1) * (k - 1))
  df1 <- p * (p + 1) * (k - 1) / 2; chi2 <- M * (1 - c1)
  c2 <- (sum(1 / (ni - 1)^2) - 1 / (N - k)^2) * (p - 1) * (p + 2) / (6 * (k - 1))
  df2 <- (df1 + 2) / abs(c2 - c1^2)
  if (c2 > c1^2) { b <- df1 / (1 - c1 - df1 / df2); F <- M / b }
  else { b <- df2 / (1 - c1 + 2 / df2); F <- df2 * M / (df1 * (b - M)) }
  nt <- "Box (1949) by formula (heplots not installed)"
  add("box_m", cs, "M", M, nt); add("box_m", cs, "chi2", chi2, nt); add("box_m", cs, "df", df1, nt)
  add("box_m", cs, "p", pchisq(chi2, df1, lower.tail = FALSE), nt)
  add("box_m", cs, "F", F, paste(nt, "; F approximation")); add("box_m", cs, "F_df1", df1, nt)
  add("box_m", cs, "F_df2", df2, nt); add("box_m", cs, "F_p", pf(F, df1, df2, lower.tail = FALSE), nt)
}
boxm("three_groups_four_measures", iris[, 1:4], iris$Species)
boxm("two_groups_three_measures", multi[, c("Fever", "Pressure", "Aches")], multi$Condition)

out <- do.call(rbind, rows)
write.csv(out, "r_values.csv", row.names = FALSE, na = "")
cat("wrote r_values.csv:", nrow(out), "values\n")
cat("R", as.character(getRversion()), "car", as.character(packageVersion("car")), "afex", as.character(packageVersion("afex")),
    "rstatix", as.character(packageVersion("rstatix")), "\n")
