"""Adaptere til leverandør/betaling/kanal. I denne version findes KUN mocks (is_mock=True).
En mock kan aldrig bruges til livekøb: gatewayen afviser live-mode for adaptere med is_mock (P10)."""
import random


class SupplierTimeout(Exception):
    pass


class MockSupplier:
    is_mock = True
    scoped_credentials = False

    def __init__(self, seed=0, timeout_rate=0.0, reject_rate=0.0, lost_rate=0.0):
        self.rng = random.Random(seed)
        self.timeout_rate, self.reject_rate, self.lost_rate = timeout_rate, reject_rate, lost_rate
        self.received = {}   # idempotency_key -> external ref (leverandørens side)
        self.calls = 0

    def place_order(self, idempotency_key, payload):
        self.calls += 1
        if idempotency_key in self.received:          # leverandøren dedupliker på nøglen
            return "confirmed", self.received[idempotency_key]
        r = self.rng.random()
        if r < self.reject_rate:
            return "rejected", None
        ref = f"SUP-{len(self.received)+1:05d}"
        if r < self.reject_rate + self.timeout_rate:
            # ordren nåede frem, men svaret gik tabt (det farlige tilfælde)
            self.received[idempotency_key] = ref
            raise SupplierTimeout()
        if r < self.reject_rate + self.timeout_rate + self.lost_rate:
            raise SupplierTimeout()                    # ordren nåede ikke frem
        self.received[idempotency_key] = ref
        return "confirmed", ref

    def lookup(self, idempotency_key):
        return self.received.get(idempotency_key)


def run_outbox(gw, worker_token, supplier, max_attempts=3):
    from .gateway import Denied
    def submit(action):
        try:
            gw.submit(worker_token, action)
        except Denied:
            pass  # afvisningen er logget; én fejl må ikke stoppe resten af køen
    _run(gw, submit, supplier, max_attempts)


def _run(gw, submit, supplier, max_attempts):
    """Udfører ventende leverandørbestillinger. Ukendt resultat afstemmes via lookup før retry (P07)."""
    from .gateway import Denied, setting
    con = gw.con
    rows = con.execute("SELECT * FROM outbox WHERE status IN ('pending','uncertain') AND kind='supplier_order'").fetchall()
    for ob in rows:
        key = ob["idempotency_key"]
        # P10: mock kun til sandbox; live kræver fasegates og verificeret liveadapter.
        if ob["mode"] == "live":
            try:
                gw.require_live("place_supplier_order", adapter=supplier)  # den adapter der faktisk bruges
            except Denied:
                continue
        elif getattr(supplier, "is_mock", None) is not True:
            continue  # fail closed: sandbox-ordrer kun til adaptere, der udtrykkeligt er mocks
        stopped = setting(con, "emergency_stop") == "1"
        if ob["status"] == "uncertain":
            ref = supplier.lookup(key)
            if ref:
                submit({"kind": "record_supplier_result", "idempotency_key": key, "result": "confirmed", "external_ref": ref})
                continue
            if ob["attempts"] >= max_attempts:
                submit({"kind": "record_supplier_result", "idempotency_key": key, "result": "rejected"})
                continue
        if stopped:  # P08: ingen nye leverandørkald under nødstop (afstemning ovenfor er tilladt)
            continue
        try:
            res, ref = supplier.place_order(key, ob["payload"])
        except SupplierTimeout:
            submit({"kind": "record_supplier_result", "idempotency_key": key, "result": "uncertain"})
            continue
        submit({"kind": "record_supplier_result", "idempotency_key": key, "result": res, "external_ref": ref})
