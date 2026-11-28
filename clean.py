from pathlib import Path

import pandas as pd

data_dir = Path(__file__).resolve().parent / "data"

# Exercise 1: Inspect the source before changing any values.
df = pd.read_csv(data_dir / "messy_sales.csv")
df.info()
print(df.isnull().sum())
# Of 4,800 rows, 31 lack an order ID, 25 lack a date, and 94 lack a quantity.
# Unit Price contains currency text, so pandas cannot multiply it as a number.
# Region is missing in 111 rows and Customer ID is missing in 362 rows.

# Exercise 2: Use consistent names so later steps can refer to the same columns.
df.columns = df.columns.str.lower().str.replace(" ", "_", regex=False)
print(df.columns.tolist())
