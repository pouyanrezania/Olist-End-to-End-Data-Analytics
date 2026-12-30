# Notes on my analysis

## Which orders did I use?

I started with 99,441 orders. I kept delivered orders with a purchase date from January 2017 through August 2018, an item total, a destination state and both delivery dates. That left 96,203 orders. I grouped them by purchase month.

I marked an order late if it arrived after the estimated date. An order delivered at 5 p.m. on the promised date still counts as on time. When an order had several reviews, I used the last one answered. The query breaks ties using the local review ID and then the source row.

## Does the review gap change if I compare similar orders?

I compared late and on-time orders within the same state and month. I kept groups with at least five reviews on each side, then weighted each difference by the number of reviewed late orders in that group. This covered 6,011 of the 6,378 reviewed late orders.

The gap went from 53.2 to 52.2 percentage points. I still don't know how much of the gap is due to the delivery itself. I didn't account for the type of product or who chose to leave a review.

## How I ranked states

For each state I subtracted the expected number of late orders from the actual number. I calculated the expected count using the overall late rate for the selected months, including the state itself. I used the unrounded rate.

| Period | State | Delivered | Late | State rate | Overall rate | Extra late orders |
|---|---|---:|---:|---:|---:|---:|
| Jan 2017 to Aug 2018 | RJ | 12,310 | 1,495 | 12.14% | 6.79% | 659 |
| Jun to Aug 2018 | SP | 8,611 | 405 | 4.70% | 3.61% | 94 |

I used a minimum of 500 orders to keep small samples out of the ranking. The dashboard shows up to five states with at least half an extra order before rounding. A large state can rank first even if a smaller one has a higher late rate.

The slider is a what-if calculation. For example, reducing 405 late deliveries by 20% would mean 81 fewer late orders at the same volume. I didn't test a change to Olist's delivery process.

## Files and units

- `data/sample.zip` holds a reduced copy of five source tables. I left out review text and replaced IDs with local numbers. To recreate it, download the original archive and run `python3 prepare.py /path/to/archive.zip` from the project folder.
- `output/monthly.csv` has one row per state and purchase month with orders. Add counts before calculating percentages. GMV is the sum of item prices, excluding shipping. It came to R$13,179,777.95. The R$985,618.47 of goods delivered late doesn't tell me how much money anyone lost.
- `output/reconciliation.csv` uses cents. The difference is payment minus item prices and shipping. The absolute differences above one cent add up to R$3,023.49. I kept missing payments separate and found none in the selected orders.
- `output/priority.csv` gives the full-period ranking. `output/checks.json` contains totals from before and after the joins.
