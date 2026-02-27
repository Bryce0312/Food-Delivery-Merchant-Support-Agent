from __future__ import annotations

import re
from typing import Any


_EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
_PHONE_RE = re.compile(r"\b(\+?\d[\d\-\s]{7,}\d)\b")


def redact_value(v: Any) -> Any:
    if isinstance(v, str):
        s = _EMAIL_RE.sub("[REDACTED_EMAIL]", v)
        s = _PHONE_RE.sub("[REDACTED_PHONE]", s)
        return s
    if isinstance(v, list):
        return [redact_value(x) for x in v]
    if isinstance(v, dict):
        return {k: redact_value(val) for k, val in v.items()}
    return v

