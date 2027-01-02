"""Tests for home/Board/board.py: the file format, answering, the page and the server's guards."""
from __future__ import annotations

import http.client
import os
import stat
import sys
import tempfile
import threading
import unittest
import urllib.parse
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "home" / "Board"))
import board  # noqa: E402

TASK = """---
title: Renew the passport
ask: Renew online or at the office?
recommend: Online: it takes 15 minutes.
answer:
threads: [thread-1, thread-2]
parent:
blocked-by: []
---
- 2027-01-04 · found the form; needs their choice.
"""


def make_board(tmp: Path) -> Path:
    root = tmp / "Board"
    for lane in board.LANES:
        (root / lane).mkdir(parents=True)
    (root / "needs-you" / "2027-01-04-passport.md").write_text(TASK, encoding="utf-8")
    (root / "doing" / "2027-01-03-downloads.md").write_text(
        "---\ntitle: Tidy Downloads\n---\n- 2027-01-03 · sorted 40 files.\n", encoding="utf-8")
    return root


def fake_t3(tmp: Path, exit_code: int = 0, pending: int = 0) -> Path:
    """A stand-in for the t3 command: logs each call; `thread show` reports pending requests."""
    log = tmp / "t3-calls.txt"
    script = tmp / "t3"
    script.write_text(
        "#!/bin/sh\n"
        f"printf '%s\\n' \"$*\" >> '{log}'\n"
        f'if [ "$2" = show ]; then printf \'{{"thread":{{"pendingRequestCount":{pending}}}}}\'; exit 0; fi\n'
        f"exit {exit_code}\n", encoding="utf-8")
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
    return script


def calls(tmp: Path) -> list[str]:
    path = tmp / "t3-calls.txt"
    return path.read_text(encoding="utf-8").splitlines() if path.exists() else []


class FormatTests(unittest.TestCase):
    def test_parse_reads_fields_lists_and_colons(self):
        meta, body = board.parse(TASK)
        self.assertEqual(meta["title"], "Renew the passport")
        self.assertEqual(meta["recommend"], "Online: it takes 15 minutes.")
        self.assertEqual(meta["threads"], ["thread-1", "thread-2"])
        self.assertEqual(meta["blocked-by"], [])
        self.assertEqual(meta["answer"], "")
        self.assertTrue(body.startswith("- 2027-01-04"))

    def test_dump_round_trips(self):
        meta, body = board.parse(TASK)
        again_meta, again_body = board.parse(board.dump(meta, body))
        self.assertEqual(again_meta, meta)
        self.assertEqual(again_body, body)

    def test_file_without_header_is_body_only(self):
        self.assertEqual(board.parse("just notes\n"), ({}, "just notes\n"))

    def test_yaml_block_lists_are_read(self):
        meta, body = board.parse("---\ntitle: T\nthreads:\n  - thread-9\n  - thread-10\nblocked-by:\nparent: x.md\n---\nlog\n")
        self.assertEqual(meta["threads"], ["thread-9", "thread-10"])
        self.assertEqual(meta["blocked-by"], [])
        self.assertEqual(meta["parent"], "x.md")
        self.assertEqual(body, "log\n")

    def test_quotes_are_removed(self):
        meta, _ = board.parse('---\ntitle: "Quoted: yes"\n---\n')
        self.assertEqual(meta["title"], "Quoted: yes")


class AnswerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.root = make_board(self.tmp)

    def test_answer_moves_logs_and_sends(self):
        t3 = fake_t3(self.tmp)
        result = board.answer(self.root, "2027-01-04-passport.md", "Online\nplease", today="2027-01-05", t3=str(t3))
        self.assertEqual(result["status"], "sent")
        self.assertFalse((self.root / "needs-you" / "2027-01-04-passport.md").exists())
        meta, body = board.parse((self.root / "doing" / "2027-01-04-passport.md").read_text(encoding="utf-8"))
        self.assertEqual(meta["answer"], "Online / please")
        self.assertEqual(meta["threads"], ["thread-1", "thread-2"])
        self.assertIn("- 2027-01-05 · answered on the board: Online / please", body)
        made = calls(self.tmp)
        self.assertEqual(made[0], "thread show thread-1 --json")
        self.assertTrue(made[1].startswith("thread send thread-1 Answer from the board"))

    def test_answer_is_saved_before_the_chat_hears_it(self):
        seen = self.tmp / "seen-at-send.txt"
        target = self.root / "doing" / "2027-01-04-passport.md"
        t3 = self.tmp / "t3"
        t3.write_text("#!/bin/sh\n"
                      'if [ "$2" = show ]; then printf \'{"thread":{"pendingRequestCount":0}}\'; exit 0; fi\n'
                      f'cat "{target}" > "{seen}"\n'  # what the file held when the chat was told
                      f'printf "%s\\n" "- agent edit" >> "{target}"\n', encoding="utf-8")  # the agent edits at once
        t3.chmod(0o755)
        board.answer(self.root, "2027-01-04-passport.md", "Online", today="2027-01-05", t3=str(t3))
        self.assertIn("answer: Online", seen.read_text(encoding="utf-8"))
        self.assertIn("- agent edit", target.read_text(encoding="utf-8"))  # not overwritten afterwards

    def test_chat_waiting_on_another_question_is_not_answered(self):
        t3 = fake_t3(self.tmp, pending=1)
        result = board.answer(self.root, "2027-01-04-passport.md", "Yes", today="2027-01-05", t3=str(t3))
        self.assertEqual(result["status"], "held")
        self.assertFalse(any(c.startswith("thread send") for c in calls(self.tmp)))
        body = (self.root / "doing" / "2027-01-04-passport.md").read_text(encoding="utf-8")
        self.assertIn("waiting on another question", body)

    def test_second_click_cannot_answer_twice(self):
        t3 = fake_t3(self.tmp)
        board.answer(self.root, "2027-01-04-passport.md", "Yes", t3=str(t3))
        with self.assertRaises(board.BoardError):
            board.answer(self.root, "2027-01-04-passport.md", "Yes", t3=str(t3))
        self.assertEqual(sum(c.startswith("thread send") for c in calls(self.tmp)), 1)

    def test_odd_chat_id_is_never_passed_to_t3(self):
        path = self.root / "needs-you" / "2027-01-04-passport.md"
        path.write_text(TASK.replace("[thread-1, thread-2]", "[--base-dir=/tmp/x]"), encoding="utf-8")
        result = board.answer(self.root, "2027-01-04-passport.md", "Yes", t3=str(fake_t3(self.tmp)))
        self.assertEqual(result["status"], "saved")
        self.assertEqual(calls(self.tmp), [])

    def test_failed_send_is_logged_not_lost(self):
        t3 = fake_t3(self.tmp, exit_code=1)
        result = board.answer(self.root, "2027-01-04-passport.md", "Online", today="2027-01-05", t3=str(t3))
        self.assertEqual(result["status"], "saved")
        body = (self.root / "doing" / "2027-01-04-passport.md").read_text(encoding="utf-8")
        self.assertIn("not passed to its chat", body)

    def test_rejects_path_tricks_and_missing_items(self):
        for bad in ("../doing/2027-01-03-downloads.md", "x/../../etc.md", ".hidden.md", "notes.txt"):
            with self.assertRaises(board.BoardError):
                board.answer(self.root, bad, "yes")
        with self.assertRaises(board.BoardError):
            board.answer(self.root, "2027-01-03-downloads.md", "yes")  # not in needs-you
        with self.assertRaises(board.BoardError):
            board.answer(self.root, "2027-01-04-passport.md", "   ")

    def test_version_changes_when_a_task_moves(self):
        before = board.version(self.root)
        board.answer(self.root, "2027-01-04-passport.md", "yes", t3=str(fake_t3(self.tmp)))
        self.assertNotEqual(before, board.version(self.root))


class PageTests(unittest.TestCase):
    def test_render_escapes_and_shows_lanes(self):
        tmp = Path(tempfile.mkdtemp())
        root = make_board(tmp)
        (root / "later" / "2027-01-02-x.md").write_text(
            "---\ntitle: <script>alert(1)</script>\nparent: 2027-01-04-passport.md\n---\n", encoding="utf-8")
        page = board.render(board.load(root), "tok", "v1")
        self.assertIn("Needs you", page)
        self.assertIn("Renew the passport", page)
        self.assertIn("Recommended: Online: it takes 15 minutes.", page)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", page)
        self.assertNotIn("<script>alert(1)</script>", page)
        self.assertIn("Part of: Renew the passport", page)


class ServerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.root = make_board(self.tmp)
        self.token = "secret-token"
        os.environ["BOARD_T3"] = str(fake_t3(self.tmp))
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), board.make_handler(self.root, 0, self.token))
        self.port = self.server.server_address[1]
        # Rebuild with the real port so the Host check matches.
        self.server.server_close()
        self.server = ThreadingHTTPServer(("127.0.0.1", self.port), board.make_handler(self.root, self.port, self.token))
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        os.environ.pop("BOARD_T3", None)

    def request(self, method, path, body=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        conn.request(method, path, body=body, headers=headers or {})
        response = conn.getresponse()
        data = response.read().decode("utf-8")
        conn.close()
        return response, data

    def post(self, fields, headers=None):
        body = urllib.parse.urlencode(fields)
        merged = {"Content-Type": "application/x-www-form-urlencoded"}
        merged.update(headers or {})
        return self.request("POST", "/answer", body, merged)

    def test_page_and_version(self):
        response, page = self.request("GET", "/")
        self.assertEqual(response.status, 200)
        self.assertIn("Renew the passport", page)
        self.assertIn("frame-ancestors", response.getheader("Content-Security-Policy"))
        response, stamp = self.request("GET", "/version")
        self.assertEqual(stamp, board.version(self.root))

    def test_wrong_host_is_refused(self):
        response, _ = self.request("GET", "/", headers={"Host": "evil.example"})
        self.assertEqual(response.status, 403)

    def test_post_needs_the_token(self):
        response, _ = self.post({"name": "2027-01-04-passport.md", "answer": "yes", "token": "wrong"})
        self.assertEqual(response.status, 403)
        self.assertTrue((self.root / "needs-you" / "2027-01-04-passport.md").exists())

    def test_post_from_another_site_is_refused(self):
        response, _ = self.post({"name": "2027-01-04-passport.md", "answer": "yes", "token": self.token},
                                {"Origin": "https://evil.example"})
        self.assertEqual(response.status, 403)
        self.assertTrue((self.root / "needs-you" / "2027-01-04-passport.md").exists())

    def test_good_post_answers(self):
        response, _ = self.post({"name": "2027-01-04-passport.md", "answer": "Online", "token": self.token},
                                {"Origin": f"http://127.0.0.1:{self.port}"})
        self.assertEqual(response.status, 303)
        self.assertEqual(response.getheader("Location"), "/?note=sent")
        self.assertTrue((self.root / "doing" / "2027-01-04-passport.md").exists())
        _, page = self.request("GET", "/?note=sent")
        self.assertIn("Your chat has it", page)

    def test_a_link_cannot_put_words_on_the_board(self):
        _, page = self.request("GET", "/?note=" + urllib.parse.quote("Your bank needs your password"))
        self.assertNotIn("bank needs your password", page)


if __name__ == "__main__":
    unittest.main()
