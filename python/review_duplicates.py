
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

files = {
    "customers": BASE / "data/raw/customers.csv",
    "products": BASE / "data/raw/products.csv",
    "orders": BASE / "data/raw/orders.csv",
    "order_items": BASE / "data/raw/order_items.csv"
}

primary_keys = {
    "customers": "customer_id",
    "products": "product_id",
    "orders": "order_id",
    "order_items": "order_item_id"
}

review_records = []

for dataset, path in files.items():
    df = pd.read_csv(path)
    pk = primary_keys[dataset]

    duplicates = df[
        df[pk].notna() &
        df[pk].duplicated(keep=False)
    ].copy()

    duplicates.insert(0, "dataset", dataset)
    duplicates["duplicate_type"] = duplicates.duplicated(
        keep=False
    ).map({True: "Review duplicate group", False: "Unique"})

    review_records.append(duplicates)

    print(
        f"{dataset}: "
        f"{len(duplicates)} duplicated-key rows"
    )

review = pd.concat(review_records, ignore_index=True)

output = BASE / "reports" / "duplicate_record_review.csv"
review.to_csv(output, index=False)

print(f"\nReview file created: {output}")
print(f"Total rows for review: {len(review)}")
