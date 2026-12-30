# Step by Step

This guide follows the actual project workflow and source code. Each numbered row points to the corresponding source line; multi-line expressions should be read as a unit.

## Project overview

I loaded the five Olist tables into SQLite, ran SQL aggregation, checked joins against original totals, and exported reports and an offline dashboard.

## Main technical decision

The main challenge was preventing duplicated sales when orders have multiple items and payments. I made the pipeline stop if reconciled totals differ.

## Project workflow

1. Prepare the Olist source tables and preserve their keys across the sample ZIP.
2. Load orders, customers, items, payments and reviews into an in-memory SQLite database.
3. In `sql/analysis.sql`, aggregate items and payments separately before joining to one order row.
4. Keep orders without reviews through LEFT JOIN and choose a single review when duplicates exist.
5. Check that source order counts, merchandise totals and payment totals match the reporting tables.
6. Export priority and reconciliation CSVs, then embed monthly results in an offline HTML dashboard.

## Key code decisions

- `TABLES = [`: Only the five tables needed for this delivery, payment and rating analysis are loaded.
- `db.executemany(`: Inserts CSV rows using placeholders rather than concatenating data values into SQL.
- `db.executescript(sql)`: Runs the SQL transformations after source tables have been loaded.
- `source_goods_cents`: Checks that merchandise amounts are unchanged after the order-level join.
- `source_paid_cents`: Checks that joining multiple items and payments did not multiply paid amounts.
- `raise ValueError(f"Check failed`: Stops the reporting process if the original and joined totals disagree.
- `template.replace("__ROWS__"`: Embeds exported monthly data in HTML so the dashboard can open without a server.

## Main source file: `run.py`

The table follows the source file in order and keeps the original line numbers. Empty lines and closing punctuation are omitted; read multiline expressions together.

| Line | Code | What it does and why I used it |
|---:|---|---|
| 1 | `"""Run the Olist analysis with Python and SQLite."""` | States the purpose of this script or function for readers of the source. |
| 3 | `import csv` | Makes csv available from the installed Python package for the operations in this script. |
| 4 | `import io` | Makes io available from the installed Python package for the operations in this script. |
| 5 | `import json` | Makes json available from the installed Python package for the operations in this script. |
| 6 | `import os` | Makes os available from the installed Python package for the operations in this script. |
| 7 | `import sqlite3` | Makes sqlite3 available from the installed Python package for the operations in this script. |
| 8 | `import zipfile` | Makes zipfile available from the installed Python package for the operations in this script. |
| 9 | `from pathlib import Path` | Makes Path available from pathlib for the operations in this script. |
| 11 | `ROOT = Path(__file__).resolve().parent` | Stores Path(__file__).resolve().parent in ROOT; this value is used by the following analysis step. |
| 12 | `OUTPUT = ROOT / "output"` | Stores ROOT / "output" in OUTPUT; this value is used by the following analysis step. |
| 13 | `TABLES = ["orders", "customers", "order_items", "order_payments", "order_reviews"]` | Item records must be summed to order level before joining with payments, because an order may contain multiple items. |
| 16 | `def load(db):` | Defines load as a reusable unit, keeping its inputs and output separate from the rest of the pipeline. |
| 17 | `    # Read the five small CSV files directly from the zip.` | Read the five small CSV files directly from the zip. This documents the choice immediately below. |
| 18 | `    with zipfile.ZipFile(ROOT / "data/sample.zip") as archive:` | Uses a context manager for zipfile.ZipFile(ROOT / "data/sample.zip") as archive so the file or database resource is released after this block. |
| 19 | `        for table in TABLES:` | Repeats the following operation for each table taken from TABLES. |
| 20 | `            with archive.open(table + ".csv") as file:` | Uses a context manager for archive.open(table + ".csv") as file so the file or database resource is released after this block. |
| 21 | `                rows = csv.reader(io.TextIOWrapper(file, encoding="utf-8"))` | Stores csv.reader(io.TextIOWrapper(file, encoding="utf-8")) in rows; this value is used by the following analysis step. |
| 22 | `                columns = next(rows)` | Stores next(rows) in columns; this value is used by the following analysis step. |
| 23 | `                fields = []` | Stores [] in fields; this value is used by the following analysis step. |
| 24 | `                for name in columns:` | Repeats the following operation for each name taken from columns. |
| 25 | `                    if not name.isidentifier():` | Runs the following block only when not name.isidentifier() is true. |
| 26 | `                        raise ValueError(f"Unexpected column: {name}")` | Stops the pipeline with ValueError(f"Unexpected column: {name}") instead of publishing an inconsistent result. |
| 27 | `                    is_text = name.endswith(("status", "date", "timestamp", "state"))` | Stores name.endswith(("status", "date", "timestamp", "state")) in is_text; this value is used by the following analysis step. |
| 28 | `                    fields.append(name + (" TEXT" if is_text else " INTEGER"))` | Adds name + (" TEXT" if is_text else " INTEGER")) to the results being assembled. |
| 30 | `                schema = ", ".join(fields)` | Joins the selected tables; duplicate keys can inflate totals, so the expected relationship matters. |
| 31 | `                db.execute(f"CREATE TABLE {table} ({schema})")` | Runs the SQL statement against the database at this point in the pipeline. |
| 32 | `                slots = ", ".join(["?"] * len(columns))` | Joins the selected tables; duplicate keys can inflate totals, so the expected relationship matters. |
| 33 | `                db.executemany(f"INSERT INTO {table} VALUES ({slots})", rows)` | Inserts CSV rows with parameter placeholders rather than building SQL strings from data values. |
| 35 | `    sql = (ROOT / "sql/analysis.sql").read_text(encoding="utf-8")` | Stores (ROOT / "sql/analysis.sql").read_text(encoding="utf-8") in sql; this value is used by the following analysis step. |
| 36 | `    db.executescript(sql)` | Runs the SQL transformation after the five source tables are loaded. |
| 39 | `def audit(db):` | Defines audit as a reusable unit, keeping its inputs and output separate from the rest of the pipeline. |
| 40 | `    # Each query returns one number.` | Each query returns one number. This documents the choice immediately below. |
| 41 | `    def value(query):` | Defines value as a reusable unit, keeping its inputs and output separate from the rest of the pipeline. |
| 42 | `        return db.execute(query).fetchone()[0]` | Returns db.execute(query).fetchone()[0] to the caller rather than storing it in a global variable. |
| 44 | `    checks = {` | Stores { in checks; this value is used by the following analysis step. |
| 45 | `        "orders": value("SELECT COUNT(*) FROM orders"),` | Specifies "orders": value("SELECT COUNT(*) FROM orders") as an input field, configuration value, or output label for the surrounding statement. |
| 46 | `        "unique_orders": value("SELECT COUNT(DISTINCT order_id) FROM orders"),` | Specifies "unique_orders": value("SELECT COUNT(DISTINCT order_id) FROM orders") as an input field, configuration value, or output label for the surrounding statement. |
| 47 | `        "joined_orders": value("SELECT COUNT(*) FROM fact"),` | Specifies "joined_orders": value("SELECT COUNT(*) FROM fact") as an input field, configuration value, or output label for the surrounding statement. |
| 48 | `        "source_goods_cents": value("SELECT SUM(price) FROM order_items"),` | Item records must be summed to order level before joining with payments, because an order may contain multiple items. |
| 49 | `        "joined_goods_cents": value("SELECT SUM(goods) FROM fact"),` | Specifies "joined_goods_cents": value("SELECT SUM(goods) FROM fact") as an input field, configuration value, or output label for the surrounding statement. |
| 50 | `        "source_paid_cents": value("SELECT SUM(payment_value) FROM order_payments"),` | Payment records must also be summed per order to avoid a many-to-many multiplication. |
| 51 | `        "joined_paid_cents": value("SELECT SUM(paid) FROM fact"),` | Specifies "joined_paid_cents": value("SELECT SUM(paid) FROM fact") as an input field, configuration value, or output label for the surrounding statement. |
| 52 | `        "eligible": value("SELECT COUNT(*) FROM eligible"),` | Specifies "eligible": value("SELECT COUNT(*) FROM eligible") as an input field, configuration value, or output label for the surrounding statement. |
| 53 | `        "exported_orders": value("SELECT SUM(orders) FROM monthly"),` | Specifies "exported_orders": value("SELECT SUM(orders) FROM monthly") as an input field, configuration value, or output label for the surrounding statement. |
| 54 | `        "invalid_groups": value("""` | Flags summaries where review or low-rating counts exceed the eligible order counts. |
| 55 | `            SELECT COUNT(*) FROM monthly` | Selects or computes COUNT(*) FROM monthly for the current reporting query. |
| 56 | `            WHERE late_reviews &gt; late_orders OR ontime_reviews &gt; orders - late_orders` | Applies the condition late_reviews > late_orders OR ontime_reviews > orders - late_orders to filter or validate the result. |
| 57 | `               OR late_low &gt; late_reviews OR ontime_low &gt; ontime_reviews` | Applies the condition late_low > late_reviews OR ontime_low > ontime_reviews to filter or validate the result. |
| 58 | `        """),` | States the purpose of this script or function for readers of the source. |
| 59 | `        "matched_reviews": value("SELECT SUM(late_reviews) FROM matched"),` | Specifies "matched_reviews": value("SELECT SUM(late_reviews) FROM matched") as an input field, configuration value, or output label for the surrounding statement. |
| 60 | `        "adjusted_gap_pp": value("""` | Specifies "adjusted_gap_pp": value(""" as an input field, configuration value, or output label for the surrounding statement. |
| 61 | `            SELECT ROUND(100 * SUM(gap * late_reviews) / SUM(late_reviews), 2)` | Selects or computes ROUND(100 * SUM(gap * late_reviews) / SUM(late_reviews), 2) for the current reporting query. |
| 62 | `            FROM matched` | Uses FROM matched as part of the surrounding calculation; the adjacent lines complete this statement. |
| 63 | `        """),` | States the purpose of this script or function for readers of the source. |
| 66 | `    # Stop before publishing totals if the joins changed the numbers.` | Stop before publishing totals if the joins changed the numbers. This documents the choice immediately below. |
| 67 | `    pairs = [` | Stores [ in pairs; this value is used by the following analysis step. |
| 68 | `        ("orders", "unique_orders"),` | Uses ("orders", "unique_orders"), as part of the surrounding calculation; the adjacent lines complete this statement. |
| 69 | `        ("orders", "joined_orders"),` | Uses ("orders", "joined_orders"), as part of the surrounding calculation; the adjacent lines complete this statement. |
| 70 | `        ("source_goods_cents", "joined_goods_cents"),` | Checks that merchandise totals match between source items and the order-level result. |
| 71 | `        ("source_paid_cents", "joined_paid_cents"),` | Checks that payment totals are unchanged by the reporting joins. |
| 72 | `        ("eligible", "exported_orders"),` | Uses ("eligible", "exported_orders"), as part of the surrounding calculation; the adjacent lines complete this statement. |
| 74 | `    for before, after in pairs:` | Repeats the following operation for each before, after taken from pairs. |
| 75 | `        if checks[before] != checks[after]:` | Runs the following block only when checks[before] != checks[after] is true. |
| 76 | `            raise ValueError(f"Check failed: {before} and {after} differ")` | Stops the pipeline with ValueError(f"Check failed: {before} and {after} differ") instead of publishing an inconsistent result. |
| 77 | `    if checks["invalid_groups"]:` | Flags summaries where review or low-rating counts exceed the eligible order counts. |
| 78 | `        raise ValueError("Review counts exceed order counts")` | Stops the pipeline with ValueError("Review counts exceed order counts") instead of publishing an inconsistent result. |
| 79 | `    return checks` | Returns checks to the caller rather than storing it in a global variable. |
| 82 | `def export_csv(db, filename, query):` | Defines export_csv as a reusable unit, keeping its inputs and output separate from the rest of the pipeline. |
| 83 | `    result = db.execute(query)` | Runs the SQL statement against the database at this point in the pipeline. |
| 84 | `    columns = [column[0] for column in result.description]` | Stores [column[0] for column in result.description] in columns; this value is used by the following analysis step. |
| 85 | `    rows = [dict(row) for row in result]` | Stores [dict(row) for row in result] in rows; this value is used by the following analysis step. |
| 86 | `    with (OUTPUT / filename).open("w", newline="", encoding="utf-8") as file:` | Uses a context manager for (OUTPUT / filename).open("w", newline="", encoding="utf-8") as file so the file or database resource is released after this block. |
| 87 | `        writer = csv.DictWriter(file, fieldnames=columns)` | Stores csv.DictWriter(file, fieldnames=columns) in writer; this value is used by the following analysis step. |
| 88 | `        writer.writeheader()` | Uses writer.writeheader() as part of the surrounding calculation; the adjacent lines complete this statement. |
| 89 | `        writer.writerows(rows)` | Writes the calculated result to a reproducible output file. |
| 90 | `    return rows` | Returns rows to the caller rather than storing it in a global variable. |
| 93 | `def build():` | Defines build as a reusable unit, keeping its inputs and output separate from the rest of the pipeline. |
| 94 | `    OUTPUT.mkdir(exist_ok=True)` | Uses OUTPUT.mkdir(exist_ok=True) as part of the surrounding calculation; the adjacent lines complete this statement. |
| 95 | `    with sqlite3.connect(":memory:") as db:` | Uses a context manager for sqlite3.connect(":memory:") as db so the file or database resource is released after this block. |
| 96 | `        db.row_factory = sqlite3.Row` | Uses db.row_factory = sqlite3.Row as part of the surrounding calculation; the adjacent lines complete this statement. |
| 97 | `        load(db)` | Uses load(db) as part of the surrounding calculation; the adjacent lines complete this statement. |
| 98 | `        checks = audit(db)` | Stores audit(db) in checks; this value is used by the following analysis step. |
| 99 | `        (OUTPUT / "checks.json").write_text(json.dumps(checks, indent=2))` | Writes the calculated result to a reproducible output file. |
| 101 | `        export_csv(db, "priority.csv", "SELECT * FROM priority")` | Uses export_csv(db, "priority.csv", "SELECT * FROM priority") as part of the surrounding calculation; the adjacent lines complete this statement. |
| 102 | `        export_csv(db, "reconciliation.csv", """` | Uses export_csv(db, "reconciliation.csv", """ as part of the surrounding calculation; the adjacent lines complete this statement. |
| 103 | `            SELECT order_id, month, state, goods, shipping, paid, delta` | Selects or computes order_id, month, state, goods, shipping, paid, delta for the current reporting query. |
| 104 | `            FROM eligible` | Uses FROM eligible as part of the surrounding calculation; the adjacent lines complete this statement. |
| 105 | `            WHERE ABS(delta) &gt; 1 OR delta IS NULL` | Applies the condition ABS(delta) > 1 OR delta IS NULL to filter or validate the result. |
| 106 | `            ORDER BY ABS(delta) DESC` | Uses ORDER BY ABS(delta) DESC as part of the surrounding calculation; the adjacent lines complete this statement. |
| 107 | `        """)` | States the purpose of this script or function for readers of the source. |
| 108 | `        monthly = export_csv(db, "monthly.csv", "SELECT * FROM monthly ORDER BY period, state")` | Stores export_csv(db, "monthly.csv", "SELECT * FROM monthly ORDER BY period, state") in monthly; this value is used by the following analysis step. |
| 110 | `        # Embed monthly totals so the dashboard works offline.` | Embed monthly totals so the dashboard works offline. This documents the choice immediately below. |
| 111 | `        template = (ROOT / "dashboard.html").read_text(encoding="utf-8")` | Stores (ROOT / "dashboard.html").read_text(encoding="utf-8") in template; this value is used by the following analysis step. |
| 112 | `        data = json.dumps(monthly, separators=(",", ":"))` | Stores json.dumps(monthly, separators=(",", ":")) in data; this value is used by the following analysis step. |
| 113 | `        html = template.replace("__ROWS__", data)` | Replaces a placeholder with serialized monthly results so the dashboard works offline. |
| 114 | `        (OUTPUT / "Olist_Dashboard.html").write_text(html, encoding="utf-8")` | Writes the calculated result to a reproducible output file. |
| 116 | `        if os.getenv("SAVE_DB"):` | Runs the following block only when os.getenv("SAVE_DB") is true. |
| 117 | `            with sqlite3.connect(OUTPUT / "olist.sqlite") as saved:` | Uses a context manager for sqlite3.connect(OUTPUT / "olist.sqlite") as saved so the file or database resource is released after this block. |
| 118 | `                db.backup(saved)` | Uses db.backup(saved) as part of the surrounding calculation; the adjacent lines complete this statement. |
| 120 | `    print(f"Included {checks['eligible']:,} of {checks['orders']:,} orders.")` | Prints the calculated result so the exported output can be checked. |
| 121 | `    print("Open output/Olist_Dashboard.html to see the results.")` | Prints the calculated result so the exported output can be checked. |
| 124 | `if __name__ == "__main__":` | Runs the following block only when __name__ == "__main__" is true. |
| 125 | `    build()` | Uses build() as part of the surrounding calculation; the adjacent lines complete this statement. |


## Supporting Python and SQL files

## [prepare.py](prepare.py)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `"""Optional first step: create the smaller zip from the Kaggle download."""` | States the purpose of this script or function for readers of the source. |
| 3 | `import csv` | Makes csv available from the installed Python package for the operations in this script. |
| 4 | `import io` | Makes io available from the installed Python package for the operations in this script. |
| 5 | `import sys` | Makes sys available from the installed Python package for the operations in this script. |
| 6 | `import zipfile` | Makes zipfile available from the installed Python package for the operations in this script. |
| 7 | `from decimal import Decimal` | Makes Decimal available from decimal for the operations in this script. |
| 8 | `from pathlib import Path` | Makes Path available from pathlib for the operations in this script. |
| 10 | `ROOT = Path(__file__).resolve().parent` | Stores Path(__file__).resolve().parent in ROOT; this value is used by the following analysis step. |
| 11 | `COLUMNS = {` | Stores { in COLUMNS; this value is used by the following analysis step. |
| 12 | `    "orders": [` | Specifies "orders": [ as an input field, configuration value, or output label for the surrounding statement. |
| 13 | `        "order_id", "customer_id", "order_status", "order_purchase_timestamp",` | Specifies "order_id", "customer_id", "order_status", "order_purchase_timestamp" as an input field, configuration value, or output label for the surrounding statement. |
| 14 | `        "order_delivered_customer_date", "order_estimated_delivery_date",` | Specifies "order_delivered_customer_date", "order_estimated_delivery_date" as an input field, configuration value, or output label for the surrounding statement. |
| 16 | `    "customers": ["customer_id", "customer_state"],` | Specifies "customers": ["customer_id", "customer_state"] as an input field, configuration value, or output label for the surrounding statement. |
| 17 | `    "order_items": ["order_id", "order_item_id", "price", "freight_value"],` | Item records must be summed to order level before joining with payments, because an order may contain multiple items. |
| 18 | `    "order_payments": ["order_id", "payment_sequential", "payment_value"],` | Payment records must also be summed per order to avoid a many-to-many multiplication. |
| 19 | `    "order_reviews": ["order_id", "review_id", "review_score", "review_answer_timestamp"],` | Specifies "order_reviews": ["order_id", "review_id", "review_score", "review_answer_timestamp"] as an input field, configuration value, or output label for the surrounding statement. |
| 21 | `MONEY = {"price", "freight_value", "payment_value"}` | Stores {"price", "freight_value", "payment_value"} in MONEY; this value is used by the following analysis step. |
| 24 | `def small_csv(source, table, ids):` | Defines small_csv as a reusable unit, keeping its inputs and output separate from the rest of the pipeline. |
| 25 | `    columns = COLUMNS[table]` | Stores COLUMNS[table] in columns; this value is used by the following analysis step. |
| 26 | `    buffer = io.StringIO()` | Stores io.StringIO() in buffer; this value is used by the following analysis step. |
| 27 | `    writer = csv.writer(buffer)` | Stores csv.writer(buffer) in writer; this value is used by the following analysis step. |
| 28 | `    writer.writerow(columns)` | Uses writer.writerow(columns) as part of the surrounding calculation; the adjacent lines complete this statement. |
| 30 | `    with source.open(f"olist_{table}_dataset.csv") as file:` | Uses a context manager for source.open(f"olist_{table}_dataset.csv") as file so the file or database resource is released after this block. |
| 31 | `        for row in csv.DictReader(io.TextIOWrapper(file, encoding="utf-8-sig")):` | Repeats the following operation for each row taken from csv.DictReader(io.TextIOWrapper(file, encoding="utf-8-sig")). |
| 32 | `            for field in columns:` | Repeats the following operation for each field taken from columns. |
| 33 | `                value = row[field]` | Stores row[field] in value; this value is used by the following analysis step. |
| 34 | `                if field in ids:` | Runs the following block only when field in ids is true. |
| 35 | `                    # Keep the same ID across files so the joins still work.` | Keep the same ID across files so the joins still work. This documents the choice immediately below. |
| 36 | `                    lookup = ids[field]` | Stores ids[field] in lookup; this value is used by the following analysis step. |
| 37 | `                    if value not in lookup:` | Runs the following block only when value not in lookup is true. |
| 38 | `                        lookup[value] = len(lookup) + 1` | Stores len(lookup) + 1 in lookup[value]; this value is used by the following analysis step. |
| 39 | `                    row[field] = lookup[value]` | Stores lookup[value] in row[field]; this value is used by the following analysis step. |
| 40 | `                elif field in MONEY:` | Handles the alternative branch of the preceding condition. |
| 41 | `                    # Store whole cents to avoid rounding errors.` | Store whole cents to avoid rounding errors. This documents the choice immediately below. |
| 42 | `                    row[field] = int(Decimal(value) * 100)` | Stores int(Decimal(value) * 100) in row[field]; this value is used by the following analysis step. |
| 43 | `            writer.writerow([row[field] for field in columns])` | Uses writer.writerow([row[field] for field in columns]) as part of the surrounding calculation; the adjacent lines complete this statement. |
| 44 | `    return buffer.getvalue()` | Returns buffer.getvalue() to the caller rather than storing it in a global variable. |
| 47 | `def main(path):` | Defines main as a reusable unit, keeping its inputs and output separate from the rest of the pipeline. |
| 48 | `    ids = {"order_id": {}, "customer_id": {}, "review_id": {}}` | Stores {"order_id": {}, "customer_id": {}, "review_id": {}} in ids; this value is used by the following analysis step. |
| 49 | `    output = ROOT / "data" / "sample.zip"` | Stores ROOT / "data" / "sample.zip" in output; this value is used by the following analysis step. |
| 50 | `    output.parent.mkdir(exist_ok=True)` | Uses output.parent.mkdir(exist_ok=True) as part of the surrounding calculation; the adjacent lines complete this statement. |
| 51 | `    with zipfile.ZipFile(path) as source:` | Uses a context manager for zipfile.ZipFile(path) as source so the file or database resource is released after this block. |
| 52 | `        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as target:` | Uses a context manager for zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as target so the file or database resource is released after this block. |
| 53 | `            for table in COLUMNS:` | Repeats the following operation for each table taken from COLUMNS. |
| 54 | `                target.writestr(table + ".csv", small_csv(source, table, ids))` | Uses target.writestr(table + ".csv", small_csv(source, table, ids)) as part of the surrounding calculation; the adjacent lines complete this statement. |
| 57 | `if __name__ == "__main__":` | Runs the following block only when __name__ == "__main__" is true. |
| 58 | `    main(sys.argv[1])` | Uses main(sys.argv[1]) as part of the surrounding calculation; the adjacent lines complete this statement. |

## [sql/analysis.sql](sql/analysis.sql)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `-- 1. Add up the items and payments separately. One order can have several of each.` | 1. Add up the items and payments separately. One order can have several of each. This comment states the rule for the following query. |
| 2 | `CREATE VIEW basket AS` | Creates the named reporting structure so the next query can reuse or validate the results. |
| 3 | `SELECT order_id, SUM(price) AS goods, SUM(freight_value) AS shipping, COUNT(*) AS units` | Chooses the reporting fields and calculations for this query stage. |
| 4 | `FROM order_items` | Item records must be summed to order level before joining with payments, because an order may contain multiple items. |
| 5 | `GROUP BY order_id;` | Sets the level of aggregation, such as one row per order, customer, or month. |
| 7 | `CREATE VIEW payments AS` | Creates the named reporting structure so the next query can reuse or validate the results. |
| 8 | `SELECT order_id, SUM(payment_value) AS paid` | Chooses the reporting fields and calculations for this query stage. |
| 9 | `FROM order_payments` | Payment records must also be summed per order to avoid a many-to-many multiplication. |
| 10 | `GROUP BY order_id;` | Sets the level of aggregation, such as one row per order, customer, or month. |
| 12 | `-- 2. Number each order's reviews, starting with the latest answer.` | 2. Number each order's reviews, starting with the latest answer. This comment states the rule for the following query. |
| 13 | `CREATE VIEW ranked_reviews AS` | Creates the named reporting structure so the next query can reuse or validate the results. |
| 14 | `SELECT order_id, review_score,` | Chooses the reporting fields and calculations for this query stage. |
| 15 | `       ROW_NUMBER() OVER (` | Selects one review per order when more than one review record exists. |
| 16 | `           PARTITION BY order_id` | Restarts the window calculation for each entity instead of mixing all records. |
| 17 | `           ORDER BY review_answer_timestamp DESC, review_id DESC, rowid DESC` | Makes output ordering deterministic or sets the ranking priority. |
| 18 | `       ) AS seq` | Uses ) AS seq as part of the surrounding calculation; the adjacent lines complete this statement. |
| 19 | `FROM order_reviews;` | Identifies the source relation for the selected fields. |
| 21 | `-- 3. Keep one row per order. A missing review should not remove a sale.` | 3. Keep one row per order. A missing review should not remove a sale. This comment states the rule for the following query. |
| 22 | `CREATE TABLE fact AS` | Creates the named reporting structure so the next query can reuse or validate the results. |
| 23 | `SELECT o.order_id,` | Chooses the reporting fields and calculations for this query stage. |
| 24 | `       SUBSTR(order_purchase_timestamp, 1, 7) AS month,` | Converts or extracts date components for time-based grouping or eligibility. |
| 25 | `       customer_state AS state,` | Uses customer_state AS state, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 26 | `       order_status AS status,` | Uses order_status AS status, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 27 | `       goods, shipping, units, paid,` | Uses goods, shipping, units, paid, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 28 | `       paid - goods - shipping AS delta,` | Uses paid - goods - shipping AS delta, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 29 | `       CAST(` | Uses CAST( as part of the surrounding calculation; the adjacent lines complete this statement. |
| 30 | `           JULIANDAY(DATE(order_delivered_customer_date))` | Converts or extracts date components for time-based grouping or eligibility. |
| 31 | `           - JULIANDAY(DATE(order_estimated_delivery_date)) AS INTEGER` | Converts or extracts date components for time-based grouping or eligibility. |
| 32 | `       ) AS days_late,` | Uses ) AS days_late, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 33 | `       review_score AS score` | Uses review_score AS score as part of the surrounding calculation; the adjacent lines complete this statement. |
| 34 | `FROM orders o` | Identifies the source relation for the selected fields. |
| 35 | `LEFT JOIN customers USING (customer_id)` | Preserves an order even if the customer, payment or review information is missing. |
| 36 | `LEFT JOIN basket USING (order_id)` | Preserves an order even if the customer, payment or review information is missing. |
| 37 | `LEFT JOIN payments USING (order_id)` | Preserves an order even if the customer, payment or review information is missing. |
| 38 | `LEFT JOIN ranked_reviews r ON o.order_id = r.order_id AND r.seq = 1;` | Preserves an order even if the customer, payment or review information is missing. |
| 40 | `CREATE UNIQUE INDEX unique_order ON fact(order_id);` | Prevents duplicate order IDs in the order-level fact table. |
| 42 | `-- 4. A delivery on the promised date counts as on time.` | 4. A delivery on the promised date counts as on time. This comment states the rule for the following query. |
| 43 | `CREATE VIEW eligible AS` | Creates the named reporting structure so the next query can reuse or validate the results. |
| 44 | `SELECT *, days_late &gt; 0 AS late` | Chooses the reporting fields and calculations for this query stage. |
| 45 | `FROM fact` | Identifies the source relation for the selected fields. |
| 46 | `WHERE month BETWEEN '2017-01' AND '2018-08'` | Restricts the eligible records according to the stated business and date rules. |
| 47 | `  AND status = 'delivered'` | Adds another eligibility condition to the preceding WHERE or JOIN clause. |
| 48 | `  AND goods IS NOT NULL` | Adds another eligibility condition to the preceding WHERE or JOIN clause. |
| 49 | `  AND days_late IS NOT NULL` | Adds another eligibility condition to the preceding WHERE or JOIN clause. |
| 50 | `  AND state IS NOT NULL;` | Adds another eligibility condition to the preceding WHERE or JOIN clause. |
| 52 | `-- 5. Store counts so the dashboard can recompute rates after filtering.` | 5. Store counts so the dashboard can recompute rates after filtering. This comment states the rule for the following query. |
| 53 | `CREATE TABLE monthly AS` | Creates the named reporting structure so the next query can reuse or validate the results. |
| 54 | `SELECT month &#124;&#124; '-01' AS period, state,` | Chooses the reporting fields and calculations for this query stage. |
| 55 | `       COUNT(*) AS orders,` | Counts the specified records or non-null values for the reporting denominator. |
| 56 | `       SUM(units) AS units,` | Sums the stated measure within the current group; the join grain must be correct first. |
| 57 | `       ROUND(SUM(goods) / 100.0, 2) AS gmv,` | Sums the stated measure within the current group; the join grain must be correct first. |
| 58 | `       ROUND(SUM(shipping) / 100.0, 2) AS freight,` | Sums the stated measure within the current group; the join grain must be correct first. |
| 59 | `       SUM(late) AS late_orders,` | Sums the stated measure within the current group; the join grain must be correct first. |
| 60 | `       ROUND(SUM(late * goods) / 100.0, 2) AS late_gmv,` | Sums the stated measure within the current group; the join grain must be correct first. |
| 61 | `       SUM(late AND score IS NOT NULL) AS late_reviews,` | Sums the stated measure within the current group; the join grain must be correct first. |
| 62 | `       SUM(CASE WHEN late AND score &lt;= 2 THEN 1 ELSE 0 END) AS late_low,` | Sums the stated measure within the current group; the join grain must be correct first. |
| 63 | `       SUM(NOT late AND score IS NOT NULL) AS ontime_reviews,` | Sums the stated measure within the current group; the join grain must be correct first. |
| 64 | `       SUM(CASE WHEN NOT late AND score &lt;= 2 THEN 1 ELSE 0 END) AS ontime_low,` | Sums the stated measure within the current group; the join grain must be correct first. |
| 65 | `       SUM(paid IS NULL) AS missing_payments,` | Sums the stated measure within the current group; the join grain must be correct first. |
| 66 | `       SUM(CASE WHEN ABS(delta) &gt; 1 THEN 1 ELSE 0 END) AS exceptions,` | Sums the stated measure within the current group; the join grain must be correct first. |
| 67 | `       ROUND(SUM(CASE WHEN ABS(delta) &gt; 1 THEN ABS(delta) ELSE 0 END) / 100.0, 2) AS abs_gap` | Sums the stated measure within the current group; the join grain must be correct first. |
| 68 | `FROM eligible` | Identifies the source relation for the selected fields. |
| 69 | `GROUP BY month, state` | Sets the level of aggregation, such as one row per order, customer, or month. |
| 70 | `ORDER BY month, state;` | Makes output ordering deterministic or sets the ranking priority. |
| 72 | `-- 6. Compare reviews from the same state and month.` | 6. Compare reviews from the same state and month. This comment states the rule for the following query. |
| 73 | `CREATE VIEW matched AS` | Creates the named reporting structure so the next query can reuse or validate the results. |
| 74 | `SELECT *, 1.0 * late_low / late_reviews - 1.0 * ontime_low / ontime_reviews AS gap` | Chooses the reporting fields and calculations for this query stage. |
| 75 | `FROM monthly` | Identifies the source relation for the selected fields. |
| 76 | `WHERE late_reviews &gt;= 5 AND ontime_reviews &gt;= 5;` | Restricts the eligible records according to the stated business and date rules. |
| 78 | `-- 7. Use all states for the average, then rank states with at least 500 orders.` | 7. Use all states for the average, then rank states with at least 500 orders. This comment states the rule for the following query. |
| 79 | `CREATE VIEW priority AS` | Creates the named reporting structure so the next query can reuse or validate the results. |
| 80 | `WITH summary AS (` | Starts named intermediate queries so aggregation and filtering can be separated. |
| 81 | `    SELECT state, SUM(orders) AS orders, SUM(late_orders) AS delayed,` | Chooses the reporting fields and calculations for this query stage. |
| 82 | `           SUM(late_gmv) AS exposure` | Sums the stated measure within the current group; the join grain must be correct first. |
| 83 | `    FROM monthly` | Identifies the source relation for the selected fields. |
| 84 | `    GROUP BY state` | Sets the level of aggregation, such as one row per order, customer, or month. |
| 85 | `), benchmark AS (` | Ends the previous common table expression and starts the next named calculation. |
| 86 | `    SELECT 1.0 * SUM(delayed) / SUM(orders) AS rate FROM summary` | Chooses the reporting fields and calculations for this query stage. |
| 88 | `SELECT state, orders, delayed,` | Chooses the reporting fields and calculations for this query stage. |
| 89 | `       ROUND(100.0 * delayed / orders, 2) AS late_pct,` | Uses ROUND(100.0 * delayed / orders, 2) AS late_pct, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 90 | `       ROUND(exposure, 2) AS late_gmv,` | Uses ROUND(exposure, 2) AS late_gmv, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 91 | `       ROUND(100 * rate, 2) AS benchmark_pct,` | Uses ROUND(100 * rate, 2) AS benchmark_pct, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 92 | `       ROUND(MAX(0, delayed - orders * rate), 1) AS excess_orders` | Uses ROUND(MAX(0, delayed - orders * rate), 1) AS excess_orders as part of the surrounding calculation; the adjacent lines complete this statement. |
| 93 | `FROM summary CROSS JOIN benchmark` | Identifies the source relation for the selected fields. |
| 94 | `WHERE orders &gt;= 500` | Restricts the eligible records according to the stated business and date rules. |
| 95 | `ORDER BY excess_orders DESC, delayed DESC;` | Makes output ordering deterministic or sets the ranking priority. |

## [payments/reconcile.sql](payments/reconcile.sql)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `-- Summing each side before joining prevents duplicate payment totals.` | Summing each side before joining prevents duplicate payment totals. This comment states the rule for the following query. |
| 2 | `CREATE TEMP TABLE balances ON COMMIT DROP AS` | Creates the named reporting structure so the next query can reuse or validate the results. |
| 3 | `WITH bills AS (` | Starts named intermediate queries so aggregation and filtering can be separated. |
| 4 | `    SELECT order_id, SUM(price) AS merchandise, SUM(freight) AS shipping` | Chooses the reporting fields and calculations for this query stage. |
| 5 | `    FROM items GROUP BY order_id` | Identifies the source relation for the selected fields. |
| 6 | `), receipts AS (` | Ends the previous common table expression and starts the next named calculation. |
| 7 | `    SELECT order_id, SUM(amount) AS paid` | Chooses the reporting fields and calculations for this query stage. |
| 8 | `    FROM payments GROUP BY order_id` | Identifies the source relation for the selected fields. |
| 10 | `SELECT order_id, purchased::date AS purchase_date, status,` | Chooses the reporting fields and calculations for this query stage. |
| 11 | `       delivered IS NOT NULL AND promised IS NOT NULL AS dates_complete,` | Uses delivered IS NOT NULL AND promised IS NOT NULL AS dates_complete, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 12 | `       merchandise, shipping, paid, paid - merchandise - shipping AS gap` | Uses merchandise, shipping, paid, paid - merchandise - shipping AS gap as part of the surrounding calculation; the adjacent lines complete this statement. |
| 13 | `FROM orders` | Identifies the source relation for the selected fields. |
| 14 | `LEFT JOIN bills USING (order_id)` | Preserves an order even if the customer, payment or review information is missing. |
| 15 | `LEFT JOIN receipts USING (order_id);` | Preserves an order even if the customer, payment or review information is missing. |
| 17 | `CREATE SCHEMA IF NOT EXISTS olist_demo;` | Creates the named reporting structure so the next query can reuse or validate the results. |
| 19 | `CREATE TABLE IF NOT EXISTS olist_demo.ledger (` | Creates the named reporting structure so the next query can reuse or validate the results. |
| 20 | `    order_id integer PRIMARY KEY,` | Uses order_id integer PRIMARY KEY, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 21 | `    purchase_date date NOT NULL,` | Uses purchase_date date NOT NULL, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 22 | `    merchandise bigint NOT NULL,` | Uses merchandise bigint NOT NULL, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 23 | `    shipping bigint NOT NULL,` | Uses shipping bigint NOT NULL, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 24 | `    paid bigint,` | Uses paid bigint, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 25 | `    gap bigint,` | Uses gap bigint, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 26 | `    outcome text NOT NULL` | Uses outcome text NOT NULL as part of the surrounding calculation; the adjacent lines complete this statement. |
| 29 | `-- Replace only this project's snapshot, inside the transaction.` | Replace only this project's snapshot, inside the transaction. This comment states the rule for the following query. |
| 30 | `DELETE FROM olist_demo.ledger;` | Refreshes the reporting snapshot; the transaction protects against partial updates. |
| 31 | `INSERT INTO olist_demo.ledger` | Refreshes the reporting snapshot; the transaction protects against partial updates. |
| 32 | `SELECT order_id, purchase_date, merchandise, shipping, paid, gap,` | Chooses the reporting fields and calculations for this query stage. |
| 33 | `       CASE WHEN paid IS NULL THEN 'missing payment'` | Applies a conditional business rule, including which rows contribute to the measure. |
| 34 | `            WHEN abs(gap) &lt;= 1 THEN 'matched'` | Uses WHEN abs(gap) <= 1 THEN 'matched' as part of the surrounding calculation; the adjacent lines complete this statement. |
| 35 | `            WHEN gap &gt; 0 THEN 'above invoice'` | Uses WHEN gap > 0 THEN 'above invoice' as part of the surrounding calculation; the adjacent lines complete this statement. |
| 36 | `            ELSE 'below invoice' END` | Uses ELSE 'below invoice' END as part of the surrounding calculation; the adjacent lines complete this statement. |
| 37 | `FROM balances` | Identifies the source relation for the selected fields. |
| 38 | `WHERE status = 'delivered' AND dates_complete` | Restricts the eligible records according to the stated business and date rules. |
| 39 | `  AND purchase_date BETWEEN DATE '2017-01-01' AND DATE '2018-08-31'` | Adds another eligibility condition to the preceding WHERE or JOIN clause. |
| 40 | `  AND merchandise IS NOT NULL;` | Adds another eligibility condition to the preceding WHERE or JOIN clause. |
| 42 | `CREATE OR REPLACE VIEW olist_demo.review_queue AS` | Uses CREATE OR REPLACE VIEW olist_demo.review_queue AS as part of the surrounding calculation; the adjacent lines complete this statement. |
| 43 | `SELECT order_id, purchase_date, outcome, gap,` | Chooses the reporting fields and calculations for this query stage. |
| 44 | `       ROW_NUMBER() OVER (ORDER BY ABS(gap) DESC NULLS FIRST, order_id) AS review_rank` | Selects one review per order when more than one review record exists. |
| 45 | `FROM olist_demo.ledger` | Identifies the source relation for the selected fields. |
| 46 | `WHERE outcome &lt;&gt; 'matched';` | Restricts the eligible records according to the stated business and date rules. |
| 48 | `CREATE OR REPLACE VIEW olist_demo.monthly AS` | Uses CREATE OR REPLACE VIEW olist_demo.monthly AS as part of the surrounding calculation; the adjacent lines complete this statement. |
| 49 | `SELECT DATE_TRUNC('month',purchase_date)::date AS month,` | Chooses the reporting fields and calculations for this query stage. |
| 50 | `       COUNT(*) AS orders,` | Counts the specified records or non-null values for the reporting denominator. |
| 51 | `       COUNT(*) FILTER (WHERE outcome = 'above invoice') AS above,` | Counts the specified records or non-null values for the reporting denominator. |
| 52 | `       COUNT(*) FILTER (WHERE outcome = 'below invoice') AS below,` | Counts the specified records or non-null values for the reporting denominator. |
| 53 | `       COUNT(*) FILTER (WHERE paid IS NULL) AS missing,` | Counts the specified records or non-null values for the reporting denominator. |
| 54 | `       COALESCE(SUM(ABS(gap)) FILTER (WHERE ABS(gap)&gt;1),0) / 100.0 AS absolute_gap_brl` | Sums the stated measure within the current group; the join grain must be correct first. |
| 55 | `FROM olist_demo.ledger GROUP BY 1;` | Identifies the source relation for the selected fields. |

## [payments/load.py](payments/load.py)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `"""Reconcile the bundled Olist snapshot in PostgreSQL."""` | States the purpose of this script or function for readers of the source. |
| 2 | `from pathlib import Path` | Makes Path available from pathlib for the operations in this script. |
| 3 | `from zipfile import ZipFile` | Makes ZipFile available from zipfile for the operations in this script. |
| 5 | `import psycopg` | Makes psycopg available from the installed Python package for the operations in this script. |
| 7 | `HERE = Path(__file__).resolve().parent` | Stores Path(__file__).resolve().parent in HERE; this value is used by the following analysis step. |
| 8 | `SOURCE = HERE.parent / "data/sample.zip"` | Stores HERE.parent / "data/sample.zip" in SOURCE; this value is used by the following analysis step. |
| 11 | `def load(db, archive=SOURCE):` | Defines load as a reusable unit, keeping its inputs and output separate from the rest of the pipeline. |
| 12 | `    # Only one rebuild should write the reporting tables at a time.` | Only one rebuild should write the reporting tables at a time. This documents the choice immediately below. |
| 13 | `    db.execute("SELECT pg_advisory_xact_lock(724155)")` | Prevents concurrent PostgreSQL refreshes from writing to the same reporting tables at once. |
| 14 | `    db.execute((HERE / "stage.sql").read_text())` | Runs the SQL statement against the database at this point in the pipeline. |
| 15 | `    files = {"orders": "orders", "items": "order_items", "payments": "order_payments"}` | Item records must be summed to order level before joining with payments, because an order may contain multiple items. |
| 16 | `    with ZipFile(archive) as data, db.cursor() as cur:` | Uses a context manager for ZipFile(archive) as data, db.cursor() as cur so the file or database resource is released after this block. |
| 17 | `        for table, name in files.items():` | Repeats the following operation for each table, name taken from files.items(). |
| 18 | `            with data.open(name + ".csv") as source:` | Uses a context manager for data.open(name + ".csv") as source so the file or database resource is released after this block. |
| 19 | `                with cur.copy(f"COPY {table} FROM STDIN WITH (FORMAT CSV, HEADER)") as dest:` | Uses a context manager for cur.copy(f"COPY {table} FROM STDIN WITH (FORMAT CSV, HEADER)") as dest so the file or database resource is released after this block. |
| 20 | `                    while chunk := source.read(65536):` | Uses while chunk := source.read(65536): as part of the surrounding calculation; the adjacent lines complete this statement. |
| 21 | `                        dest.write(chunk)` | Writes this chunk of input or output data to the open destination. |
| 22 | `    db.execute((HERE / "reconcile.sql").read_text())` | Runs the SQL statement against the database at this point in the pipeline. |
| 24 | `    # Check both sides, since a bad join can change either total.` | Check both sides, since a bad join can change either total. This documents the choice immediately below. |
| 25 | `    for raw, joined in [` | Iterates over the listed cases so each uses the same calculation and reporting structure. |
| 26 | `        ("COUNT(*) FROM orders", "COUNT(*) FROM balances"),` | Uses ("COUNT(*) FROM orders", "COUNT(*) FROM balances"), as part of the surrounding calculation; the adjacent lines complete this statement. |
| 27 | `        ("SUM(price) FROM items", "SUM(merchandise) FROM balances"),` | Uses ("SUM(price) FROM items", "SUM(merchandise) FROM balances"), as part of the surrounding calculation; the adjacent lines complete this statement. |
| 28 | `        ("SUM(freight) FROM items", "SUM(shipping) FROM balances"),` | Uses ("SUM(freight) FROM items", "SUM(shipping) FROM balances"), as part of the surrounding calculation; the adjacent lines complete this statement. |
| 29 | `        ("SUM(amount) FROM payments", "SUM(paid) FROM balances"),` | Uses ("SUM(amount) FROM payments", "SUM(paid) FROM balances"), as part of the surrounding calculation; the adjacent lines complete this statement. |
| 30 | `    ]:` | Uses ]: as part of the surrounding calculation; the adjacent lines complete this statement. |
| 31 | `        if db.execute("SELECT " + raw).fetchone() != db.execute("SELECT " + joined).fetchone():` | Runs the following block only when db.execute("SELECT " + raw).fetchone() != db.execute("SELECT " + joined).fetchone() is true. |
| 32 | `            raise ValueError("Totals changed for " + raw)` | Stops the pipeline with ValueError("Totals changed for " + raw) instead of publishing an inconsistent result. |
| 34 | `    count = db.execute("SELECT COUNT(*) FROM olist_demo.ledger").fetchone()[0]` | Runs the SQL statement against the database at this point in the pipeline. |
| 35 | `    if count != 96203:` | Runs the following block only when count != 96203 is true. |
| 36 | `        raise ValueError("Unexpected row count for the bundled snapshot")` | Stops the pipeline with ValueError("Unexpected row count for the bundled snapshot") instead of publishing an inconsistent result. |
| 37 | `    return count` | Returns count to the caller rather than storing it in a global variable. |
| 40 | `if __name__ == "__main__":` | Runs the following block only when __name__ == "__main__" is true. |
| 41 | `    # Psycopg reads PGHOST, PGPORT, PGUSER, PGPASSWORD and PGDATABASE.` | Psycopg reads PGHOST, PGPORT, PGUSER, PGPASSWORD and PGDATABASE. This documents the choice immediately below. |
| 42 | `    with psycopg.connect() as db:` | Uses a context manager for psycopg.connect() as db so the file or database resource is released after this block. |
| 43 | `        count = load(db)` | Stores load(db) in count; this value is used by the following analysis step. |
| 44 | `        rows = db.execute("""` | Runs the SQL statement against the database at this point in the pipeline. |
| 45 | `            SELECT outcome, COUNT(*), SUM(ABS(gap)) FROM olist_demo.ledger` | Selects or computes outcome, COUNT(*), SUM(ABS(gap)) FROM olist_demo.ledger for the current reporting query. |
| 46 | `            GROUP BY outcome ORDER BY outcome` | Uses GROUP BY outcome ORDER BY outcome as part of the surrounding calculation; the adjacent lines complete this statement. |
| 47 | `        """).fetchall()` | States the purpose of this script or function for readers of the source. |
| 48 | `        with db.cursor().copy("""` | Uses a context manager for db.cursor().copy("" so the file or database resource is released after this block. |
| 49 | `            COPY (SELECT month, orders, above, below, missing,` | Uses COPY (SELECT month, orders, above, below, missing, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 50 | `                  ROUND(absolute_gap_brl,2) AS absolute_gap_brl` | Uses ROUND(absolute_gap_brl,2) AS absolute_gap_brl as part of the surrounding calculation; the adjacent lines complete this statement. |
| 51 | `                  FROM olist_demo.monthly ORDER BY month)` | Uses FROM olist_demo.monthly ORDER BY month) as part of the surrounding calculation; the adjacent lines complete this statement. |
| 52 | `            TO STDOUT WITH (FORMAT CSV, HEADER)` | Uses TO STDOUT WITH (FORMAT CSV, HEADER) as part of the surrounding calculation; the adjacent lines complete this statement. |
| 53 | `        """) as export:` | States the purpose of this script or function for readers of the source. |
| 54 | `            report = b"".join(export)` | Joins the selected tables; duplicate keys can inflate totals, so the expected relationship matters. |
| 55 | `    (HERE / "monthly.csv").write_bytes(report)` | Uses (HERE / "monthly.csv").write_bytes(report) as part of the surrounding calculation; the adjacent lines complete this statement. |
| 56 | `    print("Committed orders:", count)` | Prints the calculated result so the exported output can be checked. |
| 57 | `    for outcome, n, cents in rows:` | Repeats the following operation for each outcome, n, cents taken from rows. |
| 58 | `        print(outcome, n, "orders,", cents, "absolute cents")` | Prints the calculated result so the exported output can be checked. |

## [payments/verify.py](payments/verify.py)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `"""Run after load.py against a local demo database."""` | States the purpose of this script or function for readers of the source. |
| 2 | `import csv` | Makes csv available from the installed Python package for the operations in this script. |
| 3 | `from pathlib import Path` | Makes Path available from pathlib for the operations in this script. |
| 4 | `from tempfile import TemporaryDirectory` | Makes TemporaryDirectory available from tempfile for the operations in this script. |
| 5 | `from zipfile import ZipFile` | Makes ZipFile available from zipfile for the operations in this script. |
| 7 | `import psycopg` | Makes psycopg available from the installed Python package for the operations in this script. |
| 9 | `from load import HERE, SOURCE, load` | Makes HERE, SOURCE, load available from load for the operations in this script. |
| 12 | `def snapshot():` | Defines snapshot as a reusable unit, keeping its inputs and output separate from the rest of the pipeline. |
| 13 | `    with psycopg.connect() as db:` | Uses a context manager for psycopg.connect() as db so the file or database resource is released after this block. |
| 14 | `        ledger = db.execute("SELECT * FROM olist_demo.ledger ORDER BY order_id").fetchall()` | Runs the SQL statement against the database at this point in the pipeline. |
| 15 | `        queue = db.execute("SELECT order_id, gap FROM olist_demo.review_queue").fetchall()` | Runs the SQL statement against the database at this point in the pipeline. |
| 16 | `    return ledger, sorted(queue)` | Returns ledger, sorted(queue) to the caller rather than storing it in a global variable. |
| 19 | `first, flags = snapshot()` | Uses first, flags = snapshot() as part of the surrounding calculation; the adjacent lines complete this statement. |
| 20 | `with (HERE.parent / 'output/reconciliation.csv').open() as file:` | Uses a context manager for (HERE.parent / 'output/reconciliation.csv').open() as file so the file or database resource is released after this block. |
| 21 | `    expected = sorted((int(r['order_id']), int(r['delta'])) for r in csv.DictReader(file))` | Stores sorted((int(r['order_id']), int(r['delta'])) for r in csv.DictReader(file)) in expected; this value is used by the following analysis step. |
| 22 | `assert len(first) == 96203 and len(flags) == 294` | Fails early if len(first) == 96203 and len(flags) == 294 is false, preventing an unexpected input from silently reaching the report. |
| 23 | `assert flags == expected` | Fails early if flags == expected is false, preventing an unexpected input from silently reaching the report. |
| 24 | `assert sum(abs(gap) for _, gap in flags) == 302349` | Fails early if sum(abs(gap) for _, gap in flags) == 302349 is false, preventing an unexpected input from silently reaching the report. |
| 25 | `print("All flagged IDs and amounts match the SQLite analysis.")` | Prints the calculated result so the exported output can be checked. |
| 27 | `with psycopg.connect() as db:` | Uses a context manager for psycopg.connect() as db so the file or database resource is released after this block. |
| 28 | `    load(db)` | Uses load(db) as part of the surrounding calculation; the adjacent lines complete this statement. |
| 29 | `assert snapshot() == (first, flags)` | Fails early if snapshot() == (first, flags) is false, preventing an unexpected input from silently reaching the report. |
| 30 | `print("Second load gave identical results.")` | Prints the calculated result so the exported output can be checked. |
| 32 | `# Remove one delivered order from the reporting window without changing its ID.` | Remove one delivered order from the reporting window without changing its ID. This documents the choice immediately below. |
| 33 | `with TemporaryDirectory() as folder:` | Uses a context manager for TemporaryDirectory() as folder so the file or database resource is released after this block. |
| 34 | `    bad = Path(folder) / 'incomplete.zip'` | Stores Path(folder) / 'incomplete.zip' in bad; this value is used by the following analysis step. |
| 35 | `    with ZipFile(SOURCE) as source, ZipFile(bad, 'w') as copy:` | Uses a context manager for ZipFile(SOURCE) as source, ZipFile(bad, 'w') as copy so the file or database resource is released after this block. |
| 36 | `        for name in source.namelist():` | Repeats the following operation for each name taken from source.namelist(). |
| 37 | `            data = source.read(name)` | Stores source.read(name) in data; this value is used by the following analysis step. |
| 38 | `            if name == 'orders.csv':` | Runs the following block only when name == 'orders.csv' is true. |
| 39 | `                data = data.replace(b',delivered,', b',canceled,', 1)` | Stores data.replace(b',delivered,', b',canceled,', 1) in data; this value is used by the following analysis step. |
| 40 | `            copy.writestr(name, data)` | Uses copy.writestr(name, data) as part of the surrounding calculation; the adjacent lines complete this statement. |
| 41 | `    try:` | Uses try: as part of the surrounding calculation; the adjacent lines complete this statement. |
| 42 | `        with psycopg.connect() as db:` | Uses a context manager for psycopg.connect() as db so the file or database resource is released after this block. |
| 43 | `            load(db, bad)` | Uses load(db, bad) as part of the surrounding calculation; the adjacent lines complete this statement. |
| 44 | `    except ValueError as error:` | Uses except ValueError as error: as part of the surrounding calculation; the adjacent lines complete this statement. |
| 45 | `        assert "Unexpected row count" in str(error)` | Fails early if "Unexpected row count" in str(error) is false, preventing an unexpected input from silently reaching the report. |
| 46 | `    else:` | Handles the alternative branch of the preceding condition. |
| 47 | `        raise AssertionError("An incomplete snapshot was accepted")` | Stops the pipeline with AssertionError("An incomplete snapshot was accepted") instead of publishing an inconsistent result. |
| 48 | `assert snapshot() == (first, flags)` | Fails early if snapshot() == (first, flags) is false, preventing an unexpected input from silently reaching the report. |
| 49 | `print("The rejected load left the previous report unchanged.")` | Prints the calculated result so the exported output can be checked. |



## Interpretation

See [README](README.md) for the results, data sources, and limitations. Code execution alone does not establish generalization or business impact.
