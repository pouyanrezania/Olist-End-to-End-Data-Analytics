"""Produce a minimal, pseudonymized extract from Olist's original Kaggle archive."""
import csv,io,zipfile,sys
from pathlib import Path
from decimal import Decimal
fields={'orders':'order_id customer_id order_status order_purchase_timestamp order_delivered_customer_date order_estimated_delivery_date','customers':'customer_id customer_state','order_items':'order_id order_item_id price freight_value','order_payments':'order_id payment_sequential payment_value','order_reviews':'order_id review_id review_score review_answer_timestamp'}
def main(path):
    keys={}
    with zipfile.ZipFile(path) as src, zipfile.ZipFile('data/sample.zip','w',compression=zipfile.ZIP_DEFLATED) as dst:
        for name,cols in fields.items():
            cols=cols.split()
            s=io.StringIO()
            w=csv.writer(s)
            w.writerow(cols)
            with src.open('olist_'+name+'_dataset.csv') as f:
                for r in csv.DictReader(io.TextIOWrapper(f,encoding='utf-8-sig')):
                    for k in cols:
                        if k in ('order_id','customer_id','review_id'):
                            lookup=keys.setdefault(k,{})
                            r[k]=lookup.setdefault(r[k],len(lookup)+1)
                        if k in ('price','freight_value','payment_value'):
                            r[k]=int(Decimal(r[k])*100)
                    w.writerow([r[k] for k in cols])
            dst.writestr(name+'.csv',s.getvalue())
if __name__=='__main__': main(sys.argv[1])
