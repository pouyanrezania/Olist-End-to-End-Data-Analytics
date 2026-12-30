# Olist | Where should delivery improve first?

**Pouyan Rezania · Data analytics portfolio · Python, SQL, Excel and interactive reporting**

A marketplace operations team has capacity to investigate one destination state. Which one would it choose, and would recent performance change the decision?

**Start with São Paulo (SP) for the most recent three months in the sample.** A full-history ranking would instead send the team to Rio de Janeiro (RJ). In June–August 2018, SP accounted for 405 of 672 late deliveries. Its 4.70% late rate was above the network's 3.61%, while RJ had fallen to 3.20%. These are historical results.

[Download the offline dashboard](output/Olist_Dashboard.html) and open it in a browser. Select **Last 3 months** to see the priority change. Click a state bar to filter, adjust the scenario slider, or export the selected data. GitHub's code preview does not run the dashboard.

![Sales, service and customer feedback dashboard](output/preview.png)

## What the team should do

| Purchase window | Priority | Delivered | Late | Late rate | Network | Above benchmark |
|---|---|---:|---:|---:|---:|---:|
| Jan 2017 – Aug 2018 | RJ | 12,310 | 1,495 | 12.14% | 6.79% | 659 |
| Jun – Aug 2018 | SP | 8,611 | 405 | 4.70% | 3.61% | 94 |

Rank destinations by late orders above the number expected at the network rate. The 500-order minimum screens out small samples. The benchmark includes all states and uses unrounded rates. A large state may lead even when another state has a higher rate.

**Next investigation.** Compare seller handoff times with transit times on high-volume SP routes. Request carrier and route identifiers before assigning responsibility. Pilot an earlier dispatch cutoff on comparable routes, randomize participating routes if feasible, and track late rate, freight per order and promised delivery time. A relative 20% reduction in SP delays in the last three months would mean 81 fewer late orders at constant volume. This is a scenario, not an achieved saving.

## Results and quality checks

- **Sales.** 96,203 delivered orders contained 109,872 items worth R$13,179,777.95 excluding freight. Late orders contained R$985,618.47 of merchandise. This exposure does not measure lost revenue or profit.
- **Customer experience.** 3,981 of 6,378 reviewed late orders received one or two stars (62.4%), versus 8,247 of 89,182 on-time orders (9.2%). The observed gap was 53.2 percentage points. After comparing within state and purchase month, the weighted gap was 52.2 points. Only cells with at least five reviews per group qualified, covering 6,011 reviewed late orders. Weight each cell by its count of reviewed late orders. Product mix, review timing and selection can still affect the association.
- **Payment review.** 294 orders had an absolute difference above R$0.01 between total paid and goods plus freight. Absolute differences summed to R$3,023.49. Check vouchers, adjustments and rounding against source documents before classifying any case. The data do not establish fraud.
- **Data integrity.** Joining items directly to payments would multiply records. SQL aggregates each separately, retains one review and checks one row per order. Python independently verifies that item and payment totals survived the joins. No missing payment records appeared in the reporting cohort.

## Run offline

Use Python 3.10+ with SQLite 3.25+ and a modern browser. No API keys or third-party Python packages are needed. Run from the repository root.

~~~bash
python3 run.py
python3 -m unittest discover -s tests -v
~~~

On macOS run `open output/Olist_Dashboard.html`. To explore the warehouse, run `SAVE_DB=1 python3 run.py` and open output/olist.sqlite in a SQLite client. Try:

~~~sql
SELECT state, orders, delayed, late_pct, excess_orders
FROM priority ORDER BY excess_orders DESC LIMIT 5;
~~~

## What is included

| Path | Use |
|---|---|
| data/sample.zip | All source orders, reduced to required fields. IDs are remapped. No free-text reviews or contact details. |
| prepare.py | Optional extraction from an original Kaggle download. Run python3 prepare.py /path/to/archive.zip from this directory. |
| sql/analysis.sql | Order-level fact table, eligibility rules, monthly aggregates, matched comparisons and priority ranking. |
| run.py, dashboard.html | Rebuild CSVs, QA checks and the standalone HTML dashboard. |
| output/Olist_Priorities.xlsx | Excel snapshot with editable state totals and formula-based comparisons for both windows. |
| output/monthly.csv | One row per observed state and purchase month. Sums are additive. Compute rates from summed counts. |
| output/priority.csv | Full-window state benchmark for destinations with at least 500 deliveries. |
| output/reconciliation.csv | Review queue. Goods, shipping, paid and signed delta are in integer centavos. IDs refer to the local extract. |
| output/checks.json | Pre- and post-join control totals and matched analysis. |
| powerbi/ | Optional DAX measures and Power BI build instructions. |
| tests/ | Six regression tests against the included historical snapshot. |

The workbook and preview image are static companions. Python rebuilds the analytics outputs and HTML. Recheck the narrative and snapshots if the underlying source changes.

## Definitions and scope

The extract starts with 99,441 orders. Exclude orders outside January 2017 through August 2018, orders without delivered status, and any missing required merchandise, dates or state. This leaves 96,203 orders. Cancellations and incomplete deliveries are outside the question. Delivery is late only after the promised calendar day. A review is the last answered record per order, with remapped review ID and source row as tie breakers. The purchase month may precede both delivery and review.

In monthly.csv, period is the first day of the purchase month. State is destination. Orders count distinct orders, units count item rows. GMV, freight, late_gmv and abs_gap are BRL. The late and ontime review counts exclude missing reviews. Low counts include scores 1–2. Missing payments are reported separately from exceptions. All comparisons use historical marketplace data and may be affected by the final observation cutoff.

## Attribution

Adapted from [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), © Olist, licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). This noncommercial educational project and adapted material are shared under the same license. Changes include column selection, remapped identifiers, converted currency units, joins, filters, derived metrics and visualization. No affiliation or endorsement by Olist. Source archive SHA-256: 967e41e04fc306fe604e2a693f488995a8b41e5047418f8a5c8e4abd6deca784.
