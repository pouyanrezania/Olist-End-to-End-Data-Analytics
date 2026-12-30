"""Run after load.py against a local demo database."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import psycopg

from load import HERE, SOURCE, load


def snapshot():
    with psycopg.connect() as db:
        ledger = db.execute("SELECT * FROM olist_demo.ledger ORDER BY order_id").fetchall()
        queue = db.execute("SELECT order_id, gap FROM olist_demo.review_queue").fetchall()
    return ledger, sorted(queue)


first, flags = snapshot()
with (HERE.parent / 'output/reconciliation.csv').open() as file:
    expected = sorted((int(r['order_id']), int(r['delta'])) for r in csv.DictReader(file))
assert len(first) == 96203 and len(flags) == 294
assert flags == expected
assert sum(abs(gap) for _, gap in flags) == 302349
print("All flagged IDs and amounts match the SQLite analysis.")

with psycopg.connect() as db:
    load(db)
assert snapshot() == (first, flags)
print("Second load gave identical results.")

# Remove one delivered order from the reporting window without changing its ID.
with TemporaryDirectory() as folder:
    bad = Path(folder) / 'incomplete.zip'
    with ZipFile(SOURCE) as source, ZipFile(bad, 'w') as copy:
        for name in source.namelist():
            data = source.read(name)
            if name == 'orders.csv':
                data = data.replace(b',delivered,', b',canceled,', 1)
            copy.writestr(name, data)
    try:
        with psycopg.connect() as db:
            load(db, bad)
    except ValueError as error:
        assert "Unexpected row count" in str(error)
    else:
        raise AssertionError("An incomplete snapshot was accepted")
assert snapshot() == (first, flags)
print("The rejected load left the previous report unchanged.")
