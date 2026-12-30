"""Check repeated amounts and compare three review lists on real orders."""

from pathlib import Path
from zipfile import ZipFile
import sys
import pandas as pd
from sklearn.ensemble import IsolationForest

root = Path(__file__).resolve().parent


def read_orders(path):
    with ZipFile(path) as z:
        orders = pd.read_csv(
            z.open("olist_orders_dataset.csv"),
            usecols=[
                "order_id",
                "order_purchase_timestamp",
                "order_status",
                "order_delivered_customer_date",
            ],
        )
        items = pd.read_csv(
            z.open("olist_order_items_dataset.csv"),
            usecols=["order_id", "price", "freight_value"],
        )
        payments = pd.read_csv(z.open("olist_order_payments_dataset.csv"))
    orders = orders[
        orders.order_status.eq("delivered")
        & orders.order_delivered_customer_date.notna()
    ].copy()
    orders["month"] = orders.order_purchase_timestamp.str[:7]
    orders = orders[orders.month.between("2017-01", "2018-08")]
    assert not payments.duplicated(["order_id", "payment_sequential"]).any()
    # Count equal positive amounts within one order and payment method.
    payments["amount"] = (100 * payments.payment_value).round().astype(int)
    keys = ["order_id", "payment_type", "amount"]
    payments["repeat"] = payments.duplicated(keys, keep=False) & payments.amount.gt(0)
    payments["voucher"] = payments.payment_type.eq("voucher")
    receipts = payments.groupby("order_id").agg(
        paid=("amount", "sum"),
        parts=("amount", "size"),
        methods=("payment_type", "nunique"),
        repeat=("repeat", "max"),
        voucher=("voucher", "max"),
    )
    items["cost"] = (100 * items.price).round().astype(int) + (
        100 * items.freight_value
    ).round().astype(int)
    bills = items.groupby("order_id").cost.sum()
    # Join after adding up each side so items can't multiply payments.
    data = (
        orders.set_index("order_id")[["month"]].join(receipts).join(bills).sort_index()
    )
    assert len(data) == 96203 and not data.isna().any().any()
    data["gap"] = (data.paid - data.cost).abs()
    data["review"] = data.gap > 1
    assert data.review.sum() == 294 and data.loc[data.review, "gap"].sum() == 302349
    return data


data = read_orders(sys.argv[1])
print(data.groupby(["repeat", "voucher"]).review.agg(["size", "sum"]))
# Could a payments-only model find the same cases before the invoice arrives?
train = data[data.month < "2018-01"]
test = data[data.month >= "2018-01"].copy()
features = ["paid", "parts", "methods", "repeat", "voucher"]
model = IsolationForest(random_state=42, n_estimators=100)
model.fit(train[features])
test["score"] = -model.score_samples(test[features])
print("Test orders and discrepancies:", len(test), test.review.sum())
results = []
for limit in [50, 100, 250]:
    for field in ["paid", "score", "gap"]:
        queue = test.nlargest(limit, field)
        matches = queue[queue.review]
        results.append([limit, field, len(matches), matches.gap.sum() / 100])
report = pd.DataFrame(
    results, columns=["limit", "rank_by", "discrepancies", "absolute_gap_brl"]
)
report.to_csv(root / "queues.csv", index=False)
print(report.to_string(index=False))
summary = data.groupby(["repeat", "voucher"]).review.agg(["size", "sum"])
summary.columns = ["orders", "discrepancies"]
summary.to_csv(root / "checks.csv")

assert len(test) == 52777 and test.review.sum() == 150
assert summary.loc[True, "orders"].sum() == 271
assert summary.loc[True, "discrepancies"].sum() == 0
