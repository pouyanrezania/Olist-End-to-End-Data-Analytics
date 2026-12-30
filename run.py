"""Rebuild locally with Python 3.10+ and SQLite 3.25+. No network or external packages."""
import csv,io,json,sqlite3,zipfile,os
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def load(db):
    with zipfile.ZipFile(ROOT/'data/sample.zip') as z:
        for name in ['orders','customers','order_items','order_payments','order_reviews']:
            with z.open(name+'.csv') as f:
                rows=csv.reader(io.TextIOWrapper(f))
                cols=next(rows)
                assert all(c.isidentifier() for c in cols)
                schema=','.join(c+(' TEXT' if c.endswith(('status','date','timestamp','state')) else ' INTEGER') for c in cols)
                db.execute(f'CREATE TABLE {name} ({schema})')
                db.executemany(f"INSERT INTO {name} VALUES ({','.join('?' for _ in cols)})",rows)
    db.executescript((ROOT/'sql/analysis.sql').read_text())
def audit(db):
    def val(q):return db.execute(q).fetchone()[0]
    checks={
      'orders':val('select count(*) from orders'),
      'unique_orders':val('select count(distinct order_id) from orders'),
      'joined_orders':val('select count(*) from fact'),
      'source_goods_cents':val('select sum(price) from order_items'),
      'joined_goods_cents':val('select sum(goods) from fact'),
      'source_paid_cents':val('select sum(payment_value) from order_payments'),
      'joined_paid_cents':val('select sum(paid) from fact'),
      'eligible':val('select count(*) from eligible'),
      'exported_orders':val('select sum(orders) from monthly'),
      'invalid_groups':val('select count(*) from monthly where late_reviews>late_orders or ontime_reviews>orders-late_orders or late_low>late_reviews or ontime_low>ontime_reviews'),
      'matched_reviews':val('select sum(late_reviews) from matched'),
      'adjusted_gap_pp':val('select round(100*sum(gap*late_reviews)/sum(late_reviews),2) from matched')}
    assert checks['orders']==checks['unique_orders']==checks['joined_orders']
    for field in ['goods','paid']:assert checks['source_'+field+'_cents']==checks['joined_'+field+'_cents']
    assert checks['eligible']==checks['exported_orders'] and not checks['invalid_groups']
    return checks
def build():
    out=ROOT/'output'
    out.mkdir(exist_ok=True)
    with sqlite3.connect(':memory:') as db:
        db.row_factory=sqlite3.Row
        load(db)
        checks=audit(db)
        print(checks)
        (out/'checks.json').write_text(json.dumps(checks,indent=2))
        for name,q in {'priority':'select * from priority','reconciliation':"""select order_id,month,state,goods,shipping,paid,delta from eligible where abs(delta)>1 or delta is null order by abs(delta) desc""",'monthly':'select * from monthly order by period,state'}.items():
            cur=db.execute(q)
            rows=[dict(r) for r in cur]
            with (out/(name+'.csv')).open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=[c[0] for c in cur.description])
                w.writeheader()
                w.writerows(rows)
        print({k:round(sum(r[k] for r in rows),2) for k in list(rows[0])[2:]})
        if (ROOT/'dashboard.html').exists():
            (out/'Olist_Dashboard.html').write_text((ROOT/'dashboard.html').read_text().replace('__ROWS__',json.dumps(rows,separators=(',',':'))))
        if os.getenv('SAVE_DB'):
            with sqlite3.connect(out/'olist.sqlite') as dest:db.backup(dest)
if __name__=='__main__':build()
