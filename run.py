"""Run the Olist analysis with Python and SQLite."""

import csv
import io
import json
import os
import sqlite3
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output"
TABLES = ["orders", "customers", "order_items", "order_payments", "order_reviews"]


def load(db):
    # Read the five small CSV files directly from the zip.
    with zipfile.ZipFile(ROOT / "data/sample.zip") as archive:
        for table in TABLES:
            with archive.open(table + ".csv") as file:
                rows = csv.reader(io.TextIOWrapper(file, encoding="utf-8"))
                columns = next(rows)
                fields = []
                for name in columns:
                    if not name.isidentifier():
                        raise ValueError(f"Unexpected column: {name}")
                    is_text = name.endswith(("status", "date", "timestamp", "state"))
                    fields.append(name + (" TEXT" if is_text else " INTEGER"))

                schema = ", ".join(fields)
                db.execute(f"CREATE TABLE {table} ({schema})")
                slots = ", ".join(["?"] * len(columns))
                db.executemany(f"INSERT INTO {table} VALUES ({slots})", rows)

    sql = (ROOT / "sql/analysis.sql").read_text(encoding="utf-8")
    db.executescript(sql)


def audit(db):
    # Each query returns one number.
    def value(query):
        return db.execute(query).fetchone()[0]

    checks = {
        "orders": value("SELECT COUNT(*) FROM orders"),
        "unique_orders": value("SELECT COUNT(DISTINCT order_id) FROM orders"),
        "joined_orders": value("SELECT COUNT(*) FROM fact"),
        "source_goods_cents": value("SELECT SUM(price) FROM order_items"),
        "joined_goods_cents": value("SELECT SUM(goods) FROM fact"),
        "source_paid_cents": value("SELECT SUM(payment_value) FROM order_payments"),
        "joined_paid_cents": value("SELECT SUM(paid) FROM fact"),
        "eligible": value("SELECT COUNT(*) FROM eligible"),
        "exported_orders": value("SELECT SUM(orders) FROM monthly"),
        "invalid_groups": value("""
            SELECT COUNT(*) FROM monthly
            WHERE late_reviews > late_orders OR ontime_reviews > orders - late_orders
               OR late_low > late_reviews OR ontime_low > ontime_reviews
        """),
        "matched_reviews": value("SELECT SUM(late_reviews) FROM matched"),
        "adjusted_gap_pp": value("""
            SELECT ROUND(100 * SUM(gap * late_reviews) / SUM(late_reviews), 2)
            FROM matched
        """),
    }

    # Stop before publishing totals if the joins changed the numbers.
    pairs = [
        ("orders", "unique_orders"),
        ("orders", "joined_orders"),
        ("source_goods_cents", "joined_goods_cents"),
        ("source_paid_cents", "joined_paid_cents"),
        ("eligible", "exported_orders"),
    ]
    for before, after in pairs:
        if checks[before] != checks[after]:
            raise ValueError(f"Check failed: {before} and {after} differ")
    if checks["invalid_groups"]:
        raise ValueError("Review counts exceed order counts")
    return checks


def export_csv(db, filename, query):
    result = db.execute(query)
    columns = [column[0] for column in result.description]
    rows = [dict(row) for row in result]
    with (OUTPUT / filename).open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    return rows


def build():
    OUTPUT.mkdir(exist_ok=True)
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        load(db)
        checks = audit(db)
        (OUTPUT / "checks.json").write_text(json.dumps(checks, indent=2))

        export_csv(db, "priority.csv", "SELECT * FROM priority")
        export_csv(db, "reconciliation.csv", """
            SELECT order_id, month, state, goods, shipping, paid, delta
            FROM eligible
            WHERE ABS(delta) > 1 OR delta IS NULL
            ORDER BY ABS(delta) DESC
        """)
        monthly = export_csv(db, "monthly.csv", "SELECT * FROM monthly ORDER BY period, state")

        # Embed monthly totals so the dashboard works offline.
        template = (ROOT / "dashboard.html").read_text(encoding="utf-8")
        data = json.dumps(monthly, separators=(",", ":"))
        html = template.replace("__ROWS__", data)
        (OUTPUT / "Olist_Dashboard.html").write_text(html, encoding="utf-8")

        if os.getenv("SAVE_DB"):
            with sqlite3.connect(OUTPUT / "olist.sqlite") as saved:
                db.backup(saved)

    print(f"Included {checks['eligible']:,} of {checks['orders']:,} orders.")
    print("Open output/Olist_Dashboard.html to see the results.")


if __name__ == "__main__":
    build()
