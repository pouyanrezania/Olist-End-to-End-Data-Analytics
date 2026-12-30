# How I analyzed sales and delivery delays

I wanted to answer two questions. Were customers more likely to leave a low rating when their order was late? And if I could look into one state first, which one would I pick?

Here’s how I went from the original files to the dashboard. I’ll use one order to show why the way I joined the tables mattered.

## 1. I picked the columns I needed

In [prepare.py](prepare.py), I kept five tables. Orders gave me the dates, customers gave me the state, and reviews gave me the score. I needed two more tables to compare prices with payments.

I left out the written reviews and replaced the original IDs with numbers. Each order gets the same number in every file. That’s how I can follow order 482 through the project. I also stored money in cents so I could compare amounts exactly.

The smaller zip is already in this repository. You can skip this step unless you want to start from the original download.

## 2. I loaded the files into SQLite

The first function in [run.py](run.py), `load()`, reads each CSV and creates a table. This line adds the rows:

```python
db.executemany(f"INSERT INTO {table} VALUES ({slots})", rows)
```

Each question mark in `slots` stands for one value. Python fills those positions from the CSV. I used SQLite because I could run the queries on my laptop without setting up a server.

## 3. I checked one order before adding up all sales

Open [analysis.sql](sql/analysis.sql) and look at the first two views, `basket` and `payments`. Both use `GROUP BY order_id`.

Order 482 has **two items and two payments**. If I join the raw rows, each item appears once for each payment. I get four rows. Adding up item prices at that point would give me R$236 instead of R$118.

My solution was to sum each table by order first. Here's how I checked the result in the combined table:

```sql
SELECT order_id, units, goods, shipping, paid, delta
FROM fact
WHERE order_id = 482;
```

| Order | Items | Goods (cents) | Shipping (cents) | Paid (cents) | Difference |
|---|---:|---:|---:|---:|---:|
| 482 | 2 | 11800 | 2614 | 14414 | 0 |

R$118.00 plus R$26.14 comes to R$144.14. That's exactly what the customer paid. In the full analysis, 294 orders differed by more than one cent. I saved those in [reconciliation.csv](output/reconciliation.csv) for review. I don't know what caused each difference.

## 4. I decided what counted as late

The estimated delivery date has no useful time of day. Comparing timestamps would count an afternoon delivery as late even if it arrived on the promised day. I used just the dates.

In the `eligible` view, `days_late > 0` gives me 1 for late and 0 for on time. Adding that column gives me the late count:

```sql
SELECT COUNT(*) AS delivered, SUM(late) AS delayed,
       ROUND(100.0 * SUM(late) / COUNT(*), 2) AS late_pct
FROM eligible;
```

I started with 99,441 orders. After keeping delivered orders in the selected months with the required fields, I had 96,203. Of those, 6,531 arrived late, or 6.79%.

## 5. I compared the ratings

I wanted one rating per order. In `ranked_reviews`, I used `ROW_NUMBER()` to put the most recent answer first. A left join kept orders that had no review, so those sales still counted.

```sql
SELECT late, COUNT(score) AS reviews,
       SUM(CASE WHEN score <= 2 THEN 1 ELSE 0 END) AS low_ratings
FROM eligible
GROUP BY late;
```

Why use `COUNT(score)` here? A missing rating tells me nothing about how happy the customer was. With only actual reviews in the denominator, the low-rating share was 62.4% for late orders and 9.2% for on-time orders.

I wondered if different states or months explained the gap. When I compared both groups within the same state and month, the gap was still 52.2 percentage points. I explain the weighting in [my notes](notes.md). The data can show a pattern, but a low rating could have several causes.

## 6. I checked whether the time period changed my answer

I used the overall late rate to estimate how many late orders each state would have at that rate. Then I subtracted that estimate from the actual count. This gave me a way to compare states with different sales volumes.

Try it in the [dashboard](output/Olist_Dashboard.html). Download it, open it in a browser, then follow these steps:

1. Look at the first state in the ranking. It should be RJ (Rio de Janeiro).
2. Click **Last 3 months**. SP (São Paulo) moves to the top.
3. Select SP. There were 405 late orders out of 8,611. At the overall rate for those months, I'd expect around 311.
4. Set the slider to 20%. That's 81 fewer late orders in this example. It's a way to explore a target, not a result I achieved.

I also put both periods side by side in [Excel](output/Olist_Priorities.xlsx). The Orders sheet holds state totals. The Priorities sheet uses formulas to calculate rates and compare states.

## 7. I checked the results and saved the files

The `audit()` function compares order counts, item prices and payments before and after the joins. If a total changes, the script stops. Next, `export_csv()` writes the tables. The script copies the monthly numbers into the HTML file so the charts work offline.

To try the SQL examples on macOS, open Terminal in the project folder and run:

```bash
SAVE_DB=1 python3 run.py
python3 -m unittest discover -s tests -v
sqlite3 output/olist.sqlite
```

Paste a query at the SQLite prompt. Use `.quit` when you're done. You can also open the database in a SQLite desktop app.

My next question would be whether the delays started before or after the carrier picked up each order. I'd bring the pickup timestamp back into the data to check that.
