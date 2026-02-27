import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from food_delivery_agent.llm.openai_compat import ChatResult
from food_delivery_agent.runtime.online_demo import OnlineAgentConfig, OnlineSupportAgent
from food_delivery_agent.tracing.trace import TraceWriter


class _FakeClient:
    def __init__(self, *, base_url: str, api_key: str, timeout_s: int = 60) -> None:
        self.calls = 0

    def chat_completions(self, payload: dict) -> ChatResult:
        self.calls += 1
        if self.calls == 1:
            return ChatResult(
                status=200,
                raw_text="",
                json={
                    "choices": [
                        {
                            "message": {
                                "content": "",
                                "tool_calls": [
                                    {
                                        "id": "call_1",
                                        "function": {
                                            "name": "get_order",
                                            "arguments": "{\"order_id\": \"ORD-12345\"}",
                                        },
                                    }
                                ],
                            }
                        }
                    ]
                },
            )
        return ChatResult(
            status=200,
            raw_text="",
            json={"choices": [{"message": {"content": "Mock final answer."}}]},
        )


class TestOnlineSupportAgent(unittest.TestCase):
    def test_missing_api_key(self) -> None:
        cfg = OnlineAgentConfig(
            base_url="https://example.com/v1",
            model="mock-model",
            api_key_env="MISSING_KEY_FOR_TEST",
        )
        os.environ.pop(cfg.api_key_env, None)

        with patch("food_delivery_agent.runtime.online_demo.load_dotenv_fallback", return_value=None):
            with tempfile.TemporaryDirectory() as tmp:
                with TraceWriter.start(trace_dir=Path(tmp), label="test-online") as trace:
                    ans = OnlineSupportAgent().chat(cfg=cfg, trace=trace, user_text="hello")
        self.assertIn("Missing API key env var", ans)

    def test_tool_loop_with_mock_client(self) -> None:
        cfg = OnlineAgentConfig(
            base_url="https://example.com/v1",
            model="mock-model",
            api_key_env="TEST_API_KEY",
        )
        os.environ[cfg.api_key_env] = "test-key"

        with patch("food_delivery_agent.runtime.online_demo.load_dotenv_fallback", return_value=None):
            with patch("food_delivery_agent.runtime.online_demo.OpenAICompatClient", _FakeClient):
                with tempfile.TemporaryDirectory() as tmp:
                    with TraceWriter.start(trace_dir=Path(tmp), label="test-online") as trace:
                        ans = OnlineSupportAgent().chat(
                            cfg=cfg,
                            trace=trace,
                            user_text="Order ORD-12345 status?",
                        )
        self.assertEqual(ans, "Mock final answer.")


if __name__ == "__main__":
    unittest.main()

