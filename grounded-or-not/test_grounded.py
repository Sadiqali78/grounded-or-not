import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from grounded import check


ROOT = Path(__file__).resolve().parent


class GroundedTests(unittest.TestCase):
    def test_all_three_examples(self):
        examples = json.loads((ROOT / "examples.json").read_text(encoding="utf-8"))
        for example in examples:
            with self.subTest(example=example["name"]):
                verdicts = check(example["reference"], example["answer"])
                self.assertEqual([item.status for item in verdicts], example["expected"])
                for item in verdicts:
                    if item.status == "supported":
                        self.assertIsNotNone(item.evidence)
                        self.assertIn(item.evidence, example["reference"])
                    else:
                        self.assertIsNone(item.evidence)

    def test_cli_preserves_conditions_and_negation(self):
        reference = (
            "Members qualify for a refund if the seal is intact. "
            "Return shipping is not free. The replacement fee is $2.50."
        )
        answer = (
            "1. Members qualify for a refund.\n"
            "2. Return shipping is free.\n"
            "3. THE REPLACEMENT FEE IS  $2.50.\n"
        )
        with TemporaryDirectory() as temporary:
            policy_path = Path(temporary) / "policy.txt"
            answer_path = Path(temporary) / "answer.txt"
            policy_path.write_text(reference, encoding="utf-8")
            answer_path.write_text(answer, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "grounded.py"), str(policy_path), str(answer_path)],
                check=True,
                capture_output=True,
                text=True,
            )

        self.assertEqual(
            json.loads(result.stdout),
            [
                {"claim": "Members qualify for a refund.", "status": "unsupported", "evidence": None},
                {"claim": "Return shipping is free.", "status": "unsupported", "evidence": None},
                {
                    "claim": "THE REPLACEMENT FEE IS  $2.50.",
                    "status": "supported",
                    "evidence": "The replacement fee is $2.50.",
                },
            ],
        )


if __name__ == "__main__":
    unittest.main()
