"""Virksomhedens Boss-orkestrering (fase 4): opgavekø, delegation, retries, uafhængig QA,
gate-rapport og dagsrapport. Deterministisk kode; AI-rollerne leverer kun resultater,
som valideres her."""
import json
import uuid

from . import audit
from .db import now, tx
from .roles import ROLES

TASK_FIELDS = {"decision_ids": list, "role": str, "mode": str, "inputs": dict, "allowed_tools": list, "max_cost_ore": int}
RESULT_FIELDS = {"status": str, "findings": list, "sources": list, "uncertainty": str, "proposed_actions": list, "tests": list, "blockers": list}
ALLOWED_RESULT_STATUS = {"done", "blocked", "failed"}


class TaskError(Exception):
    pass


def _validate(obj, fields, what):
    if not isinstance(obj, dict):
        raise TaskError(f"{what}: skal være objekt")
    for k, t in fields.items():
        if k not in obj or not isinstance(obj[k], t) or (t is int and isinstance(obj[k], bool)):
            raise TaskError(f"{what}: felt {k} mangler eller har forkert type")
    extra = set(obj) - set(fields)
    if extra:
        raise TaskError(f"{what}: ukendte felter {sorted(extra)}")


class Orchestrator:
    def __init__(self, con):
        self.con = con

    def create_task(self, spec: dict) -> str:
        _validate(spec, TASK_FIELDS, "opgave")
        if spec["role"] not in ROLES:
            raise TaskError("ukendt rolle")
        if spec["mode"] != "sandbox":
            raise TaskError("kun sandbox-opgaver før fasegates er bestået")
        if spec["max_cost_ore"] < 0:
            raise TaskError("negativt budget")
        if not all(isinstance(d, str) and len(d) == 3 and d[0] == "D" and d[1:].isdigit() and 1 <= int(d[1:]) <= 25 for d in spec["decision_ids"]):
            raise TaskError("decision_ids skal være D01-D25")
        tid = str(uuid.uuid4())
        with tx(self.con):
            self.con.execute("""INSERT INTO tasks (task_id, decision_ids, role, mode, inputs, allowed_tools, max_cost_ore, status, created_at, updated_at)
                                VALUES (?,?,?,?,?,?,?, 'pending', ?, ?)""",
                             (tid, json.dumps(spec["decision_ids"]), spec["role"], spec["mode"], json.dumps(spec["inputs"]),
                              json.dumps(spec["allowed_tools"]), spec["max_cost_ore"], now(), now()))
            audit.append(self.con, "boss", "create_task", "allowed", {"task_id": tid, "role": spec["role"]})
        return tid

    def _role(self, agent_id):
        """Rollen slås op i databasen; en påstået rolle bruges aldrig (P01)."""
        r = self.con.execute("SELECT role FROM principals WHERE id=? AND active=1", (agent_id,)).fetchone()
        if not r:
            raise TaskError("ukendt agent")
        return r[0]

    def assign(self, task_id, agent_id, agent_role=None):
        with tx(self.con):
            agent_role = self._role(agent_id)
            t = self._get(task_id)
            if t["role"] != agent_role:
                raise TaskError("agentens rolle matcher ikke opgaven")
            if t["status"] not in ("pending", "retry"):
                raise TaskError("opgaven kan ikke tildeles nu")
            self.con.execute("UPDATE tasks SET assigned_to=?, status='running', attempts=attempts+1, updated_at=? WHERE task_id=?",
                             (agent_id, now(), task_id))

    def submit_result(self, task_id, agent_id, result: dict, cost_ore: int):
        with tx(self.con):
            t = self._get(task_id)
            if t["assigned_to"] != agent_id or t["status"] != "running":
                raise TaskError("kun den tildelte agent kan aflevere")
            if type(cost_ore) is not int or cost_ore < 0 or t["spent_ore"] + cost_ore > t["max_cost_ore"]:
                self.con.execute("UPDATE tasks SET status='failed', blockers=?, updated_at=? WHERE task_id=?",
                                 (json.dumps(["budget overskredet"]), now(), task_id))
                audit.append(self.con, agent_id, "task_result", "denied", {"task_id": task_id, "reason": "budget"})
                return "failed"
            try:
                _validate(result, RESULT_FIELDS, "resultat")
                if result["status"] not in ALLOWED_RESULT_STATUS:
                    raise TaskError("ugyldig status")
                tools = set(json.loads(t["allowed_tools"]))
                for pa in result["proposed_actions"]:
                    if not isinstance(pa, dict) or pa.get("tool") not in tools:
                        raise TaskError("foreslået handling bruger værktøj uden for allowlist")
            except TaskError as e:
                return self._retry_or_fail(t, str(e), cost_ore)
            if result["status"] == "failed":
                return self._retry_or_fail(t, "agent meldte fejl", cost_ore)
            st = "blocked" if result["status"] == "blocked" else "awaiting_qa"
            self.con.execute("UPDATE tasks SET status=?, result=?, spent_ore=spent_ore+?, blockers=?, updated_at=? WHERE task_id=?",
                             (st, json.dumps(result), cost_ore, json.dumps(result["blockers"]), now(), task_id))
            audit.append(self.con, agent_id, "task_result", "allowed", {"task_id": task_id, "status": st})
            return st

    def _retry_or_fail(self, t, reason, cost):
        st = "retry" if t["attempts"] < t["max_attempts"] else "escalated"
        self.con.execute("UPDATE tasks SET status=?, spent_ore=spent_ore+?, blockers=?, assigned_to=NULL, updated_at=? WHERE task_id=?",
                         (st, cost, json.dumps([reason]), now(), t["task_id"]))
        audit.append(self.con, "boss", "task_retry", st, {"task_id": t["task_id"], "reason": reason})
        return st

    def qa(self, task_id, qa_agent_id, qa_role=None, approve: bool = False, note=""):
        with tx(self.con):
            qa_role = self._role(qa_agent_id)
            t = self._get(task_id)
            if qa_role != "quality_assurance":
                raise TaskError("kun Quality Assurance må godkende")
            if t["status"] != "awaiting_qa":
                raise TaskError("opgaven venter ikke på QA")
            if qa_agent_id == t["assigned_to"]:
                raise TaskError("ingen selv-godkendelse")
            st = "done" if approve else ("retry" if t["attempts"] < t["max_attempts"] else "escalated")
            self.con.execute("UPDATE tasks SET qa_status=?, qa_by=?, status=?, updated_at=? WHERE task_id=?",
                             ("approved" if approve else "rejected", qa_agent_id, st, now(), task_id))
            audit.append(self.con, qa_agent_id, "qa", "approved" if approve else "rejected", {"task_id": task_id, "note": note})
            return st

    def _get(self, task_id):
        t = self.con.execute("SELECT * FROM tasks WHERE task_id=?", (task_id,)).fetchone()
        if not t:
            raise TaskError("ukendt opgave")
        return t

    def report(self) -> dict:
        c = self.con
        by = {r[0]: r[1] for r in c.execute("SELECT status, COUNT(*) FROM tasks GROUP BY status")}
        routine = sum(by.values())
        auto_done = c.execute("SELECT COUNT(*) FROM tasks WHERE status='done'").fetchone()[0]
        gates = {r[0]: r[1] for r in c.execute("SELECT phase, status FROM gates ORDER BY phase")}
        inc = c.execute("SELECT level, COUNT(*) FROM incidents WHERE resolved_at IS NULL GROUP BY level").fetchall()
        return {
            "tasks": by,
            "automation_rate_bps": (auto_done * 10000 // routine) if routine else None,
            "unfinished": routine - auto_done,
            "escalated": by.get("escalated", 0),
            "gates": gates,
            "open_incidents": {r[0]: r[1] for r in inc},
            "emergency_stop": (c.execute("SELECT value FROM settings WHERE key='emergency_stop'").fetchone() or ["0"])[0] == "1",
        }
