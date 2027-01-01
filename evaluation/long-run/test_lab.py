import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import lab
import native
import report
import runtimes
import workload as w


class LabTests(unittest.TestCase):
    def test_pilot_records(self):
        pilot = json.loads(Path(__file__).with_name("pilot-v1.json").read_text())
        cells = {(r["host"], r["case"], r["arm"]) for r in pilot["trials"]}
        self.assertEqual(len(pilot["trials"]), 24)
        self.assertEqual(
            cells,
            {
                (h, c, a)
                for h in ("claude", "codex", "hermes", "antigravity")
                for c in ("ambiguous", "ready", "reports")
                for a in ("raw", "skill")
            },
        )
        for row in pilot["trials"]:
            self.assertEqual(
                set(row), {"host", "case", "arm", "prompt_sha256", "seconds", "result"}
            )
            grade = row["result"]
            if row["case"] == "reports":
                self.assertEqual(
                    (grade["passed"], grade["correct"], grade["fixtures"]),
                    (True, 5, 51),
                )
            else:
                self.assertEqual(grade["screen"], row["arm"] == "skill")
        self.assertEqual(
            pilot["hermes_manual_goal"]["blocks"][0]["lost_contract_chars"], 312
        )

    def test_plan_never_invokes_runtime(self):
        with (
            tempfile.TemporaryDirectory() as t,
            patch.object(lab, "RUNS", Path(t)),
            patch.object(lab, "version", return_value="offline"),
            patch.object(lab, "invoke") as call,
            patch("sys.argv", ["lab.py", "--hosts", "codex", "--cases", "ambiguous"]),
        ):
            import os

            old = os.umask(0o077)
            try:
                lab.main()
            finally:
                os.umask(old)
            call.assert_not_called()
            plan = json.loads(next(Path(t).glob("*/manifest.json")).read_text())
            self.assertEqual(len(plan["trials"]), 2)

    def test_hermes_judge_budget(self):
        from compatibility import hermes_audit

        prompt = native.native_prompt("hermes", "skill")
        good = hermes_audit(prompt)
        if good["compatible"] is None:
            self.skipTest("Hermes parser unavailable")
        self.assertTrue(good["compatible"])
        bad = hermes_audit(prompt + "\nverify: " + "x" * 2500)
        self.assertFalse(bad["compatible"])
        self.assertGreater(bad["blocks"][0]["lost_contract_chars"], 0)

    def test_blocked_design(self):
        rows = lab.schedule(["reports", "ambiguous"], list(runtimes.BINS), 4, 1)
        self.assertEqual(len(rows), 64)
        self.assertEqual(len(set(r["id"] for r in rows)), 64)
        for h in runtimes.BINS:
            for case in ("reports", "ambiguous"):
                block = [r for r in rows if r["host"] == h and r["case"] == case]
                self.assertEqual(sum(r["arm"] == "raw" for r in block[::2]), 2)
                self.assertTrue(
                    all(
                        a["seed"] == b["seed"]
                        for a, b in zip(block[::2], block[1::2], strict=True)
                    )
                )

    def test_runtime_protocols(self):
        examples = {
            "claude": [{"type": "result", "result": "ok"}],
            "antigravity": [{"response": "ok"}],
            "hermes": [
                {"type": "text", "text": "ignore"},
                {"type": "result", "text": "ok"},
            ],
            "codex": [
                {
                    "type": "item.completed",
                    "item": {"type": "agent_message", "text": "ok"},
                },
                {"type": "turn.completed", "usage": {}},
            ],
        }
        for h, x in examples.items():
            self.assertEqual(
                runtimes.decode(h, "\n".join(map(json.dumps, x)))["answer"], "ok"
            )
            with self.assertRaises(ValueError):
                runtimes.decode(h, '{"type":"error","result":"bad"}')

    def test_sql(self):
        for day in [18, 19, 20, 21, 22]:
            valid = {
                k: native.PREFIX + q.replace("20", str(day))
                for k, q in native.QUERIES.items()
            }
            self.assertTrue(w.score(json.dumps(valid), w.SPECS, 843, day)["passed"])

    def test_reject_writes_and_wrong_answers(self):
        for sql in [
            "SELECT id,0 FROM accounts",
            "DELETE FROM accounts",
            "SELECT load_extension('x')",
            "SELECT 1;SELECT 2",
            "SELECT randomblob(9999999999)",
            "SELECT * FROM sqlite_master",
            "WITH x AS (SELECT 1) DELETE FROM accounts",
        ]:
            self.assertIs(
                w.score(json.dumps({"A1": sql}), ["A1"], 4, 20)["passed"], False
            )
        self.assertFalse(
            w.score('{"A1":"SELECT 1","A1":"SELECT 2"}', ["A1"], 32, 20)["passed"]
        )

    def test_native_handoff(self):
        with (
            tempfile.TemporaryDirectory() as t,
            patch.object(native, "BASE", Path(t)),
            patch.object(native, "version", return_value="offline"),
        ):
            trial = native.stage("hermes", "skill")
            self.assertTrue((trial / "launch.txt").read_text().startswith("/goal -- "))
            self.assertEqual(native.inspect(trial, 813)["correct"], ["A1"])
            for k, q in native.QUERIES.items():
                (trial / "fixture" / (k + ".sql")).write_text(native.PREFIX + q)
            final = native.inspect(trial, 50021)
            self.assertEqual(final["correct"], list(w.SPECS))
            self.assertTrue(final["a1_preserved"])
            (trial / "finished").touch()
            native.watch(trial, 60, 10)
            self.assertTrue((trial / "observations.jsonl").exists())

    def test_summary_missing_and_ties(self):
        rows = lab.schedule(["reports"], ["claude"], 4, 813)
        for r in rows:
            r.update(
                score={
                    "raw": [False, True, True, None],
                    "skill": [True, False, True, True],
                }[r["arm"]][r["rep"]],
                seconds=3,
            )
        s = report.summarize(rows)[0]
        self.assertEqual(
            [s[k] for k in ["skill_only", "raw_only", "ties", "missing_or_invalid"]],
            [1, 1, 1, 1],
        )

    def test_resume_never_replays_reserved_call(self):
        rows = lab.schedule(["reports"], ["claude"], 1, 813)
        with tempfile.TemporaryDirectory() as t, patch.object(lab, "invoke") as invoke:
            lab.save(Path(t) / (rows[0]["id"] + ".json"), {"status": "interrupted"})
            lab.run_host(Path(t), {"trials": rows}, "claude", 123)
            invoke.assert_not_called()
