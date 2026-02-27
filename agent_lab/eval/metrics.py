from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EvalMetrics:
    total: int
    success_rate: float
    refusal_accuracy: float
    ticket_accuracy: float
    order_lookup_accuracy: float
    citation_coverage: float

