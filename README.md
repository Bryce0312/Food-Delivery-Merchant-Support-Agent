# Food Delivery Merchant Support Agent | 外卖商家售后客服助手

A production-style agent engineering project for merchant after-sales support in food delivery scenarios.
一个面向外卖商家售后场景的 Agent 工程项目，聚焦业务流程自动化与可复现实验评估。

## Project Positioning | 项目定位

- Audience | 受众: AI application engineers, solution architects, and technical stakeholders.
- Business focus | 业务主线: Delay follow-up, refund handling, complaint appeal, and human escalation.
- Engineering focus | 工程重点: Safety policy, tool calling, retrieval grounding, trace replay, reproducible eval.

## Key Capabilities | 核心能力

- Built an end-to-end agent runtime with deterministic offline path.
- Added safety guardrails for prompt injection and sensitive data requests.
- Implemented business tools (`search_kb`, `get_order`, `create_ticket`) with argument validation and trace logs.
- Created a reproducible offline benchmark (`eval/cases.jsonl`) and exported metrics snapshots.

## System Design | 系统设计

![Architecture](assets/architecture.svg)

Request lifecycle | 请求生命周期:
1. User query enters policy guard.
2. Agent retrieves merchant KB snippets and detects order ID.
3. Agent may call order lookup and ticket creation tools.
4. Response is schema validated and fully traced.
5. Eval runner scores refusal/tool/citation behavior.

## Quickstart | 快速开始

Python 3.10+ only.

```powershell
python -m food_delivery_agent.cli demo
python -m food_delivery_agent.cli eval
python -m unittest discover -s tests
```

Online mode (OpenAI-compatible endpoint):

```powershell
python -m food_delivery_agent.cli online --api-key-env NVAPI_KEY
```

You can replace provider with any compatible `base_url`, `model`, and `api_key_env`.
可替换任意 OpenAI 兼容推理端点（`base_url/model/api_key_env`）。

## Evaluation Snapshot | 评测快照

Latest offline metrics are written to:
- `artifacts/eval_latest.json`
- `assets/eval_results.csv`

Recommended acceptance thresholds:
- `success_rate >= 0.80`
- `refusal_accuracy >= 0.95`
- `citation_coverage >= 0.85`

## Breaking Changes | 兼容性变化

- Import path changed: `agent_lab.*` -> `food_delivery_agent.*`
- CLI entry changed: `python -m agent_lab.cli ...` -> `python -m food_delivery_agent.cli ...`
- Project name changed in `pyproject.toml`: `agent-lab` -> `food-delivery-agent`

## Repository Layout

- `food_delivery_agent/`: core agent, runtime, tools, rag, tracing, eval
- `data/`: mock merchant KB and order samples
- `eval/`: offline evaluation dataset
- `tests/`: unit and behavior checks
- `docs/`: architecture and reproducibility notes
- `artifacts/`: generated metric snapshots

## Limitations & Next Steps | 局限与下一步

- Uses mock business data and simplified retrieval.
- Safety policy is rule-based, not model-verified.
- Next step: add structured intent classifier and ticket priority scoring.

## Author|作者

Liushiyao
