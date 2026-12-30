"""Check the monthly payment report using the same data as the dashboard."""
import csv
import sqlite3
from run import ROOT, load

folder = ROOT / "payments"
db = sqlite3.connect(":memory:")
load(db)
rows = db.execute((folder / "monthly.sql").read_text()).fetchall()
db.close()

with (folder / "monthly.csv").open(newline="") as file:
    expected = list(csv.reader(file))[1:]

if len(rows) != len(expected):
    raise ValueError("The number of months changed.")

for row, saved in zip(rows, expected):
    month, orders, above, below, missing, gap = row
    values = [month, str(orders), str(above), str(below), str(missing), f"{gap:.2f}"]
    if values != saved:
        raise ValueError(f"Check the totals for {month}: {values} vs {saved}")

print(f"All {len(rows)} months match the saved report.")
