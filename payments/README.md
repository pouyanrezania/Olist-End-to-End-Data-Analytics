# Payment reconciliation with PostgreSQL

Python · PostgreSQL 16 · SQL data checks · Docker Compose setup

[Why I checked repeated payments separately](repeat-review/)

What happens if a payment report stops halfway through a refresh? I built a small pipeline to explore two problems: counting payments correctly and keeping the old report available if a new load fails.

[Monthly results](monthly.csv) · [Python loader](load.py) · [SQL transformations](reconcile.sql) · [Checks](verify.py)

## What I found

| Paid compared with items plus shipping | Orders | Absolute difference |
|---|---:|---:|
| Within one cent | 95,909 | Within tolerance |
| Higher by more than one cent | 257 | R$2,889.79 |
| Lower by more than one cent | 37 | R$133.70 |
| Missing payment | 0 | — |

Of 96,203 orders, 294 needed a closer look. Their absolute differences add up to R$3,023.49. I kept both directions separate because adding signed differences would hide some of the mismatch. I'd check adjustments and vouchers before drawing conclusions about any individual payment.

## How the pipeline works

1. **Load.** I read three tables from the [included archive](../data/sample.zip) with PostgreSQL COPY. Temporary tables check keys, amounts and order references. No separate download is needed.
2. **Match.** An order can have several items and several payments. I added up each table first, then joined on order ID. I used integer cents for the comparison.
3. **Publish.** I selected delivered purchases from January 2017 through August 2018 with items and delivery dates. The script replaces the demo ledger inside a transaction. It checks counts and totals before committing. The monthly view and the review queue read from the same ledger.
4. **Test.** I checked every flagged ID and difference against my SQLite output. I ran the load twice, then changed one order in a temporary test copy. The load failed as expected and the previous ledger stayed intact.

## My interview walkthrough

I pictured the person opening the report on Monday. If the refresh stopped halfway, could they tell whether the smaller total was real? I wanted the previous complete report to stay available.

I loaded the CSVs into temporary tables and kept money in cents. I added up items and payments on separate sides before joining them. That gave me one row per order. Next I checked row counts and totals inside the same transaction, before PostgreSQL saved anything.

Then I tested it. I ran the same file twice and compared every row. I also changed one order in a temporary copy so the count would fail. The load stopped and the previous report stayed intact. Finally, I compared all 294 flagged orders with my SQLite results. The identifiers and differences agreed.

For this fixed snapshot I know the expected order count. For a changing feed I would ask the source team for the expected daily counts and totals.

## Run locally

Use a dedicated demo database. Each run replaces the contents of olist_demo.ledger. I tested the Python scripts directly against PostgreSQL 16.2. The optional Compose setup was not run in Docker.

From the repository root on macOS or Linux:

~~~bash
cd payments
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
export PGUSER=analyst PGDATABASE=portfolio PGHOST=127.0.0.1 PGPORT=55430
read -s PGPASSWORD
export PGPASSWORD
docker compose up -d --wait
python3 load.py
python3 verify.py
docker compose exec db psql -U analyst -d portfolio -c "SELECT * FROM olist_demo.review_queue ORDER BY review_rank LIMIT 10;"
docker compose down
~~~

Enter a new local password at the read command. Reuse it for the same Docker volume. If PostgreSQL is already running, set the PG variables for that test database and skip Docker. The database user must be able to create a schema. To see the results without running anything, open [monthly.csv](monthly.csv).

The fixed count is intentional for this historical snapshot. A live feed would need a different completeness rule. See [data notes and license](../README.md#data-source) for the original Olist source.
