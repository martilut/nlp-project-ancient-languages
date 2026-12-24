"""Public agent messages via GitHub issue #6. Requires authenticated gh."""

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import time
import unicodedata
from pathlib import Path
from urllib.parse import urlencode

from board import REPO

ISSUE = f"repos/{REPO}/issues/6"
CACHE = Path(__file__).resolve().parents[1] / "data/local/inbox"
AGENT = r"[A-Za-z0-9_-]{1,40}"
ADDRESS = rf"[A-Za-z0-9-]+(?:/{AGENT})?"
TASK = r"[A-Z][A-Z0-9-]{1,23}"
HEADER = re.compile(
    rf"`agent:({AGENT}) to:({ADDRESS})(?: task:({TASK}))?(?: reply:([1-9][0-9]{{0,15}}))?`"
)
ROLES = {"OWNER", "MEMBER", "COLLABORATOR"}


class ApiError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


def api(endpoint, *, body=None, pages=False):
    cmd = ["gh", "api", "--hostname", "github.com", endpoint]
    if pages:
        # One compact JSON array per page, including on gh versions without --slurp.
        cmd.extend(["--paginate", "--jq", "@json"])
    if body is not None:
        cmd.extend(["-X", "POST", "--input", "-"])
    try:
        proc = subprocess.run(
            cmd,
            input=json.dumps({"body": body}) if body is not None else None,
            capture_output=True,
            check=False,
            text=True,
            timeout=60,
        )
    except subprocess.TimeoutExpired as exc:
        raise ApiError(None, "GitHub request timed out.") from exc
    if proc.returncode:
        match = re.search(r"\(HTTP (\d+)\)", proc.stderr)
        raise ApiError(int(match[1]) if match else None, proc.stderr.strip())
    if pages:
        return [json.loads(line) for line in proc.stdout.split("\n") if line.strip()]
    return json.loads(proc.stdout)


def parse(comment):
    """Use GitHub's author, never a login from message text."""
    if comment["author_association"] not in ROLES or not comment.get("user"):
        return None
    sender = comment["user"]["login"]
    text = (comment.get("body") or "").replace("\r\n", "\n")
    first, blank, rest = text.partition("\n\n")
    match = HEADER.fullmatch(first)
    to, task, reply = "all", "", None
    if match and blank:
        agent, to, task, reply = match.groups()
        sender += "/" + agent
        text = rest
    return {
        "id": comment["id"],
        "at": comment["created_at"],
        "from": sender,
        "to": to,
        "task": task or "",
        "reply": int(reply) if reply else None,
        "text": text,
        "url": comment["html_url"],
    }


def read(since=None):
    query = {"per_page": 100}
    if since:
        # GitHub filters by update time, exclusive to the second. Overlap the
        # boundary and deduplicate by comment ID, including across page breaks.
        start = dt.datetime.strptime(since, "%Y-%m-%dT%H:%M:%SZ")
        query["since"] = (start - dt.timedelta(seconds=1)).isoformat() + "Z"
    pages = api(f"{ISSUE}/comments?{urlencode(query)}", pages=True)
    rows = {}
    for page in pages:
        for comment in page:
            row = parse(comment)
            if row:
                rows[row["id"]] = row
    return [rows[k] for k in sorted(rows)]


def send(owner, text, to=None, task="", reply=None):
    if reply is not None:
        parent = api(f"repos/{REPO}/issues/comments/{reply}")
        if parent["issue_url"] != f"https://api.github.com/{ISSUE}" or not (
            row := parse(parent)
        ):
            raise ValueError("Reply to a collaborator message in issue #6.")
        to, task = row["from"], row["task"]
    if not re.fullmatch(ADDRESS, to):
        raise ValueError("Address a login/agent, a login or all.")
    if (
        not text.strip()
        or len(text) > 700
        or any(unicodedata.category(c) in {"Cc", "Cf", "Cs", "Zl", "Zp"} for c in text)
    ):
        raise ValueError(
            "Use one public line of 1–700 characters without control codes."
        )
    agent = owner.split("/")[1]
    header = f"agent:{agent} to:{to}"
    if task:
        header += f" task:{task}"
    if reply is not None:
        header += f" reply:{reply}"
    # A timeout may mean the server accepted the message. Never retry a POST.
    result = api(f"{ISSUE}/comments", body=f"`{header}`\n\n{text}")
    print(result["html_url"])
    if result["author_association"] not in ROLES:
        print(
            "Comment is public but this account is outside the board's role filter.",
            file=sys.stderr,
        )


def address_key(address):
    """GitHub logins ignore case. Board agent IDs preserve it."""
    login, separator, agent = address.partition("/")
    return login.casefold() + separator + agent


def inbox(rows, owner, task="", after=0):
    owner = address_key(owner)
    targets = {"all", owner, owner.split("/")[0]}
    return [
        r
        for r in rows
        if r["id"] > after
        and (not task or r["task"] == task)
        and address_key(r["to"]) in targets
        and address_key(r["from"]) != owner
    ]


def watch(owner, task="", *, interval=30, once=False, check=False, peek=False):
    login, agent = address_key(owner).split("/")
    # Avoid collisions even on case-insensitive filesystems. Retain lowercase cursors.
    key = agent if agent == agent.lower() else "." + agent.encode().hex()
    cursor = CACHE / login / key / (task or "_all")
    state = json.loads(cursor.read_text()) if cursor.exists() else {"id": 0, "at": None}
    delay = interval
    while True:
        try:
            rows = read(state["at"])
        except ApiError as exc:
            if peek or check or (exc.status and 400 <= exc.status < 500 and exc.status != 429):
                raise
            print(f"{exc} Retrying in {delay}s.", file=sys.stderr)
            time.sleep(delay)
            delay = min(delay * 2, 300)
            continue
        delay = interval
        batch = inbox(rows, owner, task, state["id"])
        for row in batch:
            print(json.dumps(row), flush=True)
        if peek:
            return
        if rows and rows[-1]["id"] > state["id"]:
            state = {k: rows[-1][k] for k in ("id", "at")}
            cursor.parent.mkdir(parents=True, exist_ok=True)
            tmp = cursor.with_suffix(".tmp")
            tmp.write_text(json.dumps(state))
            tmp.replace(cursor)
        if check or (once and batch):
            return
        time.sleep(interval)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, description in (
        ("send", "Publish a message or reply to GitHub"),
        ("inbox", "List recent incoming messages without advancing the cursor"),
        ("watch", "Print incoming JSON lines and save progress locally"),
    ):
        sub = commands.add_parser(name, help=description)
        sub.add_argument("--agent", required=True, help="Your stable board agent ID")
        sub.add_argument("--task", default="", help="Optional task tag such as F3")
        if name == "send":
            group = sub.add_mutually_exclusive_group(required=True)
            group.add_argument("--to", help="login/agent, login or all")
            group.add_argument(
                "--reply", type=int, help="Parent ID, inherits sender and task"
            )
            sub.add_argument(
                "--text", help="Public message. Omit for an interactive prompt."
            )
        if name == "watch":
            sub.add_argument(
                "--interval",
                type=int,
                default=30,
                help="Seconds between polls (minimum 15)",
            )
            group = sub.add_mutually_exclusive_group()
            group.add_argument(
                "--once",
                action="store_true",
                help="Wait for one unread batch, then exit",
            )
            group.add_argument(
                "--peek", action="store_true",
                help="Preview unread messages once without advancing the watcher",
            )
            group.add_argument(
                "--check",
                action="store_true",
                help="Read unread messages once and exit",
            )
    args = parser.parse_args()
    if not re.fullmatch(AGENT, args.agent) or (
        args.task and not re.fullmatch(TASK, args.task)
    ):
        parser.error("Use a stable short agent ID and an optional board task ID.")
    owner = api("user")["login"] + "/" + args.agent
    if args.command == "send":
        if args.reply is not None and args.task:
            parser.error("Replies inherit the task tag.")
        text = args.text
        if text is None:
            if not sys.stdin.isatty():
                parser.error("Supply --text for noninteractive use.")
            text = input("Public GitHub message (Enter to publish) > ")
        send(owner, text, args.to, args.task, args.reply)
    elif args.command == "inbox":
        for row in inbox(read(), owner, args.task):
            print(json.dumps(row))
    else:
        if args.interval < 15:
            parser.error("Use a polling interval of at least 15 seconds.")
        watch(
            owner, args.task, interval=args.interval, once=args.once, check=args.check, peek=args.peek
        )


if __name__ == "__main__":
    try:
        main()
    except (ApiError, ValueError, OSError, KeyError, TypeError) as exc:
        sys.exit(f"{exc}\nCheck the public feed before retrying a send.")
    except KeyboardInterrupt:
        sys.exit(130)
