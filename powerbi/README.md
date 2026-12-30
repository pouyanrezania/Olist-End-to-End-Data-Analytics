# Rebuild the report in Power BI Desktop

The standalone dashboard runs on macOS. This optional implementation requires Power BI Desktop. No PBIX is included. The DAX measures are supplied for implementation and have not been executed in Power BI.

1. Get Data → Text/CSV → output/monthly.csv. Select comma as delimiter and name the query Delivery. Set period to Date, state to Text, gmv, freight, late_gmv and abs_gap to Fixed decimal using English (US) locale. Other columns are whole numbers. Close & Apply.
2. Use Modeling → New measure for each definition in measures.dax, in order. Format rates as percentages, amounts as BRL and gap as a decimal in percentage points.
3. Add date and state slicers, cards for delivered orders, GMV, late rate and payment flags, and a combo chart showing GMV columns and late rate on a secondary axis by period. Use period directly instead of date hierarchy.
4. Create a bar chart of state and Excess Late Orders, descending, visual filter > 0. Disable the state slicer's interaction with the bar chart only. Keep the period slicer active. Add a table of both low-rating rates and the gap.
5. Check all dates for 96,203 orders, 6.79% late and RJ first. Select June through August 2018. Expect 18,603 orders, 3.61% late and SP first. If every state shows zero, verify that the state field comes from Delivery.
