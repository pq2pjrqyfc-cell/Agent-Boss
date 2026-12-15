"""Personlige varer: upload-tjek, indholdstjek (fail closed), sletning efter 30 dage og ordrebekræftelse."""
import struct, tempfile, unittest, zlib
from pathlib import Path
from moneymaker import db, personal_designs as P
from moneymaker.db import now
from moneymaker.gateway import Denied
from tests.security import test_compliance as _tc

DAY = 86400


def png(w, h):
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + ihdr + struct.pack(">I", zlib.crc32(b"IHDR" + ihdr))


def jpeg(w, h):
    app0 = b"\xff\xe0" + struct.pack(">H", 16) + b"JFIF\x00" + b"\x01\x01\x00\x00\x01\x00\x01\x00\x00"
    sof = b"\xff\xc0" + struct.pack(">HBHHB", 11, 8, h, w, 1) + b"\x01\x11\x00"
    return b"\xff\xd8" + app0 + sof + b"\xff\xd9"


class Upload(unittest.TestCase):
    def test_png_and_jpeg_sizes(self):
        self.assertEqual(P.validate_upload(png(2000, 3000)), {"format": "png", "width": 2000, "height": 3000})
        self.assertEqual(P.validate_upload(jpeg(1600, 1200))["format"], "jpeg")

    def test_rejections(self):
        for data, code in ((png(800, 3000), "low_resolution"), (b"GIF89a....", "file_type"), (b"", "empty"),
                           (b"\xff\xd8\xff\xe0garbage", "corrupt_image"), (png(0, 0), "corrupt_image")):
            with self.assertRaises(P.UploadRejected) as c:
                P.validate_upload(data)
            self.assertEqual(c.exception.code, code)
        with self.assertRaises(P.UploadRejected):
            P.validate_upload(png(2000, 2000) + b"\0" * P.MAX_BYTES)


class Mod:
    is_mock = True
    def __init__(self, r): self.r = r
    def check(self, data):
        if isinstance(self.r, Exception):
            raise self.r
        return self.r


class Moderation(unittest.TestCase):
    def test_fail_closed(self):
        for r in (TimeoutError(), None, {"status": "ok"}, {"status": "clear", "persons": "1"},
                  {"status": "clear", "logos": "Nike"}):
            self.assertEqual(P.run_moderation(Mod(r), b"x")["status"], "uncertain", r)
        self.assertEqual(P.run_moderation(None, b"x")["status"], "uncertain")

    def test_passes_valid_answer(self):
        r = {"status": "flagged", "logos": ["Nike"], "persons": 1}
        self.assertEqual(P.run_moderation(Mod(r), b"x"), r)

    def test_mock_never_trusted_live(self):
        self.assertEqual(P.run_moderation(Mod({"status": "clear"}), b"x", live=True)["status"], "uncertain")


class Base(unittest.TestCase):
    """Genbruger GatewayRules' opsætning og hjælpere uden at køre dens tests igen."""
    setUp = _tc.GatewayRules.setUp
    deny = _tc.GatewayRules.deny
    personal_order = _tc.GatewayRules.personal_order
    design = _tc.GatewayRules.design


class Store:
    def __init__(self, fail=False): self.deleted, self.fail = [], fail
    def delete(self, ref):
        if self.fail:
            raise OSError("nede")
        self.deleted.append(ref)


class Purge(Base):
    def setUp(self):
        Base.setUp(self)
        self.personal_order()
        self.w.s("system", self.design())
        self.sys = self.w.tok["system"]

    def age(self, delivered_days=None, created_days=None):
        with db.tx(self.w.con):
            if delivered_days is not None:
                self.w.con.execute("UPDATE orders SET status='delivered', delivered_at=? WHERE id='o1'", (now() - delivered_days * DAY,))
            if created_days is not None:
                self.w.con.execute("UPDATE customer_designs SET created_at=? WHERE order_id='o1'", (now() - created_days * DAY,))

    def test_kept_until_30_days_after_delivery(self):
        self.assertEqual(P.due_for_purge(self.w.con), [])
        self.age(delivered_days=29)
        self.assertEqual(P.due_for_purge(self.w.con), [])
        self.deny("state", "system", {"kind": "mark_design_purged", "order_id": "o1"})
        self.age(delivered_days=31)
        store = Store()
        self.assertEqual(P.purge(self.w.gw, self.sys, store), {"deleted": ["o1"], "failed": []})
        self.assertEqual(store.deleted, ["upload/abc"])
        row = self.w.con.execute("SELECT deleted_at, file_ref FROM customer_designs").fetchone()
        self.assertIsNotNone(row["deleted_at"])
        self.assertEqual(row["file_ref"], "slettet")
        self.assertEqual(P.due_for_purge(self.w.con), [])

    def test_complaint_hold_blocks_deletion(self):
        self.age(delivered_days=40)
        self.deny("role", "order_management", {"kind": "set_design_complaint_hold", "order_id": "o1", "hold": True})
        self.w.s("customer_service", {"kind": "set_design_complaint_hold", "order_id": "o1", "hold": True})
        self.assertEqual(P.purge(self.w.gw, self.sys, Store())["deleted"], [])
        self.w.s("customer_service", {"kind": "set_design_complaint_hold", "order_id": "o1", "hold": False})
        self.assertEqual(P.purge(self.w.gw, self.sys, Store())["deleted"], ["o1"])

    def test_failed_delete_is_not_marked(self):
        self.age(delivered_days=40)
        self.assertEqual(P.purge(self.w.gw, self.sys, Store(fail=True)), {"deleted": [], "failed": ["o1"]})
        self.assertIsNone(self.w.con.execute("SELECT deleted_at FROM customer_designs").fetchone()[0])

    def test_only_system_marks_purged(self):
        self.age(delivered_days=40)
        self.deny("role", "customer_service", {"kind": "mark_design_purged", "order_id": "o1"})

    def test_rejected_design_deleted_after_a_day(self):
        with db.tx(self.w.con):
            self.w.con.execute("UPDATE customer_designs SET status='rejected' WHERE order_id='o1'")
        self.assertEqual(P.due_for_purge(self.w.con), [])
        self.age(created_days=2)
        self.assertEqual(P.due_for_purge(self.w.con), [("o1", "upload/abc")])

    def test_delivered_tracking_sets_delivered_at(self):
        with db.tx(self.w.con):
            self.w.con.execute("UPDATE orders SET status='confirmed' WHERE id='o1'")
        self.w.s("logistics",
                 {"kind": "update_tracking", "order_id": "o1", "status": "delivered"})
        self.assertIsNotNone(self.w.con.execute("SELECT delivered_at FROM orders WHERE id='o1'").fetchone()[0])


class Confirmation(Base):
    def setUp(self):
        Base.setUp(self)
        self.personal_order()
        self.w.order("o2")
        self.tmp = Path(tempfile.mkdtemp()) / "betingelser.md"
        text = P.TERMS.read_text(encoding="utf-8")
        for k, v in (("[BETALINGSUDBYDER]", "Flatpay"), ("[X–Y]", "3–6"), ("[LINK]", "https://example.org"),
                     ("[LINK TIL FORTRYDELSESFUNKTION]", "https://example.org/fortryd"),
                     ("[KANTEDE PARENTESER]", "parenteser")):
            text = text.replace(k, v)
        self.tmp.write_text(text, encoding="utf-8")

    def test_personal_order_says_no_withdrawal_right(self):
        t = P.render_order_confirmation(self.w.con, "o1", self.tmp)
        self.assertIn("har derfor ikke fortrydelsesret", t)
        self.assertIn("Reklamationsretten på 2 år", t)
        self.assertIn("Standardfortrydelsesformular", t)
        self.assertIn("Testfirma", t)
        self.assertIn("CVR 12345678", t)
        self.assertNotIn("[VIRKSOMHEDSNAVN]", t)

    def test_normal_order_has_14_days(self):
        t = P.render_order_confirmation(self.w.con, "o2", self.tmp)
        self.assertIn("14 dages fortrydelsesret", t)
        self.assertIn("199,00 kr.", t)

    def test_unfilled_terms_refused(self):
        with self.assertRaises(Denied) as c:
            P.render_order_confirmation(self.w.con, "o1")     # rigtige udkast har stadig [BETALINGSUDBYDER] m.fl.
        self.assertEqual(c.exception.code, "terms_incomplete")

    def test_missing_trader_info_refused(self):
        with db.tx(self.w.con):
            self.w.con.execute("DELETE FROM settings WHERE key='company_email'")
        with self.assertRaises(Denied) as c:
            P.render_order_confirmation(self.w.con, "o1", self.tmp)
        self.assertEqual(c.exception.code, "trader_info")


if __name__ == "__main__":
    unittest.main()
