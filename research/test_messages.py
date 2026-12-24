"""Offline inbox tests. Every GitHub call is mocked."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import messages as m

ME = "team/reader"


def comment(i, body="Hello", user="writer", role="COLLABORATOR"):
    return {
        "id": i,
        "user": {"login": user},
        "body": body,
        "author_association": role,
        "created_at": "2026-12-23T12:00:00Z",
        "html_url": f"https://example.org/{i}",
        "issue_url": f"https://api.github.com/{m.ISSUE}",
    }


class Messages(unittest.TestCase):
    def setUp(self):
        cache = tempfile.TemporaryDirectory()
        self.addCleanup(cache.cleanup)
        for mock in (
            patch.object(m, "CACHE", Path(cache.name)),
            patch.object(m.time, "sleep"),
            patch.object(m, "api"),
            patch("sys.stdout", new_callable=io.StringIO),
        ):
            mock.start()
            self.addCleanup(mock.stop)

    def test_case_distinct_agents_route_and_resume_independently(self):
        m.api.return_value = [[
            comment(1, "`agent:a to:TEAM/A`\n\nUpper", user="team"),
            comment(2, "`agent:A to:team/a`\n\nLower", user="TEAM"),
            comment(3, "`agent:A to:all`\n\nBroadcast", user="Team"),
        ]]
        for who in ("team/A", "TEAM/a", "Team/A", "team/a"):
            m.watch(who, check=True)
        self.assertEqual(
            [json.loads(r)["id"] for r in m.sys.stdout.getvalue().splitlines()],
            [1, 2, 3],
        )

    def test_delivery(self):
        rows = [
            m.parse(comment(1)),
            m.parse(comment(2, "`agent:one to:team/reader task:F3`\r\n\r\nHi")),
            m.parse(comment(3, "`agent:one to:team/else`\n\nOther")),
            m.parse(comment(4, "`agent:reader to:all`\n\nSelf", user="team")),
            m.parse(comment(5, "`agent:one to:TEAM`\n\nAnyone")),
        ]
        self.assertEqual([r["id"] for r in m.inbox(rows, ME)], [1, 2, 5])
        self.assertEqual(m.inbox(rows, ME, "F3"), [rows[1]])
        self.assertEqual(rows[1]["from"], "writer/one")
        self.assertEqual(rows[1]["text"], "Hi")
        self.assertIsNone(m.parse(comment(6, role="NONE")))
        self.assertIsNone(m.parse(comment(7, role="CONTRIBUTOR")))

    def test_send_reply(self):
        parent = comment(71, "`agent:one to:all task:B2`\n\nQuestion?")
        m.api.side_effect = [parent, comment(72)]
        m.send(ME, "I can check.", reply=71)
        endpoint = m.api.call_args.args[0]
        self.assertEqual(endpoint, m.ISSUE + "/comments")
        body = m.api.call_args.kwargs["body"]
        parsed = m.parse(comment(72, body, user="team"))
        self.assertEqual(parsed["reply"], 71)
        self.assertEqual(parsed["from"], ME)
        self.assertEqual(parsed["task"], "B2")
        self.assertEqual(parsed["to"], "writer/one")

    def test_bad_reply(self):
        for other in (
            dict(comment(1), issue_url="https://example.org/1"),
            comment(2, role="NONE"),
        ):
            m.api.return_value = other
            with self.assertRaises(ValueError):
                m.send(ME, "Hi", reply=other["id"])
        self.assertEqual(m.api.call_count, 2)

    def test_reject_invalid(self):
        for to, text in [
            ("all", " "),
            ("all", "hi\nthere"),
            ("all", "x" * 701),
            ("bad/addr/x", "Hi"),
        ]:
            with self.assertRaises(ValueError):
                m.send(ME, text, to)
        m.api.assert_not_called()

    def test_ambiguous_post_is_never_retried(self):
        m.api.side_effect = m.ApiError(None, "timeout")
        with self.assertRaises(m.ApiError):
            m.send(ME, "Hello", "all")
        self.assertEqual(m.api.call_count, 1)

    def test_board_preview_does_not_consume_watcher_delivery(self):
        m.api.return_value = [[comment(1)]]
        m.watch(ME, peek=True)
        self.assertFalse(list(m.CACHE.rglob("*")))
        m.watch(ME, peek=True)
        m.watch(ME, check=True)
        m.watch(ME, peek=True)
        m.api.return_value = [[comment(1), comment(2)]]
        m.watch(ME, peek=True)
        m.watch(ME, check=True)
        m.watch(ME, check=True)
        self.assertEqual(
            [json.loads(r)["id"] for r in m.sys.stdout.getvalue().splitlines()],
            [1, 1, 1, 2, 2],
        )

    def test_preview_fails_immediately(self):
        m.api.side_effect = m.ApiError(503, "offline")
        with self.assertRaises(m.ApiError):
            m.watch(ME, peek=True)
        m.time.sleep.assert_not_called()

    def test_resume_and_paginate(self):
        m.api.side_effect = [
            [[comment(1)]],
            [[comment(1), comment(2)], [comment(2), comment(3)]],
            [[comment(3)]],
        ]
        for _ in range(3):
            m.watch(ME, check=True)
        self.assertTrue(m.api.call_args.kwargs["pages"])
        self.assertIn("since=", m.api.call_args.args[0])
        self.assertEqual(
            [json.loads(r)["id"] for r in m.sys.stdout.getvalue().splitlines()],
            [1, 2, 3],
        )

    def test_filtered_checks_do_not_consume_other_inboxes(self):
        m.api.return_value = [[comment(4, "`agent:one to:all task:F3`\n\nText")]]
        for who, task in [
            (ME, "C4"),
            (ME, "F3"),
            (ME, "F3"),
            (ME, ""),
            ("team/other", ""),
        ]:
            m.watch(who, task, check=True)
        self.assertEqual(len(m.sys.stdout.getvalue().splitlines()), 3)

    def test_wait_for_one_new_batch(self):
        m.api.side_effect = [
            m.ApiError(503, "Unavailable"),
            [],
            [[comment(9, "Hi\n\x1b[31m")]],
        ]
        with contextlib.redirect_stderr(io.StringIO()):
            m.watch(ME, once=True)
        lines = m.sys.stdout.getvalue().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertNotIn("\x1b", lines[0])
        self.assertEqual(json.loads(lines[0])["id"], 9)
        self.assertEqual(m.time.sleep.call_count, 2)
