"""Reconcile the bundled Olist snapshot in PostgreSQL."""
from pathlib import Path
from zipfile import ZipFile

import psycopg

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "data/sample.zip"


def load(db, archive=SOURCE):
    # Only one rebuild should write the reporting tables at a time.
    db.execute("SELECT pg_advisory_xact_lock(724155)")
    db.execute((HERE / "stage.sql").read_text())
    files = {"orders": "orders", "items": "order_items", "payments": "order_payments"}
    with ZipFile(archive) as data, db.cursor() as cur:
        for table, name in files.items():
            with data.open(name + ".csv") as source:
                with cur.copy(f"COPY {table} FROM STDIN WITH (FORMAT CSV, HEADER)") as dest:
                    while chunk := source.read(65536):
                        dest.write(chunk)
    db.execute((HERE / "reconcile.sql").read_text())

    # Check both sides, since a bad join can change either total.
    for raw, joined in [
        ("COUNT(*) FROM orders", "COUNT(*) FROM balances"),
        ("SUM(price) FROM items", "SUM(merchandise) FROM balances"),
        ("SUM(freight) FROM items", "SUM(shipping) FROM balances"),
        ("SUM(amount) FROM payments", "SUM(paid) FROM balances"),
    ]:
        if db.execute("SELECT " + raw).fetchone() != db.execute("SELECT " + joined).fetchone():
            raise ValueError("Totals changed for " + raw)

    count = db.execute("SELECT COUNT(*) FROM olist_demo.ledger").fetchone()[0]
    if count != 96203:
        raise ValueError("Unexpected row count for the bundled snapshot")
    return count


if __name__ == "__main__":
    # Psycopg reads PGHOST, PGPORT, PGUSER, PGPASSWORD and PGDATABASE.
    with psycopg.connect() as db:
        count = load(db)
        rows = db.execute("""
            SELECT outcome, COUNT(*), SUM(ABS(gap)) FROM olist_demo.ledger
            GROUP BY outcome ORDER BY outcome
        """).fetchall()
        with db.cursor().copy("""
            COPY (SELECT month, orders, above, below, missing,
                  ROUND(absolute_gap_brl,2) AS absolute_gap_brl
                  FROM olist_demo.monthly ORDER BY month)
            TO STDOUT WITH (FORMAT CSV, HEADER)
        """) as export:
            report = b"".join(export)
    (HERE / "monthly.csv").write_bytes(report)
    print("Committed orders:", count)
    for outcome, n, cents in rows:
        print(outcome, n, "orders,", cents, "absolute cents")
