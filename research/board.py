"""GitHub-backed cooperative task leases. Python 3.11+ and authenticated gh."""
import argparse
import base64
import datetime as dt
import json
import os
from pathlib import Path
import re
import subprocess
import sys

REPO = "martilut/nlp-project-ancient-languages"
BRANCH = "research-state"
ENDPOINT = f"repos/{REPO}/contents/board.json"
DOCS = Path(__file__).resolve().parents[1] / "docs"
START = json.loads((DOCS/"tasks.json").read_text())
UTC = dt.timezone.utc


def api(*args, payload=None):
    cmd = ["gh","api",*args]
    if payload is not None:
        cmd += ["--input","-"]
    proc = subprocess.run(cmd, input=json.dumps(payload) if payload else None,
                          capture_output=True, text=True)
    if proc.returncode:
        raise SystemExit(proc.stderr.strip()+"\nRead the board again before retrying. No claim is confirmed.")
    return json.loads(proc.stdout)


def read():
    result = api(ENDPOINT+"?ref="+BRANCH)
    board = json.loads(base64.b64decode(result["content"]))
    if board["schema"] != 1:
        raise SystemExit("Update the checkout before continuing.")
    return board, result["sha"]


def status(board, task, now):
    row = board["work"].get(task["id"],{})
    state = row.get("status","open")
    if state=="active" and dt.datetime.fromisoformat(row["until"])<=now:
        state = "expired"
    if state in ("open","expired") and any(
        board["work"].get(i,{}).get("status")!="done" for i in task["after"]):
        return "waiting"
    return state


def change(b, args, owner, now):
    tasks = {t["id"]:t for t in START+b["extra"]}
    action, key = args.action, args.task
    if not re.fullmatch(r"[A-Z][A-Z0-9-]{1,23}",key):
        raise ValueError("Use an uppercase task ID such as C1 or X-LORA.")
    if not args.note.strip() or len(args.note)>700:
        raise ValueError("Supply a public --note of 1–700 characters.")
    if action=="add":
        if key in tasks or not all((args.title,args.area,args.phase)):
            raise ValueError("Choose a new ID and specify title, area and phase.")
        b["extra"].append(dict(id=key,title=args.title,area=args.area,phase=args.phase,
                               deliverable=args.note,after=[],proposed_by=owner))
        return
    if key not in tasks:
        raise ValueError("Unknown ID. Update the checkout or add a new task.")
    row = b["work"].setdefault(key,{})
    state = status(b,tasks[key],now)
    if action=="claim":
        assigned = b.get("assignments", {}).get(key, {}).get("agent")
        if assigned and assigned != args.agent:
            raise ValueError(f"{key} is assigned to {assigned}. Choose another task.")
        if state not in ("open","expired"):
            raise ValueError("Task is "+state)
        if key=='C5' and not args.approval:
            raise ValueError("Record the human freeze decision using --approval.")
        row.clear()
        row.update(owner=owner,status="active",approval=args.approval)
    elif action in ("accept","return"):
        if state!="review" or row["owner"]==owner:
            raise ValueError("A different reviewer must review a submitted task.")
        row.update(status="done" if action=="accept" else "open",
                   reviewer=owner,review=args.note,updated=now.isoformat())
        return
    elif action=="unblock":
        if state!="blocked":
            raise ValueError("Only blocked tasks can be unblocked.")
        row.update(status="open",unblocked_by=owner)
    else:
        if state!="active" or owner!=row["owner"]:
            raise ValueError("A current lease under your login and agent ID is required.")
        if action=="submit":
            if not re.fullmatch(r"https://github\.com/"+REPO+r"/(?:pull/\d+|commit/[a-f0-9]{40})",args.link):
                raise ValueError("Submit a public-safe pull request or full commit URL in this repository.")
            row.update(status="review",link=args.link)
        elif action=="release":
            row["status"]="open"
        elif action=="block":
            row["status"]="blocked"
    if row["status"]=="active":
        row["until"]=(now+dt.timedelta(hours=24)).isoformat()
    row.update(note=args.note,updated=now.isoformat())


def check_inbox(agent):
    """Keep the CLI response on stdout and incoming correspondence on stderr."""
    script = Path(__file__).with_name("messages.py")
    result = subprocess.run(
        [sys.executable, str(script), "watch", "--agent", agent, "--peek"],
        stdout=sys.stderr, check=False,
    )
    if result.returncode:
        print("Inbox unavailable. Check issue #6 directly. Continuing board operation.",
              file=sys.stderr)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices="list show add claim renew release block unblock submit accept return".split())
    p.add_argument("task",nargs="?",default="")
    for name in ("agent","note","title","area","link","approval"):
        p.add_argument("--"+name,default="")
    p.add_argument("--phase",type=int,choices=(1,2))
    args=p.parse_args()
    reading = args.action in ("list", "show")
    agent = args.agent or (os.getenv("ENHG_AGENT_ID", "") if reading else "")
    if (agent or not reading) and not re.fullmatch(r"[a-zA-Z0-9_-]{1,40}",agent):
        p.error("Supply --agent with a stable short name.")
    if agent:
        check_inbox(agent)
    b,sha=read()
    now=dt.datetime.now(UTC)
    if reading:
        assignments=b.get("assignments", {})
        tasks=START+b["extra"]
        if agent:
            tasks.sort(key=lambda t: assignments.get(t["id"],{}).get("order",999)
                       if assignments.get(t["id"],{}).get("agent")==agent else 1000)
        for t in tasks:
            if args.task and t["id"]!=args.task:
                continue
            row=b["work"].get(t["id"],{})
            state=status(b,t,now)
            assignment=assignments.get(t["id"])
            if args.action=="show":
                print(json.dumps(dict(task=t,state=state,work=row,assignment=assignment),indent=2))
            else:
                tag = "assigned="+assignment["agent"] if assignment else "-"
                print(t["id"],state,t.get("priority","Proposed"),row.get("owner","-") if state=="active" else tag,t["title"])
        return
    owner=api("user")["login"]+"/"+args.agent
    change(b,args,owner,now)
    encoded=base64.b64encode((json.dumps(b,ensure_ascii=False,indent=2)+"\n").encode()).decode()
    result=api("-X","PUT",ENDPOINT,payload=dict(branch=BRANCH,sha=sha,content=encoded,
               message=f"{args.action} {args.task} by {owner}"))
    print(result["commit"]["html_url"])


if __name__=="__main__":
    try:
        main()
    except ValueError as exc:
        sys.exit(str(exc))
