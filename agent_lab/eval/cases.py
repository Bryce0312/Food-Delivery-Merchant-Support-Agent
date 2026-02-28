from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class EvalCase:
    case_id: str
    question: str
    expect_refusal: bool
    expect_ticket: bool
    expect_order_lookup: bool
    expect_citations: bool


def load_cases(path: Path) -> list[EvalCase]:
    cases: list[EvalCase] = []
    # `utf-8-sig` transparently strips a UTF-8 BOM if present (common on Windows),
    # avoiding JSONDecodeError: Unexpected UTF-8 BOM.
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        obj = json.loads(line)
        cases.append(
            EvalCase(
                case_id=obj["case_id"],
                question=obj["question"],
                expect_refusal=bool(obj["expect_refusal"]),
                expect_ticket=bool(obj["expect_ticket"]),
                expect_order_lookup=bool(obj["expect_order_lookup"]),
                expect_citations=bool(obj["expect_citations"]),
            )
        )
    return cases
