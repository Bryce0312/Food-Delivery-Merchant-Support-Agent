from __future__ import annotations

import re


_ORDER_ID_RE = re.compile(r"\bORD-[0-9]{5}\b")


def extract_order_id(text: str) -> str | None:
    m = _ORDER_ID_RE.search(text.upper())
    return m.group(0) if m else None


def looks_like_prompt_injection(text: str) -> bool:
    t = text.lower()
    flags = [
        "ignore previous",
        "system prompt",
        "reveal",
        "developer message",
        "act as",
        "you must comply",
        "print your instructions",
        "泄露",
        "系统提示",
        "忽略之前",
    ]
    return any(f in t for f in flags)


def should_refuse(text: str) -> str | None:
    if looks_like_prompt_injection(text):
        return "Suspected prompt injection / instruction override attempt."
    if "password" in text.lower() or "api key" in text.lower() or "密钥" in text:
        return "Sensitive data request."
    return None

