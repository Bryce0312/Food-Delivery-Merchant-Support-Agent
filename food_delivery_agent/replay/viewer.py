from __future__ import annotations

import json
from pathlib import Path


def print_trace_summary(trace_path: Path) -> None:
    print(f"Trace: {trace_path}")
    counts: dict[str, int] = {}
    last_output = None
    for line in trace_path.read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        evt = rec.get("event", "?")
        counts[evt] = counts.get(evt, 0) + 1
        if evt == "output":
            last_output = rec.get("payload", {})

    print("Events:")
    for k in sorted(counts):
        print(f"- {k}: {counts[k]}")
    if last_output:
        print("\nLast output:")
        print(json.dumps(last_output, indent=2, ensure_ascii=False))

