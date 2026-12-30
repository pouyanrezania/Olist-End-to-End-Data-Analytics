import sqlite3
import unittest
from run import load, audit

class OlistTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = sqlite3.connect(':memory:')
        load(cls.db)

    def one(self, query):
        return self.db.execute(query).fetchone()

    def test_no_fanout(self):
        checks = audit(self.db)
        self.assertEqual(checks['orders'], 99441)
        self.assertEqual(checks['eligible'], 96203)
        self.assertEqual(checks['joined_goods_cents'], 1359164370)

    def test_order_in_walkthrough(self):
        # Two items and two payments still give one order.
        for table in ["order_items", "order_payments"]:
            count = self.one(f"SELECT COUNT(*) FROM {table} WHERE order_id = 482")
            self.assertEqual(count, (2,))
        totals = self.one("SELECT goods, shipping, paid, delta FROM fact WHERE order_id = 482")
        self.assertEqual(totals, (11800, 2614, 14414, 0))

    def test_money(self):
        self.assertEqual(self.one('SELECT sum(goods), sum(abs(delta)>1), sum(paid IS NULL) FROM eligible'),
                         (1317977795, 294, 0))

    def test_reviews(self):
        self.assertEqual(self.one('SELECT sum(late_low),sum(late_reviews),sum(ontime_low),sum(ontime_reviews) FROM monthly'),
                         (3981,6378,8247,89182))

    def test_calendar(self):
        self.assertEqual(self.one('SELECT count(*) FROM eligible WHERE days_late=0 AND late=1'),(0,))
        self.assertEqual(self.one('SELECT sum(late),count(distinct state),count(distinct month) FROM eligible'),(6531,27,20))

    def test_priority_changes(self):
        self.assertEqual(self.one('SELECT state FROM priority ORDER BY excess_orders DESC LIMIT 1'),('RJ',))
        self.assertEqual(self.one("""
         WITH recent AS (SELECT * FROM eligible WHERE month>='2018-06')
         SELECT state FROM recent GROUP BY state HAVING count(*)>=500
         ORDER BY sum(late) - count(*)*(SELECT avg(late) FROM recent) DESC LIMIT 1"""),('SP',))

    def test_adjustment(self):
        self.assertEqual(self.one('SELECT sum(late_reviews),round(100*sum(late_reviews*gap)/sum(late_reviews),2) FROM matched'), (6011,52.2))

if __name__ == '__main__':
    unittest.main()
