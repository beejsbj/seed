#!/usr/bin/env python3
"""Show Board/ as columns and let the person answer what needs them.

    python3 Board/board.py [--port 7420]

It serves http://127.0.0.1:<port> only and needs nothing beyond Python 3. Each task
is a Markdown file and its folder is its lane (see README.md). Answering a
needs-you item writes the answer into the file, adds a log line, moves the file to
doing/, and sends the answer to the first chat in `threads` with `t3 thread send`.
"""
from __future__ import annotations

import argparse
import datetime as dt
import errno
import hashlib
import html
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

LANES = ("needs-you", "doing", "later", "done")
LABELS = {"needs-you": "Needs you", "doing": "Doing", "later": "Later", "done": "Done"}
FIELDS = ("title", "ask", "recommend", "answer", "threads", "parent", "blocked-by")
LIST_FIELDS = ("threads", "blocked-by")
DONE_SHOWN = 12
MAX_BODY = 16 * 1024
NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*\.md$")
_CLAIM = threading.Lock()
THREAD = re.compile(r"^[A-Za-z0-9][A-Za-z0-9:._-]{0,127}$")
NOTES = {
    "sent": "Answered. Your chat has it.",
    "saved": "Answered. It's in the task file; your chat will see it next time.",
    "held": "Answered and saved. The chat is waiting on another question, so it wasn't sent there.",
}


# --- the file format -------------------------------------------------------------


def parse(text: str) -> tuple[dict, str]:
    """Split a task file into its header fields and its log body."""
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---", 3)
    if end < 0:
        return {}, text
    rest = text[end + 4 :]
    body = rest[1:] if rest.startswith("\n") else rest
    meta: dict = {}
    current = None
    for line in text[4:end].splitlines():
        stripped = line.strip()
        if current and stripped.startswith("- ") and line[:1].isspace():
            meta[current].append(_unquote(stripped[2:]))  # a YAML block list item
            continue
        current = None
        key, sep, value = line.partition(":")
        key, value = key.strip(), value.strip()
        if not sep or not key or key.startswith("#"):
            continue
        if not value and key in LIST_FIELDS:
            meta[key] = []
            current = key
        elif value.startswith("[") and value.endswith("]"):
            meta[key] = [_unquote(v) for v in value[1:-1].split(",") if v.strip()]
        else:
            meta[key] = _unquote(value)
    return meta, body


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
        return value[1:-1]
    return value


def dump(meta: dict, body: str) -> str:
    """Write header fields (known ones first, in order) and the body back to text."""
    keys = [k for k in FIELDS if k in meta] + [k for k in meta if k not in FIELDS]
    lines = []
    for key in keys:
        value = meta[key]
        if isinstance(value, list):
            lines.append(f"{key}: [{', '.join(_oneline(v) for v in value)}]")
        else:
            lines.append(f"{key}: {_oneline(value)}")
    return "---\n" + "\n".join(lines) + "\n---\n" + body


def _oneline(value) -> str:
    return " / ".join(part.strip() for part in str(value).splitlines() if part.strip())


def load(root: Path) -> list[dict]:
    tasks = []
    for lane in LANES:
        folder = root / lane
        if not folder.is_dir():
            continue
        for path in sorted(folder.glob("*.md")):
            meta, body = parse(path.read_text(encoding="utf-8", errors="replace"))
            tasks.append({"lane": lane, "name": path.name, "meta": meta, "body": body,
                          "mtime": path.stat().st_mtime})
    return tasks


def version(root: Path) -> str:
    """A fingerprint that changes whenever any task file is added, moved or edited."""
    digest = hashlib.sha256()
    for lane in LANES:
        folder = root / lane
        if folder.is_dir():
            for path in sorted(folder.glob("*.md")):
                stat = path.stat()
                digest.update(f"{lane}/{path.name}:{stat.st_mtime_ns}:{stat.st_size}\n".encode())
    return digest.hexdigest()[:16]


# --- answering ---------------------------------------------------------------------


class BoardError(Exception):
    pass


ERRORS = {
    "bad-name": "That isn't a task file name.",
    "empty": "The answer is empty.",
    "too-long": "The answer is too long for the board; say it in the chat instead.",
    "gone": "This item isn't waiting on you any more. Refresh the board.",
    "clash": "A task with this name is already in doing/. Ask an agent to sort it out.",
    "error": "Something went wrong. Ask an agent to look at the board.",
}


def answer(root: Path, name: str, text: str, today: str | None = None, t3: str | None = None) -> dict:
    """Record an answer to a needs-you task, move it to doing/, and tell its chat."""
    if not NAME.match(name):
        raise BoardError(ERRORS["bad-name"])
    text = text.strip()
    if not text:
        raise BoardError(ERRORS["empty"])
    if len(text) > 4000:
        raise BoardError(ERRORS["too-long"])
    source = root / "needs-you" / name
    target = root / "doing" / name
    today = today or dt.date.today().isoformat()
    with _CLAIM:  # one answer at a time, so a double click can't answer twice
        if not source.is_file():
            raise BoardError(ERRORS["gone"])
        if target.exists():
            raise BoardError(ERRORS["clash"])
        meta, body = parse(source.read_text(encoding="utf-8"))
        meta["answer"] = _oneline(text)
        if body and not body.endswith("\n"):
            body += "\n"
        body += f"- {today} · answered on the board: {_oneline(text)}\n"
        # Save the answer in doing/ before telling the chat, so the chat never sees an answer
        # the file doesn't hold, and its own edits can't be overwritten by a late write.
        target.parent.mkdir(parents=True, exist_ok=True)
        pending = target.with_name(f".{name}.saving")
        pending.write_text(dump(meta, body), encoding="utf-8")
        os.replace(pending, target)
        source.unlink()

    status = "saved"
    threads = meta.get("threads") or []
    if isinstance(threads, str):
        threads = [threads] if threads else []
    if threads:
        title = meta.get("title") or name
        message = f'Answer from the board on "{title}" ({name}): {text}'
        status, problem = _send(threads[0], message, t3)
        if status != "sent":
            with open(target, "a", encoding="utf-8") as log:  # append only: never replace later edits
                log.write(f"- {today} · not passed to its chat ({problem}); it is recorded here.\n")
    return {"name": name, "lane": "doing", "status": status, "sent": status == "sent"}


def _send(thread: str, message: str, t3: str | None) -> tuple[str, str]:
    """Pass the answer to its chat. Returns (status, problem): sent, held or saved."""
    if not THREAD.match(thread):
        return "saved", "the chat id looks wrong"
    binary = t3 or os.environ.get("BOARD_T3") or shutil.which("t3")
    if not binary:
        return "saved", "the t3 command isn't on PATH"
    try:
        shown = subprocess.run([binary, "thread", "show", thread, "--json"],
                               capture_output=True, text=True, timeout=30)
        if shown.returncode != 0:
            return "saved", f"t3 couldn't find the chat (exit {shown.returncode})"
        state = json.loads(shown.stdout or "{}").get("thread", {})
        # `t3 thread send` delivers to a chat waiting on a question as that question's answer;
        # never let a board answer land on a different question.
        if state.get("pendingRequestCount"):
            return "held", "the chat is waiting on another question"
        result = subprocess.run([binary, "thread", "send", thread, message],
                                capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        return "saved", type(exc).__name__
    if result.returncode != 0:
        return "saved", f"t3 exited {result.returncode}"
    return "sent", ""


# --- the page ----------------------------------------------------------------------

STYLE = """
:root { --bg:#f7f7f5; --fg:#1d1d1b; --muted:#6b6b66; --card:#fff; --line:#e3e3de;
        --accent:#2f5bd3; --need:#fff4d6; --need-line:#e9c46a; --radius:10px; }
@media (prefers-color-scheme: dark) {
  :root { --bg:#151514; --fg:#ececea; --muted:#9d9d97; --card:#1f1f1d; --line:#33332f;
          --accent:#7d9cff; --need:#2e2817; --need-line:#8a6d1f; } }
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--fg);
       font:14px/1.45 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }
header { padding:14px 16px 4px; display:flex; gap:12px; align-items:baseline; flex-wrap:wrap; }
header h1 { font-size:18px; margin:0; }
header span { color:var(--muted); font-size:12px; }
.board { display:grid; grid-template-columns: 1.4fr 1fr 1fr 1fr; gap:12px; padding:12px 16px 24px; }
@media (max-width: 860px) { .board { grid-template-columns: 1fr; } }
.lane h2 { font-size:12px; text-transform:uppercase; letter-spacing:.06em; color:var(--muted);
           margin:4px 0 8px; display:flex; justify-content:space-between; }
.card { background:var(--card); border:1px solid var(--line); border-radius:var(--radius);
        padding:10px 12px; margin-bottom:8px; }
.need .card { background:var(--need); border-color:var(--need-line); }
.card h3 { font-size:14px; margin:0 0 4px; }
.card p { margin:4px 0; }
.meta { color:var(--muted); font-size:12px; }
.rec { font-weight:600; }
.empty { color:var(--muted); font-size:13px; padding:8px 2px; }
form { margin-top:8px; }
textarea { width:100%; min-height:44px; font:inherit; color:var(--fg); background:var(--bg);
           border:1px solid var(--line); border-radius:8px; padding:6px 8px; }
.row { display:flex; gap:6px; margin-top:6px; flex-wrap:wrap; }
button { font:inherit; border-radius:8px; border:1px solid var(--line); background:var(--card);
         color:var(--fg); padding:5px 10px; cursor:pointer; }
button.yes { background:var(--accent); border-color:var(--accent); color:#fff; }
.flash { margin:0 16px; padding:8px 12px; border-radius:8px; background:var(--card);
         border:1px solid var(--line); }
"""

SCRIPT = """
let seen = %s;
setInterval(async () => {
  const typing = [...document.querySelectorAll('textarea')].some(t => t.value.trim());
  if (typing) return;
  try {
    const now = await (await fetch('/version', {cache: 'no-store'})).text();
    if (now !== seen) location.replace('/');
  } catch (e) {}
}, 5000);
"""


def _e(value) -> str:
    return html.escape(str(value or ""), quote=True)


def _last_log(body: str) -> str:
    lines = [line[2:].strip() for line in body.splitlines() if line.startswith("- ")]
    return lines[-1] if lines else ""


def render(tasks: list[dict], token: str, stamp: str, flash: str = "") -> str:
    titles = {t["name"]: t["meta"].get("title") or t["name"] for t in tasks}
    open_names = {t["name"] for t in tasks if t["lane"] != "done"}
    columns = []
    for lane in LANES:
        items = [t for t in tasks if t["lane"] == lane]
        if lane == "done":
            items = sorted(items, key=lambda t: t["mtime"], reverse=True)[:DONE_SHOWN]
        cards = "".join(_card(t, token, titles, open_names) for t in items)
        if not cards:
            cards = f'<p class="empty">{"Nothing needs you." if lane == "needs-you" else "Empty."}</p>'
        css = "lane need" if lane == "needs-you" else "lane"
        columns.append(f'<section class="{css}"><h2><span>{LABELS[lane]}</span>'
                       f'<span>{len([t for t in tasks if t["lane"] == lane])}</span></h2>{cards}</section>')
    note = f'<p class="flash">{_e(flash)}</p>' if flash else ""
    script = SCRIPT % json.dumps(stamp)
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f"<title>Board</title><style>{STYLE}</style></head><body>"
            "<header><h1>Board</h1><span>Updates by itself. Answer what needs you here or in any chat.</span></header>"
            f'{note}<main class="board">{"".join(columns)}</main>'
            f"<script>{script}</script></body></html>")


def _card(task: dict, token: str, titles: dict, open_names: set) -> str:
    meta, name = task["meta"], task["name"]
    parts = [f"<h3>{_e(meta.get('title') or name)}</h3>"]
    if task["lane"] == "needs-you":
        if meta.get("ask"):
            parts.append(f"<p>{_e(meta['ask'])}</p>")
        if meta.get("recommend"):
            parts.append(f'<p class="rec">Recommended: {_e(meta["recommend"])}</p>')
        hidden = (f'<input type="hidden" name="token" value="{_e(token)}">'
                  f'<input type="hidden" name="name" value="{_e(name)}">')
        if meta.get("recommend"):
            parts.append(f'<form method="post" action="/answer">{hidden}'
                         f'<input type="hidden" name="answer" value="Yes, as you recommend.">'
                         f'<button class="yes" type="submit">Yes</button></form>')
        parts.append(f'<form method="post" action="/answer">{hidden}'
                     f'<textarea name="answer" placeholder="Or answer in your own words"></textarea>'
                     f'<div class="row"><button type="submit">Send</button></div></form>')
    else:
        last = _last_log(task["body"])
        if last:
            parts.append(f'<p class="meta">{_e(last)}</p>')
    parent = meta.get("parent")
    if parent:
        parts.append(f'<p class="meta">Part of: {_e(titles.get(parent, parent))}</p>')
    blockers = [b for b in (meta.get("blocked-by") or []) if b in open_names]
    if blockers and task["lane"] != "done":
        parts.append(f'<p class="meta">Waiting on: {_e(", ".join(titles.get(b, b) for b in blockers))}</p>')
    return f'<article class="card">{"".join(parts)}</article>'


# --- the server ----------------------------------------------------------------------


def make_handler(root: Path, port: int, token: str, t3: str | None = None):
    allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
    allowed_origins = {f"http://{h}" for h in allowed_hosts}

    class Handler(BaseHTTPRequestHandler):
        server_version = "Board"

        def log_message(self, *args):  # keep the terminal quiet
            pass

        def _host_ok(self) -> bool:
            return self.headers.get("Host", "") in allowed_hosts

        def _send(self, status: int, body: str, kind: str = "text/html; charset=utf-8", extra=None):
            data = body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Security-Policy",
                             "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
                             "connect-src 'self'; form-action 'self'; frame-ancestors 'self'")
            for key, value in (extra or {}).items():
                self.send_header(key, value)
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if not self._host_ok():
                return self._send(403, "Wrong host.", "text/plain; charset=utf-8")
            path = urllib.parse.urlsplit(self.path)
            if path.path == "/version":
                return self._send(200, version(root), "text/plain; charset=utf-8")
            if path.path != "/":
                return self._send(404, "Not found.", "text/plain; charset=utf-8")
            code = urllib.parse.parse_qs(path.query).get("note", [""])[0]
            self._send(200, render(load(root), token, version(root), NOTES.get(code, ERRORS.get(code, ""))))

        def do_POST(self):
            if not self._host_ok():
                return self._send(403, "Wrong host.", "text/plain; charset=utf-8")
            origin = self.headers.get("Origin")
            if origin and origin not in allowed_origins:
                return self._send(403, "Wrong origin.", "text/plain; charset=utf-8")
            if urllib.parse.urlsplit(self.path).path != "/answer":
                return self._send(404, "Not found.", "text/plain; charset=utf-8")
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                length = -1
            if length < 0 or length > MAX_BODY:
                return self._send(413, "Too long.", "text/plain; charset=utf-8")
            form = urllib.parse.parse_qs(self.rfile.read(length).decode("utf-8", "replace"))
            if not secrets.compare_digest(form.get("token", [""])[0], token):
                return self._send(403, "This page is out of date. Reload the board.", "text/plain; charset=utf-8")
            try:
                code = answer(root, form.get("name", [""])[0], form.get("answer", [""])[0], t3=t3)["status"]
            except BoardError as exc:
                code = next((k for k, v in ERRORS.items() if v == str(exc)), "error")
            self._send(303, "", extra={"Location": "/?note=" + code})

    return Handler


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Show the board.")
    parser.add_argument("--port", type=int, default=7420)
    parser.add_argument("--dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args(argv)
    root = args.dir.resolve()
    for lane in LANES:
        (root / lane).mkdir(parents=True, exist_ok=True)
    token = secrets.token_urlsafe(24)
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(root, args.port, token))
    except OSError as exc:
        if exc.errno == errno.EADDRINUSE:
            print(f"The board is already running: http://127.0.0.1:{args.port}")
            return 0
        raise
    print(f"Board: http://127.0.0.1:{args.port}  (Ctrl-C stops it)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
