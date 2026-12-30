"""Optional first step: create the smaller zip from the Kaggle download."""

import csv
import io
import sys
import zipfile
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COLUMNS = {
    "orders": [
        "order_id", "customer_id", "order_status", "order_purchase_timestamp",
        "order_delivered_customer_date", "order_estimated_delivery_date",
    ],
    "customers": ["customer_id", "customer_state"],
    "order_items": ["order_id", "order_item_id", "price", "freight_value"],
    "order_payments": ["order_id", "payment_sequential", "payment_value"],
    "order_reviews": ["order_id", "review_id", "review_score", "review_answer_timestamp"],
}
MONEY = {"price", "freight_value", "payment_value"}


def small_csv(source, table, ids):
    columns = COLUMNS[table]
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(columns)

    with source.open(f"olist_{table}_dataset.csv") as file:
        for row in csv.DictReader(io.TextIOWrapper(file, encoding="utf-8-sig")):
            for field in columns:
                value = row[field]
                if field in ids:
                    # Keep the same ID across files so the joins still work.
                    lookup = ids[field]
                    if value not in lookup:
                        lookup[value] = len(lookup) + 1
                    row[field] = lookup[value]
                elif field in MONEY:
                    # Store whole cents to avoid rounding errors.
                    row[field] = int(Decimal(value) * 100)
            writer.writerow([row[field] for field in columns])
    return buffer.getvalue()


def main(path):
    ids = {"order_id": {}, "customer_id": {}, "review_id": {}}
    output = ROOT / "data" / "sample.zip"
    output.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(path) as source:
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as target:
            for table in COLUMNS:
                target.writestr(table + ".csv", small_csv(source, table, ids))


if __name__ == "__main__":
    main(sys.argv[1])
