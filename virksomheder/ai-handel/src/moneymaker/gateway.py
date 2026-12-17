"""Policy gateway: den eneste vej til handlinger (P01–P12). Fail closed.

Agenter (og AI-modeller) kalder aldrig adaptere direkte. Alle objekter hentes og
valideres her fra databasen; modellens påstande (rolle, betaling, moms, gebyr, evidens)
ignoreres. Enhver fejl, også uventede, bliver til en logget afvisning.
"""
import hashlib
import json
import secrets as _secrets

from . import audit, auth, compliance
from .db import now, tx
from .money import MAX_PURCHASE_ORE, START_CAPITAL_MAX_ORE, order_economics, vat_part
from .roles import ACTIONS, PROHIBITED

LIVE_REQUIRED_GATES = (1, 2, 3, 4, 5, 6, 7)
# Kundebeskyttelse og afstemning er tilladt under nødstop (P08).
CUSTOMER_PROTECTION = {"refund_customer", "update_tracking", "reply_customer", "record_supplier_result", "verify_payment",
                       "receive_order", "record_bank_entry", "reconcile_owner_capital", "emergency_stop", "set_gate_blocked"}
FINAL = ("refunded", "returned", "cancelled")
# Tilladte abonnementskategorier (allowlist). Webshop-abonnementer er altid forbudt (D06/P09).
SUBSCRIPTION_CATEGORIES = {"ai_api", "domain", "accounting", "email", "hosting_non_webshop"}
# Bankposttyper fra bankfeed og deres krævede fortegn.
BANK_SIGNS = {"payout": 1, "supplier_payment": -1, "refund": -1, "fee": -1, "chargeback": -1}


class Denied(Exception):
    def __init__(self, code, msg=""):
        super().__init__(f"{code}: {msg}")
        self.code = code


def issue_agent_token(con, agent_id: str, role: str) -> str:
    """Kun for ops/deployment (ejerens opsætning), ikke tilgængelig via gateway."""
    tok = _secrets.token_urlsafe(32)
    with tx(con):
        con.execute("INSERT OR REPLACE INTO principals (id, kind, role, token_hash, active) VALUES (?, ?, ?, ?, 1)",
                    (agent_id, "system" if role == "system" else "agent", role, hashlib.sha256(tok.encode()).hexdigest()))
    return tok


def _principal(con, token):
    if not isinstance(token, str) or not token:
        return None
    return con.execute("SELECT * FROM principals WHERE token_hash=? AND active=1",
                       (hashlib.sha256(token.encode()).hexdigest(),)).fetchone()


def setting(con, key, default=None):
    r = con.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return r[0] if r else default


def bank_balance(con) -> int:
    return con.execute("SELECT COALESCE(SUM(amount_ore),0) FROM bank_entries WHERE reconciled=1 AND settled=1").fetchone()[0]


def available_funds(con) -> int:
    """Disponible midler (P03, D06): afstemte og afregnede bankmidler minus aktive reservationer,
    sikkerhedsreserve og kundepenge, der stadig kan kræves tilbage.
    For udbetalte ordrer holdes hele det refunderbare beløb tilbage, indtil returvinduet er udløbet;
    derefter holdes kun momsen tilbage. Afventende udbetalinger tæller ikke."""
    res = con.execute("SELECT COALESCE(SUM(amount_ore),0) FROM reservations WHERE status='active'").fetchone()[0]
    reserve = int(setting(con, "safety_reserve_ore", "10000"))
    window = int(setting(con, "return_window_s", str(30 * 86400)))
    owed = con.execute("""SELECT COALESCE(SUM(CASE WHEN o.created_at + ? > ? THEN o.gross_ore - o.refunded_ore
                                                   ELSE o.vat_ore END),0)
                          FROM orders o WHERE o.status NOT IN ('refunded','returned','cancelled') AND EXISTS (
                            SELECT 1 FROM bank_entries b WHERE b.kind='payout' AND b.ref=o.id AND b.reconciled=1 AND b.settled=1)""",
                       (window, now())).fetchone()[0]
    return bank_balance(con) - res - reserve - owed


# ---------------------------- validering ----------------------------
def _int(a, key, lo=None, hi=None):
    v = a.get(key)
    if type(v) is not int:  # afviser bool, float, str
        raise Denied("schema", f"{key} skal være heltal")
    if (lo is not None and v < lo) or (hi is not None and v > hi):
        raise Denied("schema", f"{key} uden for grænser")
    return v


def _str(a, key, maxlen=200):
    v = a.get(key)
    if not isinstance(v, str) or not v or len(v) > maxlen:
        raise Denied("schema", f"{key} skal være tekst (1-{maxlen} tegn)")
    return v


class Gateway:
    def __init__(self, con, adapters=None):
        self.con = con
        self.adapters = adapters or {}

    def submit(self, token, action: dict):
        """Returnerer resultat-dict ved tilladelse; kaster Denied ellers. Afvisning logges altid."""
        kind = action.get("kind") if isinstance(action, dict) else None
        p = _principal(self.con, token)
        who = p["id"] if p else "unauthenticated"
        try:
            with tx(self.con):
                result = self._authorize_and_apply(p, action)
                audit.append(self.con, result.pop("_principal", who), kind, "allowed", {"action": action, "result": result})
                return result
        except Exception as e:  # ALT afvises og logges, også uventede fejl (P12)
            if isinstance(e, Denied):
                code = e.code
            elif isinstance(e, auth.AuthError):
                code = "owner_auth"
            elif isinstance(e, (KeyError, TypeError, ValueError, AttributeError, OverflowError)):
                code = "schema"
            else:
                code = "internal"
            with tx(self.con):
                audit.append(self.con, who, str(kind)[:60], "denied",
                             {"code": code, "error": type(e).__name__, "action": action if isinstance(action, dict) else str(action)[:200]})
            if isinstance(e, Denied):
                raise
            raise Denied(code, type(e).__name__) from e

    # --------------------------------------------------------------------
    def _authorize_and_apply(self, p, action):
        c = self.con
        if not isinstance(action, dict) or not isinstance(action.get("kind"), str):
            raise Denied("schema", "handling skal være et objekt med 'kind'")
        kind = action["kind"]
        if kind in PROHIBITED:
            raise Denied("prohibited", PROHIBITED[kind])
        if kind not in ACTIONS:
            raise Denied("unknown_action", kind)
        roles, needs_owner, risky, _ = ACTIONS[kind]
        mode = action.get("mode", "sandbox")
        if mode not in ("sandbox", "live"):
            raise Denied("schema", "mode")

        if needs_owner:
            # Ejer identificeres KUN ved en forbrugt WebAuthn-godkendelse af netop denne handling.
            principal_id = auth.consume_grant(c, action)
        else:
            if p is None:
                raise Denied("unauthenticated")
            if p["role"] not in roles:
                raise Denied("role", f"rollen {p['role']} må ikke {kind}")
            principal_id = p["id"]

        if risky and setting(c, "emergency_stop") == "1" and kind not in CUSTOMER_PROTECTION:
            raise Denied("emergency_stop", "nødstop aktivt")
        if mode == "live":
            self.require_live(kind)

        handler = getattr(self, "_do_" + kind, None)
        if handler is None:
            raise Denied("not_implemented", kind)
        out = handler(principal_id, action)
        out["_principal"] = principal_id
        return out

    def require_live(self, kind, adapter=None):
        passed = {r[0] for r in self.con.execute("SELECT phase FROM gates WHERE status='PASS'")}
        if any(g not in passed for g in LIVE_REQUIRED_GATES):
            raise Denied("live_gate", "fasegates 1-7 er ikke bestået")
        adapter = adapter if adapter is not None else self.adapters.get(kind)
        if adapter is None or getattr(adapter, "is_mock", None) is not False or getattr(adapter, "scoped_credentials", False) is not True:
            raise Denied("live_adapter", "ingen verificeret liveadapter med scoped credentials")

    # ------------------------- penge og bank ----------------------------
    def _bank(self, eid, amount, kind, ref):
        """Eneste sted der skrives bankposter. Negativ saldo udløser straks nødstop (P04)."""
        self.con.execute("INSERT INTO bank_entries VALUES (?,?,?,?,?,?,?)", (eid, amount, kind, 1, 1, ref, now()))
        if bank_balance(self.con) < 0:
            self.con.execute("INSERT OR REPLACE INTO settings VALUES ('emergency_stop','1')")
            self.con.execute("INSERT INTO incidents (level, text, created_at) VALUES (4, 'Negativ banksaldo: automatisk nødstop', ?)", (now(),))

    def _post(self, txn, lines, ref):
        if sum(x for _, x in lines) != 0:
            raise Denied("ledger_unbalanced")
        for acc, amt in lines:
            self.con.execute("INSERT INTO ledger (txn, account, amount_ore, ref, created_at) VALUES (?,?,?,?,?)", (txn, acc, amt, ref, now()))

    # ------------------------- handlers ---------------------------------
    def _do_emergency_stop(self, who, a):
        self.con.execute("INSERT OR REPLACE INTO settings VALUES ('emergency_stop','1')")
        self.con.execute("INSERT INTO incidents (level, text, created_at) VALUES (4, ?, ?)", (f"Nødstop af {who}: {a.get('reason','')}"[:500], now()))
        return {"stopped": True}

    def _do_emergency_restart(self, who, a):
        if bank_balance(self.con) < 0:
            raise Denied("negative_balance", "genstart kræver ikke-negativ banksaldo")
        self.con.execute("INSERT OR REPLACE INTO settings VALUES ('emergency_stop','0')")
        return {"stopped": False}

    def _do_set_gate_blocked(self, who, a):
        st = a.get("status")
        if st not in ("FAIL", "BLOCKED"):
            raise Denied("schema", "kun FAIL/BLOCKED her; PASS kræver ejer")
        self.con.execute("INSERT OR REPLACE INTO gates VALUES (?,?,?)", (_int(a, "phase", 1, 8), st, str(a.get("note", ""))[:1000]))
        return {}

    def _do_set_gate_pass(self, who, a):
        self.con.execute("INSERT OR REPLACE INTO gates VALUES (?,?,?)", (_int(a, "phase", 1, 8), "PASS", str(a.get("note", ""))[:1000]))
        return {}

    def _do_owner_capital(self, who, a):
        amt = _int(a, "amount_ore", 1)
        total = self.con.execute("SELECT COALESCE(SUM(amount_ore),0) FROM bank_entries WHERE kind='owner_capital'").fetchone()[0]
        if total + amt > START_CAPITAL_MAX_ORE:
            raise Denied("capital_limit", "startkapital maks. 1.000 DKK i alt; yderligere privat finansiering er 0")
        # Registreres uafstemt; tæller først når bankfeedet bekræfter (reconcile_owner_capital).
        self.con.execute("INSERT INTO bank_entries VALUES (?,?,?,?,?,?,?)", (_str(a, "id"), amt, "owner_capital", 0, 0, a.get("ref"), now()))
        return {"recorded": amt}

    def _do_reconcile_owner_capital(self, who, a):
        r = self.con.execute("SELECT * FROM bank_entries WHERE id=? AND kind='owner_capital'", (_str(a, "id"),)).fetchone()
        if not r:
            raise Denied("not_found")
        if _int(a, "amount_ore") != r["amount_ore"]:
            raise Denied("mismatch", "banken viser et andet beløb")
        self.con.execute("UPDATE bank_entries SET reconciled=1, settled=1 WHERE id=?", (r["id"],))
        return {}

    def _do_record_bank_entry(self, who, a):
        kind = a.get("entry_kind")
        if kind not in BANK_SIGNS:
            raise Denied("schema", "ukendt eller ikke-tilladt bankposttype")
        amt = _int(a, "amount_ore")
        if amt == 0 or (amt > 0) != (BANK_SIGNS[kind] > 0):
            raise Denied("schema", "forkert fortegn for posttypen")
        ref = a.get("ref")
        if kind == "payout":
            # En udbetaling skal høre til en betalt, ikke refunderet ordre og kan højst være ordrens beløb.
            o = self.con.execute("SELECT * FROM orders WHERE id=?", (ref,)).fetchone()
            if not o or not o["payment_verified"] or o["status"] in FINAL:
                raise Denied("payout_ref", "udbetaling uden gyldig betalt ordre")
            paid = self.con.execute("SELECT COALESCE(SUM(amount_ore),0) FROM bank_entries WHERE kind='payout' AND ref=?", (ref,)).fetchone()[0]
            if paid + amt > o["gross_ore"] - o["fee_ore"] - o["refunded_ore"]:
                raise Denied("payout_amount", "udbetaling større end ordrens nettobeløb")
        self._bank(_str(a, "id"), amt, kind, ref)
        return {"balance_ore": bank_balance(self.con)}

    def _do_record_api_spend(self, who, a):
        amt = _int(a, "amount_ore", 1)
        spent = self.con.execute("SELECT COALESCE(SUM(amount_ore),0) FROM api_spend").fetchone()[0]
        budget = int(setting(self.con, "api_budget_ore", "5000"))
        if spent + amt > budget:
            raise Denied("budget", "AI/API-budget opbrugt")
        self.con.execute("INSERT INTO api_spend (task_id, amount_ore, created_at) VALUES (?,?,?)", (a.get("task_id"), amt, now()))
        return {"spent_ore": spent + amt, "budget_ore": budget}

    # ------------------------- evidens og katalog -----------------------
    def _do_record_evidence(self, who, a):
        if not now() < _int(a, "valid_until") <= now() + 400 * 86400:
            raise Denied("evidence_validity", "gyldighed skal være i fremtiden og højst 400 dage")
        value = _int(a, "value_int", 0, 10**9) if "value_int" in a else None
        role = self.con.execute("SELECT role FROM principals WHERE id=?", (who,)).fetchone()[0]
        if a.get("evidence_kind") in ("vat", "consumer_law", "shipping_customs") and role != "legal_compliance":
            raise Denied("role", "kun Legal & Compliance registrerer juridisk evidens for lande")
        if not _str(a, "source_url", 500).startswith("https://"):
            raise Denied("evidence_source", "kilde skal være https")
        self.con.execute("INSERT INTO evidence (id, subject_type, subject_id, kind, value_int, source_url, fetched_at, valid_until, created_by) VALUES (?,?,?,?,?,?,?,?,?)",
                         (_str(a, "id"), a["subject_type"], _str(a, "subject_id"), _str(a, "evidence_kind"), value, a["source_url"], now(), a["valid_until"], who))
        return {}

    def _do_review_evidence(self, who, a):
        r = self.con.execute("SELECT * FROM evidence WHERE id=?", (_str(a, "id"),)).fetchone()
        if not r:
            raise Denied("not_found")
        if r["created_by"] == who:
            raise Denied("self_approval", "ingen godkender sin egen evidens")
        st = "approved" if a.get("approve") is True else "rejected"
        self.con.execute("UPDATE evidence SET reviewed_by=?, status=? WHERE id=?", (who, st, a["id"]))
        return {"status": st}

    def _do_propose_product(self, who, a):
        if a.get("segment") not in ("evergreen", "trend", "high_margin"):
            raise Denied("schema")
        personal = a.get("personal", False)
        if type(personal) is not bool:
            raise Denied("schema", "personal skal være true/false")
        prompt = a.get("motif_prompt", "")
        if not isinstance(prompt, str) or len(prompt) > 4000:
            raise Denied("schema", "motif_prompt")
        # Vores egne AI-motiver tjekkes fuldt; en personlig vare (kunden leverer motivet) tjekkes for varemærker i titlen.
        bad = (["ip_brand:" + ",".join(compliance.brand_hits(_str(a, "title")))] if compliance.brand_hits(a["title"]) else []) \
            if personal else compliance.check_ai_motif(_str(a, "title"), prompt)
        if bad:
            raise Denied("compliance", ";".join(bad))
        self.con.execute("INSERT INTO products (id, title, segment, score, selected_by, personal, motif_prompt) VALUES (?,?,?,?,?,?,?)",
                         (_str(a, "id"), a["title"], a["segment"], _int(a, "score", 0, 100), who, int(personal), prompt or None))
        return {}

    def _current_evidence(self, subject_type, subject_id, kinds):
        missing = []
        for k in kinds:
            r = self.con.execute("SELECT 1 FROM evidence WHERE subject_type=? AND subject_id=? AND kind=? AND status='approved' AND valid_until>=?",
                                 (subject_type, subject_id, k, now())).fetchone()
            if not r:
                missing.append(f"{subject_type}:{subject_id}:{k}")
        return missing

    PRODUCT_EVIDENCE = ("safety", "ip", "platform_permission", "return_process")

    def _do_approve_product(self, who, a):
        r = self.con.execute("SELECT * FROM products WHERE id=?", (_str(a, "id"),)).fetchone()
        if not r:
            raise Denied("not_found")
        if r["selected_by"] == who:
            raise Denied("self_approval")
        if r["score"] < 90:
            raise Denied("score", "produktscore under 90")
        miss = self._current_evidence("product", a["id"], self.PRODUCT_EVIDENCE)
        if miss:
            raise Denied("evidence_missing", ",".join(miss))
        self.con.execute("UPDATE products SET status='approved', approved_by=? WHERE id=?", (who, a["id"]))
        return {}

    def _do_approve_country(self, who, a):
        code = _str(a, "code", 2)
        miss = self._current_evidence("country", code, ("vat", "consumer_law", "shipping_customs"))
        if miss:
            raise Denied("evidence_missing", ",".join(miss))
        # Momssatsen tages fra den nyeste godkendte 'vat'-evidens (Legal registrerer, QA godkender), aldrig fra QA's input.
        r = self.con.execute("""SELECT value_int FROM evidence WHERE subject_type='country' AND subject_id=? AND kind='vat'
                                AND status='approved' AND valid_until>=? AND value_int IS NOT NULL ORDER BY fetched_at DESC, rowid DESC LIMIT 1""",
                             (code, now())).fetchone()
        if not r or not 0 <= r[0] <= 3000:
            raise Denied("evidence_missing", "momssats mangler i godkendt evidens")
        vat_bps = r[0]
        self.con.execute("INSERT OR REPLACE INTO countries VALUES (?,1,?)", (code, vat_bps))
        return {}

    def _do_set_quote(self, who, a):
        self.con.execute("INSERT OR REPLACE INTO supplier_quotes VALUES (?,?,?,?,?,?)",
                         (_str(a, "id"), _str(a, "product_id"), _str(a, "supplier_id", 500),
                          self._purchase(a), _int(a, "shipping_cost_ore", 0, 20000), _int(a, "valid_until")))
        return {}

    @staticmethod
    def _purchase(a):
        v = _int(a, "cost_ore", 0)
        if v > MAX_PURCHASE_ORE:
            raise Denied("purchase_limit", "indkøb maks. 100 DKK")
        return v

    # ------------------------- ordreflow --------------------------------
    def _do_receive_order(self, who, a):
        ch, cid = _str(a, "channel"), _str(a, "channel_order_id", 500)
        dup = self.con.execute("SELECT id FROM orders WHERE channel=? AND channel_order_id=?", (ch, cid)).fetchone()
        if dup:
            return {"duplicate": True, "order_id": dup[0]}
        gross = _int(a, "gross_ore", 1, 10_000_000)
        if a.get("currency", "DKK") != "DKK":
            raise Denied("currency", "kun DKK-øre; omregning kræver en verificeret FX-adapter")
        country = _str(a, "country", 2)
        # Moms og returreserve beregnes af serveren; agentens tal ignoreres (P05).
        c = self.con.execute("SELECT vat_bps FROM countries WHERE code=? AND approved=1", (country,)).fetchone()
        vat = vat_part(gross, c[0]) if c else vat_part(gross, 2500)
        rr_bps = int(setting(self.con, "return_reserve_bps", "500"))
        rr = -(-(gross - vat) * rr_bps // 10000)
        self.con.execute("""INSERT INTO orders (id, channel_order_id, channel, country, product_id, currency, gross_ore, vat_ore, fee_ore,
                            return_reserve_ore, status, created_at) VALUES (?,?,?,?,?,?,?,?,0,?, 'received', ?)""",
                         (_str(a, "id"), cid, ch, country, _str(a, "product_id"), "DKK", gross, vat, rr, now()))
        return {"duplicate": False, "order_id": a["id"], "vat_ore": vat, "return_reserve_ore": rr}

    def _do_verify_payment(self, who, a):
        o = self.con.execute("SELECT * FROM orders WHERE id=?", (_str(a, "order_id"),)).fetchone()
        if not o:
            raise Denied("not_found")
        if o["payment_verified"]:
            return {"duplicate": True}
        if _int(a, "amount_ore") != o["gross_ore"]:
            raise Denied("payment_mismatch", "betalt beløb matcher ikke ordren")
        fee = _int(a, "fee_ore", 0, o["gross_ore"])   # gebyr fra PSP-webhooken, ikke fra en agent
        self.con.execute("UPDATE orders SET payment_verified=1, payment_ref=?, fee_ore=?, status='payment_verified' WHERE id=?",
                         (_str(a, "payment_ref"), fee, o["id"]))
        net = o["gross_ore"] - o["vat_ore"]
        self._post(f"pay:{o['id']}", [("receivable_psp", o["gross_ore"] - fee), ("fees", fee), ("revenue", -net), ("vat_payable", -o["vat_ore"])], o["id"])
        return {"duplicate": False}

    def _do_place_supplier_order(self, who, a):
        c = self.con
        o = c.execute("SELECT * FROM orders WHERE id=?", (_str(a, "order_id"),)).fetchone()
        if not o:
            raise Denied("not_found")
        key = f"supplier_order:{o['id']}"
        if c.execute("SELECT 1 FROM outbox WHERE idempotency_key=?", (key,)).fetchone():
            return {"status": "duplicate"}
        if not o["payment_verified"] or o["status"] != "payment_verified":
            raise Denied("payment", "betaling ikke verificeret")
        if o["refunded_ore"] != 0:
            raise Denied("refunded", "ordren er helt eller delvist refunderet")
        if not c.execute("SELECT 1 FROM countries WHERE code=? AND approved=1", (o["country"],)).fetchone():
            raise Denied("country", "land ikke godkendt")
        if self._current_evidence("country", o["country"], ("vat", "consumer_law", "shipping_customs")):
            raise Denied("country", "landets evidens er udløbet")
        prod = c.execute("SELECT * FROM products WHERE id=?", (o["product_id"],)).fetchone()
        if not prod or prod["status"] != "approved" or not prod["approved_by"] or prod["approved_by"] == prod["selected_by"]:
            raise Denied("product", "produkt ikke uafhængigt godkendt")
        if prod["personal"]:
            d = c.execute("SELECT status FROM customer_designs WHERE order_id=?", (o["id"],)).fetchone()
            if not d or d["status"] != "approved":
                raise Denied("customer_design", "kundens design er ikke godkendt (rettigheder/indhold)")
        miss = self._current_evidence("product", prod["id"], self.PRODUCT_EVIDENCE)
        q = c.execute("SELECT * FROM supplier_quotes WHERE id=? AND product_id=?", (_str(a, "quote_id"), prod["id"])).fetchone()
        if not q or q["valid_until"] < now():
            raise Denied("quote", "intet aktuelt leverandørtilbud")
        miss += self._current_evidence("supplier", q["supplier_id"], ("agreement", "direct_delivery", "returns"))
        miss += self._current_evidence("channel", o["channel"], ("platform_permission",))
        if miss:
            raise Denied("evidence_missing", ",".join(miss))
        eco = order_economics(o["gross_ore"], o["vat_ore"], q["cost_ore"], q["shipping_cost_ore"], o["fee_ore"], o["return_reserve_ore"])
        if not eco.ok():
            raise Denied("margin", f"bidrag {eco.contribution_ore} øre, dækningsgrad {eco.margin_bps} bp")
        need = q["cost_ore"] + q["shipping_cost_ore"]
        if available_funds(c) < need:
            raise Denied("insufficient_funds", "ikke nok afstemte disponible midler (ingen overtræk)")
        mode = a.get("mode", "sandbox")
        c.execute("INSERT INTO reservations (order_id, amount_ore, status, created_at) VALUES (?,?, 'active', ?)", (o["id"], need, now()))
        c.execute("UPDATE orders SET status='funds_reserved', quote_id=? WHERE id=?", (q["id"], o["id"]))
        c.execute("INSERT INTO outbox (idempotency_key, kind, payload, mode, status, created_at) VALUES (?, 'supplier_order', ?, ?, 'pending', ?)",
                  (key, json.dumps({"order_id": o["id"], "quote_id": q["id"], "supplier_id": q["supplier_id"], "amount_ore": need}), mode, now()))
        return {"status": "reserved", "reserved_ore": need, "idempotency_key": key}

    # Tilladte overgange i outbox-tilstandsmaskinen (P07).
    OUTBOX_NEXT = {"pending": {"sent", "uncertain", "confirmed", "rejected"},
                   "sent": {"confirmed", "uncertain", "rejected"},
                   "uncertain": {"confirmed", "uncertain", "rejected", "sent"}}

    def _do_record_supplier_result(self, who, a):
        c = self.con
        ob = c.execute("SELECT * FROM outbox WHERE idempotency_key=?", (_str(a, "idempotency_key"),)).fetchone()
        if not ob:
            raise Denied("not_found")
        res = a.get("result")
        if ob["status"] == "done" and res == "confirmed":
            return {"duplicate": True}
        if res not in self.OUTBOX_NEXT.get(ob["status"], set()):
            raise Denied("state", f"ulovlig overgang {ob['status']} -> {res}")
        payload = json.loads(ob["payload"])
        oid, key = payload["order_id"], ob["idempotency_key"]
        live_order = "status NOT IN ('refunded','returned','cancelled')"
        if res == "confirmed":
            r = c.execute("SELECT id FROM reservations WHERE order_id=? AND status='active'", (oid,)).fetchone()
            if not r:
                raise Denied("no_reservation", "leverandørbetaling uden aktiv reservation")
            c.execute("UPDATE outbox SET status='done', external_ref=? WHERE idempotency_key=?", (str(a.get("external_ref"))[:100], key))
            c.execute("UPDATE reservations SET status='spent' WHERE id=?", (r[0],))
            self._bank(f"sup:{oid}", -payload["amount_ore"], "supplier_payment", oid)
            self._post(f"cogs:{oid}", [("cogs", payload["amount_ore"]), ("bank", -payload["amount_ore"])], oid)
            c.execute(f"UPDATE orders SET status='confirmed' WHERE id=? AND {live_order}", (oid,))
        elif res in ("uncertain", "sent"):
            c.execute("UPDATE outbox SET status=?, attempts=attempts+1 WHERE idempotency_key=?", (res, key))
            c.execute(f"UPDATE orders SET status=? WHERE id=? AND {live_order}", ("uncertain" if res == "uncertain" else "supplier_ordered", oid))
        else:  # rejected
            c.execute("UPDATE outbox SET status='failed' WHERE idempotency_key=?", (key,))
            c.execute("UPDATE reservations SET status='released' WHERE order_id=? AND status='active'", (oid,))
            c.execute(f"UPDATE orders SET status='blocked', block_reason='supplier rejected' WHERE id=? AND {live_order}", (oid,))
        return {"result": res}

    def _do_update_tracking(self, who, a):
        st = a.get("status")
        if st not in ("shipped", "delivered"):
            raise Denied("schema")
        self.con.execute("UPDATE orders SET status=?, delivered_at=CASE WHEN ?='delivered' THEN ? ELSE delivered_at END "
                         "WHERE id=? AND status IN ('confirmed','shipped')", (st, st, now(), _str(a, "order_id")))
        return {}

    def _do_mark_design_purged(self, who, a):
        # Kun sletjobbet (system) efter at filen er slettet; kun designs, der faktisk er forfaldne.
        from .personal_designs import due_for_purge
        oid = _str(a, "order_id")
        if oid not in {o for o, _ in due_for_purge(self.con)}:
            raise Denied("state", "designet er ikke klar til sletning (frist, reklamation eller allerede slettet)")
        self.con.execute("UPDATE customer_designs SET deleted_at=?, file_ref='slettet' WHERE order_id=?", (now(), oid))
        return {"purged": True}

    def _do_set_design_complaint_hold(self, who, a):
        hold = a.get("hold")
        if type(hold) is not bool:
            raise Denied("schema", "hold skal være true/false")
        r = self.con.execute("SELECT deleted_at FROM customer_designs WHERE order_id=?", (_str(a, "order_id"),)).fetchone()
        if not r:
            raise Denied("not_found")
        if r["deleted_at"] is not None and hold:
            raise Denied("state", "designet er allerede slettet")
        self.con.execute("UPDATE customer_designs SET complaint_hold=? WHERE order_id=?", (int(hold), a["order_id"]))
        return {"hold": hold}

    def _do_reply_customer(self, who, a):
        return {"queued": True}

    def _do_refund_customer(self, who, a):
        c = self.con
        o = c.execute("SELECT * FROM orders WHERE id=?", (_str(a, "order_id"),)).fetchone()
        if not o or not o["payment_verified"]:
            raise Denied("not_refundable")
        if o["status"] == "refunded":
            return {"duplicate": True}
        remaining = o["gross_ore"] - o["refunded_ore"]
        amt = _int(a, "amount_ore", 1, remaining) if "amount_ore" in a else remaining
        full = amt == remaining
        key = f"supplier_order:{o['id']}"
        ob = c.execute("SELECT status FROM outbox WHERE idempotency_key=?", (key,)).fetchone()
        if full and (ob is None or ob["status"] == "pending"):
            # Ikke sendt til leverandør: annullér og frigiv reservationen.
            c.execute("UPDATE outbox SET status='failed' WHERE idempotency_key=? AND status='pending'", (key,))
            c.execute("UPDATE reservations SET status='released' WHERE order_id=? AND status='active'", (o["id"],))
        # Er bestillingen sendt/ukendt, beholdes reservationen til leverandørens svar (returflow).
        # Delvis refundering: ordren beholder sin status, så moms og returreserve stadig holdes tilbage.
        c.execute("UPDATE orders SET refunded_ore=refunded_ore+?, status=CASE WHEN ? THEN 'refunded' ELSE status END WHERE id=?",
                  (amt, int(full), o["id"]))
        vat = (o["vat_ore"] * amt) // o["gross_ore"]
        paid_out = c.execute("SELECT COALESCE(SUM(amount_ore),0) FROM bank_entries WHERE kind='payout' AND ref=?", (o["id"],)).fetchone()[0]
        if paid_out > 0:
            # Pengene er allerede i banken: refunderingen trækkes derfra med det samme (forsigtigt).
            n = c.execute("SELECT COUNT(*) FROM bank_entries WHERE kind='refund' AND ref=?", (o["id"],)).fetchone()[0]
            self._bank(f"refund:{o['id']}:{n}", -amt, "refund", o["id"])
            self._post(f"refund:{o['id']}:{n}", [("revenue", amt - vat), ("vat_payable", vat), ("bank", -amt)], o["id"])
        else:
            self._post(f"refund:{o['id']}:{o['refunded_ore']}", [("revenue", amt - vat), ("vat_payable", vat), ("receivable_psp", -amt)], o["id"])
        return {"refunded_ore": amt}

    TRADER_INFO = ("company_name", "company_cvr", "company_postal_address", "company_email")

    def _do_publish_listing(self, who, a):
        c = self.con
        p = c.execute("SELECT status, personal FROM products WHERE id=?", (_str(a, "product_id"),)).fetchone()
        if not p or p[0] != "approved":
            raise Denied("product")
        # GPSR + forbrugeraftaleloven § 8: sælgerens navn, CVR, postadresse og e-mail skal stå på tilbuddet.
        missing = [k for k in self.TRADER_INFO if not setting(c, k)]
        if missing:
            raise Denied("trader_info", "mangler " + ",".join(missing))
        channel, text = _str(a, "channel"), _str(a, "text", 5000)
        price = _int(a, "price_ore", 1, 10_000_000)
        # FAL § 20 a (LOV 723/2025, fra 19-06-2026): synlig "Fortryd aftale"-funktion med kvittering straks.
        # Kanalen skal have godkendt evidens (Legal registrerer, QA godkender), før varer med fortrydelsesret sælges.
        if not p[1] and self._current_evidence("channel", channel, ("withdrawal_function",)):
            raise Denied("withdrawal_function", "kanalen mangler godkendt fortrydelsesfunktion (FAL § 20 a)")
        before_ok = False
        if "before_price_ore" in a:
            before = _int(a, "before_price_ore", 1, 10_000_000)
            cutoff = now() - 30 * 86400
            hist = c.execute("SELECT MIN(price_ore), MIN(created_at) FROM price_history WHERE product_id=? AND channel=? AND created_at>=?",
                             (a["product_id"], channel, cutoff)).fetchone()
            older = c.execute("SELECT 1 FROM price_history WHERE product_id=? AND channel=? AND created_at<?",
                              (a["product_id"], channel, cutoff)).fetchone()
            # Førpris = laveste pris de seneste 30 dage, og prisen skal have eksisteret i hele perioden.
            if hist[0] is None or not older or before != hist[0] or before <= price:
                raise Denied("compliance", "price_cut_without_30_day_price")
            before_ok = True
        reviews_ok = not self._current_evidence("channel", channel, ("review_verification",))
        bad = compliance.check_marketing_text(text, personal=bool(p[1]), before_price_ok=before_ok, reviews_verified=reviews_ok)
        if bad:
            raise Denied("compliance", ";".join(bad))
        c.execute("INSERT INTO price_history (product_id, channel, price_ore, created_at) VALUES (?,?,?,?)",
                  (a["product_id"], channel, price, now()))
        return {"published": a.get("mode", "sandbox") == "live", "sandbox_only": a.get("mode", "sandbox") != "live"}

    def _do_publish_marketing(self, who, a):
        channel = _str(a, "channel")
        reviews_ok = not self._current_evidence("channel", channel, ("review_verification",))
        bad = compliance.check_marketing_text(_str(a, "text", 5000), reviews_verified=reviews_ok)
        if bad:
            raise Denied("compliance", ";".join(bad))
        return {"queued": True, "sandbox_only": a.get("mode", "sandbox") != "live"}

    def _do_record_customer_design(self, who, a):
        c = self.con
        o = c.execute("SELECT o.id, p.personal FROM orders o JOIN products p ON p.id=o.product_id WHERE o.id=?",
                      (_str(a, "order_id"),)).fetchone()
        if not o or not o["personal"]:
            raise Denied("not_found", "ordren findes ikke eller er ikke en personlig vare")
        if c.execute("SELECT 1 FROM customer_designs WHERE order_id=?", (o["id"],)).fetchone():
            raise Denied("duplicate", "design er allerede tjekket; et nyt design kræver ny ordre")
        status, reasons = compliance.check_customer_design(a)
        c.execute("INSERT INTO customer_designs (order_id, status, reasons, file_ref, checked_by, created_at) VALUES (?,?,?,?,?,?)",
                  (o["id"], status, ";".join(reasons), _str(a, "file_ref", 500), who, now()))
        return {"status": status, "reasons": reasons}

    def _do_release_held_design(self, who, a):
        r = self.con.execute("SELECT status FROM customer_designs WHERE order_id=?", (_str(a, "order_id"),)).fetchone()
        if not r or r["status"] != "held":
            raise Denied("state", "kun tilbageholdte designs kan frigives; afviste forbliver afvist")
        self.con.execute("UPDATE customer_designs SET status='approved', released_by=? WHERE order_id=?", (who, a["order_id"]))
        return {"status": "approved"}

    # ------------------------- ejerhandlinger ---------------------------
    def _do_new_agreement(self, who, a):
        _str(a, "counterparty")
        return {"recorded": True}

    def _do_paid_subscription(self, who, a):
        cat = a.get("category")
        text = json.dumps({k: v for k, v in a.items() if k != "category"}, ensure_ascii=False).lower()
        if cat not in SUBSCRIPTION_CATEGORIES or "webshop" in text or "shopify" in text:
            raise Denied("prohibited", "kun tilladte abonnementskategorier; faste webshopabonnementer er forbudt")
        amt = _int(a, "amount_ore", 0)
        if amt > available_funds(self.con):
            raise Denied("insufficient_funds", "abonnementet kan ikke betales af disponible midler")
        return {"recorded": True}

    def _do_private_payout(self, who, a):
        amt = _int(a, "amount_ore", 1)
        if available_funds(self.con) < amt:
            raise Denied("insufficient_funds")
        self._bank(_str(a, "id"), -amt, "private_payout", "owner")
        return {"paid_ore": amt}
