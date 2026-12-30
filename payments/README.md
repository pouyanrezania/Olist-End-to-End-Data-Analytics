# Do payments match order totals?

I found 294 differences in 96,203 delivered orders. I wanted to know which way the amounts differed, since a payment above the order total can cancel out one below it in a monthly sum.

[Monthly report](monthly.csv) · [SQL](monthly.sql) · [Repeated payments](repeat-review/)

## How I checked

1. I added up prices and shipping for each order. Then I added up each order’s payments separately. This keeps two items and two payments from turning into four rows when I join them. [Here’s one example](../walkthrough.md#3-i-checked-one-order-before-adding-up-all-sales).
2. I subtracted the order total from the amount paid. I kept the amounts in cents and allowed a one-cent difference. If an order cost R$50.00 and the payments added up to R$49.95, the difference would be −5 cents.
3. I grouped orders by purchase month. I counted amounts above and below the expected total separately and checked for missing payments.

| Result | Orders |
| --- | ---: |
| Within one cent | 95,909 |
| Above by more than one cent | 257 |
| Below by more than one cent | 37 |
| Missing | 0 |

August 2018 stood out. In that month, 17 payments were below the order total, out of 37 across the whole period. I’d start there and look for adjustments or vouchers before calling any of these errors.

## Run the check

From the repository root, run `python3 check_payments.py`. It uses Python’s built-in SQLite library and the [included data](../data/sample.zip). It compares every month with the saved CSV and reports the first difference.

[Data source](../README.md#data-source)
