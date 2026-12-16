# StudentChoices data (imaginary)

**Every number in these files is imaginary.** `make_data.R` made them up from a
fixed seed (20261130) for teaching. They describe no real people, places or
studies. The stories in the table are labels that make the questions concrete,
nothing more.

To remake them exactly, then check them:

```
Rscript make_data.R
Rscript check_data.R
```

`check_data.R` prints the numbers that show each data set does what the table
says (R 4.6.2; packages car, afex, moments, psych). The values in the
**Shows** column below come from that check.

## The data sets

| Data set | Rows | Columns | Story | Shows |
|---|---|---|---|---|
| SleepHours | 40 | student, hours | nightly sleep of 40 students | mean below 8 hours (one-sample t p = 0.0005); normal (Shapiro-Wilk p = 0.21) |
| WaitTimes | 50 | ticket, minutes | help-desk waits | **boundary:** skewness 4.5, kurtosis 22.9, Shapiro-Wilk p < 0.001; mean 7.7, median 4.25; against 6 minutes, the t-test (p = 0.39) and the Wilcoxon test (p = 0.043) disagree |
| TutoringScores | 60 | student, tutoring, score | tutored and untutored, 30 each | a clear difference (Welch p < 0.001), similar spread |
| UnevenSpread | 77 | student, section, score | sections of 12, 25 and 40 students, spread 4, 10 and 20 | **boundary:** unequal variances (Brown-Forsythe p < 0.001) with unequal sizes; the classic ANOVA (p = 0.025) and Welch's (p = 0.013) differ |
| TeachingMethods | 80 | student, method, score | four teaching methods, 20 each | a one-way difference (p < 0.001) |
| FeedbackStudy | 60 | student, feedback, timing, score | 2 x 3 design, 10 per cell | an interaction (p = 0.028) |
| PrePostStress | 60 | person, time, stress | 30 people before and after a workshop | a paired difference |
| RecallOverWeeks | 100 | person, week, recall | 25 people at four weeks | **boundary:** sphericity fails (Mauchly p < 0.001): people forget at very different rates |
| PracticeByGroup | 90 | person, group, experience, session, score | coached and self-taught, 15 each, three sessions, years of experience | a group by session interaction (p < 0.001); experience as a covariate |
| TaskAndLighting | 80 | person, task, lighting, errors | 20 people under all four combinations | a within-subjects interaction (p < 0.001) |
| ThreeOutcomes | 60 | student, program, track, reading, writing, speaking | three programs by two tracks, 10 per cell | a multivariate difference by program (Pillai p < 0.001) |
| OutcomesOverTime | 60 | person, group, time, accuracy, speed | 20 people in two groups at three times | two outputs changing over time, faster in one group |
| SatisfactionRatings | 90 | patient, clinic, rating, returns | 1 to 5 ratings in three clinics, 30 each | **boundary:** only 5 distinct values, so heavy ties; Kruskal-Wallis p = 0.002 |
| StudyHabits | 60 | student, hours, sleep, practiceTests, exam | study habits and an exam score | correlation and multiple regression |
| CurvedRelation | 40 | day, size | growth that speeds up | **boundary:** always rising but curved: Pearson r = 0.80, Spearman rho = 1.00 |
| OneOutlier | 30 | x, y | 29 unrelated points and one extreme point | **boundary:** Pearson p < 0.001 with the point, p = 0.25 without it; Spearman p = 0.074 |
| CourseChoices | 100 | student, year, major | major by year of study | majors unequally common (goodness of fit p = 0.021); major depends on year (p = 0.003); every cell expects at least 5.4 |
| SmallCourseChoices | 24 | student, year, major | the same question with 24 students | **boundary:** all 12 cells expect fewer than 5, so the chi-squared approximation is poor |
| SkillsCheck | 100 | person, time, result, confidence | 50 people before and after training | pass or fail (McNemar p = 0.004); confidence Low, Medium, High (McNemar-Bowker p = 0.029) |
| PassFailCheckpoints | 90 | person, checkpoint, result | 30 people at three checkpoints | Cochran's Q p < 0.001 |
| PretestPosttest | 60 | student, program, pretest, posttest, confidence, retest | three programs, 20 each | parallel slopes for posttest (p = 0.97); **boundary:** unequal slopes for retest (p < 0.001) |
| ClassroomScores | 80 | student, classroom, hours, score | 8 classrooms of 10 students | classrooms differ in level and in how much practice helps (random intercepts and slopes) |
| SurveyItems | 100 | person, item1 to item8 | 8 items rated 1 to 7, driven by two underlying traits | Bartlett p < 0.001, KMO 0.81, two components |
| UnrelatedItems | 60 | person, item1 to item6 | 6 items with nothing in common | **boundary:** Bartlett p = 0.38, KMO 0.52: no structure to summarize |
| TinySample | 12 | person, group, score | 6 people in each of two groups | **boundary:** an 8-point difference that isn't significant (Welch p = 0.081) |

## Forms

- Repeated measurements are in long form: one row per person and
  measurement, with a column naming the person (used with
  `SetSubjectIdentifier`) and one naming the measurement (a repeated input).
- Categories are words (`Pass`, `Fail`, `Low`), so they load as text.
- Ratings (`rating`, `item1` to `item8`) are whole numbers.
