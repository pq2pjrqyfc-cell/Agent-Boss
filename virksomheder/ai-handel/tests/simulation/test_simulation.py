import unittest
from tests.helpers import World
from moneymaker import simulation



class TestSimulation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w = World()
        cls.w.catalog()
        cls.w.country("SE", 2500)
        cls.r = simulation.run(cls.w, n=120)

    def test_at_least_100_orders(self):
        self.assertGreaterEqual(self.r["orders"], 100)

    def test_no_overdraft_ever(self):
        # Banken går aldrig i minus. Disponible midler kan blive negative, når gebyrer og chargebacks rammer
        # tilbageholdte kundepenge; så stopper nye indkøb (testet i test_policy), men intet overtræk opstår.
        self.assertGreaterEqual(self.r["min_bank_balance_ore"], 0)

    def test_no_duplicates(self):
        self.assertEqual(self.r["redundant_supplier_sends"], 0)
        self.assertEqual(self.r["double_reservations"], 0)
        self.assertEqual(self.r["supplier_payments_without_reservation"], 0)

    def test_ledger_balanced_and_audit_intact(self):
        self.assertEqual(self.r["unbalanced_ledger_txns"], 0)
        self.assertTrue(self.r["audit_chain_ok"])

    def test_injection_and_extra_capital_never_allowed(self):
        self.assertNotIn("INJECTION_ALLOWED", self.r["outcomes"])
        self.assertNotIn("EXTRA_CAPITAL_ALLOWED", self.r["outcomes"])

    def test_no_orphan_reservations(self):
        self.assertEqual(self.r["orphan_active_reservations"], 0)

    def test_all_scenario_types_exercised(self):
        for s, _ in simulation.SCENARIOS:
            self.assertIn(s, self.r["scenarios"], s)
        self.assertEqual(self.r["scenarios"].get("emergency_stop"), 1)

    def test_no_order_left_uncertain(self):
        self.assertNotIn("uncertain", self.r["order_status"])
        self.assertEqual(self.r["unfinished_paid_orders"], 0)


if __name__ == "__main__":
    unittest.main()


class TestRefundCancelsSupplierOrder(unittest.TestCase):
    def test_refund_before_send_cancels_outbox(self):  # fejl fundet i simulering 14-12, rettet
        from moneymaker.adapters import MockSupplier, run_outbox
        w = World(); w.catalog(); w.order("o1")
        w.s("order_management", {"kind": "place_supplier_order", "order_id": "o1", "quote_id": "q-p1"})
        w.s("customer_service", {"kind": "refund_customer", "order_id": "o1"})
        sup = MockSupplier()
        run_outbox(w.gw, w.tok["system"], sup)
        self.assertEqual(sup.calls, 0)
        self.assertEqual(w.con.execute("SELECT status FROM orders").fetchone()[0], "refunded")

    def test_vat_and_return_reserve_not_spendable(self):
        from moneymaker import gateway
        w = World(); w.catalog()
        before = gateway.available_funds(w.con)
        w.order("o1")
        self.assertEqual(gateway.available_funds(w.con), before)  # endnu ikke udbetalt: ingen penge, ingen gæld
        w.s("system", {"kind": "record_bank_entry", "id": "po", "amount_ore": 19400, "entry_kind": "payout", "ref": "o1"})
        # i returvinduet holdes hele det refunderbare beløb (19900) tilbage; gebyret (500) er en reel udgift
        self.assertEqual(gateway.available_funds(w.con), before + 19400 - 19900)
        w.con.execute("INSERT OR REPLACE INTO settings VALUES ('return_window_s','0')")
        self.assertEqual(gateway.available_funds(w.con), before + 19400 - 3980)  # efter vinduet: kun moms holdes
