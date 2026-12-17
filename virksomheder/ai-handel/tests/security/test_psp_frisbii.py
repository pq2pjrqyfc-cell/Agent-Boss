"""Flatpay/Frisbii-webhooks: kun ægte, friske, betalte beskeder kan markere en ordre som betalt."""
import unittest
from tests.helpers import World
from moneymaker.gateway import Denied
from moneymaker import psp_frisbii as f

SECRET = "webhook_secret_test"
T0 = 1797300000.0
TS = "2026-12-15T01:20:00Z"


class FakeFrisbii:
    is_mock = True
    def __init__(self, charges): self.charges, self.calls = charges, 0
    def get_charge(self, handle):
        self.calls += 1
        return self.charges[handle]


def hook(wid="wh1", event="invoice_settled", invoice="o1", ts=TS, secret=SECRET):
    return {"id": wid, "timestamp": ts, "event_type": event, "invoice": invoice,
            "signature": f.signature(secret, ts, wid)}


class FrisbiiWebhookTest(unittest.TestCase):
    def setUp(self):
        self.w = World()
        self.w.catalog()
        self.w.order("o1", pay=False)
        self.now = f._parse_ts(TS) + 60
        self.client = FakeFrisbii({"o1": {"state": "settled", "currency": "DKK", "amount": 19900}})
        self.seen = set()

    def run_hook(self, p, secrets=(SECRET,), client=None, now=None):
        return f.handle_webhook(self.w.gw, self.w.tok["system"], p, list(secrets), client or self.client,
                                self.seen, 99, now or self.now)

    def paid(self):
        return self.w.gw.con.execute("SELECT payment_verified, fee_ore FROM orders WHERE id='o1'").fetchone()

    def test_doc_signature_formula(self):
        import hmac, hashlib
        self.assertEqual(f.signature("k", "t", "i"), hmac.new(b"k", b"ti", hashlib.sha256).hexdigest())

    def test_valid_webhook_marks_paid_with_fee(self):
        self.assertEqual(self.run_hook(hook()), "verified")
        row = self.paid()
        self.assertEqual(row["payment_verified"], 1)
        self.assertEqual(row["fee_ore"], 198)   # 0,99 % af 199 kr., rundet op

    def test_wrong_secret_rejected(self):
        with self.assertRaises(f.WebhookRejected) as c:
            self.run_hook(hook(secret="forkert"))
        self.assertEqual(c.exception.code, "signature")
        self.assertEqual(self.paid()["payment_verified"], 0)
        self.assertEqual(self.client.calls, 0)

    def test_tampered_id_rejected(self):
        p = hook(); p["id"] = "wh2"
        with self.assertRaises(f.WebhookRejected):
            self.run_hook(p)

    def test_missing_signature_rejected(self):
        p = hook(); del p["signature"]
        with self.assertRaises(f.WebhookRejected):
            self.run_hook(p)

    def test_old_secret_accepted_during_rotation(self):
        self.assertEqual(self.run_hook(hook(secret="gammel"), secrets=("ny", "gammel")), "verified")

    def test_stale_webhook_rejected(self):
        with self.assertRaises(f.WebhookRejected) as c:
            self.run_hook(hook(), now=self.now + 5 * 86400)
        self.assertEqual(c.exception.code, "stale")

    def test_replay_is_duplicate_no_second_lookup(self):
        self.run_hook(hook())
        self.assertEqual(self.run_hook(hook()), "duplicate")
        self.assertEqual(self.client.calls, 1)

    def test_amount_comes_from_lookup_not_payload(self):
        """Signaturen dækker ikke indholdet: et forfalsket beløb i beskeden må ikke bruges."""
        p = hook(); p["amount"] = 1
        self.assertEqual(self.run_hook(p), "verified")

    def test_unsettled_charge_rejected(self):
        c = FakeFrisbii({"o1": {"state": "authorized", "currency": "DKK", "amount": 19900}})
        with self.assertRaises(f.WebhookRejected) as e:
            self.run_hook(hook(), client=c)
        self.assertEqual(e.exception.code, "not_settled")
        self.assertEqual(self.paid()["payment_verified"], 0)

    def test_wrong_currency_rejected(self):
        c = FakeFrisbii({"o1": {"state": "settled", "currency": "EUR", "amount": 19900}})
        with self.assertRaises(f.WebhookRejected):
            self.run_hook(hook(), client=c)

    def test_underpaid_rejected_by_gateway(self):
        c = FakeFrisbii({"o1": {"state": "settled", "currency": "DKK", "amount": 100}})
        with self.assertRaises(Denied) as e:
            self.run_hook(hook(), client=c)
        self.assertEqual(e.exception.code, "payment_mismatch")
        self.assertEqual(self.paid()["payment_verified"], 0)

    def test_other_events_ignored(self):
        self.assertEqual(self.run_hook(hook(event="invoice_created")), "ignored")
        self.assertEqual(self.paid()["payment_verified"], 0)


if __name__ == "__main__":
    unittest.main()
