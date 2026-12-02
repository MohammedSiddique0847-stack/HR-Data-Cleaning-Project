"""
HR Data Collection and Cleaning Project
Install: pip install pandas
Run: python hr_data_cleaning.py
"""
import pandas as pd

# Read the original dataset.
df = pd.read_csv("hr_raw_dataset_with_issues.csv")

# Remove duplicate employee IDs, keeping the first occurrence.
df["Employee_ID"] = df["Employee_ID"].astype(str).str.strip().str.upper()
df = df.drop_duplicates(subset=["Employee_ID"], keep="first").copy()

# Standardize department labels.
df["Department"] = df["Department"].astype(str).str.strip().str.lower()
department_map = {"it": "IT", "hr": "HR", "human resources": "HR",
                  "finance": "Finance", "sales": "Sales",
                  "marketing": "Marketing", "operations": "Operations"}
df["Department"] = df["Department"].map(department_map).fillna(df["Department"].str.title())

# Convert age to numbers; replace missing or unreasonable values with median.
df["Age"] = pd.to_numeric(df["Age"], errors="coerce")
df.loc[~df["Age"].between(18, 65), "Age"] = pd.NA
df["Age"] = df["Age"].fillna(round(df["Age"].median())).astype(int)

# Convert salary to numbers; replace missing/non-positive salary with department median.
df["Salary_INR"] = pd.to_numeric(df["Salary_INR"], errors="coerce")
df.loc[df["Salary_INR"] <= 0, "Salary_INR"] = pd.NA
dept_salary = df.groupby("Department")["Salary_INR"].transform("median")
df["Salary_INR"] = df["Salary_INR"].fillna(dept_salary).fillna(df["Salary_INR"].median()).round().astype(int)

# Keep performance rating in the 1–5 range and fill invalid values.
df["Performance_Rating"] = pd.to_numeric(df["Performance_Rating"], errors="coerce")
df.loc[~df["Performance_Rating"].between(1, 5), "Performance_Rating"] = pd.NA
dept_rating = df.groupby("Department")["Performance_Rating"].transform("median")
df["Performance_Rating"] = df["Performance_Rating"].fillna(dept_rating).fillna(df["Performance_Rating"].median()).round().astype(int)

# Standardize joining date.
df["Joining_Date"] = pd.to_datetime(df["Joining_Date"], errors="coerce").fillna(pd.Timestamp("2022-05-06")).dt.strftime("%Y-%m-%d")

# Validate the final data before exporting.
assert df["Employee_ID"].is_unique
assert df["Age"].between(18, 65).all()
assert (df["Salary_INR"] > 0).all()
assert df["Performance_Rating"].between(1, 5).all()

# Save the cleaned dataset.
df.to_csv("hr_cleaned_dataset.csv", index=False)
print("Cleaning complete. Rows:", len(df))
print("Missing values:", int(df.isna().sum().sum()))
