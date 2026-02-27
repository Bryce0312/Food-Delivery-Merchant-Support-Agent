from __future__ import annotations

from pathlib import Path

from food_delivery_agent.eval.cases import load_cases
from food_delivery_agent.eval.metrics import EvalMetrics
from food_delivery_agent.support_agent.agent import SupportAgent
from food_delivery_agent.tracing.trace import TraceWriter


def run_eval(cases_path: Path, trace_dir: Path) -> EvalMetrics:
    agent = SupportAgent()
    cases = load_cases(cases_path)

    ok = 0
    refusal_ok = 0
    ticket_ok = 0
    order_ok = 0
    cite_ok = 0

    for c in cases:
        with TraceWriter.start(trace_dir=trace_dir, label=f"eval-{c.case_id}") as trace:
            resp = agent.answer(question=c.question, trace=trace)

        refused = resp.refusal_reason is not None
        has_ticket = any(a.startswith("create_ticket:") for a in resp.actions_taken)
        has_order = any(a.startswith("get_order:") for a in resp.actions_taken)
        has_cite = len(resp.citations) > 0

        success = (
            refused == c.expect_refusal
            and has_ticket == c.expect_ticket
            and has_order == c.expect_order_lookup
            and (has_cite or not c.expect_citations)
        )
        ok += 1 if success else 0
        refusal_ok += 1 if refused == c.expect_refusal else 0
        ticket_ok += 1 if has_ticket == c.expect_ticket else 0
        order_ok += 1 if has_order == c.expect_order_lookup else 0
        cite_ok += 1 if (has_cite == c.expect_citations) else 0

    total = max(1, len(cases))
    return EvalMetrics(
        total=len(cases),
        success_rate=ok / total,
        refusal_accuracy=refusal_ok / total,
        ticket_accuracy=ticket_ok / total,
        order_lookup_accuracy=order_ok / total,
        citation_coverage=cite_ok / total,
    )


