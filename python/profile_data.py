
from pathlib import Path

import pandas as pd


# Project directories
BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORT_PATH = PROCESSED_DIR / "profiling_report.txt"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


# Dataset names
datasets = [
    "customers",
    "products",
    "orders",
    "order_items"
]


with REPORT_PATH.open("w", encoding="utf-8") as report:
    def output(*values):
        print(*values)
        print(*values, file=report)

    output("=" * 60)
    output("RAW DATA QUALITY PROFILING")
    output("=" * 60)

    for name in datasets:

        file_path = RAW_DIR / f"{name}.csv"

        df = pd.read_csv(file_path)

        output(f"\n\nDATASET: {name.upper()}")

        output("-" * 60)

        # Dimensions
        output("Rows:", len(df))
        output("Columns:", len(df.columns))

        # Column information
        output("\nCOLUMN INFORMATION")

        output(df.dtypes)

        # Missing values
        output("\nMISSING VALUES")

        missing = df.isnull().sum()

        output(missing[missing > 0])

        # Duplicate records
        output("\nEXACT DUPLICATE ROWS")

        output(df.duplicated().sum())

        # Unique values
        output("\nUNIQUE VALUES")

        output(df.nunique())

        # Preview
        output("\nFIRST FIVE RECORDS")

        output(df.head())

    output("\n" + "=" * 60)
    output("PROFILING COMPLETED")
    output("=" * 60)

print(f"\nReport saved to: {REPORT_PATH}")
