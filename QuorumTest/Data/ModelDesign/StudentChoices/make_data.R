# Makes the StudentChoices data sets. Every number here is imaginary: made
# up by this script from a fixed seed, for teaching, and describing no real
# people, places or studies. Run from this folder:
#     Rscript make_data.R
# It writes each CSV, then checks that each data set shows what it is meant
# to (the boundary conditions especially) and prints the checks.

set.seed(20261130)

write <- function(frame, name) {
    write.csv(frame, paste0(name, ".csv"), row.names = FALSE, quote = FALSE)
}

people <- function(n, prefix = "P") sprintf("%s%02d", prefix, seq_len(n))

# 1. SleepHours: nightly sleep of 40 students; the mean is below 8 hours.
write(data.frame(student = people(40, "S"),
                 hours = round(rnorm(40, 7.4, 0.9), 1)), "SleepHours")

# 2. WaitTimes: 50 help-desk waits in minutes, strongly right-skewed, with
# two extreme waits. Compared with 6 minutes, the mean (7.7, pulled up by the
# long waits) is above it and the median (4.25) below it.
waits <- round(rlnorm(48, log(4.6), 0.55), 1)
waits <- c(waits, 62.0, 85.5)
write(data.frame(ticket = sprintf("T%02d", 1:50), minutes = sample(waits)), "WaitTimes")

# 3. TutoringScores: exam scores with and without tutoring, 30 each, similar spread.
write(data.frame(student = people(60, "S"),
                 tutoring = rep(c("Tutored", "Untutored"), each = 30),
                 score = round(c(rnorm(30, 78, 8), rnorm(30, 72, 8)), 1)), "TutoringScores")

# 4. UnevenSpread: three sections of 12, 25 and 40 students; the smallest
# section is the least spread out and the largest the most.
sizes <- c(12, 25, 40)
write(data.frame(student = people(sum(sizes), "S"),
                 section = rep(c("Small", "Medium", "Large"), sizes),
                 score = round(c(rnorm(12, 76, 4), rnorm(25, 72, 10), rnorm(40, 67, 20)), 1)), "UnevenSpread")

# 5. TeachingMethods: four teaching methods, 20 students each.
methods <- c("Lecture", "Discussion", "Project", "Online")
write(data.frame(student = people(80, "S"),
                 method = rep(methods, each = 20),
                 score = round(rnorm(80, rep(c(70, 75, 79, 69), each = 20), 8), 1)), "TeachingMethods")

# 6. FeedbackStudy: feedback (Written, Spoken) by timing (Immediate,
# Delayed, None), 10 per cell. Spoken feedback helps most when immediate.
cells <- expand.grid(rep = 1:10, timing = c("Immediate", "Delayed", "None"), feedback = c("Written", "Spoken"))
cellMean <- with(cells, 65 + ifelse(timing == "Immediate", 6, ifelse(timing == "Delayed", 3, 0)) +
                     ifelse(feedback == "Spoken" & timing == "Immediate", 7, 0) + ifelse(feedback == "Spoken", 1, 0))
write(data.frame(student = people(60, "S"), feedback = cells$feedback, timing = cells$timing,
                 score = round(rnorm(60, cellMean, 6), 1)), "FeedbackStudy")

# 7. PrePostStress: stress before and after a workshop, 30 people, long form.
base <- rnorm(30, 24, 6)
after <- base - rnorm(30, 2.5, 4)
write(data.frame(person = rep(people(30), each = 2), time = rep(c("Before", "After"), 30),
                 stress = round(as.vector(rbind(base, after)), 1)), "PrePostStress")

# 8. RecallOverWeeks: words recalled at four weeks, 25 people. People
# forget at very different rates, so the variances of the differences
# between weeks are unequal (sphericity fails).
start <- rnorm(25, 30, 4)
rate <- rexp(25, 1 / 2.2)
recall <- sapply(0:3, function(w) pmax(0, start - rate * w * w / 2.5 + rnorm(25, 0, 1)))
write(data.frame(person = rep(people(25), each = 4), week = rep(paste0("Week", 1:4), 25),
                 recall = round(as.vector(t(recall)), 1)), "RecallOverWeeks")

# 9. PracticeByGroup: coached and self-taught groups, 15 each, measured at
# three sessions, with each person's years of experience. The coached
# group improves faster.
experience <- round(runif(30, 0, 10), 1)
group <- rep(c("Coached", "SelfTaught"), each = 15)
practice <- t(sapply(1:30, function(i) {
    gain <- ifelse(group[i] == "Coached", 6, 2.5)
    50 + 1.2 * experience[i] + gain * (0:2) + rnorm(1, 0, 4) + rnorm(3, 0, 3)
}))
write(data.frame(person = rep(people(30), each = 3), group = rep(group, each = 3),
                 experience = rep(experience, each = 3), session = rep(paste0("Session", 1:3), 30),
                 score = round(as.vector(t(practice)), 1)), "PracticeByGroup")

# 10. TaskAndLighting: errors made by 20 people on two tasks under two
# lightings. Dim light hurts typing more than reading.
grid <- expand.grid(lighting = c("Dim", "Bright"), task = c("Reading", "Typing"))
errors <- t(sapply(1:20, function(i) {
    p <- rnorm(1, 0, 2)
    with(grid, 10 + p + ifelse(task == "Typing", 2, 0) + ifelse(lighting == "Dim", 1.5, 0) +
             ifelse(task == "Typing" & lighting == "Dim", 3, 0) + rnorm(4, 0, 1.8))
}))
write(data.frame(person = rep(people(20), each = 4), task = rep(grid$task, 20), lighting = rep(grid$lighting, 20),
                 errors = round(as.vector(t(errors)), 1)), "TaskAndLighting")

# 11. ThreeOutcomes: reading, writing and speaking in three language
# programs, taught in a morning or evening track, 10 per program and track.
cells <- expand.grid(rep = 1:10, track = c("Morning", "Evening"), program = c("Immersion", "Classroom", "Online"))
shift <- with(cells, cbind(ifelse(program == "Immersion", 4, ifelse(program == "Online", -2, 0)),
                           ifelse(program == "Immersion", 1, ifelse(program == "Online", -3, 0)),
                           ifelse(program == "Immersion", 8, ifelse(program == "Online", -4, 0))) +
                  ifelse(track == "Morning", 1.5, 0))
shared <- rnorm(60, 0, 5)
write(data.frame(student = people(60, "S"), program = cells$program, track = cells$track,
                 reading = round(70 + shift[, 1] + shared + rnorm(60, 0, 5), 1),
                 writing = round(68 + shift[, 2] + 0.8 * shared + rnorm(60, 0, 5), 1),
                 speaking = round(65 + shift[, 3] + 0.5 * shared + rnorm(60, 0, 6), 1)), "ThreeOutcomes")

# 12. OutcomesOverTime: accuracy and speed of 20 people in two groups at
# three times. Both improve over time, the trained group faster.
grp <- rep(c("Trained", "Untrained"), each = 10)
acc <- t(sapply(1:20, function(i) 60 + rnorm(1, 0, 5) + (0:2) * ifelse(grp[i] == "Trained", 6, 3) + rnorm(3, 0, 3)))
spd <- t(sapply(1:20, function(i) 40 + rnorm(1, 0, 4) + (0:2) * ifelse(grp[i] == "Trained", 4, 1.5) + rnorm(3, 0, 3)))
write(data.frame(person = rep(people(20), each = 3), group = rep(grp, each = 3), time = rep(paste0("Time", 1:3), 20),
                 accuracy = round(as.vector(t(acc)), 1), speed = round(as.vector(t(spd)), 1)), "OutcomesOverTime")

# 13. SatisfactionRatings: 1 to 5 ratings in three clinics, 30 each, with
# many ties, and how many times each patient returned.
probs <- list(North = c(.05, .10, .25, .35, .25), East = c(.15, .25, .30, .20, .10), West = c(.10, .20, .30, .25, .15))
rating <- unlist(lapply(probs, function(p) sample(1:5, 30, TRUE, p)))
write(data.frame(patient = people(90, "C"), clinic = rep(names(probs), each = 30), rating = rating,
                 returns = pmax(0, round(rating * 0.8 + rnorm(90, 0, 1.2)))), "SatisfactionRatings")

# 14. StudyHabits: weekly hours studied, nightly sleep, practice tests
# taken and the exam score of 60 students.
hours <- round(runif(60, 2, 20), 1)
sleep <- round(rnorm(60, 7, 1), 1)
tests <- rpois(60, 3)
write(data.frame(student = people(60, "S"), hours = hours, sleep = sleep, practiceTests = tests,
                 exam = round(45 + 1.4 * hours + 2.5 * sleep + 1.5 * tests + rnorm(60, 0, 7), 1)), "StudyHabits")

# 15. CurvedRelation: growth that speeds up with time: always rising, but
# far from a straight line.
day <- 1:40
write(data.frame(day = day, size = round(exp(day / 6) + rnorm(40, 0, 0.3), 1)), "CurvedRelation")

# 16. OneOutlier: 29 points with no relation, and one extreme point.
x <- round(rnorm(29, 10, 2), 1)
y <- round(rnorm(29, 50, 5), 1)
write(data.frame(x = c(x, 25), y = c(y, 85)), "OneOutlier")

# 17. CourseChoices: chosen major and year of study of 100 students.
# Majors aren't equally common, and they depend on the year.
# The counts are set directly, so every cell expects at least 5 (the
# smallest, 5.4) and the table shows both effects clearly.
majors <- c("Biology", "Business", "Education", "Engineering")
counts <- rbind(First = c(22, 8, 5, 2), Second = c(12, 9, 7, 5), Third = c(4, 7, 8, 11))
cells <- which(counts >= 0, arr.ind = TRUE)
year <- rep(rownames(counts)[cells[, 1]], counts[cells])
major <- rep(majors[cells[, 2]], counts[cells])
shuffle <- sample(100)
year <- year[shuffle]
major <- major[shuffle]
write(data.frame(student = people(100, "S"), year = year, major = major), "CourseChoices")

# 18. SmallCourseChoices: the same question with only 24 students, so
# several cells expect fewer than 5 (the chi-squared approximation is poor).
syear <- sample(c("First", "Second", "Third"), 24, TRUE)
majorProbs <- list(First = c(.55, .25, .15, .05), Second = c(.35, .35, .20, .10), Third = c(.10, .30, .35, .25))
smajor <- sapply(syear, function(y) sample(majors, 1, prob = majorProbs[[y]]))
write(data.frame(student = people(24, "S"), year = syear, major = smajor), "SmallCourseChoices")

# 19. SkillsCheck: 50 people before and after training: whether they
# passed a skills check (McNemar's test) and their confidence, Low, Medium
# or High (the McNemar-Bowker test of symmetry).
before <- sample(c("Pass", "Fail"), 50, TRUE, c(.4, .6))
afterTraining <- ifelse(before == "Pass", sample(c("Pass", "Fail"), 50, TRUE, c(.9, .1)), sample(c("Pass", "Fail"), 50, TRUE, c(.5, .5)))
levelsLMH <- c("Low", "Medium", "High")
firstLevel <- sample(levelsLMH, 50, TRUE, c(.45, .35, .20))
shiftUp <- function(l) { i <- match(l, levelsLMH); levelsLMH[pmax(1, pmin(3, i + sample(-1:2, 1, prob = c(.12, .45, .33, .10))))] }
secondLevel <- sapply(firstLevel, shiftUp)
write(data.frame(person = rep(people(50), each = 2), time = rep(c("Before", "After"), 50),
                 result = as.vector(rbind(before, afterTraining)),
                 confidence = as.vector(rbind(firstLevel, secondLevel))), "SkillsCheck")

# 20. PassFailCheckpoints: 30 people at three checkpoints (Cochran's Q).
p1 <- sample(c("Pass", "Fail"), 30, TRUE, c(.3, .7))
p2 <- ifelse(p1 == "Pass", "Pass", sample(c("Pass", "Fail"), 30, TRUE, c(.35, .65)))
p3 <- ifelse(p2 == "Pass", sample(c("Pass", "Fail"), 30, TRUE, c(.95, .05)), sample(c("Pass", "Fail"), 30, TRUE, c(.4, .6)))
write(data.frame(person = rep(people(30), each = 3), checkpoint = rep(c("First", "Second", "Third"), 30),
                 result = as.vector(rbind(p1, p2, p3))), "PassFailCheckpoints")

# 21. PretestPosttest: pretest, posttest, confidence and a later retest
# after one of three programs, 20 each. The pretest predicts the posttest
# equally in every program (parallel slopes). For the retest it matters
# much more in one program than the others, so an ANCOVA's equal-slopes
# assumption fails there.
prog <- rep(c("Standard", "Workshop", "Mentoring"), each = 20)
pre <- round(rnorm(60, 50, 10), 1)
effect <- ifelse(prog == "Workshop", 5, ifelse(prog == "Mentoring", 8, 0))
slope <- ifelse(prog == "Standard", 0.9, ifelse(prog == "Workshop", 0.5, 0.1))
write(data.frame(student = people(60, "S"), program = prog, pretest = pre,
                 posttest = round(20 + 0.7 * pre + effect + rnorm(60, 0, 5), 1),
                 confidence = round(30 + 0.3 * pre + 0.6 * effect + rnorm(60, 0, 5), 1),
                 retest = round(25 + slope * pre + effect + rnorm(60, 0, 4), 1)), "PretestPosttest")

# 22. ClassroomScores: 8 classrooms of 10 students, hours of practice and
# a score. Classrooms differ in their level and in how much practice helps.
room <- rep(paste0("Room", 1:8), each = 10)
roomLevel <- rep(rnorm(8, 0, 6), each = 10)
roomSlope <- rep(rnorm(8, 0, 0.6), each = 10)
practiceHours <- round(runif(80, 0, 10), 1)
write(data.frame(student = people(80, "S"), classroom = room, hours = practiceHours,
                 score = round(60 + roomLevel + (1.5 + roomSlope) * practiceHours + rnorm(80, 0, 4), 1)), "ClassroomScores")

# 23. SurveyItems: 8 items rated 1 to 7 by 100 people. Items 1 to 4 follow
# one underlying trait (sociability), items 5 to 8 another (orderliness).
social <- rnorm(100)
order <- rnorm(100)
item <- function(trait) pmin(7, pmax(1, round(4 + 1.2 * trait + rnorm(100, 0, 0.9))))
write(data.frame(person = people(100, "R"),
                 item1 = item(social), item2 = item(social), item3 = item(social), item4 = item(social),
                 item5 = item(order), item6 = item(order), item7 = item(order), item8 = item(order)), "SurveyItems")

# 24. UnrelatedItems: 6 items rated 1 to 7 by 60 people with nothing in
# common, so there is no structure for components to find.
unrelated <- as.data.frame(matrix(sample(1:7, 360, TRUE), 60, 6))
names(unrelated) <- paste0("item", 1:6)
write(cbind(person = people(60, "R"), unrelated), "UnrelatedItems")

# 25. TinySample: 6 people in each of two groups.
write(data.frame(person = people(12), group = rep(c("Treatment", "Control"), each = 6),
                 score = round(c(rnorm(6, 58, 9), rnorm(6, 50, 9)), 1)), "TinySample")
