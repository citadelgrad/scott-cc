"""Run from the skill directory with python3 -B scripts/test_render.py."""

import unittest

from render import ASSETS, read, render


class PromptTests(unittest.TestCase):
    def setUp(self):
        self.plan = read(ASSETS.parent / "references/example.json")
        self.rows = self.plan["criteria"]

    def test_same_contract_for_both_targets(self):
        self.plan["headline"] = "Add $5 credit support"
        plain = render(self.plan, "plain")
        hermes = render(self.plan, "hermes")
        self.assertTrue(hermes.startswith("/goal -- "))
        self.assertEqual(hermes.split("\n", 1)[1], plain)
        self.assertIn(self.plan["headline"], plain)
        for row in self.rows:
            for text in row["tests"].values():
                self.assertIn(text, plain)

    def test_missing_method_for_combined_risks(self):
        self.rows[0]["risks"].append("boundary")
        with self.assertRaisesRegex(ValueError, "integration"):
            render(self.plan, "plain")

    def test_substitution_must_be_explicit(self):
        row = self.rows[0]
        row["tests"] = {"unit": "Truncated fields reject without writes."}
        with self.assertRaisesRegex(ValueError, "fuzz"):
            render(self.plan, "plain")
        note = "Only fixed encodings are supported. Truncation cases leave arbitrary bytes uncovered."
        row["exceptions"] = {"fuzz": note}
        self.assertIn(note, render(self.plan, "plain"))

    def test_ambiguous_proof_rejected(self):
        self.rows.append(self.rows[0])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            render(self.plan, "plain")

    def test_no_extra_contract_lines_or_invalid_limits(self):
        for override in [
            {"scope": "Local\nboundaries: push"},
            {"gates": []},
            {"attempts": 0},
            {"reviews": -1},
            {"reviews": True},
            {"permisisons": "Local"},
        ]:
            with self.subTest(override=override), self.assertRaises(ValueError):
                render({**self.plan, **override}, "plain")

    def test_judge_limits_are_specific_to_hermes(self):
        for field in ["checkpoint", "decisions"]:
            plan = {**self.plan, field: "x" * 2501}
            self.assertIn(plan[field], render(plan, "plain"))
            with self.assertRaisesRegex(ValueError, "truncate"):
                render(plan, "hermes")


if __name__ == "__main__":
    unittest.main()
