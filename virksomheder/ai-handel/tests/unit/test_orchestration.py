import json
import unittest
from tests.helpers import World
from moneymaker.orchestration import Orchestrator, TaskError

SPEC = {"decision_ids": ["D03", "D14"], "role": "supplier_management", "mode": "sandbox", "inputs": {"product": "p1"},
        "allowed_tools": ["web_search"], "max_cost_ore": 100}
GOOD = {"status": "done", "findings": ["x"], "sources": ["https://a"], "uncertainty": "lav",
        "proposed_actions": [{"tool": "web_search"}], "tests": [], "blockers": []}


class TestOrchestration(unittest.TestCase):
    def setUp(self):
        self.w = World(start_capital=0)
        self.o = Orchestrator(self.w.con)

    def test_happy_path_with_independent_qa(self):
        t = self.o.create_task(dict(SPEC))
        self.o.assign(t, "supplier_management-1", "supplier_management")
        self.assertEqual(self.o.submit_result(t, "supplier_management-1", GOOD, 50), "awaiting_qa")
        with self.assertRaises(TaskError):
            self.o.qa(t, "supplier_management-1", "supplier_management", True)
        self.assertEqual(self.o.qa(t, "quality_assurance-1", "quality_assurance", True), "done")
        self.assertEqual(self.o.report()["automation_rate_bps"], 10000)

    def test_live_and_bad_specs_refused(self):
        for bad in ({**SPEC, "mode": "live"}, {**SPEC, "role": "ejer"}, {**SPEC, "decision_ids": ["D26"]},
                    {**SPEC, "max_cost_ore": -1}, {**SPEC, "extra": 1}):
            with self.assertRaises(TaskError):
                self.o.create_task(bad)

    def test_wrong_role_cannot_take_task(self):
        t = self.o.create_task(dict(SPEC))
        with self.assertRaises(TaskError):
            self.o.assign(t, "finance-1", "finance")

    def test_tool_outside_allowlist_retries_then_escalates(self):
        t = self.o.create_task(dict(SPEC))
        bad = {**GOOD, "proposed_actions": [{"tool": "bank_transfer"}]}
        for i in range(3):
            self.o.assign(t, "supplier_management-1", "supplier_management")
            st = self.o.submit_result(t, "supplier_management-1", bad, 0)
        self.assertEqual(st, "escalated")
        self.assertIn("allowlist", json.loads(self.w.con.execute("SELECT blockers FROM tasks").fetchone()[0])[0])

    def test_budget(self):
        t = self.o.create_task(dict(SPEC))
        self.o.assign(t, "supplier_management-1", "supplier_management")
        self.assertEqual(self.o.submit_result(t, "supplier_management-1", GOOD, 101), "failed")

    def test_only_assigned_agent_submits(self):
        t = self.o.create_task(dict(SPEC))
        self.o.assign(t, "supplier_management-1", "supplier_management")
        with self.assertRaises(TaskError):
            self.o.submit_result(t, "intruder", GOOD, 0)

    def test_db_constraint_blocks_self_qa(self):
        import sqlite3
        t = self.o.create_task(dict(SPEC))
        self.o.assign(t, "supplier_management-1")
        with self.assertRaises(sqlite3.IntegrityError):
            self.w.con.execute("UPDATE tasks SET qa_by='supplier_management-1' WHERE task_id=?", (t,))

    def test_claimed_role_is_ignored(self):  # QA2-fund N6
        t = self.o.create_task(dict(SPEC))
        self.o.assign(t, "supplier_management-1")
        self.o.submit_result(t, "supplier_management-1", GOOD, 0)
        with self.assertRaises(TaskError):
            self.o.qa(t, "pricing-1", "quality_assurance", True)
        with self.assertRaises(TaskError):
            self.o.assign(self.o.create_task(dict(SPEC)), "finance-1", "supplier_management")


if __name__ == "__main__":
    unittest.main()
