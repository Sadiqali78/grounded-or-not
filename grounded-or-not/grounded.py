"""Check whether an answer repeats complete statements from a policy."""

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal


CLAIM_BOUNDARY = re.compile(r"(?<=[.!?])\s+|;")
BULLET_PREFIX = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s+")


@dataclass(frozen=True)
class Verdict:
    claim: str
    status: Literal["supported", "unsupported"]
    evidence: str | None


def split_claims(text: str) -> list[str]:
    """Treat each sentence, bullet, line, or semicolon section as a claim."""
    claims = []
    for line in text.splitlines():
        line = BULLET_PREFIX.sub("", line)
        for part in CLAIM_BOUNDARY.split(line):
            claim = part.strip()
            if any(character.isalnum() for character in claim):
                claims.append(claim)
    return claims


def normalize(statement: str) -> str:
    """Ignore casing, repeated whitespace, and a final period."""
    return " ".join(statement.casefold().split()).removesuffix(".")


def check(reference: str, answer: str) -> list[Verdict]:
    """Return verdicts in answer order, with policy text for supported claims."""
    evidence_by_statement = {}
    for statement in split_claims(reference):
        evidence_by_statement.setdefault(normalize(statement), statement)

    verdicts = []
    for claim in split_claims(answer):
        evidence = evidence_by_statement.get(normalize(claim))
        status = "supported" if evidence is not None else "unsupported"
        verdicts.append(Verdict(claim, status, evidence))
    return verdicts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", nargs="?", type=Path, help="UTF-8 policy file")
    parser.add_argument("answer", nargs="?", type=Path, help="UTF-8 answer file")
    parser.add_argument("--demo", action="store_true", help="Run the three examples")
    args = parser.parse_args()

    try:
        if args.demo and args.reference is None and args.answer is None:
            examples_path = Path(__file__).with_name("examples.json")
            examples = json.loads(examples_path.read_text(encoding="utf-8"))
            output = {
                example["name"]: [
                    asdict(verdict)
                    for verdict in check(example["reference"], example["answer"])
                ]
                for example in examples
            }
        elif not args.demo and args.reference is not None and args.answer is not None:
            reference = args.reference.read_text(encoding="utf-8-sig")
            answer = args.answer.read_text(encoding="utf-8-sig")
            output = [asdict(verdict) for verdict in check(reference, answer)]
        else:
            parser.error("pass two file paths or use --demo")
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
