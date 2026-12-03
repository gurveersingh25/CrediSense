from pathlib import Path
import pandas as pd
import re

# 1. Define the file paths
project_dir = Path(__file__).resolve().parent.parent
input_file = project_dir / "data" / "Mudra_loans.csv"
output_file = project_dir / "data" / "mudra_loans_sample_1000.csv"

# 2. Read only the first 1,000 records
df = pd.read_csv(input_file, nrows=1000, encoding="utf-8-sig")

# 3. Clean and standardize column names
def clean_column_name(column):
    column = column.strip().lower()
    column = re.sub(r"\s+", "_", column)
    column = re.sub(r"_+", "_", column)
    return column.strip("_")

df.columns = [clean_column_name(col) for col in df.columns]

# 4. Correct the known spelling mistake
df = df.rename(columns={"jobs_reatained": "jobs_retained"})

# 5. Display basic dataset information
print("\n--- DATASET OVERVIEW ---")
print("Number of records:", len(df))
print("Number of columns:", len(df.columns))
print("\nColumn names:")
print(df.columns.tolist())

# 6. Check the target column
print("\n--- DEFAULT DISTRIBUTION ---")
if "default" in df.columns:
    print(df["default"].value_counts(dropna=False).sort_index())
    print("\nDefault percentages:")
    print((df["default"].value_counts(normalize=True) * 100).round(2))
else:
    print("ERROR: Default column was not found.")

# 7. Check data quality
print("\n--- DATA QUALITY ---")
print("Duplicate records:", df.duplicated().sum())
print("Missing values by column:")
print(df.isnull().sum().sort_values(ascending=False).head(10))

# 8. Save the sample separately
df.to_csv(output_file, index=False)

print("\nSample saved to:", output_file)
print("\n--- FIRST 5 RECORDS ---")
print(df.head().to_string(index=False))