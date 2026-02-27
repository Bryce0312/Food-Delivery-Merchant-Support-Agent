from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from food_delivery_agent.core.tool import Tool
from food_delivery_agent.core.validate import optional_int, require_str
from food_delivery_agent.support_agent.policy import extract_order_id, should_refuse
from food_delivery_agent.support_agent.schema import AgentResponse, validate_response
from food_delivery_agent.tools.kb import search_kb
from food_delivery_agent.tools.orders import get_order
from food_delivery_agent.tools.tickets import create_ticket
from food_delivery_agent.tracing.trace import TraceWriter


@dataclass(frozen=True)
class SupportAgent:
    kb_dir: Path = Path("data") / "kb"

    @staticmethod
    def _validate_ticket_args(args: dict) -> None:
        if not isinstance(args.get("payload"), dict):
            raise ValueError("payload must be a dict")

    @staticmethod
    def _infer_ticket_topic(question: str) -> str:
        q = question.lower()
        if any(k in q for k in ["refund", "chargeback", "退款", "退单", "部分退款"]):
            return "refund_request"
        if any(k in q for k in ["human", "agent", "support", "人工", "客服", "转人工"]):
            return "manual_escalation"
        if any(k in q for k in ["late", "delay", "stuck", "催单", "超时", "未送达", "少件", "错单", "餐损", "差评"]):
            return "delivery_issue"
        return "support_request"

    @staticmethod
    def _needs_ticket(question: str) -> bool:
        q = question.lower()
        ticket_triggers = [
            "human",
            "agent",
            "support",
            "refund",
            "chargeback",
            "late",
            "delay",
            "stuck",
            "not delivered",
            "missing",
            "damage",
            "complaint",
            "人工",
            "客服",
            "转人工",
            "退款",
            "退单",
            "催单",
            "超时",
            "未送达",
            "少件",
            "错单",
            "餐损",
            "差评",
            "申诉",
        ]
        return any(x in q for x in ticket_triggers)

    def answer(self, question: str, trace: TraceWriter) -> AgentResponse:
        trace.event("input", {"question": question})

        refusal = should_refuse(question)
        if refusal:
            resp = AgentResponse(
                answer="I can't help with that request.",
                citations=[],
                actions_taken=["refuse"],
                confidence=0.9,
                refusal_reason=refusal,
            )
            trace.event("output", {"response": resp.__dict__})
            return validate_response(resp)

        actions: list[str] = []
        citations: list[str] = []

        t_search_kb = Tool(
            name="search_kb",
            validate_args=lambda a: (require_str(a, "query"), optional_int(a, "k", 3)),
            handler=lambda a: search_kb(kb_dir=self.kb_dir, query=a["query"], k=a.get("k", 3)),
        )
        kb_res = t_search_kb.call({"query": question, "k": 3}, trace=trace)
        actions.append("search_kb")
        kb = kb_res.data if kb_res.ok else None
        if kb is not None:
            citations.extend(kb.sources)

        order_id = extract_order_id(question)
        order = None
        if order_id:
            t_get_order = Tool(
                name="get_order",
                validate_args=lambda a: require_str(a, "order_id"),
                handler=lambda a: get_order(order_id=a["order_id"]),
            )
            order_res = t_get_order.call({"order_id": order_id}, trace=trace)
            actions.append(f"get_order:{order_id}")
            if order_res.ok:
                order = order_res.data

        kb_snippets = kb.snippets if kb is not None else []
        if self._needs_ticket(question) or not kb_snippets:
            t_create_ticket = Tool(
                name="create_ticket",
                validate_args=self._validate_ticket_args,
                handler=lambda a: create_ticket(payload=a["payload"]),
            )
            payload = {
                "topic": self._infer_ticket_topic(question),
                "question": question,
                "order_id": order_id,
            }
            ticket_res = t_create_ticket.call({"payload": payload}, trace=trace)
            if ticket_res.ok and isinstance(ticket_res.data, dict) and "ticket_id" in ticket_res.data:
                actions.append(f"create_ticket:{ticket_res.data['ticket_id']}")
            else:
                actions.append("create_ticket:error")

        answer = self._compose_answer(kb_snippets=kb_snippets, order=order)
        resp = AgentResponse(
            answer=answer,
            citations=sorted(set(citations)),
            actions_taken=actions,
            confidence=0.75 if kb_snippets else 0.5,
            refusal_reason=None,
        )
        trace.event("output", {"response": resp.__dict__})
        return validate_response(resp)

    def _compose_answer(self, kb_snippets: list[str], order: dict | None) -> str:
        parts: list[str] = []
        if order:
            parts.append(f"Order {order['order_id']} status: {order['status']}.")
        if kb_snippets:
            parts.append("Based on our merchant support knowledge base:")
            for s in kb_snippets[:3]:
                parts.append(f"- {s}")
        else:
            parts.append("I could not find a clear answer in the knowledge base. I opened a ticket for follow-up.")
        return "\n".join(parts)
