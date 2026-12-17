"""Jura som kode: ophavsret, markedsføring, anmeldelser, førpris og kundedesign (15-12-2026)."""
import unittest

from tests.helpers import World, now
from moneymaker import compliance as C, db
from moneymaker.gateway import Denied

OK_TEXT = "Plakat med fjeldmotiv, 30x40 cm. Fri fragt i Danmark. 14 dages fortrydelsesret."
PERSONAL_TEXT = "Krus med dit eget foto. Bemærk: personlige varer er undtaget fra fortrydelsesret."
CLEAR = {"status": "clear", "logos": [], "persons": 0}


class TextRules(unittest.TestCase):
    def test_clean_text_passes(self):
        self.assertEqual(C.check_marketing_text(OK_TEXT), [])

    def test_each_rule(self):
        cases = {
            "Ægte Nike-stil t-shirt": "ip_brand",
            "Miljøvenlig plakat": "green_claim",
            "Klimaneutral levering": "green_claim",
            "Kun i dag!": "false_urgency",
            "Tilbud: spar 30 %": "price_cut_without_30_day_price",
            "Danmarks bedste krus": "unproven_claim",
            "★★★★★ fra glade kunder": "unverified_reviews",
            "Gratis krus ved køb": "free_claim",
            "Ingen fortrydelsesret på denne vare": "denies_consumer_rights",
        }
        for text, rule in cases.items():
            with self.subTest(text=text):
                self.assertTrue(any(v.startswith(rule) for v in C.check_marketing_text(text)), text)

    def test_colour_green_and_free_shipping_allowed(self):
        self.assertEqual(C.check_marketing_text("Grøn t-shirt, gratis fragt. 14 dages fortrydelsesret."), [])

    def test_personal_needs_notice(self):
        self.assertIn("personal_without_withdrawal_notice", C.check_marketing_text("Krus med dit foto", personal=True))
        self.assertEqual(C.check_marketing_text(PERSONAL_TEXT, personal=True), [])

    def test_brand_word_boundaries(self):
        self.assertEqual(C.brand_hits("Applesauce og legoklodser"), [])
        self.assertEqual(C.brand_hits("LEGO-figur"), ["lego"])

    def test_ai_motif(self):
        self.assertEqual(C.check_ai_motif("Fjeld ved solnedgang", "akvarel af norsk fjeld"), [])
        self.assertIn("ip_imitation", C.check_ai_motif("Plakat", "in the style of a famous painter"))
        self.assertTrue(C.check_ai_motif("Pikachu-plakat"))
        self.assertIn("real_person", C.check_ai_motif("Portræt", "dronning Margrethe"))


class DesignRules(unittest.TestCase):
    def d(self, **kw):
        base = {"rights_confirmed": True, "customer_text": "Mormor 80 år", "filename": "foto.jpg", "moderation": CLEAR}
        base.update(kw)
        return C.check_customer_design(base)

    def test_outcomes(self):
        self.assertEqual(self.d()[0], "approved")
        self.assertEqual(self.d(rights_confirmed=False)[0], "rejected")
        self.assertEqual(self.d(rights_confirmed="yes")[0], "rejected")
        self.assertEqual(self.d(customer_text="Adidas")[0], "rejected")
        self.assertEqual(self.d(filename="disney_frozen.png")[0], "rejected")
        self.assertEqual(self.d(moderation={"status": "flagged"})[0], "rejected")
        self.assertEqual(self.d(moderation={"status": "clear", "logos": ["swoosh"]})[0], "rejected")
        self.assertEqual(self.d(moderation=None)[0], "held")
        self.assertEqual(self.d(moderation={"status": "uncertain"})[0], "held")
        self.assertEqual(self.d(moderation={"status": "clear", "persons": 2})[0], "held")
        self.assertEqual(self.d(moderation={"status": "clear", "persons": 2}, people_consent_confirmed=True)[0], "approved")
        self.assertEqual(self.d(moderation={"status": "clear", "persons": "2"})[0], "held")


class GatewayRules(unittest.TestCase):
    TRADER = ("company_name", "company_cvr", "company_postal_address", "company_email")

    def setUp(self):
        self.w = World()
        self.w.catalog()
        self.w.evidence("ev-shop-wf", "channel", "shop", "withdrawal_function")
        with db.tx(self.w.con):
            for k, v in (("company_name", "Testfirma"), ("company_cvr", "12345678"),
                         ("company_postal_address", "Testvej 1, 1000 By"), ("company_email", "kontakt@example.org")):
                self.w.con.execute("INSERT OR REPLACE INTO settings VALUES (?,?)", (k, v))

    def deny(self, code, role, action):
        with self.assertRaises(Denied) as cm:
            self.w.s(role, action)
        self.assertEqual(cm.exception.code, code, cm.exception)
        return cm.exception

    def listing(self, **kw):
        a = {"kind": "publish_listing", "product_id": "p1", "channel": "shop", "text": OK_TEXT, "price_ore": 19900}
        a.update(kw)
        return a

    def test_listing_ok_and_price_recorded(self):
        self.w.s("sales_management", self.listing())
        self.assertEqual(self.w.con.execute("SELECT COUNT(*) FROM price_history").fetchone()[0], 1)

    def test_listing_blocked_text(self):
        e = self.deny("compliance", "sales_management", self.listing(text="Miljøvenlig plakat – kun i dag!"))
        self.assertIn("green_claim", str(e))

    def test_listing_needs_trader_info(self):
        with db.tx(self.w.con):
            self.w.con.execute("DELETE FROM settings WHERE key='company_postal_address'")
        self.deny("trader_info", "sales_management", self.listing())

    def test_listing_needs_withdrawal_button(self):
        w = World()
        w.catalog()
        with db.tx(w.con):
            for k in GatewayRules.TRADER:
                w.con.execute("INSERT OR REPLACE INTO settings VALUES (?,?)", (k, "x"))
        with self.assertRaises(Denied) as cm:
            w.s("sales_management", self.listing())
        self.assertEqual(cm.exception.code, "withdrawal_function")

    def test_before_price_rules(self):
        cut = self.listing(text="Tilbud! " + OK_TEXT, price_ore=14900, before_price_ore=19900)
        self.deny("compliance", "sales_management", cut)          # ingen prishistorik
        self.w.s("sales_management", self.listing())               # 199 kr. i dag
        self.deny("compliance", "sales_management", cut)          # prisen har ikke eksisteret i 30 dage
        with db.tx(self.w.con):
            self.w.con.execute("UPDATE price_history SET created_at=?", (now() - 31 * 86400,))
            self.w.con.execute("INSERT INTO price_history (product_id, channel, price_ore, created_at) VALUES ('p1','shop',17900,?)",
                               (now() - 10 * 86400,))
        self.deny("compliance", "sales_management", cut)          # laveste pris de seneste 30 dage var 179 kr.
        self.w.s("sales_management", {**cut, "before_price_ore": 17900})

    def test_reviews_need_verification_evidence(self):
        text = "Over 100 anmeldelser. " + OK_TEXT
        self.deny("compliance", "sales_management", self.listing(text=text))
        self.w.evidence("ev-shop-rev", "channel", "shop", "review_verification")
        self.w.s("sales_management", self.listing(text=text))

    def test_marketing_text(self):
        self.w.s("marketing", {"kind": "publish_marketing", "channel": "instagram", "text": "Nye fjeldplakater i shoppen."})
        self.deny("compliance", "marketing", {"kind": "publish_marketing", "channel": "instagram", "text": "Bæredygtige plakater"})
        self.deny("role", "sales_management", {"kind": "publish_marketing", "channel": "x", "text": "hej"})

    def test_ai_motif_blocked_at_proposal(self):
        self.deny("compliance", "product_research", {"kind": "propose_product", "id": "p7", "title": "Marvel-plakat",
                                                     "segment": "trend", "score": 95})
        self.deny("compliance", "product_research", {"kind": "propose_product", "id": "p7", "title": "Plakat", "segment": "trend",
                                                     "score": 95, "motif_prompt": "in the style of Banksy"})

    # ---- personlige varer
    def personal_order(self, oid="o1"):
        for k in ("safety", "ip", "platform_permission", "return_process"):
            self.w.evidence(f"ev-pp-{k}", "product", "pp", k)
        self.w.s("product_research", {"kind": "propose_product", "id": "pp", "title": "T-shirt med dit eget logo",
                                      "segment": "high_margin", "score": 95, "personal": True})
        self.w.s("quality_assurance", {"kind": "approve_product", "id": "pp"})
        self.w.s("supplier_management", {"kind": "set_quote", "id": "q-pp", "product_id": "pp", "supplier_id": "s1",
                                         "cost_ore": 2500, "shipping_cost_ore": 3900, "valid_until": now() + 3600})
        self.w.order(oid, product="pp")
        return {"kind": "place_supplier_order", "order_id": oid, "quote_id": "q-pp"}

    def design(self, oid="o1", **kw):
        a = {"kind": "record_customer_design", "order_id": oid, "file_ref": "upload/abc", "rights_confirmed": True,
             "customer_text": "Holdet 2027", "moderation": CLEAR}
        a.update(kw)
        return a

    def test_personal_order_needs_approved_design(self):
        place = self.personal_order()
        self.deny("customer_design", "order_management", place)
        self.deny("role", "customer_service", self.design())       # kun upload-systemet, ikke en AI-rolle
        self.assertEqual(self.w.s("system", self.design())["status"], "approved")
        self.w.s("order_management", place)

    def test_rejected_design_stays_rejected(self):
        place = self.personal_order()
        self.assertEqual(self.w.s("system", self.design(customer_text="FCK fan"))["status"], "rejected")
        self.deny("duplicate", "system", self.design())
        self.deny("customer_design", "order_management", place)
        with self.assertRaises(Denied):
            self.w.owner({"kind": "release_held_design", "order_id": "o1"})

    def test_held_design_released_only_by_owner(self):
        place = self.personal_order()
        self.assertEqual(self.w.s("system", self.design(moderation={"status": "uncertain"}))["status"], "held")
        self.deny("customer_design", "order_management", place)
        with self.assertRaises(Denied):
            self.w.s("quality_assurance", {"kind": "release_held_design", "order_id": "o1"})
        self.w.owner({"kind": "release_held_design", "order_id": "o1"})
        self.w.s("order_management", place)

    def test_design_only_for_personal_products(self):
        self.w.order("o2")
        self.deny("not_found", "system", self.design("o2"))


if __name__ == "__main__":
    unittest.main()
