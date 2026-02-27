# Reproducibility Guide

## Environment

- Python 3.10+
- Offline path has no heavy third-party dependencies

## Commands

1. Offline demo
```powershell
python -m food_delivery_agent.cli demo
```

2. Offline eval
```powershell
python -m food_delivery_agent.cli eval
```

3. Trace replay
```powershell
python -m food_delivery_agent.cli replay --latest
```

4. Unit tests
```powershell
python -m unittest discover -s tests
```

5. Optional online run
```powershell
python -m food_delivery_agent.cli online --api-key-env NVAPI_KEY
```

Online runtime is provider-agnostic for OpenAI-compatible endpoints via `--base-url`, `--model`, and `--api-key-env`.

## Expected Outputs

- Eval metrics: `artifacts/eval_latest.json`
- Local traces: `runs/trace-*.jsonl`

## Troubleshooting

- `Missing API key env var`: set `NVAPI_KEY` or pass a different env name.
- `No trace found`: run `demo`, `eval`, or `online` first.
- Metric drop: replay latest eval traces and inspect tool events.
