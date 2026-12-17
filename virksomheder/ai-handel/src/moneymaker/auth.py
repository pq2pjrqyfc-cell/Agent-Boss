"""Ejerverificering med WebAuthn/passkeys (D21, P02).

Identitet kontrolleres her, uden for AI-modellen. En chatbesked, en prompt eller en agent
kan aldrig skabe en ejergodkendelse: den kræver en gyldig passkey-signatur over en
engangs-challenge, der er bundet til netop den handling (hash), origin, RP ID og udløb.
Kryptografien udføres af biblioteket py_webauthn (Duo Labs), ikke af egen kode.
"""
import base64
import hashlib
import hmac
import json
import os

from webauthn import (generate_authentication_options, generate_registration_options,
                      options_to_json, verify_authentication_response, verify_registration_response)
from webauthn.helpers.structs import (AuthenticatorSelectionCriteria, PublicKeyCredentialDescriptor,
                                      ResidentKeyRequirement, UserVerificationRequirement)

from . import audit
from .db import now, tx

CHALLENGE_TTL = 120     # sekunder
GRANT_TTL = 300         # sekunder


class AuthError(Exception):
    pass


def canonical_hash(action: dict) -> str:
    return hashlib.sha256(json.dumps(action, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def _b64d(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def _challenge_from(credential: dict) -> bytes:
    try:
        cdj = json.loads(_b64d(credential["response"]["clientDataJSON"]))
        return _b64d(cdj["challenge"])
    except Exception as e:  # forkert format = afvis
        raise AuthError("ugyldig credential") from e


class OwnerAuth:
    def __init__(self, con, rp_id: str, origin: str, owner_id: str = "owner"):
        self.con, self.rp_id, self.origin, self.owner_id = con, rp_id, origin, owner_id

    # --- Opstart: første passkey kræver en engangskode, som ejeren selv laver lokalt (ops/init_owner.py) ---
    def set_setup_code_hash(self, code: str) -> None:
        with tx(self.con):
            if self.con.execute("SELECT 1 FROM owner_credentials").fetchone():
                raise AuthError("ejer findes allerede")
            self.con.execute("INSERT OR REPLACE INTO settings VALUES ('owner_setup_code_hash', ?)",
                             (hashlib.sha256(code.encode()).hexdigest(),))
            self.con.execute("INSERT OR IGNORE INTO principals (id, kind, role) VALUES (?, 'owner', 'owner')", (self.owner_id,))
            audit.append(self.con, "system", "owner_setup_code", "created", {})

    def registration_options(self) -> str:
        ch = os.urandom(32)
        opts = generate_registration_options(
            rp_id=self.rp_id, rp_name="Money Maker", user_id=self.owner_id.encode(), user_name=self.owner_id,
            challenge=ch, authenticator_selection=AuthenticatorSelectionCriteria(
                resident_key=ResidentKeyRequirement.PREFERRED, user_verification=UserVerificationRequirement.REQUIRED))
        with tx(self.con):
            self.con.execute("INSERT INTO owner_challenges (challenge, purpose, expires_at) VALUES (?, 'register', ?)",
                             (ch, now() + CHALLENGE_TTL))
        return options_to_json(opts)

    def _deny(self, action: str, reason: str, credential=None) -> None:
        """Afvisninger logges i en separat transaktion (så de ikke rulles tilbage), og
        challengen brændes, så et fejlet forsøg ikke kan genbruges."""
        with tx(self.con):
            if credential is not None:
                try:
                    self.con.execute("UPDATE owner_challenges SET used_at=? WHERE challenge=? AND used_at IS NULL",
                                     (now(), _challenge_from(credential)))
                except AuthError:
                    pass
            audit.append(self.con, "unknown", action, "denied", {"reason": reason})

    def register(self, credential: dict, setup_code: str) -> None:
        try:
            self._register(credential, setup_code)
        except AuthError as e:
            self._deny("owner_register", str(e), credential)
            self._count_setup_failure()
            raise
        except Exception as e:
            self._deny("owner_register", type(e).__name__, credential)
            raise AuthError("registrering afvist") from e

    MAX_SETUP_FAILURES = 5

    def _count_setup_failure(self) -> None:
        """Efter 5 fejlede forsøg slettes opstartskoden; ejeren må lave en ny lokalt."""
        with tx(self.con):
            n = int((self.con.execute("SELECT value FROM settings WHERE key='owner_setup_failures'").fetchone() or ["0"])[0]) + 1
            self.con.execute("INSERT OR REPLACE INTO settings VALUES ('owner_setup_failures', ?)", (str(n),))
            if n >= self.MAX_SETUP_FAILURES:
                self.con.execute("DELETE FROM settings WHERE key='owner_setup_code_hash'")
                audit.append(self.con, "system", "owner_setup_code", "revoked", {"failures": n})

    def _register(self, credential: dict, setup_code: str) -> None:
        with tx(self.con):
            if self.con.execute("SELECT 1 FROM owner_credentials").fetchone():
                raise AuthError("flere passkeys kræver ejergodkendelse via handlingen add_owner_credential")
            row = self.con.execute("SELECT value FROM settings WHERE key='owner_setup_code_hash'").fetchone()
            if not row or not hmac.compare_digest(row[0], hashlib.sha256(setup_code.encode()).hexdigest()):
                raise AuthError("forkert opstartskode")
            ch = self._take_challenge(credential, "register", None)
            v = verify_registration_response(credential=credential, expected_challenge=ch, expected_rp_id=self.rp_id,
                                             expected_origin=self.origin, require_user_verification=True)
            self.con.execute("INSERT INTO owner_credentials VALUES (?,?,?,?,?)",
                             (v.credential_id, self.owner_id, v.credential_public_key, v.sign_count, now()))
            self.con.execute("DELETE FROM settings WHERE key IN ('owner_setup_code_hash','owner_setup_failures')")  # engangskode
            audit.append(self.con, self.owner_id, "owner_register", "allowed", {})

    # --- Godkendelse af én bestemt handling ---
    def action_options(self, action: dict) -> str:
        creds = [PublicKeyCredentialDescriptor(id=r[0]) for r in self.con.execute("SELECT credential_id FROM owner_credentials")]
        if not creds:
            raise AuthError("ingen ejer-passkey registreret")
        ch = os.urandom(32)
        opts = generate_authentication_options(rp_id=self.rp_id, challenge=ch, allow_credentials=creds,
                                               user_verification=UserVerificationRequirement.REQUIRED)
        with tx(self.con):
            self.con.execute("INSERT INTO owner_challenges (challenge, purpose, action_hash, expires_at) VALUES (?, 'action', ?, ?)",
                             (ch, canonical_hash(action), now() + CHALLENGE_TTL))
        return options_to_json(opts)

    def verify_action(self, credential: dict, action: dict) -> None:
        try:
            self._verify_action(credential, action)
        except AuthError as e:
            self._deny("owner_verify", str(e), credential)
            raise

    def _verify_action(self, credential: dict, action: dict) -> None:
        ah = canonical_hash(action)
        with tx(self.con):
            ch = self._take_challenge(credential, "action", ah)
            cred_id = _b64d(credential.get("rawId") or credential.get("id", ""))
            row = self.con.execute("SELECT * FROM owner_credentials WHERE credential_id=?", (cred_id,)).fetchone()
            if not row:
                raise AuthError("ukendt passkey")
            try:
                v = verify_authentication_response(credential=credential, expected_challenge=ch, expected_rp_id=self.rp_id,
                                                   expected_origin=self.origin, credential_public_key=row["public_key"],
                                                   credential_current_sign_count=row["sign_count"], require_user_verification=True)
            except Exception as e:
                raise AuthError(f"signatur afvist ({type(e).__name__})") from e
            self.con.execute("UPDATE owner_credentials SET sign_count=? WHERE credential_id=?", (v.new_sign_count, cred_id))
            self.con.execute("INSERT INTO owner_grants (action_hash, owner_id, credential_id, verified_at, expires_at) VALUES (?,?,?,?,?)",
                             (ah, row["owner_id"], cred_id, now(), now() + GRANT_TTL))
            audit.append(self.con, row["owner_id"], "owner_verify", "allowed", {"action_hash": ah})

    def _take_challenge(self, credential, purpose, action_hash) -> bytes:
        ch = _challenge_from(credential)
        r = self.con.execute("SELECT * FROM owner_challenges WHERE challenge=?", (ch,)).fetchone()
        if (not r or r["purpose"] != purpose or r["used_at"] is not None or r["expires_at"] < now()
                or (action_hash is not None and r["action_hash"] != action_hash)):
            raise AuthError("challenge ugyldig, brugt, udløbet eller hører til en anden handling")
        self.con.execute("UPDATE owner_challenges SET used_at=? WHERE challenge=?", (now(), ch))
        return ch


def consume_grant(con, action: dict) -> str:
    """Forbruger én gyldig ejergodkendelse for præcis denne handling. Kaldes i gatewayens transaktion."""
    ah = canonical_hash(action)
    r = con.execute("SELECT id, owner_id FROM owner_grants WHERE action_hash=? AND consumed_at IS NULL AND expires_at>=? ORDER BY id LIMIT 1",
                    (ah, now())).fetchone()
    if not r:
        raise AuthError("ingen gyldig ejergodkendelse for denne præcise handling")
    con.execute("UPDATE owner_grants SET consumed_at=? WHERE id=?", (now(), r["id"]))
    return r["owner_id"]
