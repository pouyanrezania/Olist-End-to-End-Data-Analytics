# How I'd try this in Power BI

I used HTML for the dashboard in this project. I also included [DAX formulas](measures.dax) for trying the same calculations in Power BI Desktop. I haven't tested these formulas in Power BI yet. There is no PBIX file here.

1. Import [monthly.csv](../output/monthly.csv) as a table named Delivery. Set period to Date and state to Text. Use fixed decimals for gmv, freight, late_gmv and abs_gap, and whole numbers for the other columns.
2. Add each formula as a separate measure in the order shown in the file. Format the rates as percentages.
3. Try a line chart of Late Rate by period and a bar chart of Excess Late Orders by state. Add a date filter to both charts.
4. Check the results against the HTML dashboard. I got 96,203 orders and a 6.79% late rate for the full period. From June through August 2018, I got 18,603 orders and a 3.61% late rate.
