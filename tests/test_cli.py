import unittest
from pathlib import Path

from food_delivery_agent.cli import DEFAULT_EVAL_OUT, _parse_args


class TestCLI(unittest.TestCase):
    def test_eval_defaults(self) -> None:
        args = _parse_args(["eval"])
        self.assertEqual(args.cmd, "eval")
        self.assertEqual(Path(args.out), DEFAULT_EVAL_OUT)
        self.assertEqual(args.trace_dir, "runs")

    def test_online_parse(self) -> None:
        args = _parse_args(["online", "--preset", "general", "--no-tools", "--timeout", "30"])
        self.assertEqual(args.cmd, "online")
        self.assertEqual(args.preset, "general")
        self.assertTrue(args.no_tools)
        self.assertEqual(args.timeout, 30)


if __name__ == "__main__":
    unittest.main()

