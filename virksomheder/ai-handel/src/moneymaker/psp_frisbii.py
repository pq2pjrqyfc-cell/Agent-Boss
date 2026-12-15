"""Flatpay Online / Frisbii: modtag betalingsbeskeder (webhooks) sikkert.

Efter Frisbiis dokumentation (docs.frisbii.com/reference/intro_webhooks, læst 15-12-2026):
- signature = hex(HMAC-SHA256(webhook_secret, timestamp + id)). Den dækker KUN id og tidspunkt.
- Gentagelser sendes med samme signatur i op til 3 dage; ved skift af nøgle kan den gamle bruges i 3 dage.
- Beskeder kan komme flere gange, så id gemmes og dubletter besvares med 200.

Derfor stoler vi aldrig på indholdet: efter tjek af signaturen slår vi betalingen op via API
(GET /v1/charge/{handle}) og bruger KUN opslagets tilstand, beløb og valuta.
"""
import base64, hashlib, hmac, json, time, urllib.request

MAX_AGE_S = 4 * 86400   # gentagelser i op til 3 dage + margen
PAID_STATES = {"settled"}


class WebhookRejected(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def signature(secret: str, timestamp: str, wid: str) -> str:
    return hmac.new(secret.encode(), (timestamp + wid).encode(), hashlib.sha256).hexdigest()


def verify_signature(payload: dict, secrets: list) -> bool:
    ts, wid, sig = payload.get("timestamp"), payload.get("id"), payload.get("signature")
    if not all(isinstance(x, str) and x for x in (ts, wid, sig)) or not secrets:
        return False
    return any(hmac.compare_digest(signature(s, ts, wid), sig.lower()) for s in secrets if s)


def _parse_ts(ts: str) -> float:
    from datetime import datetime
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()


class FrisbiiClient:
    """Rigtig klient. Kræver ejerens private API-nøgle (fra Flatpay/Frisbii). Bruges ikke i tests."""
    is_mock = False
    BASE = "https://api.frisbii.com/v1"

    def __init__(self, private_key: str):
        self._auth = "Basic " + base64.b64encode((private_key + ":").encode()).decode()

    def get_charge(self, handle: str) -> dict:
        req = urllib.request.Request(f"{self.BASE}/charge/{urllib.request.quote(handle, safe='')}",
                                     headers={"Authorization": self._auth, "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read())


def handle_webhook(gw, system_token, payload: dict, secrets: list, client, seen: set, fee_bps: int, now=None):
    """Behandl én webhook. Returnerer status-streng; kaster WebhookRejected ved alt mistænkeligt.

    seen: gemte webhook-id'er (i drift: en DB-tabel). fee_bps: PSP-gebyr fra ejerens aftale (fx 99 = 0,99 %).
    """
    now = time.time() if now is None else now
    if not isinstance(payload, dict) or not verify_signature(payload, secrets):
        raise WebhookRejected("signature")
    try:
        age = now - _parse_ts(payload["timestamp"])
    except (ValueError, TypeError):
        raise WebhookRejected("timestamp")
    if age > MAX_AGE_S or age < -300:
        raise WebhookRejected("stale")
    if payload["id"] in seen:
        return "duplicate"
    if payload.get("event_type") != "invoice_settled":
        seen.add(payload["id"])
        return "ignored"
    handle = payload.get("invoice")
    if not isinstance(handle, str) or not handle:
        raise WebhookRejected("schema")
    charge = client.get_charge(handle)          # sandheden kommer fra opslaget, ikke fra beskeden
    if charge.get("state") not in PAID_STATES:
        raise WebhookRejected("not_settled")
    if charge.get("currency") != "DKK":
        raise WebhookRejected("currency")
    amount = charge.get("amount")
    if type(amount) is not int or amount <= 0:
        raise WebhookRejected("amount")
    fee = -(-amount * fee_bps // 10000)
    gw.submit(system_token, {"kind": "verify_payment", "order_id": handle, "amount_ore": amount,
                             "fee_ore": fee, "payment_ref": "frisbii:" + handle})
    seen.add(payload["id"])
    return "verified"
