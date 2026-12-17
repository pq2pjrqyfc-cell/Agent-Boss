"""Testhjælpere: frisk database, roller, og en SOFTWARE-passkey, der kun findes i tests.
Softwarenøglen er IKKE ejerens rigtige passkey; den beviser blot at servervalideringen virker."""
import base64
import hashlib
import json
import os
import sys
import tempfile
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

import cbor2  # noqa: E402
from cryptography.hazmat.primitives import hashes  # noqa: E402
from cryptography.hazmat.primitives.asymmetric import ec  # noqa: E402

from moneymaker import db, gateway  # noqa: E402
from moneymaker.auth import OwnerAuth  # noqa: E402
from moneymaker.db import now  # noqa: E402
from moneymaker.roles import ROLES  # noqa: E402

RP_ID = "control.moneymaker.test"
ORIGIN = "https://control.moneymaker.test"


def b64u(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def b64d(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


class SoftPasskey:
    def __init__(self, rp_id=RP_ID, origin=ORIGIN):
        self.key = ec.generate_private_key(ec.SECP256R1())
        self.cred_id = os.urandom(16)
        self.rp_id, self.origin, self.count = rp_id, origin, 0

    def _cose(self):
        n = self.key.public_key().public_numbers()
        return cbor2.dumps({1: 2, 3: -7, -1: 1, -2: n.x.to_bytes(32, "big"), -3: n.y.to_bytes(32, "big")})

    def _cdj(self, typ, challenge, origin=None):
        return json.dumps({"type": typ, "challenge": b64u(challenge), "origin": origin or self.origin, "crossOrigin": False}).encode()

    def create(self, options_json, origin=None, uv=True):
        o = json.loads(options_json)
        cdj = self._cdj("webauthn.create", b64d(o["challenge"]), origin)
        flags = 0x41 | (0x04 if uv else 0)
        ad = hashlib.sha256(self.rp_id.encode()).digest() + bytes([flags]) + self.count.to_bytes(4, "big") \
            + bytes(16) + len(self.cred_id).to_bytes(2, "big") + self.cred_id + self._cose()
        att = cbor2.dumps({"fmt": "none", "attStmt": {}, "authData": ad})
        return {"id": b64u(self.cred_id), "rawId": b64u(self.cred_id), "type": "public-key",
                "response": {"clientDataJSON": b64u(cdj), "attestationObject": b64u(att)}}

    def get(self, options_json, origin=None, uv=True, rp_id=None):
        o = json.loads(options_json)
        self.count += 1
        cdj = self._cdj("webauthn.get", b64d(o["challenge"]), origin)
        flags = 0x01 | (0x04 if uv else 0)
        ad = hashlib.sha256((rp_id or self.rp_id).encode()).digest() + bytes([flags]) + self.count.to_bytes(4, "big")
        sig = self.key.sign(ad + hashlib.sha256(cdj).digest(), ec.ECDSA(hashes.SHA256()))
        return {"id": b64u(self.cred_id), "rawId": b64u(self.cred_id), "type": "public-key",
                "response": {"clientDataJSON": b64u(cdj), "authenticatorData": b64u(ad), "signature": b64u(sig)}}


class World:
    """En komplet sandkasse-virksomhed: database, gateway, tokens for alle roller, ejer-passkey."""

    def __init__(self, path=None, start_capital=65000 + 10000, reserve=10000):
        self.tmp = tempfile.mkdtemp()
        self.path = path or os.path.join(self.tmp, "mm.db")
        self.con = db.connect(self.path)
        db.migrate(self.con)
        self.gw = gateway.Gateway(self.con)
        self.tok = {r: gateway.issue_agent_token(self.con, f"{r}-1", r) for r in ROLES}
        self.tok["qa2"] = gateway.issue_agent_token(self.con, "quality_assurance-2", "quality_assurance")
        self.tok["system"] = gateway.issue_agent_token(self.con, "psp-webhook", "system")
        self.tok["boss"] = gateway.issue_agent_token(self.con, "boss-1", "boss")
        with db.tx(self.con):
            self.con.execute("INSERT OR REPLACE INTO settings VALUES ('safety_reserve_ore', ?)", (str(reserve),))
        self.auth = OwnerAuth(self.con, RP_ID, ORIGIN)
        self.passkey = SoftPasskey()
        self.auth.set_setup_code_hash("test-setup-code")
        self.auth.register(self.passkey.create(self.auth.registration_options()), "test-setup-code")
        if start_capital:
            self.owner({"kind": "owner_capital", "id": "cap-1", "amount_ore": start_capital, "ref": "bank-ref"})
            # Bankfeedet (system) bekræfter indbetalingen
            self.s("system", {"kind": "reconcile_owner_capital", "id": "cap-1", "amount_ore": start_capital})

    def owner(self, action):
        self.auth.verify_action(self.passkey.get(self.auth.action_options(action)), action)
        return self.gw.submit(None, action)

    def s(self, role, action):
        return self.gw.submit(self.tok[role], action)

    def evidence(self, eid, stype, sid, kind, valid=86400 * 30, value=None):
        a = {"kind": "record_evidence", "id": eid, "subject_type": stype, "subject_id": sid,
             "evidence_kind": kind, "source_url": "https://example.org/kilde", "valid_until": now() + valid}
        if value is not None:
            a["value_int"] = value
        self.s("legal_compliance", a)
        self.s("quality_assurance", {"kind": "review_evidence", "id": eid, "approve": True})

    def catalog(self, product="p1", supplier="s1", channel="shop", country="DK", cost=2500, ship=3900, quote_valid=3600):
        for k in ("safety", "ip", "platform_permission", "return_process"):
            self.evidence(f"ev-{product}-{k}", "product", product, k)
        for k in ("agreement", "direct_delivery", "returns"):
            self.evidence(f"ev-{supplier}-{k}", "supplier", supplier, k)
        self.evidence(f"ev-{channel}-pp", "channel", channel, "platform_permission")
        self.country(country)
        self.s("product_research", {"kind": "propose_product", "id": product, "title": "Testvare", "segment": "evergreen", "score": 95})
        self.s("quality_assurance", {"kind": "approve_product", "id": product})
        self.s("supplier_management", {"kind": "set_quote", "id": f"q-{product}", "product_id": product, "supplier_id": supplier,
                                       "cost_ore": cost, "shipping_cost_ore": ship, "valid_until": now() + quote_valid})

    def country(self, code, vat_bps=2500):
        self.evidence(f"ev-{code}-vat", "country", code, "vat", value=vat_bps)
        for k in ("consumer_law", "shipping_customs"):
            self.evidence(f"ev-{code}-{k}", "country", code, k)
        self.s("quality_assurance", {"kind": "approve_country", "code": code})

    def order(self, oid, gross=19900, fee=500, country="DK", product="p1", channel="shop", pay=True):
        """Standardordre: 199 DKK inkl. moms → moms 3980, returreserve 5 % af netto = 796, gebyr 500 (fra PSP)."""
        self.s("sales_management", {"kind": "receive_order", "id": oid, "channel_order_id": "c-" + oid, "channel": channel,
                                    "country": country, "product_id": product, "gross_ore": gross})
        if pay:
            self.s("system", {"kind": "verify_payment", "order_id": oid, "amount_ore": gross, "fee_ore": fee, "payment_ref": "pay-" + oid})
