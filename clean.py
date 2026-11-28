# Self-assessment
# 1. Filling a missing quantity is the hardest call for me. Before estimating
#    it, I would check the receipt and ask whether a blank ever means zero.
# 2. Yes. The comments explain why I estimate quantities, leave unknown customer
#    IDs blank, remove placeholders, and keep refunds in the sales totals.
# 3. I expected a large order to explain the highest quantity. Seeing 9,999
#    next to a much smaller median showed how one bad entry can inflate sales.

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

# Exercise 3: Keep orders that can be identified and assigned to a date.
print("Before checking required fields:", df.shape)
df = df.dropna(subset=["order_id", "order_date"]).copy()
print("After dropping missing IDs or dates:", df.shape)
# Estimate missing quantities from known quantities. Exclude the documented
# 9,999 placeholder from the mean and round because items are sold whole.
valid_quantities = df.loc[df["quantity_sold"] != 9999, "quantity_sold"]
df["quantity_sold"] = df["quantity_sold"].fillna(round(valid_quantities.mean()))
# Keep unknown region and customer IDs blank: guessing would misattribute sales.
print(df[["order_id", "order_date", "quantity_sold"]].isnull().sum())

# Exercise 4: Count dates the default parser misses. Recover valid alternate dates
# before dropping entries like TBD, which cannot be assigned to a sales period.
raw_dates = df["order_date"]
dates = pd.to_datetime(raw_dates, errors="coerce")
print("Dates converted to NaT on first pass:", dates.isna().sum())
for date_format in ("%m/%d/%Y", "%B %d %Y"):
    dates = dates.fillna(pd.to_datetime(raw_dates, format=date_format, errors="coerce"))
df["order_date"] = dates
print("Dates still unreadable:", df["order_date"].isna().sum())
df = df.dropna(subset=["order_date"]).copy()
# Remove currency formatting while preserving the minus sign on returns.
df["unit_price"] = df["unit_price"].str.replace(r"[$,]", "", regex=True).astype(float)
df["quantity_sold"] = df["quantity_sold"].astype(int)
df["revenue"] = (df["unit_price"] * df["quantity_sold"]).round(2)
print(df.dtypes)

# Exercise 5: Remove exact repeat rows so one transaction is counted once.
print("Duplicate rows:", df.duplicated().sum())
df = df.drop_duplicates()
print("After removing duplicates:", df.shape)

# Exercise 6: Review the extremes before deciding which transactions to keep.
print(df.describe())
# The maximum quantity is 9,999, a data-entry placeholder that inflates revenue.
# The minimum revenue is negative because a refund sends money back to a customer.
df = df.loc[df["quantity_sold"] != 9999].copy()

# Exercise 7: CSV stores dates as text. Parse them again for Lab 15.
output = data_dir / "clean_sales.csv"
df.to_csv(output, index=False)
print("Saved shape:", df.shape)
pd.read_csv(output).info()
pd.read_csv(output, parse_dates=["order_date"]).info()
