# Architecture

## Objective
Build an inspectable and reproducible after-sales support agent for food-delivery merchants.

## Components

1. `food_delivery_agent/support_agent/agent.py`
- Deterministic offline orchestrator.
- Runs policy guard, KB retrieval, order lookup, and ticket escalation.

2. `food_delivery_agent/support_agent/policy.py`
- Prompt-injection and sensitive-request refusal layer.
- Extracts order IDs in `ORD-xxxxx` format.

3. `food_delivery_agent/tools/`
- `kb.py`: local KB retrieval with BM25.
- `orders.py`: mock merchant order lookup.
- `tickets.py`: mock after-sales ticket creation.

4. `food_delivery_agent/tracing/`
- Structured JSONL traces with redaction support.
- Replay helper in `food_delivery_agent/replay/viewer.py`.

5. `food_delivery_agent/eval/`
- Loads case set and computes refusal/tool/citation metrics.

6. `food_delivery_agent/runtime/online_demo.py`
- OpenAI-compatible online runtime with optional tool loop.

## Request Lifecycle

1. Log input event.
2. Run safety policy (refuse or continue).
3. Execute retrieval and optional tools.
4. Validate output schema and persist trace events.
5. Score behavior with offline eval runner.

## Failure Modes and Mitigations

- Prompt injection: refused by policy keywords.
- Sensitive data request: refused with explicit reason.
- Missing API key: actionable runtime message.
- Invalid order ID or tool args: blocked by validators.
