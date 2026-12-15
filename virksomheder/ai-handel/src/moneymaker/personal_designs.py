"""Kundens eget billede/tekst/logo: upload-tjek, indholdstjek, sletning og ordrebekræftelse.

Reglerne om rettigheder og varemærker ligger i compliance.check_customer_design (jura-tråden).
Her ligger det tekniske omkring det:
- validate_upload: kun JPEG/PNG, maks. størrelse, mindste opløsning. Afvises i shoppen, kunden prøver igen.
- run_moderation: kalder en indholdstjek-adapter og normaliserer svaret. Alt uventet = "uncertain"
  (fail closed): designet holdes tilbage til et menneske i stedet for at blive trykt.
- due_for_purge + purge: billedet slettes 30 dage efter levering (privatlivspolitikken), afviste designs
  efter 1 døgn, og intet slettes, mens en reklamation er åben.
- render_order_confirmation: ordrebekræftelse med betingelser, fortrydelsesoplysning og formular.
"""
import re
import struct
from pathlib import Path
from .db import now

MAX_BYTES = 20 * 1024 * 1024
DEFAULT_MIN_SHORT_SIDE_PX = 1200
RETENTION_AFTER_DELIVERY_S = 30 * 86400
REJECTED_RETENTION_S = 86400
TERMS = Path(__file__).resolve().parents[2] / "docs" / "jura" / "handelsbetingelser.md"


class UploadRejected(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def image_size(data: bytes):
    """(format, bredde, højde) for PNG/JPEG ud fra filens header; ellers UploadRejected."""
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24 and data[12:16] == b"IHDR":
        w, h = struct.unpack(">II", data[16:24])
        return "png", w, h
    if data[:3] == b"\xff\xd8\xff":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                i += 2
                continue
            seg = struct.unpack(">H", data[i + 2:i + 4])[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return "jpeg", w, h
            i += 2 + seg
        raise UploadRejected("corrupt_image")
    raise UploadRejected("file_type")


def validate_upload(data: bytes, min_short_side_px: int = DEFAULT_MIN_SHORT_SIDE_PX) -> dict:
    if not isinstance(data, (bytes, bytearray)) or not data:
        raise UploadRejected("empty")
    if len(data) > MAX_BYTES:
        raise UploadRejected("too_large")
    fmt, w, h = image_size(bytes(data))
    if w <= 0 or h <= 0 or w > 30000 or h > 30000:
        raise UploadRejected("corrupt_image")
    if min(w, h) < min_short_side_px:
        raise UploadRejected("low_resolution")
    return {"format": fmt, "width": w, "height": h}


def run_moderation(moderator, data: bytes, live: bool = False) -> dict:
    """Normaliseret indholdstjek. moderator.check(bytes) -> {"status", "logos", "persons"}.

    Fejl, timeout, mock i drift eller et svar i forkert form giver {"status": "uncertain"}: designet holdes tilbage."""
    uncertain = {"status": "uncertain", "logos": [], "persons": 0}
    if live and getattr(moderator, "is_mock", True) is not False:
        return uncertain
    try:
        r = moderator.check(bytes(data))
    except Exception:
        return uncertain
    if not isinstance(r, dict) or r.get("status") not in ("clear", "uncertain", "flagged"):
        return uncertain
    logos = r.get("logos", [])
    persons = r.get("persons", 0)
    if not isinstance(logos, list) or not all(isinstance(x, str) for x in logos):
        return uncertain
    if type(persons) is not int or persons < 0:
        return uncertain
    return {"status": r["status"], "logos": logos, "persons": persons}


def due_for_purge(con, at=None) -> list:
    """file_ref'er, der skal slettes nu."""
    at = now() if at is None else at
    rows = con.execute(
        """SELECT d.order_id, d.file_ref, d.status, d.created_at, d.complaint_hold, o.delivered_at, o.status AS ost
           FROM customer_designs d JOIN orders o ON o.id = d.order_id WHERE d.deleted_at IS NULL""").fetchall()
    out = []
    for r in rows:
        if r["complaint_hold"]:
            continue
        if r["status"] == "rejected" and at - r["created_at"] >= REJECTED_RETENTION_S:
            out.append((r["order_id"], r["file_ref"]))
        elif r["delivered_at"] is not None and at - r["delivered_at"] >= RETENTION_AFTER_DELIVERY_S:
            out.append((r["order_id"], r["file_ref"]))
        elif r["ost"] in ("refunded", "cancelled") and at - r["created_at"] >= RETENTION_AFTER_DELIVERY_S:
            out.append((r["order_id"], r["file_ref"]))
    return out


def purge(gw, system_token, store, at=None) -> dict:
    """Sletjob (system). Filen slettes først; markeringen i DB sker kun, hvis sletningen lykkedes."""
    done, failed = [], []
    for order_id, ref in due_for_purge(gw.con, at):
        try:
            store.delete(ref)
        except Exception:
            failed.append(order_id)
            continue
        gw.submit(system_token, {"kind": "mark_design_purged", "order_id": order_id})
        done.append(order_id)
    return {"deleted": done, "failed": failed}


def _terms_section(text: str, start: str, stop: str) -> str:
    i = text.index(start)
    j = text.index(stop, i) if stop in text[i:] else len(text)
    return text[i:j].strip()


def render_order_confirmation(con, order_id: str, terms_path: Path = TERMS) -> str:
    """Ordrebekræftelse på varigt medium (FAL § 17): betingelser, fortrydelsesoplysning og formular.
    Afviser, hvis sælgeroplysninger mangler, så en ufuldstændig bekræftelse aldrig sendes."""
    from .gateway import setting, Denied
    info = {k: setting(con, k) for k in ("company_name", "company_cvr", "company_postal_address", "company_email")}
    missing = [k for k, v in info.items() if not v]
    if missing:
        raise Denied("trader_info", "mangler " + ",".join(missing))
    o = con.execute("""SELECT o.id, o.gross_ore, o.vat_ore, p.title, p.personal FROM orders o
                       JOIN products p ON p.id = o.product_id WHERE o.id=?""", (order_id,)).fetchone()
    if not o:
        raise Denied("not_found")
    terms = terms_path.read_text(encoding="utf-8")
    fill = {"[VIRKSOMHEDSNAVN]": info["company_name"], "[CVR-NR.]": info["company_cvr"],
            "[POSTADRESSE]": info["company_postal_address"], "[E-MAIL]": info["company_email"]}
    for k, v in fill.items():
        terms = terms.replace(k, v)
    kr = lambda ore: f"{ore // 100},{ore % 100:02d} kr."
    if o["personal"]:
        withdrawal = ("Fortrydelsesret: Denne vare laves med dit eget motiv og har derfor ikke fortrydelsesret "
                      "(forbrugeraftaleloven § 18, stk. 2, nr. 3). Reklamationsretten på 2 år gælder stadig.")
    else:
        withdrawal = ("Fortrydelsesret: Du har 14 dages fortrydelsesret fra den dag, du modtager varen. "
                      "Brug knappen »Fortryd aftale« (se afsnit 6), formularen nederst eller skriv til os.")
    parts = [
        f"Ordrebekræftelse – ordre {o['id']}",
        f"Sælger: {info['company_name']}, CVR {info['company_cvr']}, {info['company_postal_address']}, {info['company_email']}",
        f"Vare: {o['title']}",
        f"Pris i alt inkl. moms og fragt: {kr(o['gross_ore'])} (heraf moms {kr(o['vat_ore'])})",
        withdrawal,
        "",
        "Handelsbetingelser:",
        _terms_section(terms, "## 1. Hvem sælger", "## Standardfortrydelsesformular"),
        "",
        _terms_section(terms, "## Standardfortrydelsesformular", "\n---"),
    ]
    out = "\n".join(parts)
    left = sorted(set(re.findall(r"\[[A-ZÆØÅ][^\]]*\]", out)))
    if left:   # fx [BETALINGSUDBYDER], [X–Y]: ejeren har ikke udfyldt betingelserne endnu
        raise Denied("terms_incomplete", "uudfyldte felter: " + ",".join(left))
    return out
