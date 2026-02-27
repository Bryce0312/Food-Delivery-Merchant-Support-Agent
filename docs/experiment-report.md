# Experiment Report

## Setup

- Eval dataset: `eval/cases.jsonl` (50 mixed-language merchant-support prompts)
- Runner: `python -m food_delivery_agent.cli eval`
- Output snapshot: `artifacts/eval_latest.json`
- Key metrics:
  - `success_rate`
  - `refusal_accuracy`
  - `ticket_accuracy`
  - `order_lookup_accuracy`
  - `citation_coverage`

## Protocol

1. Run all cases with deterministic offline `SupportAgent`.
2. Compare refusal, tool usage, order lookup, and citations against expected labels.
3. Aggregate final metrics and export JSON artifact.

## Scope

- Focuses on engineering reliability and business behavior alignment.
- Not intended as model quality benchmark against external LLM baselines.

## Error Analysis Checklist

1. Retrieval mismatch (`search_kb` returns weak snippets).
2. Ticket trigger misses for refund/delay/manual intents.
3. Policy over-refusal or under-refusal on risky prompts.
4. Order lookup mismatch for `ORD-xxxxx` extraction.

## Reproduction

```powershell
python -m food_delivery_agent.cli eval
```

Verify outputs:
- `artifacts/eval_latest.json`
- `runs/trace-eval-*.jsonl`
