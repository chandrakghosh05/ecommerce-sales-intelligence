
import pandas as pd
import numpy as np
from pathlib import Path

# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

BASE = Path(__file__).resolve().parent.parent

RAW = BASE / "data" / "raw"
PROCESSED = BASE / "data" / "processed"
QUARANTINE = BASE / "data" / "quarantine"
REPORTS = BASE / "reports"

for folder in [PROCESSED, QUARANTINE, REPORTS]:
    folder.mkdir(parents=True, exist_ok=True)

FILES = {
    "customers": ("customers.csv", "customer_id"),
    "products": ("products.csv", "product_id"),
    "orders": ("orders.csv", "order_id"),
    "order_items": ("order_items.csv", "order_item_id")
}

raw_data = {
    name: pd.read_csv(RAW / filename)
    for name, (filename, _) in FILES.items()
}

raw_counts = {
    name: len(df) for name, df in raw_data.items()
}

quarantine_records = []
reconciliation = []


# ==================================================
# 2. REPORTING HELPERS
# ==================================================

def record_stage(dataset, stage, count):
    reconciliation.append({
        "dataset": dataset,
        "stage": stage,
        "row_count": int(count)
    })


def quarantine(dataset, rows, reason):
    if rows.empty:
        return

    result = rows.copy()

    if "quarantine_reason" in result.columns:
        result["quarantine_reason"] = (
            result["quarantine_reason"].fillna("")
            + "; " + reason
        ).str.strip("; ")
    else:
        result["quarantine_reason"] = reason

    result.insert(0, "source_dataset", dataset)
    quarantine_records.append(result)


def numeric(series):
    return pd.to_numeric(series, errors="coerce")


# ==================================================
# 3. CUSTOMER CLEANING
# ==================================================

customers = raw_data["customers"].copy()

exact_removed = len(customers) - len(
    customers.drop_duplicates()
)

customers = customers.drop_duplicates().copy()

customer_output = []
customer_conflicts = []

for customer_id, group in customers.groupby(
    "customer_id", dropna=False
):

    other_columns = [
        col for col in customers.columns
        if col not in ["customer_id", "email"]
    ]

    differences = group[other_columns].nunique(
        dropna=False
    )

    emails = group["email"].dropna().unique()

    if (
        (differences <= 1).all()
        and len(emails) <= 1
        and pd.notna(customer_id)
    ):

        record = group.iloc[0].copy()

        if len(emails) == 1:
            record["email"] = emails[0]

        customer_output.append(record)

    else:
        customer_conflicts.append(group)

if customer_conflicts:
    quarantine(
        "customers",
        pd.concat(customer_conflicts),
        "Conflicting customer attributes or invalid ID"
    )

clean_customers = pd.DataFrame(customer_output)

record_stage("customers", "raw", raw_counts["customers"])
record_stage("customers", "exact_duplicates_removed", exact_removed)
record_stage(
    "customers",
    "conflicting_rows_quarantined",
    sum(len(x) for x in customer_conflicts)
)
record_stage("customers", "cleaned", len(clean_customers))


# ==================================================
# 4. PRODUCT CLEANING
# ==================================================

products = raw_data["products"].copy()

# Normalize category formatting before duplicate resolution
products["category"] = (
    products["category"]
    .astype("string")
    .str.strip()
    .str.title()
)

exact_removed = len(products) - len(
    products.drop_duplicates()
)

products = products.drop_duplicates().copy()


product_output = []
product_conflicts = []

for product_id, group in products.groupby(
    "product_id", dropna=False
):

    # Compare all attributes except category and optional description
    core_columns = [
        col for col in products.columns
        if col not in ["product_id", "category", "description"]
    ]

    differences = group[core_columns].nunique(
        dropna=False
    )

    categories = group["category"].dropna().unique()

    # Collect distinct, populated descriptions
    descriptions = (
        group["description"]
        .dropna()
        .astype(str)
        .str.strip()
    )

    descriptions = descriptions[descriptions != ""].unique()

    # A product is valid if its core attributes and description
    # are consistent, and its ID is present.
    if (
        (differences <= 1).all()
        and len(descriptions) <= 1
        and pd.notna(product_id)
    ):

        record = group.iloc[0].copy()

        # Preserve an available optional description
        if len(descriptions) == 1:
            record["description"] = descriptions[0]

        # Genuine category conflicts require manual review
        if len(categories) > 1:
            record["category"] = "Needs Review"

        elif len(categories) == 1:
            record["category"] = categories[0]

        product_output.append(record)

    else:
        product_conflicts.append(group)

if product_conflicts:
    quarantine(
        "products",
        pd.concat(product_conflicts),
        "Conflicting product attributes or invalid ID"
    )

clean_products = pd.DataFrame(product_output)


record_stage("products", "raw", raw_counts["products"])
record_stage("products", "exact_duplicates_removed", exact_removed)
record_stage(
    "products",
    "conflicting_rows_quarantined",
    sum(len(x) for x in product_conflicts)
)
record_stage("products", "cleaned", len(clean_products))


# ==================================================
# 5. ORDER CLEANING
# ==================================================

orders = raw_data["orders"].copy()

exact_removed = len(orders) - len(
    orders.drop_duplicates()
)

orders = orders.drop_duplicates().copy()

conflicting_orders = orders[
    orders["order_id"].isna()
    | orders["order_id"].duplicated(keep=False)
].copy()

if not conflicting_orders.empty:
    quarantine(
        "orders",
        conflicting_orders,
        "Missing or conflicting order ID"
    )

clean_orders = orders[
    ~orders["order_id"].isna()
    & ~orders["order_id"].duplicated(keep=False)
].copy()

# Validate customer relationships.

invalid_customer_orders = clean_orders[
    ~clean_orders["customer_id"].isin(
        clean_customers["customer_id"]
    )
].copy()

if not invalid_customer_orders.empty:
    quarantine(
        "orders",
        invalid_customer_orders,
        "Customer reference not found"
    )

clean_orders = clean_orders[
    clean_orders["customer_id"].isin(
        clean_customers["customer_id"]
    )
].copy()

record_stage("orders", "raw", raw_counts["orders"])
record_stage("orders", "exact_duplicates_removed", exact_removed)
record_stage(
    "orders",
    "conflicting_rows_quarantined",
    len(conflicting_orders)
)
record_stage(
    "orders",
    "invalid_customer_references",
    len(invalid_customer_orders)
)
record_stage("orders", "cleaned", len(clean_orders))


# ==================================================
# 6. ORDER ITEM DEDUPLICATION
# ==================================================

items = raw_data["order_items"].copy()

exact_removed = len(items) - len(
    items.drop_duplicates()
)

items = items.drop_duplicates().copy()

conflicting_items = items[
    items["order_item_id"].isna()
    | items["order_item_id"].duplicated(keep=False)
].copy()

if not conflicting_items.empty:
    quarantine(
        "order_items",
        conflicting_items,
        "Missing or conflicting order item ID"
    )

clean_items = items[
    ~items["order_item_id"].isna()
    & ~items["order_item_id"].duplicated(keep=False)
].copy()

record_stage("order_items", "raw", raw_counts["order_items"])
record_stage(
    "order_items",
    "exact_duplicates_removed",
    exact_removed
)
record_stage(
    "order_items",
    "conflicting_rows_quarantined",
    len(conflicting_items)
)


# ==================================================
# 7. NUMERIC VALIDATION
# ==================================================

for col in ["quantity", "unit_price", "discount_pct"]:
    clean_items[col] = numeric(clean_items[col])

reasons = pd.Series(
    "",
    index=clean_items.index,
    dtype="object"
)


def flag(mask, reason):
    reasons.loc[mask] = reasons.loc[mask].apply(
        lambda current: (
            current + "; " if current else ""
        ) + reason
    )


flag(
    clean_items["quantity"].isna(),
    "Missing or invalid quantity"
)

flag(
    clean_items["quantity"] == 0,
    "Zero quantity"
)

flag(
    clean_items["quantity"] < 0,
    "Negative quantity"
)

flag(
    clean_items["unit_price"].isna(),
    "Missing or invalid unit price"
)

flag(
    clean_items["unit_price"] <= 0,
    "Non-positive unit price"
)

flag(
    clean_items["discount_pct"].isna(),
    "Missing or invalid discount"
)

flag(
    clean_items["discount_pct"].notna()
    & ~clean_items["discount_pct"].between(0, 100),
    "Discount outside 0-100%"
)


# ==================================================
# 8. FOREIGN KEY VALIDATION
# ==================================================

flag(
    ~clean_items["order_id"].isin(
        clean_orders["order_id"]
    ),
    "Order reference not found"
)

flag(
    ~clean_items["product_id"].isin(
        clean_products["product_id"]
    ),
    "Product reference not found"
)

invalid_items = clean_items[reasons != ""].copy()
valid_items = clean_items[reasons == ""].copy()

if not invalid_items.empty:
    invalid_items["quarantine_reason"] = reasons[
        reasons != ""
    ]

    quarantine(
        "order_items",
        invalid_items,
        "Transaction validation failed"
    )


# ==================================================
# 9. ADD ORDER STATUS
# ==================================================

status_lookup = clean_orders[
    ["order_id", "status"]
].rename(columns={"status": "order_status"})

valid_items = valid_items.merge(
    status_lookup,
    on="order_id",
    how="left",
    validate="many_to_one"
)

# Only known statuses are allowed in this model.
allowed_statuses = [
    "completed",
    "cancelled",
    "refunded"
]

valid_status = valid_items["order_status"].isin(
    allowed_statuses
)

unknown_status_items = valid_items[~valid_status].copy()

if not unknown_status_items.empty:
    quarantine(
        "order_items",
        unknown_status_items,
        "Missing or unrecognized order status"
    )

valid_items = valid_items[valid_status].copy()


# ==================================================
# 10. REVENUE CALCULATIONS
# ==================================================

valid_items["gross_sales"] = (
    valid_items["quantity"]
    * valid_items["unit_price"]
)

valid_items["discount_amount"] = (
    valid_items["gross_sales"]
    * valid_items["discount_pct"] / 100
)

valid_items["net_sales"] = (
    valid_items["gross_sales"]
    - valid_items["discount_amount"]
)

# Preserve all valid statuses in the clean dataset.
clean_order_items = valid_items.copy()

# Create separate analytical datasets.
completed_sales = valid_items[
    valid_items["order_status"] == "completed"
].copy()

cancelled_items = valid_items[
    valid_items["order_status"] == "cancelled"
].copy()

refunded_items = valid_items[
    valid_items["order_status"] == "refunded"
].copy()

record_stage(
    "order_items",
    "validation_rows_quarantined",
    len(invalid_items) + len(unknown_status_items)
)

record_stage(
    "order_items",
    "cleaned_all_statuses",
    len(clean_order_items)
)

record_stage(
    "order_items",
    "completed_sales",
    len(completed_sales)
)

record_stage(
    "order_items",
    "cancelled",
    len(cancelled_items)
)

record_stage(
    "order_items",
    "refunded",
    len(refunded_items)
)


# ==================================================
# 11. SAVE CLEANED DATASETS
# ==================================================

outputs = {
    "clean_customers.csv": clean_customers,
    "clean_products.csv": clean_products,
    "clean_orders.csv": clean_orders,
    "clean_order_items.csv": clean_order_items,
    "fact_completed_sales.csv": completed_sales,
    "fact_cancelled_items.csv": cancelled_items,
    "fact_refunded_items.csv": refunded_items
}

for filename, df in outputs.items():
    df.to_csv(PROCESSED / filename, index=False)


# ==================================================
# 12. SAVE QUARANTINE
# ==================================================

if quarantine_records:
    all_quarantine = pd.concat(
        quarantine_records,
        ignore_index=True,
        sort=False
    )
else:
    all_quarantine = pd.DataFrame()

all_quarantine.to_csv(
    QUARANTINE / "quarantined_records.csv",
    index=False
)


# ==================================================
# 13. SAVE RECONCILIATION
# ==================================================

reconciliation_df = pd.DataFrame(reconciliation)

reconciliation_df.to_csv(
    REPORTS / "etl_reconciliation.csv",
    index=False
)


# ==================================================
# 14. REVENUE SUMMARY
# ==================================================

status_summary = (
    clean_order_items
    .groupby("order_status")
    .agg(
        order_count=("order_id", "nunique"),
        item_lines=("order_item_id", "count"),
        gross_sales=("gross_sales", "sum"),
        discount_amount=("discount_amount", "sum"),
        net_sales=("net_sales", "sum")
    )
    .reset_index()
)

status_summary.to_csv(
    REPORTS / "revenue_by_order_status.csv",
    index=False
)


# ==================================================
# 15. FINAL VALIDATION
# ==================================================

assert clean_customers["customer_id"].is_unique
assert clean_products["product_id"].is_unique
assert clean_orders["order_id"].is_unique
assert clean_order_items["order_item_id"].is_unique

assert clean_order_items["order_id"].isin(
    clean_orders["order_id"]
).all()

assert clean_order_items["product_id"].isin(
    clean_products["product_id"]
).all()

assert np.isclose(
    completed_sales["net_sales"].sum(),
    completed_sales["gross_sales"].sum()
    - completed_sales["discount_amount"].sum()
)

assert len(clean_order_items) == (
    len(completed_sales)
    + len(cancelled_items)
    + len(refunded_items)
)

print("\n" + "=" * 55)
print("DATAPILOT ANALYTICS ETL COMPLETED")
print("=" * 55)

print("\nCLEANED ROW COUNTS")

for filename, df in outputs.items():
    print(f"{filename}: {len(df)}")

print("\nQUARANTINED RECORDS:", len(all_quarantine))

print("\nREVENUE BY ORDER STATUS")
print(status_summary.to_string(index=False))

print("\nCOMPLETED SALES KPIs")

print(
    f"Gross sales: "
    f"{completed_sales['gross_sales'].sum():,.2f}"
)

print(
    f"Discounts: "
    f"{completed_sales['discount_amount'].sum():,.2f}"
)

print(
    f"Net sales: "
    f"{completed_sales['net_sales'].sum():,.2f}"
)

print("\nALL FINAL ASSERTIONS PASSED")
