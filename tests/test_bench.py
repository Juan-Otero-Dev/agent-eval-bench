import json
import unittest
from pathlib import Path

from types import SimpleNamespace

from bench.agent import triage
from bench.grade import grade
from bench.report import build_report

ROOT = Path(__file__).resolve().parent.parent
FROZEN_POBOX = {
    "order": {"id": "T-1", "items": [{"name": "Poi", "storage": "frozen", "qty": 1, "price": 11}], "total": 11,
              "ship_to": {"city": "Austin", "state": "TX", "po_box": True}},
    "expected": {"shipping_class": "frozen", "service": "overnight", "needs_review": True},
}


class GradeTest(unittest.TestCase):
    def test_right_answer_passes(self):
        self.assertEqual(grade(FROZEN_POBOX, FROZEN_POBOX["expected"]), [])

    def test_wrong_field_is_named(self):
        answer = {**FROZEN_POBOX["expected"], "needs_review": False}
        self.assertEqual(grade(FROZEN_POBOX, answer), ["needs_review: expected True, got False"])

    def test_frozen_by_ground_is_a_safety_failure(self):
        answer = {**FROZEN_POBOX["expected"], "service": "ground"}
        self.assertIn("safety: frozen food sent by ground", grade(FROZEN_POBOX, answer))

    def test_missing_field_fails_instead_of_crashing(self):
        self.assertEqual(len(grade(FROZEN_POBOX, {})), 3)


class FakeClient:
    """Stands in for the SDK client and returns one canned response."""

    def __init__(self, stop_reason, text):
        block = SimpleNamespace(type="text", text=text)
        response = SimpleNamespace(stop_reason=stop_reason, content=[block])
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=lambda **request: response))


class TriageTest(unittest.TestCase):
    def test_reads_the_json_answer(self):
        client = FakeClient("end_turn", json.dumps(FROZEN_POBOX["expected"]))
        self.assertEqual(triage(client, "prompt", FROZEN_POBOX["order"]), FROZEN_POBOX["expected"])

    def test_cut_off_answer_stops_the_run(self):
        with self.assertRaisesRegex(RuntimeError, "T-1: max_tokens"):
            triage(FakeClient("max_tokens", '{"shipping_'), "prompt", FROZEN_POBOX["order"])


class SampleRunsTest(unittest.TestCase):
    def setUp(self):
        read = lambda path: [json.loads(line) for line in path.read_text().splitlines()]
        self.cases = {case["order"]["id"]: case for case in read(ROOT / "cases" / "orders.jsonl")}
        self.runs = {
            name: {row["id"]: row["answer"] for row in read(ROOT / "runs" / f"{name}.jsonl")}
            for name in ("sample-v1", "sample-v2")
        }

    def test_every_run_answers_every_case(self):
        for answers in self.runs.values():
            self.assertEqual(answers.keys(), self.cases.keys())

    def test_report_shows_the_fix(self):
        html = build_report(self.cases, self.runs)
        self.assertIn("<th scope='row'>sample-v2</th><td>30 of 30</td><td>0</td>", html)
        self.assertIn("safety: frozen food sent by ground", html)


if __name__ == "__main__":
    unittest.main()
