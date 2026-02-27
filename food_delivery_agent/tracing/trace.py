from __future__ import annotations

import json
import time
import uuid
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterator

from food_delivery_agent.tracing.redact import redact_value


@dataclass
class TraceWriter:
    path: Path
    run_id: str
    start_ts: float

    def event(self, name: str, payload: dict[str, Any]) -> None:
        rec = {
            "ts": time.time(),
            "run_id": self.run_id,
            "event": name,
            "payload": redact_value(payload),
        }
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    @classmethod
    @contextmanager
    def start(cls, trace_dir: Path, label: str) -> Iterator["TraceWriter"]:
        run_id = f"{label}-{uuid.uuid4().hex[:12]}"
        path = trace_dir / f"trace-{run_id}.jsonl"
        tw = cls(path=path, run_id=run_id, start_ts=time.time())
        tw.event("run.start", {"label": label})
        try:
            yield tw
        finally:
            tw.event("run.end", {"duration_s": time.time() - tw.start_ts})


