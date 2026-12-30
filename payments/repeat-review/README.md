# Payment Review | When the same amount appears twice

I'd be wary of a rule that sends every repeated payment to a fraud analyst. In 96,203 delivered orders from Olist, I found 271 orders with the same positive amount repeated under the same payment method. All 271 balanced within one cent. A voucher was present in 259 of them.

[My walkthrough](#my-walkthrough) · [Python](review.py) · [Repeat checks](checks.csv) · [Review limits](queues.csv)

## What would I put in the review queue?

I tried a second question. Suppose I have payment data first and I can only check 100 orders. Would the most unusual payments lead me to the orders with a difference?

I fitted Isolation Forest on orders from 2017. I kept January through August 2018 for testing. There were 150 discrepancies among 52,777 test orders. Here is how many turned up in each list.

| How I picked orders | First 50 | First 100 | First 250 |
| --- | ---: | ---: | ---: |
| Largest payments | 0 | 0 | 3 |
| Most unusual payment patterns | 0 | 0 | 0 |
| Largest absolute differences once both sides were available | 50 | 100 | 150 |

The last row is a direct calculation using the answer itself. I included it to show what I gained by waiting for the item records. It would be unfair to call it a prediction. Once the bills were available, the first 100 differences accounted for R$1,615.66 of R$1,657.65 in absolute discrepancies. I'd start there.

## My walkthrough

**Why look at repeated amounts?** A reviewer might see two equal entries and suspect a duplicate charge. I wanted to know what extra evidence I'd need before asking someone to investigate.

I started by checking the payment sequence within each order. The sequence numbers were unique. Then I looked for two positive entries with the same method and amount. I kept the voucher flag separate. It tells me a voucher was used somewhere on the order, even if another payment method repeated.

Next I added the item prices and shipping in cents. I summed payments separately and joined the two totals to one order. Otherwise two items and two payments could turn into four rows. I checked my 294 differences against the totals from [my monthly payment report](../).

I was curious whether a model could help earlier. I only gave it payment amounts, counts, methods and the two flags. I left out the bill and the difference. I ranked the test orders by unusualness and checked the highest scores against the bills afterwards. Ties follow sorted order IDs.

What surprised me was that the first 250 model picks missed every discrepancy. The model was looking for unusual payment patterns. An ordinary-looking payment can still be the wrong amount.

I'd keep the direct comparison and ask for refunds, adjustments and processor references before escalating a case. A balanced order could still involve fraud. This dataset has no confirmed fraud labels, so I can't measure fraud detection accuracy or claim a loss was prevented.

## Run it

Download the original [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and keep the CSVs zipped. I used Python 3.12 and scikit-learn 1.8.0.

~~~bash
python3 -m pip install -r requirements.txt
python3 review.py /path/to/olist.zip
~~~

I used orders, items and payments from January 2017 through August 2018. The comparison is retrospective and uses final delivery status. I shared only aggregate outputs. The data and this adaptation are available under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
