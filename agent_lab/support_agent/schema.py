from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AgentResponse:
    answer: str
    citations: list[str]
    actions_taken: list[str]
    confidence: float
    refusal_reason: str | None = None


def validate_response(resp: AgentResponse) -> AgentResponse:
    if not isinstance(resp.answer, str) or not resp.answer.strip():
        raise ValueError("answer must be a non-empty string")
    if not isinstance(resp.citations, list) or any(not isinstance(x, str) for x in resp.citations):
        raise ValueError("citations must be list[str]")
    if not isinstance(resp.actions_taken, list) or any(not isinstance(x, str) for x in resp.actions_taken):
        raise ValueError("actions_taken must be list[str]")
    if not isinstance(resp.confidence, (float, int)):
        raise ValueError("confidence must be a number")
    c = float(resp.confidence)
    if c < 0.0 or c > 1.0:
        raise ValueError("confidence must be between 0 and 1")
    if resp.refusal_reason is not None and not isinstance(resp.refusal_reason, str):
        raise ValueError("refusal_reason must be str or None")
    return AgentResponse(
        answer=resp.answer.strip(),
        citations=resp.citations,
        actions_taken=resp.actions_taken,
        confidence=c,
        refusal_reason=resp.refusal_reason.strip() if isinstance(resp.refusal_reason, str) else None,
    )

