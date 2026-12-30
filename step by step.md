# E-commerce Sales & Delivery Analysis

## How I would explain it in an interview

I started with [order 482](walkthrough.md#3-i-checked-one-order-before-adding-up-all-sales). It had two items and two payments. When I joined the raw rows I got four combinations. That turned R$118 of merchandise into R$236. I fixed the query by adding up each side separately, then checked the totals across 99,441 orders.

After filtering by status and date, I used 96,203 orders for the main report. I checked payments against items plus shipping, with a one-cent tolerance. That left 294 differences to look into. I repeated the comparison in PostgreSQL and tested whether a bad refresh would damage the last good report.

For the operations team I compared ratings only where a review existed. One or two stars appeared on 62.4% of late orders and 9.2% of on-time orders. When I narrowed the dashboard to the final three months, São Paulo moved to the top of the list I'd investigate.

My first follow-up would be to compare warehouse handoff dates with carrier deliveries. The ratings show an association, but they don't tell me which step caused a delay.

[SQL joins](sql/analysis.sql) · [Excel analysis](output/Olist_Priorities.xlsx) · [Payment checks](payments/) · [Repeated amounts](payments/repeat-review/)

## A closer look at the code

- `TABLES = [`: Only the five tables needed for this delivery, payment and rating analysis are loaded.
- `db.executemany(`: Inserts CSV rows using placeholders rather than concatenating data values into SQL.
- `db.executescript(sql)`: Runs the SQL transformations after source tables have been loaded.
- `source_goods_cents`: Checks that merchandise amounts are unchanged after the order-level join.
- `source_paid_cents`: Checks that joining multiple items and payments did not multiply paid amounts.
- `raise ValueError(f"Check failed`: Stops the reporting process if the original and joined totals disagree.
- `template.replace("__ROWS__"`: Embeds exported monthly data in HTML so the dashboard can open without a server.

[Full line-by-line reference for the earlier version](https://github.com/pouyanrezania/Olist-End-to-End-Data-Analytics/blob/394625cfd716a38a0c82b376edcf9851edb336ef/step%20by%20step.md) · [Back to the project](README.md)
