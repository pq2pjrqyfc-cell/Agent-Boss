import os
import threading
import unittest
from tests.helpers import World
from moneymaker import audit, db, gateway
from moneymaker.adapters import MockSupplier, SupplierTimeout, run_outbox
from moneymaker.gateway import Denied, Gateway


class TestConcurrency(unittest.TestCase):
    def test_parallel_reservations_cannot_overspend(self):  # P03
        w = World()
        w.catalog()
        for i in range(30):
            w.order(f"o{i}")
        tok = w.tok["order_management"]
        results, lock = [], threading.Lock()

        def worker(i):
            con = db.connect(w.path)       # egen forbindelse pr. tråd = rigtig samtidighed
            gw = Gateway(con)
            try:
                r = gw.submit(tok, {"kind": "place_supplier_order", "order_id": f"o{i}", "quote_id": "q-p1"})["status"]
            except Denied as e:
                r = e.code
            with lock:
                results.append(r)
            con.close()

        ts = [threading.Thread(target=worker, args=(i,)) for i in range(30)]
        [t.start() for t in ts]
        [t.join() for t in ts]
        self.assertEqual(results.count("reserved"), 10)          # 65.000 / 6.400 = 10
        self.assertEqual(results.count("insufficient_funds"), 20)
        self.assertGreaterEqual(gateway.available_funds(w.con), 0)

    def test_parallel_same_order(self):
        w = World(); w.catalog(); w.order("same")
        tok, results = w.tok["order_management"], []

        def worker():
            con = db.connect(w.path)
            try:
                results.append(Gateway(con).submit(tok, {"kind": "place_supplier_order", "order_id": "same", "quote_id": "q-p1"})["status"])
            except Denied as e:
                results.append(e.code)
            con.close()
        ts = [threading.Thread(target=worker) for _ in range(20)]
        [t.start() for t in ts]; [t.join() for t in ts]
        self.assertEqual(results.count("reserved"), 1)
        self.assertEqual(w.con.execute("SELECT COUNT(*) FROM outbox").fetchone()[0], 1)


class TestSupplierReconciliation(unittest.TestCase):
    def test_timeout_then_lookup_no_double_order(self):  # P07: ukendt status afstemmes før retry
        w = World(); w.catalog(); w.order("o1")
        w.s("order_management", {"kind": "place_supplier_order", "order_id": "o1", "quote_id": "q-p1"})

        class ArrivedButTimedOut(MockSupplier):
            def place_order(self, key, payload):
                self.calls += 1
                self.received[key] = "SUP-1"
                raise SupplierTimeout()
        sup = ArrivedButTimedOut()
        run_outbox(w.gw, w.tok["system"], sup)
        self.assertEqual(w.con.execute("SELECT status FROM orders").fetchone()[0], "uncertain")
        run_outbox(w.gw, w.tok["system"], sup)
        self.assertEqual(sup.calls, 1)  # ingen blind retry
        self.assertEqual(w.con.execute("SELECT status FROM orders").fetchone()[0], "confirmed")

    def test_lost_order_retried_then_given_up_and_funds_released(self):
        w = World(); w.catalog(); w.order("o1")
        w.s("order_management", {"kind": "place_supplier_order", "order_id": "o1", "quote_id": "q-p1"})

        class Lost(MockSupplier):
            def place_order(self, key, payload):
                self.calls += 1
                raise SupplierTimeout()
        sup = Lost()
        for _ in range(6):
            run_outbox(w.gw, w.tok["system"], sup)
        self.assertEqual(sup.calls, 3)
        self.assertEqual(w.con.execute("SELECT status FROM orders").fetchone()[0], "blocked")
        self.assertEqual(gateway.available_funds(w.con), 65000)


class TestBackupRestore(unittest.TestCase):
    def test_backup_restore_roundtrip(self):
        w = World(); w.catalog(); w.order("o1")
        w.s("order_management", {"kind": "place_supplier_order", "order_id": "o1", "quote_id": "q-p1"})
        bk = os.path.join(w.tmp, "backup.db")
        db.backup(w.con, bk)
        w.order("o2")  # sker efter backup
        restored = db.restore(bk, os.path.join(w.tmp, "restored.db"))
        self.assertEqual(restored.execute("SELECT COUNT(*) FROM orders").fetchone()[0], 1)
        self.assertEqual(gateway.available_funds(restored), 65000 - 6400)
        self.assertTrue(audit.verify_chain(restored))
        with self.assertRaises(Exception):
            restored.execute("DELETE FROM audit")


if __name__ == "__main__":
    unittest.main()
