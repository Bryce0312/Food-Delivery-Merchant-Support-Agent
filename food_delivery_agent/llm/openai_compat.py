from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any


def load_dotenv(path: str = ".env") -> None:
    """
    Tiny .env loader (no deps). Format: KEY=VALUE, optional quotes, '#' comments.
    Only sets keys that are not already present in the environment.
    """
    if not os.path.exists(path):
        return
    try:
        with open(path, "r", encoding="utf-8") as f:
            for raw in f.read().splitlines():
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip("'").strip('"')
                if k and k not in os.environ:
                    os.environ[k] = v
    except OSError:
        return


def load_dotenv_fallback(paths: list[str]) -> str | None:
    for p in paths:
        if os.path.exists(p):
            load_dotenv(p)
            return p
    return None


def _join_url(base_url: str, path: str) -> str:
    return base_url.rstrip("/") + "/" + path.lstrip("/")


def _api_path(base_url: str, path_under_v1: str) -> str:
    b = base_url.rstrip("/")
    if b.endswith("/v1"):
        return "/" + path_under_v1.lstrip("/")
    return "/v1/" + path_under_v1.lstrip("/")


def _http_json(url: str, api_key: str, payload: dict[str, Any], timeout_s: int) -> tuple[int, str]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Authorization", f"Bearer {api_key}")
    req.add_header("Accept", "application/json")
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return resp.status, body
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        return e.code, body


@dataclass(frozen=True)
class ChatResult:
    status: int
    raw_text: str
    json: dict[str, Any] | None


class OpenAICompatClient:
    def __init__(self, *, base_url: str, api_key: str, timeout_s: int = 60) -> None:
        self.base_url = base_url
        self.api_key = api_key
        self.timeout_s = timeout_s

    def chat_completions(self, payload: dict[str, Any]) -> ChatResult:
        url = _join_url(self.base_url, _api_path(self.base_url, "chat/completions"))
        status, body = _http_json(url, self.api_key, payload, timeout_s=self.timeout_s)
        try:
            obj = json.loads(body)
        except json.JSONDecodeError:
            obj = None
        return ChatResult(status=status, raw_text=body, json=obj)
