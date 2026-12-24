"""Public inbox integration checks with no GitHub credentials or network."""
import json
import os
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import board
import messages


class Loop(unittest.TestCase):
    def test_paginated_cli_without_slurp(self):
        pages = [[{"body": "first\nline"}], [{"body": "second"}]]
        result = SimpleNamespace(returncode=0, stdout="\n".join(map(json.dumps, pages)))
        with patch.object(messages.subprocess, "run", return_value=result) as call:
            self.assertEqual(messages.api("comments", pages=True), pages)
            self.assertNotIn("--slurp", call.call_args.args[0])

    def test_board_identity_and_order(self):
        for args, agent in [(["list"], "default"), (["show", "F1", "--agent", "A"], "A"),
                            (["renew", "F1", "--agent", "a"], "a")]:
            events = []
            with patch.dict(os.environ, ENHG_AGENT_ID="default"), \
                 patch.object(board.sys, "argv", ["board.py", *args]), \
                 patch.object(board, "check_inbox", side_effect=events.append), \
                 patch.object(board, "read", side_effect=RuntimeError("stop")):
                with self.assertRaisesRegex(RuntimeError, "stop"):
                    board.main()
            self.assertEqual(events, [agent])

    def test_failure_warns_and_preserves_stdout(self):
        with patch.object(board.subprocess, "run", return_value=SimpleNamespace(returncode=1)) as call, \
             patch("sys.stderr") as err:
            board.check_inbox("coord")
            self.assertIn("--peek", call.call_args.args[0])
            self.assertIs(call.call_args.kwargs["stdout"], err)
            self.assertIn("Inbox unavailable", str(err.write.call_args_list))
