"""The pingouin routes of AncovaTest, in Python, on the made-up
pingouin_ancova.csv here (README.md). Adapted from ComputeShaders' Compute/References/Ancova/example.py;
reference.R computes the same tables in R. Run from this folder:
    python3 reference.py
"""
import pandas as pd
from pingouin import ancova

pd.set_option("display.precision", 17)
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 10)
df = pd.read_csv("pingouin_ancova.csv")
print(ancova(data=df, dv="Scores", covar="Income", between="Method"))
print(ancova(data=df, dv="Scores", covar=["Income", "BMI"], between="Method", effsize="np2"))
