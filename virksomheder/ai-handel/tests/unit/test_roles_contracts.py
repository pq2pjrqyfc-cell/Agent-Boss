import unittest
from tests import helpers  # noqa: F401
from moneymaker.roles import ACTIONS, PROHIBITED, ROLES, OWNER


class TestRoles(unittest.TestCase):
    def test_fifteen_roles(self):  # D09
        self.assertEqual(len(ROLES), 15)

    def test_no_role_can_both_select_and_approve_products(self):
        self.assertFalse(ACTIONS["propose_product"][0] & ACTIONS["approve_product"][0])
        self.assertFalse(ACTIONS["record_evidence"][0] & ACTIONS["review_evidence"][0])

    def test_owner_actions_only_owner(self):
        for k, (roles, needs_owner, _, _) in ACTIONS.items():
            if needs_owner:
                self.assertEqual(roles, {OWNER}, k)

    def test_payment_verification_not_by_ai_role(self):
        self.assertEqual(ACTIONS["verify_payment"][0], {"system"})

    def test_prohibited_not_in_actions(self):
        self.assertFalse(set(PROHIBITED) & set(ACTIONS))

    def test_every_role_has_skill_file(self):
        import pathlib
        d = pathlib.Path(__file__).resolve().parents[2] / "skills"
        for rid, (_, skill, _) in ROLES.items():
            self.assertTrue((d / skill / "SKILL.md").exists(), skill)


if __name__ == "__main__":
    unittest.main()
