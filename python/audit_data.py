
from pathlib import Path
import pandas as pd

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_DIR / "data" / "raw"
REPORT_DIR = PROJECT_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 2. LOAD RAW DATA
# --------------------------------------------------

files = {
    "customers": "customers.csv",
    "products": "products.csv",
    "orders": "orders.csv",
    "order_items": "order_items.csv"
}

data = {}

for name, filename in files.items():
    path = RAW_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    data[name] = pd.read_csv(path)

customers = data["customers"]
products = data["products"]
orders = data["orders"]
order_items = data["order_items"]

# --------------------------------------------------
# 3. AUDIT STORAGE
# --------------------------------------------------

summary = []
issues = []


def add_summary(dataset, check, count, status, note=""):
    summary.append({
        "dataset": dataset,
        "check": check,
        "issue_count": int(count),
        "status": status,
        "note": note
    })


def add_issues(dataset, check, df, mask, id_column=None):
    """Save affected records with their original row index."""

    affected = df.loc[mask].copy()

    for idx, row in affected.iterrows():
        record_id = (
            row.get(id_column)
            if id_column and id_column in df.columns
            else None
        )

        issues.append({
            "dataset": dataset,
            "check": check,
            "row_index": idx,
            "record_id": record_id,
            "details": row.to_dict()
        })


# --------------------------------------------------
# 4. PRIMARY KEY AND DUPLICATE AUDIT
# --------------------------------------------------

primary_keys = {
    "customers": "customer_id",
    "products": "product_id",
    "orders": "order_id",
    "order_items": "order_item_id"
}

for name, key in primary_keys.items():

    df = data[name]

    # Missing primary keys
    missing_key = df[key].isna() | (
        df[key].astype("string").str.strip() == ""
    )

    add_summary(
        name, "Missing primary keys",
        missing_key.sum(),
        "FAIL" if missing_key.any() else "PASS"
    )

    add_issues(name, "Missing primary keys", df,
               missing_key, key)

    # Duplicate primary keys
    duplicate_key = df[key].duplicated(keep=False)

    duplicate_ids = df.loc[duplicate_key, key].dropna().unique()

    add_summary(
        name, "Duplicate primary key rows",
        duplicate_key.sum(),
        "FAIL" if duplicate_key.any() else "PASS"
    )

    add_issues(name, "Duplicate primary key", df,
               duplicate_key, key)

    # Conflicting records sharing the same ID
    valid = df.loc[~missing_key]

    conflicting_ids = []

    for record_id, group in valid.groupby(key, dropna=False):

        if len(group) <= 1:
            continue

        other_columns = [c for c in df.columns if c != key]

        if any(
            group[col].nunique(dropna=False) > 1
            for col in other_columns
        ):
            conflicting_ids.append(record_id)

    conflict_mask = df[key].isin(conflicting_ids)

    add_summary(
        name, "Conflicting duplicate ID rows",
        conflict_mask.sum(),
        "WARNING" if conflict_mask.any() else "PASS"
    )

    add_issues(name, "Conflicting duplicate ID",
               df, conflict_mask, key)

    # Exact duplicate rows
    exact_duplicates = df.duplicated(keep=False)

    add_summary(
        name, "Exact duplicate rows",
        exact_duplicates.sum(),
        "WARNING" if exact_duplicates.any() else "PASS"
    )

    add_issues(name, "Exact duplicate rows",
               df, exact_duplicates, key)


# --------------------------------------------------
# 5. REFERENTIAL INTEGRITY AUDIT
# --------------------------------------------------

relationships = [
    (
        "orders", "customer_id",
        "customers", "customer_id"
    ),
    (
        "order_items", "order_id",
        "orders", "order_id"
    ),
    (
        "order_items", "product_id",
        "products", "product_id"
    )
]

for child_name, child_col, parent_name, parent_col in relationships:

    child = data[child_name]
    parent = data[parent_name]

    missing_fk = child[child_col].isna() | (
        child[child_col].astype("string").str.strip() == ""
    )

    valid_parent_ids = set(
        parent[parent_col].dropna().astype(str).str.strip()
    )

    orphan_fk = (
        ~missing_fk
        & ~child[child_col].astype(str).str.strip().isin(valid_parent_ids)
    )

    add_summary(
        child_name,
        f"Missing FK: {child_col}",
        missing_fk.sum(),
        "FAIL" if missing_fk.any() else "PASS"
    )

    add_summary(
        child_name,
        f"Orphan FK: {child_col}",
        orphan_fk.sum(),
        "FAIL" if orphan_fk.any() else "PASS"
    )

    add_issues(child_name, f"Missing FK: {child_col}",
               child, missing_fk, child_col)

    add_issues(child_name, f"Orphan FK: {child_col}",
               child, orphan_fk, child_col)


# --------------------------------------------------
# 6. NUMERIC VALIDATION
# --------------------------------------------------

def check_numeric(
    name, column, condition, check_name, note=""
):
    df = data[name]

    raw = df[column]
    numeric = pd.to_numeric(raw, errors="coerce")

    missing = raw.isna() | (
        raw.astype("string").str.strip().eq("").fillna(False)
    )

    unparseable = (~missing) & numeric.isna()

    invalid_range = (
        numeric.notna() & condition(numeric)
    )

    # Missing values
    add_summary(
        name,
        f"Missing numeric values: {column}",
        missing.sum(),
        "WARNING" if missing.any() else "PASS"
    )

    add_issues(
        name,
        f"Missing numeric values: {column}",
        df,
        missing,
        {
            "order_items": "order_item_id",
            "products": "product_id"
        }.get(name)
    )

    # Unparseable values
    add_summary(
        name,
        f"Unparseable numeric values: {column}",
        unparseable.sum(),
        "FAIL" if unparseable.any() else "PASS"
    )

    add_issues(
        name,
        f"Unparseable numeric values: {column}",
        df,
        unparseable,
        {
            "order_items": "order_item_id",
            "products": "product_id"
        }.get(name)
    )

    # Business rule violations
    add_summary(
        name,
        check_name,
        invalid_range.sum(),
        "WARNING" if invalid_range.any() else "PASS",
        note
    )

    add_issues(
        name,
        check_name,
        df,
        invalid_range,
        {
            "order_items": "order_item_id",
            "products": "product_id"
        }.get(name)
    )


# Quantity must be positive for ordinary sales.
# Zero and negative quantities require investigation.
check_numeric(
    "order_items",
    "quantity",
    lambda x: x <= 0,
    "Non-positive quantities",
    "Investigate possible returns, adjustments or invalid transactions."
)

# Unit price must be positive.
check_numeric(
    "order_items",
    "unit_price",
    lambda x: x <= 0,
    "Non-positive unit prices",
    "Zero or negative prices require investigation."
)

# Discount must be between 0 and 100.
check_numeric(
    "order_items",
    "discount_pct",
    lambda x: (x < 0) | (x > 100),
    "Discount outside 0-100%",
    "Valid discount percentage assumed to be 0-100."
)

# Product costs and list prices
for column in ["unit_cost", "list_price"]:
    check_numeric(
        "products",
        column,
        lambda x: x <= 0,
        f"Non-positive {column}"
    )

# Cost greater than list price
cost = pd.to_numeric(
    products["unit_cost"], errors="coerce"
)

price = pd.to_numeric(
    products["list_price"], errors="coerce"
)

cost_above_price = (
    cost.notna()
    & price.notna()
    & (cost > price)
)

add_summary(
    "products",
    "Unit cost greater than list price",
    cost_above_price.sum(),
    "WARNING" if cost_above_price.any() else "PASS",
    "Commercially unusual, but not automatically invalid."
)

add_issues(
    "products",
    "Unit cost greater than list price",
    products,
    cost_above_price,
    "product_id"
)



# --------------------------------------------------
# 7. DATE VALIDATION
# --------------------------------------------------

date_columns = {
    "customers": ["signup_date"],
    "orders": ["order_date"]
}

for name, columns in date_columns.items():

    df = data[name]

    for column in columns:

        parsed = pd.to_datetime(df[column], errors="coerce")

        invalid_date = parsed.isna()

        add_summary(
            name,
            f"Invalid or missing dates: {column}",
            invalid_date.sum(),
            "FAIL" if invalid_date.any() else "PASS"
        )

        add_issues(
            name,
            f"Invalid or missing dates: {column}",
            df,
            invalid_date
        )

        valid_dates = parsed.dropna()

        if not valid_dates.empty:
            print(
                f"{name.upper()} - {column}: "
                f"{valid_dates.min()} to {valid_dates.max()}"
            )

# Expected order period
order_dates = pd.to_datetime(
    orders["order_date"], errors="coerce"
)

outside_period = (
    order_dates.notna()
    & ~order_dates.dt.year.eq(2025)
)

add_summary(
    "orders",
    "Orders outside expected 2025 period",
    outside_period.sum(),
    "WARNING" if outside_period.any() else "PASS"
)

add_issues(
    "orders",
    "Orders outside expected 2025 period",
    orders,
    outside_period,
    "order_id"
)


# --------------------------------------------------
# 8. SAVE AUDIT REPORTS
# --------------------------------------------------

summary_df = pd.DataFrame(summary)

summary_df.to_csv(
    REPORT_DIR / "data_quality_audit_summary.csv",
    index=False
)

issues_df = pd.DataFrame(issues)

issues_df.to_csv(
    REPORT_DIR / "data_quality_audit_issues.csv",
    index=False
)

# --------------------------------------------------
# 9. PRINT AUDIT RESULTS
# --------------------------------------------------

print("\n" + "=" * 60)
print("DATA QUALITY AUDIT COMPLETED")
print("=" * 60)

print(summary_df.to_string(index=False))

print("\nTOTAL CHECKS:", len(summary_df))
print("TOTAL ISSUE ROWS:", len(issues_df))

print("\nREPORTS SAVED:")
print(REPORT_DIR / "data_quality_audit_summary.csv")
print(REPORT_DIR / "data_quality_audit_issues.csv")

print("\n" + "=" * 60)
