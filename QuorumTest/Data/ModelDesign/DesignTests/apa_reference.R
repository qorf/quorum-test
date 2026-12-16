# Reference values for ApaSummaryTest: the numbers ModelDesign's APA formal summaries report,
# computed in base R (with car for none of them). Run from the Compute folder:
#     Rscript Data/ModelDesign/DesignTests/apa_reference.R
f2 <- function(x) formatC(x, format = "f", digits = 2)
p3 <- function(p) if (p < .001) "p < .001" else paste0("p = ", sub("^0", "", formatC(p, format = "f", digits = 3)))
nz <- function(s) sub("^(-?)0\\.", "\\1.", s)
d_ci <- function(t, df, scale, conf = .95) {
  f <- function(delta, target) pt(t, df, ncp = delta) - target
  lo <- uniroot(f, c(t - 50, t + 50), target = (1 + conf) / 2, tol = 1e-12)$root
  hi <- uniroot(f, c(t - 50, t + 50), target = (1 - conf) / 2, tol = 1e-12)$root
  c(lo, hi) * scale
}
eta_ci <- function(F, d1, d2, conf = .95) {
  f <- function(l, p) pf(F, d1, d2, ncp = l) - p
  up <- F * d1 * 20 + 1000
  lo <- if (pf(F, d1, d2) < (1 + conf) / 2) 0 else uniroot(f, c(0, up), p = (1 + conf) / 2, tol = 1e-12)$root
  hi <- if (pf(F, d1, d2) < (1 - conf) / 2) 0 else uniroot(f, c(0, up), p = (1 - conf) / 2, tol = 1e-12)$root
  c(lo, hi) / (c(lo, hi) + d1 + d2 + 1)
}
chi_ci <- function(x, df, conf = .95) {
  f <- function(l, p) pchisq(x, df, ncp = l) - p
  up <- x * 20 + 1000
  lo <- if (pchisq(x, df) < (1 + conf) / 2) 0 else uniroot(f, c(0, up), p = (1 + conf) / 2, tol = 1e-12)$root
  hi <- if (pchisq(x, df) < (1 - conf) / 2) 0 else uniroot(f, c(0, up), p = (1 - conf) / 2, tol = 1e-12)$root
  c(lo, hi)
}
D <- "Data/ModelDesign/Datasets/"

cat("== sleep, Welch's t-test (extra by group)\n")
s <- read.csv(paste0(D, "paired_two_conditions.csv")); a <- s$extra[s$group == "G1"]; b <- s$extra[s$group == "G2"]
w <- t.test(b, a)
diff <- mean(b) - mean(a)
cat(sprintf("t(%s) = %s, %s, mean difference = %s, 95%% CI [%s, %s], d = %s\n", f2(w$parameter), f2(abs(w$statistic)), p3(w$p.value),
    f2(diff), f2(w$conf.int[1]), f2(w$conf.int[2]), f2(abs(diff) / sqrt((var(a) + var(b)) / 2))))
cat("means", f2(mean(b)), f2(mean(a)), "\n")
cat("== sleep, Student's t-test\n")
st <- t.test(b, a, var.equal = TRUE); dci <- d_ci(abs(st$statistic), st$parameter, sqrt(1/10 + 1/10))
sp <- sqrt(((9) * var(a) + 9 * var(b)) / 18)
cat(sprintf("t(%s) = %s, %s, mean difference = %s, 95%% CI [%s, %s], d = %s, 95%% CI [%s, %s]\n", st$parameter, f2(abs(st$statistic)), p3(st$p.value),
    f2(diff), f2(st$conf.int[1]), f2(st$conf.int[2]), f2(diff / sp), f2(dci[1]), f2(dci[2])))
cat("== sleep, one-sample t-test (extra against 0)\n")
o <- t.test(s$extra, mu = 0); oci <- d_ci(abs(o$statistic), o$parameter, 1 / sqrt(20))
cat(sprintf("mean %s; t(%s) = %s, %s, mean difference = %s, 95%% CI [%s, %s], d = %s, 95%% CI [%s, %s]\n", f2(mean(s$extra)), o$parameter, f2(abs(o$statistic)),
    p3(o$p.value), f2(mean(s$extra)), f2(o$conf.int[1]), f2(o$conf.int[2]), f2(mean(s$extra) / sd(s$extra)), f2(oci[1]), f2(oci[2])))
cat("== plantgrowth, one-way ANOVA (weight by group)\n")
pg <- read.csv(paste0(D, "three_groups.csv")); m <- anova(lm(weight ~ group, data = pg))
F <- m$`F value`[1]; e <- eta_ci(F, 2, 27)
cat(sprintf("F(2, 27) = %s, MSE = %s, %s, η² = %s, 95%% CI [%s, %s]\n", f2(F), f2(m$`Mean Sq`[2]), p3(m$`Pr(>F)`[1]),
    nz(f2(m$`Sum Sq`[1] / sum(m$`Sum Sq`))), nz(f2(e[1])), nz(f2(e[2]))))
for (g in sort(unique(pg$group))) { x <- pg$weight[pg$group == g]; cat(sprintf("M = %s (SD = %s, n = %d) for %s\n", f2(mean(x)), f2(sd(x)), length(x), g)) }
cat("== mtcars, Pearson (wt and mpg)\n")
mt <- read.csv(paste0(D, "cars.csv")); ct <- cor.test(mt$wt, mt$mpg)
cat(sprintf("r(%d) = %s, %s, 95%% CI [%s, %s]\n", ct$parameter, nz(f2(ct$estimate)), p3(ct$p.value), nz(f2(ct$conf.int[1])), nz(f2(ct$conf.int[2]))))
cat("== mtcars, regression (mpg on wt and hp)\n")
r <- lm(mpg ~ wt + hp, data = mt); sm <- summary(r); fs <- sm$fstatistic; rci <- eta_ci(fs[1], fs[2], fs[3]); ci <- confint(r)
cat(sprintf("F(%d, %d) = %s, %s, R² = %s, 95%% CI [%s, %s], adjusted R² = %s\n", fs[2], fs[3], f2(fs[1]), p3(pf(fs[1], fs[2], fs[3], lower.tail = FALSE)),
    nz(f2(sm$r.squared)), nz(f2(rci[1])), nz(f2(rci[2])), nz(f2(sm$adj.r.squared))))
co <- sm$coefficients
for (v in c("wt", "hp")) cat(sprintf("B = %s, SE = %s, 95%% CI [%s, %s], t(%d) = %s, %s, for %s\n", f2(co[v, 1]), f2(co[v, 2]), f2(ci[v, 1]), f2(ci[v, 2]),
    fs[3], f2(co[v, 3]), p3(co[v, 4]), v))
cat("== survey, chi-squared test of independence (Exer by Smoke)\n")
sv <- read.csv(paste0(D, "small_expected_counts.csv")); sv <- sv[!is.na(sv$Exer) & !is.na(sv$Smoke) & sv$Exer != "" & sv$Smoke != "", ]
tb <- table(sv$Exer, sv$Smoke); ch <- suppressWarnings(chisq.test(tb, correct = FALSE)); n <- sum(tb); k <- min(dim(tb))
l <- chi_ci(ch$statistic, ch$parameter)
cat(sprintf("χ²(%d, N = %d) = %s, %s, V = %s, 95%% CI [%s, %s]; expected below 5: %d of %d\n", ch$parameter, n, f2(ch$statistic), p3(ch$p.value),
    nz(f2(sqrt(ch$statistic / (n * (k - 1))))), nz(f2(sqrt(l[1] / (n * (k - 1))))), nz(f2(sqrt(l[2] / (n * (k - 1))))), sum(ch$expected < 5), length(tb)))
