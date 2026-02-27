from __future__ import annotations

from pathlib import Path

from food_delivery_agent.support_agent.agent import SupportAgent
from food_delivery_agent.tracing.trace import TraceWriter


def run_demo_chat(trace_dir: Path) -> None:
    agent = SupportAgent()
    print("SupportAgent demo. Type 'exit' to quit.\n")
    while True:
        q = input("You> ").strip()
        if not q:
            continue
        if q.lower() in {"exit", "quit"}:
            return

        with TraceWriter.start(trace_dir=trace_dir, label="demo") as trace:
            resp = agent.answer(question=q, trace=trace)
        print(f"\nAgent> {resp.answer}\n")
        if resp.citations:
            print("Citations:")
            for c in resp.citations:
                print(f"- {c}")
            print()


