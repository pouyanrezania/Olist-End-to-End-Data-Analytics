# Interview walkthrough and line-by-line code guide

This guide explains the **current code in [run.py](run.py)**. It is written in first person so I can practice explaining my decisions in a job interview. The code comments and line references describe the repository version reviewed for this guide; they are not a claim that every experiment was done in this exact order.

## How I would explain the project in an interview

**Question: What problem were you trying to solve?**

I loaded the five Olist tables into SQLite, ran SQL aggregation, checked joins against original totals, and exported reports and an offline dashboard.

**Question: What was the most important design decision?**

The main challenge was preventing duplicated sales when orders have multiple items and payments. I made the pipeline stop if reconciled totals differ.

**Question: How did you work through it, step by step?**

1. I identified the business question and checked which dataset fields could answer it.
2. I read and prepared the records, paying attention to missing values, dates, joins and possible leakage.
3. I created features or SQL summaries using the code linked below.
4. I chose a simple comparison or baseline before interpreting the more complex method.
5. I evaluated results with the metric that matches the business question.
6. I checked limitations and saved results so another person could review them.

**Question: What would you improve next?**

I would test the approach on newer and more varied data, add checks for unusual inputs, and compare the practical cost of mistakes before recommending operational use.

## Code walkthrough: `run.py`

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
| 13 | `TABLES = ["orders", "customers", "order_items", "order_payments", "order_reviews"]` | Assigns the expression ["orders", "customers", "order_items", "order_payments", "order_reviews"] to TABLES; this prepares a value used by the next analysis step. |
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
| 33 | `                db.executemany(f"INSERT INTO {table} VALUES ({slots})", rows)` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 34 | ` ` | Blank line separating logical steps for readability. |
| 35 | `    sql = (ROOT / "sql/analysis.sql").read_text(encoding="utf-8")` | Assigns the expression (ROOT / "sql/analysis.sql").read_text(encoding="utf-8") to sql; this prepares a value used by the next analysis step. |
| 36 | `    db.executescript(sql)` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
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
| 48 | `        "source_goods_cents": value("SELECT SUM(price) FROM order_items"),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 49 | `        "joined_goods_cents": value("SELECT SUM(goods) FROM fact"),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 50 | `        "source_paid_cents": value("SELECT SUM(payment_value) FROM order_payments"),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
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
| 70 | `        ("source_goods_cents", "joined_goods_cents"),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 71 | `        ("source_paid_cents", "joined_paid_cents"),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 72 | `        ("eligible", "exported_orders"),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 73 | `    ]` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 74 | `    for before, after in pairs:` | Loops over pairs, assigning each item to before, after so the same operation runs for every item. |
| 75 | `        if checks[before] != checks[after]:` | Checks checks[before] != checks[after]; the following indented lines run only when the condition is true. |
| 76 | `            raise ValueError(f"Check failed: {before} and {after} differ")` | Stops the analysis with ValueError(f"Check failed: {before} and {after} differ") rather than continuing with invalid input. |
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
| 113 | `        html = template.replace("__ROWS__", data)` | Assigns the expression template.replace("__ROWS__", data) to html; this prepares a value used by the next analysis step. |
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

## Files to open during an interview

- [Main script](run.py) — point to the exact operation while explaining it.
- [README](README.md) — discuss the measured outcomes and limitations.

**Important:** This guide documents the current main Python script. Other scripts, SQL, notebooks and dashboards in this repository may have additional implementation details; they are not covered line by line here.
