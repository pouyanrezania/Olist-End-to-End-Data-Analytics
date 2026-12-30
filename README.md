# What I found in Olist’s delivery data

I'm Pouyan, a master's student in Artificial Intelligence at Kennesaw State University. I wanted to practice SQL and Python on a question I could explain without a machine learning model. When an order arrives late, how often does the customer give it a low rating?

I used public data from Olist, an online marketplace in Brazil. I looked at 96,203 delivered orders placed between January 2017 and August 2018.

## Late orders had more low ratings

I counted one or two stars as a low rating. I left out orders with no review for this comparison.

| Delivery | Low ratings | Orders with a review | Share with a low rating |
|---|---:|---:|---:|
| On time | 8,247 | 89,182 | 9.2% |
| Late | 3,981 | 6,378 | 62.4% |

It's a big difference, but I can't tell from the rating alone why someone was unhappy. For example, a customer might have received a damaged item.

## Where would I look first?

My answer changed when I looked at a shorter period. Over the full 20 months, Rio de Janeiro (RJ) stood out. In the last three months, São Paulo (SP) stood out instead.

Here's how I compared states. In June through August 2018, 3.61% of orders arrived late across Brazil. At that rate, I'd expect about 311 late orders out of the 8,611 delivered in São Paulo. I counted 405. That's about **94 more late orders** than the comparison suggests.

I'd look at the time between purchase and shipment next. That would help me see whether delays started before or after the carrier picked up an order.

[Open the dashboard file](output/Olist_Dashboard.html) and choose **Download raw file**. Open it in a browser and click **Last 3 months** to see the ranking change. You can also [download the Excel comparison](output/Olist_Priorities.xlsx).

![My dashboard showing monthly sales, late deliveries and customer ratings](output/preview.png)

## How I checked my work

One order can have several items and several payments. Joining those tables directly could count the same sale twice. I added up items and payments separately in SQL before joining them. Then I checked that the totals still matched the original files.

I also compared what customers paid with item prices plus shipping. I found 294 orders where the amounts differed by more than R$0.01. I'd need more information about those payments to explain the differences.

## Run it locally

You need Python 3.10 or later and SQLite 3.25 or later. The data is included, and the Python scripts use only the standard library. From the project folder, run:

~~~bash
python3 run.py
python3 -m unittest discover -s tests -v
~~~

The first command rebuilds the dashboard, CSV files and data checks. The second runs six tests. The Excel file and screenshot are saved examples. To keep a copy of the database on macOS or Linux, run `SAVE_DB=1 python3 run.py`.

- [SQL queries](sql/analysis.sql) and [Python script](run.py)
- [Notes on the data and calculations](notes.md)
- [Optional Power BI exercise](powerbi/README.md)

## Data source

I used the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). I kept only the fields I needed, replaced IDs, converted amounts to cents and created summaries. The original data and this adaptation are shared under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). This is a personal study using historical data. I have no affiliation with Olist.
