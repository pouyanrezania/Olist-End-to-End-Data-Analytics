# Project and Code Explain Step by Step

This document describes the project workflow and explains the source code line by line. For multiline statements, read adjacent lines together.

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

The table follows the actual file **line by line**, including imports, comments and lines that continue a longer expression. For multiline Python statements, read adjacent rows together. Explanations describe what the code does and why that operation belongs in the analysis.

| Line | Code | What it does and why I used it |
|---:|---|---|
| 1 | `"""Run the Olist analysis with Python and SQLite."""` | Module or function description, included to explain the purpose of this code. |
| 2 | ` ` | Blank line separating logical steps for readability. |
| 3 | `import csv` | Imports csv for the data-processing or program operations used below. |
| 4 | `import io` | Imports io for the data-processing or program operations used below. |
| 5 | `import json` | Imports json for the data-processing or program operations used below. |
| 6 | `import os` | Imports os for the data-processing or program operations used below. |
| 7 | `import sqlite3` | Imports sqlite3 for the data-processing or program operations used below. |
| 8 | `import zipfile` | Imports zipfile for the data-processing or program operations used below. |
| 9 | `from pathlib import Path` | Imports Path from pathlib so this script can use those functions or models. |
| 10 | ` ` | Blank line separating logical steps for readability. |
| 11 | `ROOT = Path(__file__).resolve().parent` | Assigns the expression Path(__file__).resolve().parent to ROOT; this prepares a value used by the next analysis step. |
| 12 | `OUTPUT = ROOT / "output"` | Assigns the expression ROOT / "output" to OUTPUT; this prepares a value used by the next analysis step. |
| 13 | `TABLES = ["orders", "customers", "order_items", "order_payments", "order_reviews"]` | Only the five tables needed for this delivery, payment and rating analysis are loaded. |
| 14 | ` ` | Blank line separating logical steps for readability. |
| 15 | ` ` | Blank line separating logical steps for readability. |
| 16 | `def load(db):` | Starts the load helper function; its following indented lines implement this step. |
| 17 | `    # Read the five small CSV files directly from the zip.` | Documents the reason for the next operation:  |
| 18 | `    with zipfile.ZipFile(ROOT / "data/sample.zip") as archive:` | Opens a managed context for zipfile.ZipFile(ROOT / "data/sample.zip") as archive; Python closes or cleans it up when the block ends. |
| 19 | `        for table in TABLES:` | Loops over TABLES, assigning each item to table so the same operation runs for every item. |
| 20 | `            with archive.open(table + ".csv") as file:` | Opens a managed context for archive.open(table + ".csv") as file; Python closes or cleans it up when the block ends. |
| 21 | `                rows = csv.reader(io.TextIOWrapper(file, encoding="utf-8"))` | Assigns the expression csv.reader(io.TextIOWrapper(file, encoding="utf-8")) to rows; this prepares a value used by the next analysis step. |
| 22 | `                columns = next(rows)` | Assigns the expression next(rows) to columns; this prepares a value used by the next analysis step. |
| 23 | `                fields = []` | Assigns the expression [] to fields; this prepares a value used by the next analysis step. |
| 24 | `                for name in columns:` | Loops over columns, assigning each item to name so the same operation runs for every item. |
| 25 | `                    if not name.isidentifier():` | Checks not name.isidentifier(); the following indented lines run only when the condition is true. |
| 26 | `                        raise ValueError(f"Unexpected column: {name}")` | Stops the analysis with ValueError(f"Unexpected column: {name}") rather than continuing with invalid input. |
| 27 | `                    is_text = name.endswith(("status", "date", "timestamp", "state"))` | Assigns the expression name.endswith(("status", "date", "timestamp", "state")) to is_text; this prepares a value used by the next analysis step. |
| 28 | `                    fields.append(name + (" TEXT" if is_text else " INTEGER"))` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 29 | ` ` | Blank line separating logical steps for readability. |
| 30 | `                schema = ", ".join(fields)` | Assigns the expression ", ".join(fields) to schema; this prepares a value used by the next analysis step. |
| 31 | `                db.execute(f"CREATE TABLE {table} ({schema})")` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 32 | `                slots = ", ".join(["?"] * len(columns))` | Assigns the expression ", ".join(["?"] * len(columns)) to slots; this prepares a value used by the next analysis step. |
| 33 | `                db.executemany(f"INSERT INTO {table} VALUES ({slots})", rows)` | Inserts CSV rows using placeholders rather than concatenating data values into SQL. |
| 34 | ` ` | Blank line separating logical steps for readability. |
| 35 | `    sql = (ROOT / "sql/analysis.sql").read_text(encoding="utf-8")` | Assigns the expression (ROOT / "sql/analysis.sql").read_text(encoding="utf-8") to sql; this prepares a value used by the next analysis step. |
| 36 | `    db.executescript(sql)` | Runs the SQL transformations after source tables have been loaded. |
| 37 | ` ` | Blank line separating logical steps for readability. |
| 38 | ` ` | Blank line separating logical steps for readability. |
| 39 | `def audit(db):` | Starts the audit helper function; its following indented lines implement this step. |
| 40 | `    # Each query returns one number.` | Documents the reason for the next operation:  |
| 41 | `    def value(query):` | Starts the value helper function; its following indented lines implement this step. |
| 42 | `        return db.execute(query).fetchone()[0]` | Returns db.execute(query).fetchone()[0] to the caller as the result of this helper. |
| 43 | ` ` | Blank line separating logical steps for readability. |
| 44 | `    checks = {` | Assigns the expression { to checks; this prepares a value used by the next analysis step. |
| 45 | `        "orders": value("SELECT COUNT(*) FROM orders"),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 46 | `        "unique_orders": value("SELECT COUNT(DISTINCT order_id) FROM orders"),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 47 | `        "joined_orders": value("SELECT COUNT(*) FROM fact"),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 48 | `        "source_goods_cents": value("SELECT SUM(price) FROM order_items"),` | Checks that merchandise amounts are unchanged after the order-level join. |
| 49 | `        "joined_goods_cents": value("SELECT SUM(goods) FROM fact"),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 50 | `        "source_paid_cents": value("SELECT SUM(payment_value) FROM order_payments"),` | Checks that joining multiple items and payments did not multiply paid amounts. |
| 51 | `        "joined_paid_cents": value("SELECT SUM(paid) FROM fact"),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 52 | `        "eligible": value("SELECT COUNT(*) FROM eligible"),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 53 | `        "exported_orders": value("SELECT SUM(orders) FROM monthly"),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 54 | `        "invalid_groups": value("""` | Specifies a named input field, output column, option, or text value used by the surrounding statement. |
| 55 | `            SELECT COUNT(*) FROM monthly` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 56 | `            WHERE late_reviews &gt; late_orders OR ontime_reviews &gt; orders - late_orders` | This line contributes WHERE late_reviews > late_orders OR ontime_reviews > orders - late_orders to the surrounding operation; I would explain it together with the preceding and following lines. |
| 57 | `               OR late_low &gt; late_reviews OR ontime_low &gt; ontime_reviews` | This line contributes OR late_low > late_reviews OR ontime_low > ontime_reviews to the surrounding operation; I would explain it together with the preceding and following lines. |
| 58 | `        """),` | Module or function description, included to explain the purpose of this code. |
| 59 | `        "matched_reviews": value("SELECT SUM(late_reviews) FROM matched"),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 60 | `        "adjusted_gap_pp": value("""` | Specifies a named input field, output column, option, or text value used by the surrounding statement. |
| 61 | `            SELECT ROUND(100 * SUM(gap * late_reviews) / SUM(late_reviews), 2)` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 62 | `            FROM matched` | This line contributes FROM matched to the surrounding operation; I would explain it together with the preceding and following lines. |
| 63 | `        """),` | Module or function description, included to explain the purpose of this code. |
| 64 | `    }` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 65 | ` ` | Blank line separating logical steps for readability. |
| 66 | `    # Stop before publishing totals if the joins changed the numbers.` | Documents the reason for the next operation:  |
| 67 | `    pairs = [` | Assigns the expression [ to pairs; this prepares a value used by the next analysis step. |
| 68 | `        ("orders", "unique_orders"),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 69 | `        ("orders", "joined_orders"),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 70 | `        ("source_goods_cents", "joined_goods_cents"),` | Checks that merchandise amounts are unchanged after the order-level join. |
| 71 | `        ("source_paid_cents", "joined_paid_cents"),` | Checks that joining multiple items and payments did not multiply paid amounts. |
| 72 | `        ("eligible", "exported_orders"),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 73 | `    ]` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 74 | `    for before, after in pairs:` | Loops over pairs, assigning each item to before, after so the same operation runs for every item. |
| 75 | `        if checks[before] != checks[after]:` | Checks checks[before] != checks[after]; the following indented lines run only when the condition is true. |
| 76 | `            raise ValueError(f"Check failed: {before} and {after} differ")` | Stops the reporting process if the original and joined totals disagree. |
| 77 | `    if checks["invalid_groups"]:` | Checks checks["invalid_groups"]; the following indented lines run only when the condition is true. |
| 78 | `        raise ValueError("Review counts exceed order counts")` | Stops the analysis with ValueError("Review counts exceed order counts") rather than continuing with invalid input. |
| 79 | `    return checks` | Returns checks to the caller as the result of this helper. |
| 80 | ` ` | Blank line separating logical steps for readability. |
| 81 | ` ` | Blank line separating logical steps for readability. |
| 82 | `def export_csv(db, filename, query):` | Starts the export_csv helper function; its following indented lines implement this step. |
| 83 | `    result = db.execute(query)` | Assigns the expression db.execute(query) to result; this prepares a value used by the next analysis step. |
| 84 | `    columns = [column[0] for column in result.description]` | Assigns the expression [column[0] for column in result.description] to columns; this prepares a value used by the next analysis step. |
| 85 | `    rows = [dict(row) for row in result]` | Assigns the expression [dict(row) for row in result] to rows; this prepares a value used by the next analysis step. |
| 86 | `    with (OUTPUT / filename).open("w", newline="", encoding="utf-8") as file:` | Opens a managed context for (OUTPUT / filename).open("w", newline="", encoding="utf-8") as file; Python closes or cleans it up when the block ends. |
| 87 | `        writer = csv.DictWriter(file, fieldnames=columns)` | Assigns the expression csv.DictWriter(file, fieldnames=columns) to writer; this prepares a value used by the next analysis step. |
| 88 | `        writer.writeheader()` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 89 | `        writer.writerows(rows)` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 90 | `    return rows` | Returns rows to the caller as the result of this helper. |
| 91 | ` ` | Blank line separating logical steps for readability. |
| 92 | ` ` | Blank line separating logical steps for readability. |
| 93 | `def build():` | Starts the build helper function; its following indented lines implement this step. |
| 94 | `    OUTPUT.mkdir(exist_ok=True)` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 95 | `    with sqlite3.connect(":memory:") as db:` | Opens a managed context for sqlite3.connect(":memory:") as db; Python closes or cleans it up when the block ends. |
| 96 | `        db.row_factory = sqlite3.Row` | This line contributes db.row_factory = sqlite3.Row to the surrounding operation; I would explain it together with the preceding and following lines. |
| 97 | `        load(db)` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 98 | `        checks = audit(db)` | Assigns the expression audit(db) to checks; this prepares a value used by the next analysis step. |
| 99 | `        (OUTPUT / "checks.json").write_text(json.dumps(checks, indent=2))` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 100 | ` ` | Blank line separating logical steps for readability. |
| 101 | `        export_csv(db, "priority.csv", "SELECT * FROM priority")` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 102 | `        export_csv(db, "reconciliation.csv", """` | This line contributes export_csv(db, "reconciliation.csv", """ to the surrounding operation; I would explain it together with the preceding and following lines. |
| 103 | `            SELECT order_id, month, state, goods, shipping, paid, delta` | This line contributes SELECT order_id, month, state, goods, shipping, paid, delta to the surrounding operation; I would explain it together with the preceding and following lines. |
| 104 | `            FROM eligible` | This line contributes FROM eligible to the surrounding operation; I would explain it together with the preceding and following lines. |
| 105 | `            WHERE ABS(delta) &gt; 1 OR delta IS NULL` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 106 | `            ORDER BY ABS(delta) DESC` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 107 | `        """)` | Module or function description, included to explain the purpose of this code. |
| 108 | `        monthly = export_csv(db, "monthly.csv", "SELECT * FROM monthly ORDER BY period, state")` | Assigns the expression export_csv(db, "monthly.csv", "SELECT * FROM monthly ORDER BY period, state") to monthly; this prepares a value used by the next analysis step. |
| 109 | ` ` | Blank line separating logical steps for readability. |
| 110 | `        # Embed monthly totals so the dashboard works offline.` | Documents the reason for the next operation:  |
| 111 | `        template = (ROOT / "dashboard.html").read_text(encoding="utf-8")` | Assigns the expression (ROOT / "dashboard.html").read_text(encoding="utf-8") to template; this prepares a value used by the next analysis step. |
| 112 | `        data = json.dumps(monthly, separators=(",", ":"))` | Assigns the expression json.dumps(monthly, separators=(",", ":")) to data; this prepares a value used by the next analysis step. |
| 113 | `        html = template.replace("__ROWS__", data)` | Embeds exported monthly data in HTML so the dashboard can open without a server. |
| 114 | `        (OUTPUT / "Olist_Dashboard.html").write_text(html, encoding="utf-8")` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 115 | ` ` | Blank line separating logical steps for readability. |
| 116 | `        if os.getenv("SAVE_DB"):` | Checks os.getenv("SAVE_DB"); the following indented lines run only when the condition is true. |
| 117 | `            with sqlite3.connect(OUTPUT / "olist.sqlite") as saved:` | Opens a managed context for sqlite3.connect(OUTPUT / "olist.sqlite") as saved; Python closes or cleans it up when the block ends. |
| 118 | `                db.backup(saved)` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 119 | ` ` | Blank line separating logical steps for readability. |
| 120 | `    print(f"Included {checks['eligible']:,} of {checks['orders']:,} orders.")` | Prints a check or result so I can inspect what the run produced. |
| 121 | `    print("Open output/Olist_Dashboard.html to see the results.")` | Prints a check or result so I can inspect what the run produced. |
| 122 | ` ` | Blank line separating logical steps for readability. |
| 123 | ` ` | Blank line separating logical steps for readability. |
| 124 | `if __name__ == "__main__":` | Checks __name__ == "__main__"; the following indented lines run only when the condition is true. |
| 125 | `    build()` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 126 | ` ` | Blank line separating logical steps for readability. |


## Supporting Python and SQL files

## [prepare.py](prepare.py)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `"""Optional first step: create the smaller zip from the Kaggle download."""` | Documents the script or function's purpose. |
| 2 | ` ` | Spacing separates the next logical step. |
| 3 | `import csv` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 4 | `import io` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 5 | `import sys` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 6 | `import zipfile` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 7 | `from decimal import Decimal` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 8 | `from pathlib import Path` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 9 | ` ` | Spacing separates the next logical step. |
| 10 | `ROOT = Path(__file__).resolve().parent` | Stores an intermediate value or configuration that the following code uses. |
| 11 | `COLUMNS = {` | Stores an intermediate value or configuration that the following code uses. |
| 12 | `    "orders": [` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 13 | `        "order_id", "customer_id", "order_status", "order_purchase_timestamp",` | Adds an argument or field to the multiline expression immediately above. |
| 14 | `        "order_delivered_customer_date", "order_estimated_delivery_date",` | Adds an argument or field to the multiline expression immediately above. |
| 15 | `    ],` | Closes the list, function call, or mapping begun on earlier lines. |
| 16 | `    "customers": ["customer_id", "customer_state"],` | Adds an argument or field to the multiline expression immediately above. |
| 17 | `    "order_items": ["order_id", "order_item_id", "price", "freight_value"],` | Adds an argument or field to the multiline expression immediately above. |
| 18 | `    "order_payments": ["order_id", "payment_sequential", "payment_value"],` | Adds an argument or field to the multiline expression immediately above. |
| 19 | `    "order_reviews": ["order_id", "review_id", "review_score", "review_answer_timestamp"],` | Adds an argument or field to the multiline expression immediately above. |
| 20 | `}` | Closes the list, function call, or mapping begun on earlier lines. |
| 21 | `MONEY = {"price", "freight_value", "payment_value"}` | Stores an intermediate value or configuration that the following code uses. |
| 22 | ` ` | Spacing separates the next logical step. |
| 23 | ` ` | Spacing separates the next logical step. |
| 24 | `def small_csv(source, table, ids):` | Defines a reusable function to keep this part of the analysis separate. |
| 25 | `    columns = COLUMNS[table]` | Stores an intermediate value or configuration that the following code uses. |
| 26 | `    buffer = io.StringIO()` | Stores an intermediate value or configuration that the following code uses. |
| 27 | `    writer = csv.writer(buffer)` | Stores an intermediate value or configuration that the following code uses. |
| 28 | `    writer.writerow(columns)` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 29 | ` ` | Spacing separates the next logical step. |
| 30 | `    with source.open(f"olist_{table}_dataset.csv") as file:` | Opens a managed file, database, or archive context so resources are closed correctly. |
| 31 | `        for row in csv.DictReader(io.TextIOWrapper(file, encoding="utf-8-sig")):` | Repeats the same operation for each table, record, model, or reporting group. |
| 32 | `            for field in columns:` | Repeats the same operation for each table, record, model, or reporting group. |
| 33 | `                value = row[field]` | Stores an intermediate value or configuration that the following code uses. |
| 34 | `                if field in ids:` | Checks a condition before choosing which code path to run. |
| 35 | `                    # Keep the same ID across files so the joins still work.` | Explains the reason for the next data-processing step. |
| 36 | `                    lookup = ids[field]` | Stores an intermediate value or configuration that the following code uses. |
| 37 | `                    if value not in lookup:` | Checks a condition before choosing which code path to run. |
| 38 | `                        lookup[value] = len(lookup) + 1` | Stores an intermediate value or configuration that the following code uses. |
| 39 | `                    row[field] = lookup[value]` | Stores an intermediate value or configuration that the following code uses. |
| 40 | `                elif field in MONEY:` | Checks a condition before choosing which code path to run. |
| 41 | `                    # Store whole cents to avoid rounding errors.` | Explains the reason for the next data-processing step. |
| 42 | `                    row[field] = int(Decimal(value) * 100)` | Controls numerical precision, which is important for financial amounts. |
| 43 | `            writer.writerow([row[field] for field in columns])` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 44 | `    return buffer.getvalue()` | Sends the prepared data or calculated result back to the calling code. |
| 45 | ` ` | Spacing separates the next logical step. |
| 46 | ` ` | Spacing separates the next logical step. |
| 47 | `def main(path):` | Defines a reusable function to keep this part of the analysis separate. |
| 48 | `    ids = {"order_id": {}, "customer_id": {}, "review_id": {}}` | Stores an intermediate value or configuration that the following code uses. |
| 49 | `    output = ROOT / "data" / "sample.zip"` | Stores an intermediate value or configuration that the following code uses. |
| 50 | `    output.parent.mkdir(exist_ok=True)` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 51 | `    with zipfile.ZipFile(path) as source:` | Opens a managed file, database, or archive context so resources are closed correctly. |
| 52 | `        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as target:` | Opens a managed file, database, or archive context so resources are closed correctly. |
| 53 | `            for table in COLUMNS:` | Repeats the same operation for each table, record, model, or reporting group. |
| 54 | `                target.writestr(table + ".csv", small_csv(source, table, ids))` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 55 | ` ` | Spacing separates the next logical step. |
| 56 | ` ` | Spacing separates the next logical step. |
| 57 | `if __name__ == "__main__":` | Checks a condition before choosing which code path to run. |
| 58 | `    main(sys.argv[1])` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 59 | ` ` | Spacing separates the next logical step. |

## [sql/analysis.sql](sql/analysis.sql)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `-- 1. Add up the items and payments separately. One order can have several of each.` | This SQL comment explains the purpose of the next query section. |
| 2 | `CREATE VIEW basket AS` | Creates a named query result or table that the next SQL steps can reuse. |
| 3 | `SELECT order_id, SUM(price) AS goods, SUM(freight_value) AS shipping, COUNT(*) AS units` | Selects the fields and calculated measures required by the report. |
| 4 | `FROM order_items` | Sets the source table for this query step. |
| 5 | `GROUP BY order_id;` | Groups rows at the required reporting level so counts and totals are not mixed. |
| 6 | ` ` | Spacing separates the next logical step. |
| 7 | `CREATE VIEW payments AS` | Creates a named query result or table that the next SQL steps can reuse. |
| 8 | `SELECT order_id, SUM(payment_value) AS paid` | Selects the fields and calculated measures required by the report. |
| 9 | `FROM order_payments` | Sets the source table for this query step. |
| 10 | `GROUP BY order_id;` | Groups rows at the required reporting level so counts and totals are not mixed. |
| 11 | ` ` | Spacing separates the next logical step. |
| 12 | `-- 2. Number each order's reviews, starting with the latest answer.` | This SQL comment explains the purpose of the next query section. |
| 13 | `CREATE VIEW ranked_reviews AS` | Creates a named query result or table that the next SQL steps can reuse. |
| 14 | `SELECT order_id, review_score,` | Selects the fields and calculated measures required by the report. |
| 15 | `       ROW_NUMBER() OVER (` | Assigns a sequence number within each group to identify a single record or rank an operational priority. |
| 16 | `           PARTITION BY order_id` | Restarts the window calculation for each business group instead of mixing all records. |
| 17 | `           ORDER BY review_answer_timestamp DESC, review_id DESC, rowid DESC` | Sorts the output to make the results easier to inspect or rank. |
| 18 | `       ) AS seq` | Closes the preceding SQL expression or CTE. |
| 19 | `FROM order_reviews;` | Sets the source table for this query step. |
| 20 | ` ` | Spacing separates the next logical step. |
| 21 | `-- 3. Keep one row per order. A missing review should not remove a sale.` | This SQL comment explains the purpose of the next query section. |
| 22 | `CREATE TABLE fact AS` | Creates a named query result or table that the next SQL steps can reuse. |
| 23 | `SELECT o.order_id,` | Selects the fields and calculated measures required by the report. |
| 24 | `       SUBSTR(order_purchase_timestamp, 1, 7) AS month,` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 25 | `       customer_state AS state,` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 26 | `       order_status AS status,` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 27 | `       goods, shipping, units, paid,` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 28 | `       paid - goods - shipping AS delta,` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 29 | `       CAST(` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 30 | `           JULIANDAY(DATE(order_delivered_customer_date))` | Converts or compares dates to calculate a period or apply a time-window rule. |
| 31 | `           - JULIANDAY(DATE(order_estimated_delivery_date)) AS INTEGER` | Converts or compares dates to calculate a period or apply a time-window rule. |
| 32 | `       ) AS days_late,` | Closes the preceding SQL expression or CTE. |
| 33 | `       review_score AS score` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 34 | `FROM orders o` | Sets the source table for this query step. |
| 35 | `LEFT JOIN customers USING (customer_id)` | Preserves records on the left even if the related table has no matching row. |
| 36 | `LEFT JOIN basket USING (order_id)` | Preserves records on the left even if the related table has no matching row. |
| 37 | `LEFT JOIN payments USING (order_id)` | Preserves records on the left even if the related table has no matching row. |
| 38 | `LEFT JOIN ranked_reviews r ON o.order_id = r.order_id AND r.seq = 1;` | Preserves records on the left even if the related table has no matching row. |
| 39 | ` ` | Spacing separates the next logical step. |
| 40 | `CREATE UNIQUE INDEX unique_order ON fact(order_id);` | Enforces a unique order identifier to catch duplicated order-level records. |
| 41 | ` ` | Spacing separates the next logical step. |
| 42 | `-- 4. A delivery on the promised date counts as on time.` | This SQL comment explains the purpose of the next query section. |
| 43 | `CREATE VIEW eligible AS` | Creates a named query result or table that the next SQL steps can reuse. |
| 44 | `SELECT *, days_late &gt; 0 AS late` | Selects the fields and calculated measures required by the report. |
| 45 | `FROM fact` | Sets the source table for this query step. |
| 46 | `WHERE month BETWEEN '2017-01' AND '2018-08'` | Applies a business rule or date filter to limit which records count. |
| 47 | `  AND status = 'delivered'` | Applies a business rule or date filter to limit which records count. |
| 48 | `  AND goods IS NOT NULL` | Applies a business rule or date filter to limit which records count. |
| 49 | `  AND days_late IS NOT NULL` | Applies a business rule or date filter to limit which records count. |
| 50 | `  AND state IS NOT NULL;` | Applies a business rule or date filter to limit which records count. |
| 51 | ` ` | Spacing separates the next logical step. |
| 52 | `-- 5. Store counts so the dashboard can recompute rates after filtering.` | This SQL comment explains the purpose of the next query section. |
| 53 | `CREATE TABLE monthly AS` | Creates a named query result or table that the next SQL steps can reuse. |
| 54 | `SELECT month &#124;&#124; '-01' AS period, state,` | Selects the fields and calculated measures required by the report. |
| 55 | `       COUNT(*) AS orders,` | Counts records or nonmissing observations; the denominator matters for interpreting rates. |
| 56 | `       SUM(units) AS units,` | Adds values or indicator flags across the relevant group to measure volume or amount. |
| 57 | `       ROUND(SUM(goods) / 100.0, 2) AS gmv,` | Adds values or indicator flags across the relevant group to measure volume or amount. |
| 58 | `       ROUND(SUM(shipping) / 100.0, 2) AS freight,` | Adds values or indicator flags across the relevant group to measure volume or amount. |
| 59 | `       SUM(late) AS late_orders,` | Adds values or indicator flags across the relevant group to measure volume or amount. |
| 60 | `       ROUND(SUM(late * goods) / 100.0, 2) AS late_gmv,` | Adds values or indicator flags across the relevant group to measure volume or amount. |
| 61 | `       SUM(late AND score IS NOT NULL) AS late_reviews,` | Adds values or indicator flags across the relevant group to measure volume or amount. |
| 62 | `       SUM(CASE WHEN late AND score &lt;= 2 THEN 1 ELSE 0 END) AS late_low,` | Adds values or indicator flags across the relevant group to measure volume or amount. |
| 63 | `       SUM(NOT late AND score IS NOT NULL) AS ontime_reviews,` | Adds values or indicator flags across the relevant group to measure volume or amount. |
| 64 | `       SUM(CASE WHEN NOT late AND score &lt;= 2 THEN 1 ELSE 0 END) AS ontime_low,` | Adds values or indicator flags across the relevant group to measure volume or amount. |
| 65 | `       SUM(paid IS NULL) AS missing_payments,` | Adds values or indicator flags across the relevant group to measure volume or amount. |
| 66 | `       SUM(CASE WHEN ABS(delta) &gt; 1 THEN 1 ELSE 0 END) AS exceptions,` | Adds values or indicator flags across the relevant group to measure volume or amount. |
| 67 | `       ROUND(SUM(CASE WHEN ABS(delta) &gt; 1 THEN ABS(delta) ELSE 0 END) / 100.0, 2) AS abs_gap` | Adds values or indicator flags across the relevant group to measure volume or amount. |
| 68 | `FROM eligible` | Sets the source table for this query step. |
| 69 | `GROUP BY month, state` | Groups rows at the required reporting level so counts and totals are not mixed. |
| 70 | `ORDER BY month, state;` | Sorts the output to make the results easier to inspect or rank. |
| 71 | ` ` | Spacing separates the next logical step. |
| 72 | `-- 6. Compare reviews from the same state and month.` | This SQL comment explains the purpose of the next query section. |
| 73 | `CREATE VIEW matched AS` | Creates a named query result or table that the next SQL steps can reuse. |
| 74 | `SELECT *, 1.0 * late_low / late_reviews - 1.0 * ontime_low / ontime_reviews AS gap` | Selects the fields and calculated measures required by the report. |
| 75 | `FROM monthly` | Sets the source table for this query step. |
| 76 | `WHERE late_reviews &gt;= 5 AND ontime_reviews &gt;= 5;` | Applies a business rule or date filter to limit which records count. |
| 77 | ` ` | Spacing separates the next logical step. |
| 78 | `-- 7. Use all states for the average, then rank states with at least 500 orders.` | This SQL comment explains the purpose of the next query section. |
| 79 | `CREATE VIEW priority AS` | Creates a named query result or table that the next SQL steps can reuse. |
| 80 | `WITH summary AS (` | Defines or separates a common table expression (CTE) so intermediate totals can be inspected before the final result. |
| 81 | `    SELECT state, SUM(orders) AS orders, SUM(late_orders) AS delayed,` | Selects the fields and calculated measures required by the report. |
| 82 | `           SUM(late_gmv) AS exposure` | Adds values or indicator flags across the relevant group to measure volume or amount. |
| 83 | `    FROM monthly` | Sets the source table for this query step. |
| 84 | `    GROUP BY state` | Groups rows at the required reporting level so counts and totals are not mixed. |
| 85 | `), benchmark AS (` | Defines or separates a common table expression (CTE) so intermediate totals can be inspected before the final result. |
| 86 | `    SELECT 1.0 * SUM(delayed) / SUM(orders) AS rate FROM summary` | Selects the fields and calculated measures required by the report. |
| 87 | `)` | Closes the preceding SQL expression or CTE. |
| 88 | `SELECT state, orders, delayed,` | Selects the fields and calculated measures required by the report. |
| 89 | `       ROUND(100.0 * delayed / orders, 2) AS late_pct,` | Rounds the reported metric for presentation, after the underlying calculation. |
| 90 | `       ROUND(exposure, 2) AS late_gmv,` | Rounds the reported metric for presentation, after the underlying calculation. |
| 91 | `       ROUND(100 * rate, 2) AS benchmark_pct,` | Rounds the reported metric for presentation, after the underlying calculation. |
| 92 | `       ROUND(MAX(0, delayed - orders * rate), 1) AS excess_orders` | Rounds the reported metric for presentation, after the underlying calculation. |
| 93 | `FROM summary CROSS JOIN benchmark` | Sets the source table for this query step. |
| 94 | `WHERE orders &gt;= 500` | Applies a business rule or date filter to limit which records count. |
| 95 | `ORDER BY excess_orders DESC, delayed DESC;` | Sorts the output to make the results easier to inspect or rank. |
| 96 | ` ` | Spacing separates the next logical step. |

## [payments/reconcile.sql](payments/reconcile.sql)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `-- Summing each side before joining prevents duplicate payment totals.` | This SQL comment explains the purpose of the next query section. |
| 2 | `CREATE TEMP TABLE balances ON COMMIT DROP AS` | Creates a named query result or table that the next SQL steps can reuse. |
| 3 | `WITH bills AS (` | Defines or separates a common table expression (CTE) so intermediate totals can be inspected before the final result. |
| 4 | `    SELECT order_id, SUM(price) AS merchandise, SUM(freight) AS shipping` | Selects the fields and calculated measures required by the report. |
| 5 | `    FROM items GROUP BY order_id` | Sets the source table for this query step. |
| 6 | `), receipts AS (` | Defines or separates a common table expression (CTE) so intermediate totals can be inspected before the final result. |
| 7 | `    SELECT order_id, SUM(amount) AS paid` | Selects the fields and calculated measures required by the report. |
| 8 | `    FROM payments GROUP BY order_id` | Sets the source table for this query step. |
| 9 | `)` | Closes the preceding SQL expression or CTE. |
| 10 | `SELECT order_id, purchased::date AS purchase_date, status,` | Selects the fields and calculated measures required by the report. |
| 11 | `       delivered IS NOT NULL AND promised IS NOT NULL AS dates_complete,` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 12 | `       merchandise, shipping, paid, paid - merchandise - shipping AS gap` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 13 | `FROM orders` | Sets the source table for this query step. |
| 14 | `LEFT JOIN bills USING (order_id)` | Preserves records on the left even if the related table has no matching row. |
| 15 | `LEFT JOIN receipts USING (order_id);` | Preserves records on the left even if the related table has no matching row. |
| 16 | ` ` | Spacing separates the next logical step. |
| 17 | `CREATE SCHEMA IF NOT EXISTS olist_demo;` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 18 | ` ` | Spacing separates the next logical step. |
| 19 | `CREATE TABLE IF NOT EXISTS olist_demo.ledger (` | Creates a named query result or table that the next SQL steps can reuse. |
| 20 | `    order_id integer PRIMARY KEY,` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 21 | `    purchase_date date NOT NULL,` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 22 | `    merchandise bigint NOT NULL,` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 23 | `    shipping bigint NOT NULL,` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 24 | `    paid bigint,` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 25 | `    gap bigint,` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 26 | `    outcome text NOT NULL` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 27 | `);` | Closes the preceding SQL expression or CTE. |
| 28 | ` ` | Spacing separates the next logical step. |
| 29 | `-- Replace only this project's snapshot, inside the transaction.` | This SQL comment explains the purpose of the next query section. |
| 30 | `DELETE FROM olist_demo.ledger;` | Updates the reporting snapshot as part of the reconciliation workflow. |
| 31 | `INSERT INTO olist_demo.ledger` | Updates the reporting snapshot as part of the reconciliation workflow. |
| 32 | `SELECT order_id, purchase_date, merchandise, shipping, paid, gap,` | Selects the fields and calculated measures required by the report. |
| 33 | `       CASE WHEN paid IS NULL THEN 'missing payment'` | Uses conditional logic so the calculation reflects the business definition. |
| 34 | `            WHEN abs(gap) &lt;= 1 THEN 'matched'` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 35 | `            WHEN gap &gt; 0 THEN 'above invoice'` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 36 | `            ELSE 'below invoice' END` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 37 | `FROM balances` | Sets the source table for this query step. |
| 38 | `WHERE status = 'delivered' AND dates_complete` | Applies a business rule or date filter to limit which records count. |
| 39 | `  AND purchase_date BETWEEN DATE '2017-01-01' AND DATE '2018-08-31'` | Applies a business rule or date filter to limit which records count. |
| 40 | `  AND merchandise IS NOT NULL;` | Applies a business rule or date filter to limit which records count. |
| 41 | ` ` | Spacing separates the next logical step. |
| 42 | `CREATE OR REPLACE VIEW olist_demo.review_queue AS` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 43 | `SELECT order_id, purchase_date, outcome, gap,` | Selects the fields and calculated measures required by the report. |
| 44 | `       ROW_NUMBER() OVER (ORDER BY ABS(gap) DESC NULLS FIRST, order_id) AS review_rank` | Assigns a sequence number within each group to identify a single record or rank an operational priority. |
| 45 | `FROM olist_demo.ledger` | Sets the source table for this query step. |
| 46 | `WHERE outcome &lt;&gt; 'matched';` | Applies a business rule or date filter to limit which records count. |
| 47 | ` ` | Spacing separates the next logical step. |
| 48 | `CREATE OR REPLACE VIEW olist_demo.monthly AS` | Continues the SQL statement by specifying a field, condition, calculated value, or query structure; read it with the surrounding lines. |
| 49 | `SELECT DATE_TRUNC('month',purchase_date)::date AS month,` | Selects the fields and calculated measures required by the report. |
| 50 | `       COUNT(*) AS orders,` | Counts records or nonmissing observations; the denominator matters for interpreting rates. |
| 51 | `       COUNT(*) FILTER (WHERE outcome = 'above invoice') AS above,` | Counts records or nonmissing observations; the denominator matters for interpreting rates. |
| 52 | `       COUNT(*) FILTER (WHERE outcome = 'below invoice') AS below,` | Counts records or nonmissing observations; the denominator matters for interpreting rates. |
| 53 | `       COUNT(*) FILTER (WHERE paid IS NULL) AS missing,` | Counts records or nonmissing observations; the denominator matters for interpreting rates. |
| 54 | `       COALESCE(SUM(ABS(gap)) FILTER (WHERE ABS(gap)&gt;1),0) / 100.0 AS absolute_gap_brl` | Adds values or indicator flags across the relevant group to measure volume or amount. |
| 55 | `FROM olist_demo.ledger GROUP BY 1;` | Sets the source table for this query step. |
| 56 | ` ` | Spacing separates the next logical step. |

## [payments/load.py](payments/load.py)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `"""Reconcile the bundled Olist snapshot in PostgreSQL."""` | Documents the script or function's purpose. |
| 2 | `from pathlib import Path` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 3 | `from zipfile import ZipFile` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 4 | ` ` | Spacing separates the next logical step. |
| 5 | `import psycopg` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 6 | ` ` | Spacing separates the next logical step. |
| 7 | `HERE = Path(__file__).resolve().parent` | Stores an intermediate value or configuration that the following code uses. |
| 8 | `SOURCE = HERE.parent / "data/sample.zip"` | Stores an intermediate value or configuration that the following code uses. |
| 9 | ` ` | Spacing separates the next logical step. |
| 10 | ` ` | Spacing separates the next logical step. |
| 11 | `def load(db, archive=SOURCE):` | Defines a reusable function to keep this part of the analysis separate. |
| 12 | `    # Only one rebuild should write the reporting tables at a time.` | Explains the reason for the next data-processing step. |
| 13 | `    db.execute("SELECT pg_advisory_xact_lock(724155)")` | Runs the SQL operation or data-quality check against the database. |
| 14 | `    db.execute((HERE / "stage.sql").read_text())` | Runs the SQL operation or data-quality check against the database. |
| 15 | `    files = {"orders": "orders", "items": "order_items", "payments": "order_payments"}` | Stores an intermediate value or configuration that the following code uses. |
| 16 | `    with ZipFile(archive) as data, db.cursor() as cur:` | Opens a managed file, database, or archive context so resources are closed correctly. |
| 17 | `        for table, name in files.items():` | Repeats the same operation for each table, record, model, or reporting group. |
| 18 | `            with data.open(name + ".csv") as source:` | Opens a managed file, database, or archive context so resources are closed correctly. |
| 19 | `                with cur.copy(f"COPY {table} FROM STDIN WITH (FORMAT CSV, HEADER)") as dest:` | Opens a managed file, database, or archive context so resources are closed correctly. |
| 20 | `                    while chunk := source.read(65536):` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 21 | `                        dest.write(chunk)` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 22 | `    db.execute((HERE / "reconcile.sql").read_text())` | Runs the SQL operation or data-quality check against the database. |
| 23 | ` ` | Spacing separates the next logical step. |
| 24 | `    # Check both sides, since a bad join can change either total.` | Explains the reason for the next data-processing step. |
| 25 | `    for raw, joined in [` | Repeats the same operation for each table, record, model, or reporting group. |
| 26 | `        ("COUNT(*) FROM orders", "COUNT(*) FROM balances"),` | Adds an argument or field to the multiline expression immediately above. |
| 27 | `        ("SUM(price) FROM items", "SUM(merchandise) FROM balances"),` | Adds an argument or field to the multiline expression immediately above. |
| 28 | `        ("SUM(freight) FROM items", "SUM(shipping) FROM balances"),` | Adds an argument or field to the multiline expression immediately above. |
| 29 | `        ("SUM(amount) FROM payments", "SUM(paid) FROM balances"),` | Adds an argument or field to the multiline expression immediately above. |
| 30 | `    ]:` | Closes the list, function call, or mapping begun on earlier lines. |
| 31 | `        if db.execute("SELECT " + raw).fetchone() != db.execute("SELECT " + joined).fetchone():` | Checks a condition before choosing which code path to run. |
| 32 | `            raise ValueError("Totals changed for " + raw)` | Stops with an explicit error rather than publishing an unreliable result. |
| 33 | ` ` | Spacing separates the next logical step. |
| 34 | `    count = db.execute("SELECT COUNT(*) FROM olist_demo.ledger").fetchone()[0]` | Runs the SQL operation or data-quality check against the database. |
| 35 | `    if count != 96203:` | Checks a condition before choosing which code path to run. |
| 36 | `        raise ValueError("Unexpected row count for the bundled snapshot")` | Stops with an explicit error rather than publishing an unreliable result. |
| 37 | `    return count` | Sends the prepared data or calculated result back to the calling code. |
| 38 | ` ` | Spacing separates the next logical step. |
| 39 | ` ` | Spacing separates the next logical step. |
| 40 | `if __name__ == "__main__":` | Checks a condition before choosing which code path to run. |
| 41 | `    # Psycopg reads PGHOST, PGPORT, PGUSER, PGPASSWORD and PGDATABASE.` | Explains the reason for the next data-processing step. |
| 42 | `    with psycopg.connect() as db:` | Opens a managed file, database, or archive context so resources are closed correctly. |
| 43 | `        count = load(db)` | Stores an intermediate value or configuration that the following code uses. |
| 44 | `        rows = db.execute("""` | Runs the SQL operation or data-quality check against the database. |
| 45 | `            SELECT outcome, COUNT(*), SUM(ABS(gap)) FROM olist_demo.ledger` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 46 | `            GROUP BY outcome ORDER BY outcome` | Sorts results in a stable order for inspection or reporting. |
| 47 | `        """).fetchall()` | Documents the script or function's purpose. |
| 48 | `        with db.cursor().copy("""` | Opens a managed file, database, or archive context so resources are closed correctly. |
| 49 | `            COPY (SELECT month, orders, above, below, missing,` | Loads records into a database for SQL aggregation and reconciliation. |
| 50 | `                  ROUND(absolute_gap_brl,2) AS absolute_gap_brl` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 51 | `                  FROM olist_demo.monthly ORDER BY month)` | Sorts results in a stable order for inspection or reporting. |
| 52 | `            TO STDOUT WITH (FORMAT CSV, HEADER)` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 53 | `        """) as export:` | Documents the script or function's purpose. |
| 54 | `            report = b"".join(export)` | Combines tables; I check the join keys to avoid counting the same transaction more than once. |
| 55 | `    (HERE / "monthly.csv").write_bytes(report)` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 56 | `    print("Committed orders:", count)` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 57 | `    for outcome, n, cents in rows:` | Repeats the same operation for each table, record, model, or reporting group. |
| 58 | `        print(outcome, n, "orders,", cents, "absolute cents")` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 59 | ` ` | Spacing separates the next logical step. |

## [payments/verify.py](payments/verify.py)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `"""Run after load.py against a local demo database."""` | Documents the script or function's purpose. |
| 2 | `import csv` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 3 | `from pathlib import Path` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 4 | `from tempfile import TemporaryDirectory` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 5 | `from zipfile import ZipFile` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 6 | ` ` | Spacing separates the next logical step. |
| 7 | `import psycopg` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 8 | ` ` | Spacing separates the next logical step. |
| 9 | `from load import HERE, SOURCE, load` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 10 | ` ` | Spacing separates the next logical step. |
| 11 | ` ` | Spacing separates the next logical step. |
| 12 | `def snapshot():` | Defines a reusable function to keep this part of the analysis separate. |
| 13 | `    with psycopg.connect() as db:` | Opens a managed file, database, or archive context so resources are closed correctly. |
| 14 | `        ledger = db.execute("SELECT * FROM olist_demo.ledger ORDER BY order_id").fetchall()` | Runs the SQL operation or data-quality check against the database. |
| 15 | `        queue = db.execute("SELECT order_id, gap FROM olist_demo.review_queue").fetchall()` | Runs the SQL operation or data-quality check against the database. |
| 16 | `    return ledger, sorted(queue)` | Sends the prepared data or calculated result back to the calling code. |
| 17 | ` ` | Spacing separates the next logical step. |
| 18 | ` ` | Spacing separates the next logical step. |
| 19 | `first, flags = snapshot()` | Stores an intermediate value or configuration that the following code uses. |
| 20 | `with (HERE.parent / 'output/reconciliation.csv').open() as file:` | Opens a managed file, database, or archive context so resources are closed correctly. |
| 21 | `    expected = sorted((int(r['order_id']), int(r['delta'])) for r in csv.DictReader(file))` | Reads selected source records into a structured format for analysis. |
| 22 | `assert len(first) == 96203 and len(flags) == 294` | Checks an expected property and stops if the data or result is inconsistent. |
| 23 | `assert flags == expected` | Checks an expected property and stops if the data or result is inconsistent. |
| 24 | `assert sum(abs(gap) for _, gap in flags) == 302349` | Checks an expected property and stops if the data or result is inconsistent. |
| 25 | `print("All flagged IDs and amounts match the SQLite analysis.")` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 26 | ` ` | Spacing separates the next logical step. |
| 27 | `with psycopg.connect() as db:` | Opens a managed file, database, or archive context so resources are closed correctly. |
| 28 | `    load(db)` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 29 | `assert snapshot() == (first, flags)` | Checks an expected property and stops if the data or result is inconsistent. |
| 30 | `print("Second load gave identical results.")` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 31 | ` ` | Spacing separates the next logical step. |
| 32 | `# Remove one delivered order from the reporting window without changing its ID.` | Explains the reason for the next data-processing step. |
| 33 | `with TemporaryDirectory() as folder:` | Opens a managed file, database, or archive context so resources are closed correctly. |
| 34 | `    bad = Path(folder) / 'incomplete.zip'` | Stores an intermediate value or configuration that the following code uses. |
| 35 | `    with ZipFile(SOURCE) as source, ZipFile(bad, 'w') as copy:` | Opens a managed file, database, or archive context so resources are closed correctly. |
| 36 | `        for name in source.namelist():` | Repeats the same operation for each table, record, model, or reporting group. |
| 37 | `            data = source.read(name)` | Stores an intermediate value or configuration that the following code uses. |
| 38 | `            if name == 'orders.csv':` | Checks a condition before choosing which code path to run. |
| 39 | `                data = data.replace(b',delivered,', b',canceled,', 1)` | Stores an intermediate value or configuration that the following code uses. |
| 40 | `            copy.writestr(name, data)` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 41 | `    try:` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 42 | `        with psycopg.connect() as db:` | Opens a managed file, database, or archive context so resources are closed correctly. |
| 43 | `            load(db, bad)` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 44 | `    except ValueError as error:` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 45 | `        assert "Unexpected row count" in str(error)` | Checks an expected property and stops if the data or result is inconsistent. |
| 46 | `    else:` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 47 | `        raise AssertionError("An incomplete snapshot was accepted")` | Stops with an explicit error rather than publishing an unreliable result. |
| 48 | `assert snapshot() == (first, flags)` | Checks an expected property and stops if the data or result is inconsistent. |
| 49 | `print("The rejected load left the previous report unchanged.")` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 50 | ` ` | Spacing separates the next logical step. |



## Interpretation

See [README](README.md) for the results, data sources, and limitations. Code execution alone does not establish generalization or business impact.
