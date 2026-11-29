# Imaginary data

Data for Science tests. **Every file here is made up**, so no packaged data
set or its license is copied into quorum-test.

| File | What | Made by |
|---|---|---|
| `ImaginaryStudy.csv` | 30 people: Group (Reading, Tutor, Video), Passed (Yes, No) and other columns | Compute's `Data/ImaginaryStudy.csv` |
| `ImaginaryCommute.csv` | 121 people: Commute (Bike, Bus, Car, Walk) and Sleep (Long, Medium, Short); Commute is blank at data row 40 | ComputeShaders' `Compute/References/Science/imaginary_datasets.py` |
| `ImaginaryMeasures.csv` | 20 rows of four numerical columns, A to D | the same script |
| `ImaginaryOneGroup.csv` | Group A only, with Score | Compute's `References/DesignErrors/one_group.csv` |
| `ImaginaryMissingFactor.csv` | Group (A, B) and Score, with one Group blank | Compute's `References/DesignErrors/missing_factor.csv` |

The tests' reference values come from `imaginary_values.R` in the same folder
as the script (R 4.6.2), checked against SciPy (they agree to about 1e-15).
