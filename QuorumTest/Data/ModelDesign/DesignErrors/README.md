# DesignErrors: small imaginary files for DesignErrorsTest

Every file here is made up (2026-11-29) to make ModelDesign stop, or to
probe what it does, in one particular way. None is real data.

| File | What it's for |
|---|---|
| `rm_good.csv` | A repeated measures ANCOVA that runs: 6 subjects, Group between, Session within (3), Age once per subject. The files below change one thing in it. |
| `rm_age_changes.csv` | E7: P01's Age is 22 in its second row (a control that changes within a subject). |
| `rm_group_changes.csv` | E8: P02's Group is B in its second row (a between-subjects factor that changes). |
| `rm_duplicate.csv` | E9: P03 has two First rows and no Second. |
| `rm_few_subjects.csv` | E10: 3 subjects for 3 between-subjects columns (intercept, Group, Age). |
| `group_of_one.csv` | E12: three groups, C with one value. |
| `one_group.csv` | P9: every row in group A. |
| `empty.csv` | P3: headers and no rows. |
| `all_missing.csv` | P4: every Score missing. |
| `one_subject.csv` | P5: one subject's three sessions. |
| `constant_output.csv` | P6: every Score 10. |
| `collinear.csv` | P7: DoubleAge is twice Age. |
| `missing_factor.csv` | P8: one Group missing. |
