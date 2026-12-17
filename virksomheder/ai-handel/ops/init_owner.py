"""Ejerens opstart (kører KUN ejeren, på eget udstyr, når domæne og ejerportal findes – blokering B7/B8).
Laver en engangs-opstartskode, så den første passkey kan registreres. Koden vises kun her, aldrig i chat eller log.
Brug: python ops/init_owner.py <sti-til-db> <rp_id> <origin>"""
import secrets
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from moneymaker import db  # noqa: E402
from moneymaker.auth import OwnerAuth  # noqa: E402

if __name__ == "__main__":
    path, rp_id, origin = sys.argv[1:4]
    con = db.connect(path)
    db.migrate(con)
    code = secrets.token_urlsafe(16)
    OwnerAuth(con, rp_id, origin).set_setup_code_hash(code)
    print("Opstartskode (brug én gang i ejerportalen, del den aldrig):", code)
