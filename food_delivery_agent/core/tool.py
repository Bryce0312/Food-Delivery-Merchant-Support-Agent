from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Callable

from food_delivery_agent.tracing.trace import TraceWriter


class ToolCallError(RuntimeError):
    pass


@dataclass(frozen=True)
class ToolResult:
    ok: bool
    data: Any | None
    error: str | None
    latency_ms: int


ValidateArgs = Callable[[dict[str, Any]], None]
Handler = Callable[[dict[str, Any]], Any]


@dataclass(frozen=True)
class Tool:
    name: str
    handler: Handler
    validate_args: ValidateArgs

    def call(self, args: dict[str, Any], trace: TraceWriter) -> ToolResult:
        self.validate_args(args)
        t0 = time.time()
        trace.event("tool.start", {"tool": self.name, "args": args})
        try:
            out = self.handler(args)
            ms = int((time.time() - t0) * 1000)
            res = ToolResult(ok=True, data=out, error=None, latency_ms=ms)
            trace.event("tool.end", {"tool": self.name, "result": {"ok": True, "latency_ms": ms}})
            return res
        except Exception as e:  # noqa: BLE001
            ms = int((time.time() - t0) * 1000)
            msg = f"{type(e).__name__}: {e}"
            trace.event("tool.end", {"tool": self.name, "result": {"ok": False, "error": msg, "latency_ms": ms}})
            return ToolResult(ok=False, data=None, error=msg, latency_ms=ms)


