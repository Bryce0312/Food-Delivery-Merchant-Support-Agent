from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from food_delivery_agent.eval.run import run_eval
from food_delivery_agent.replay.viewer import print_trace_summary
from food_delivery_agent.runtime.demo import run_demo_chat
from food_delivery_agent.runtime.online_demo import OnlineAgentConfig, run_online_chat

DEFAULT_EVAL_OUT = Path("artifacts") / "eval_latest.json"


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="food_delivery_agent")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_demo = sub.add_parser("demo", help="Run an interactive demo chat (offline deterministic agent).")
    p_demo.add_argument("--trace-dir", default="runs", help="Where to write traces (default: runs).")

    p_eval = sub.add_parser("eval", help="Run offline eval and print metrics.")
    p_eval.add_argument("--cases", default=str(Path("eval") / "cases.jsonl"), help="Path to eval cases JSONL.")
    p_eval.add_argument("--trace-dir", default="runs", help="Where to write traces (default: runs).")
    p_eval.add_argument(
        "--out",
        default=str(DEFAULT_EVAL_OUT),
        help=f"JSON output path for metrics (default: {DEFAULT_EVAL_OUT}).",
    )

    p_replay = sub.add_parser("replay", help="View a trace summary.")
    p_replay.add_argument("--trace", default="", help="Trace file path (JSONL).")
    p_replay.add_argument("--latest", action="store_true", help="Replay latest trace in trace-dir.")
    p_replay.add_argument("--trace-dir", default="runs", help="Trace directory (default: runs).")

    p_online = sub.add_parser("online", help="Interactive online chat (NVIDIA OpenAI-compatible endpoint).")
    p_online.add_argument("--trace-dir", default="runs", help="Where to write traces (default: runs).")
    p_online.add_argument("--base-url", default="https://integrate.api.nvidia.com/v1", help="API base URL.")
    p_online.add_argument("--model", default="moonshotai/kimi-k2.5", help="Model id/name.")
    p_online.add_argument("--api-key-env", default="NVAPI_KEY", help="Env var that holds your API key.")
    p_online.add_argument("--timeout", type=int, default=60, help="HTTP timeout seconds.")
    p_online.add_argument("--thinking", action="store_true", help="Enable thinking mode (if supported).")
    p_online.add_argument("--preset", choices=["support", "general"], default="support", help="System prompt preset.")
    p_online.add_argument("--no-tools", action="store_true", help="Disable tool calling (pure chat).")

    return parser.parse_args(argv)


def _latest_trace(trace_dir: Path) -> Path | None:
    if not trace_dir.exists():
        return None
    candidates = sorted(trace_dir.glob("trace-*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
    return candidates[0] if candidates else None


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(sys.argv[1:] if argv is None else argv)

    if args.cmd == "demo":
        trace_dir = Path(args.trace_dir)
        trace_dir.mkdir(parents=True, exist_ok=True)
        run_demo_chat(trace_dir=trace_dir)
        return 0

    if args.cmd == "eval":
        trace_dir = Path(args.trace_dir)
        trace_dir.mkdir(parents=True, exist_ok=True)
        metrics = run_eval(cases_path=Path(args.cases), trace_dir=trace_dir)
        payload = json.dumps(asdict(metrics), indent=2, ensure_ascii=False)
        print(payload)
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(payload, encoding="utf-8")
        print(f"Saved eval metrics to {out_path}")
        return 0

    if args.cmd == "replay":
        trace_dir = Path(args.trace_dir)
        trace_path = Path(args.trace) if args.trace else None
        if args.latest:
            trace_path = _latest_trace(trace_dir)
        if not trace_path or not trace_path.exists():
            print("No trace found. Use --trace PATH or --latest.", file=sys.stderr)
            return 2
        print_trace_summary(trace_path)
        return 0

    if args.cmd == "online":
        trace_dir = Path(args.trace_dir)
        trace_dir.mkdir(parents=True, exist_ok=True)
        cfg = OnlineAgentConfig(
            base_url=args.base_url,
            model=args.model,
            api_key_env=args.api_key_env,
            timeout_s=int(args.timeout),
            thinking=bool(args.thinking),
            preset=str(args.preset),
            enable_tools=not bool(args.no_tools),
        )
        run_online_chat(cfg=cfg, trace_dir=trace_dir)
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())

