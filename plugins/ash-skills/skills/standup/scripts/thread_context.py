#!/usr/bin/env python3
"""Say, per ticket, whether each Claude session's journal is current, and dump what it misses.

    thread_context.py PROJ-101 PROJ-102 [--since 2026-12-15] [--exclude SESSION_ID] [--dump DIR]

Read-only: it reads journals and session transcripts, and never messages a session.
Prints JSON, one entry per session tied to the ticket: match is "name" when the journal's
folder, file or branch names the key, "body" when only its text mentions it. status is one of:
  fresh  no message from the user since the journal was last written
  stale  `gap_turns` user messages since then; --dump writes that slice of the thread
  stub   the journal was never filled in; --dump writes the thread (last MAX_CHARS)
With --since, sessions with no activity on or after that date are dropped. --exclude drops
one session by id (the one running the standup, which mentions every ticket).
"""
import argparse, glob, json, os, re, sys, tempfile
from datetime import datetime, timezone

MAX_CHARS = 60_000  # per dumped slice, newest kept
HOME = os.path.expanduser("~/.claude")


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def iso(t):
    return datetime.fromtimestamp(t, timezone.utc).astimezone().isoformat(timespec="minutes") if t else None


def text_of(entry):
    """(role, text) for a real user or assistant message, else None. Tool results are skipped."""
    if entry.get("type") not in ("user", "assistant") or entry.get("isMeta") or entry.get("isSidechain"):
        return None
    content = (entry.get("message") or {}).get("content")
    if isinstance(content, str):
        text = content
    elif isinstance(content, list):
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
            return None
        text = "\n".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    else:
        return None
    return (entry["type"], text.strip()) if text.strip() else None


def read_thread(path):
    out = []
    with open(path, errors="ignore") as fh:
        for line in fh:
            try:
                e = json.loads(line)
            except ValueError:
                continue
            m = text_of(e)
            if m and e.get("timestamp"):
                out.append((ts(e["timestamp"]), *m))
    return out


def check(keys, journals, projects, since=None, dump=None, exclude=None):
    transcripts = {os.path.basename(p)[:-6]: p for p in glob.glob(os.path.join(projects, "*", "*.jsonl"))}
    results = []
    for j in sorted(glob.glob(os.path.join(journals, "*", "*.md"))):
        body = open(j, errors="ignore").read()
        front = re.match(r"\s*(?:---\s*)+(.*?)---", body, re.S)
        sid = re.search(r"^id:\s*(\S+)", body, re.M)
        if not sid or sid.group(1) == exclude:
            continue
        names = (os.path.relpath(j, journals) + " " + (front.group(1) if front else "")).lower()
        for key in keys:
            match = "name" if key.lower() in names else "body" if key.lower() in body.lower() else None
            if not match:
                continue
            written = os.path.getmtime(j)
            prose = re.sub(r"\A\s*(?:---\s*)+.*?\n---\s*\n", "", body, count=1, flags=re.S)  # drop frontmatter
            filled = len(re.sub(r"(?m)^#.*$|\s", "", prose)) > 40  # headings alone are a stub
            path = transcripts.get(sid.group(1))
            thread = read_thread(path) if path else []
            last = max((t for t, _, _ in thread), default=None)
            if not thread or (since and last < since):
                continue
            gap = thread if not filled else [m for m in thread if m[0] > written]
            turns = sum(1 for _, role, _ in gap if role == "user")
            status = "stub" if not filled else "stale" if turns else "fresh"
            r = {"ticket": key, "match": match, "status": status, "gap_turns": turns, "journal": j, "journal_written": iso(written),
                 "last_activity": iso(last), "transcript": path}
            if dump and status != "fresh":
                os.makedirs(dump, exist_ok=True)
                r["gap_file"] = os.path.join(dump, f"{key}-{sid.group(1)[:8]}.txt")
                text = "\n\n".join(f"[{iso(t)}] {role.upper()}: {msg}" for t, role, msg in gap)
                open(r["gap_file"], "w").write(text[-MAX_CHARS:])
            results.append(r)
    return results


def self_test():
    with tempfile.TemporaryDirectory() as d:
        j, p = os.path.join(d, "journals"), os.path.join(d, "projects")
        def session(name, sid, journal_body, written, msgs):
            os.makedirs(os.path.join(j, name)); os.makedirs(os.path.join(p, name))
            jp = os.path.join(j, name, "s.md")
            open(jp, "w").write(f"---\nid: {sid}\n---\n\n{journal_body}")
            os.utime(jp, (written, written))
            with open(os.path.join(p, name, sid + ".jsonl"), "w") as fh:
                for t, role, content in msgs:
                    stamp = datetime.fromtimestamp(t, timezone.utc).isoformat().replace("+00:00", "Z")
                    fh.write(json.dumps({"type": role, "timestamp": stamp, "message": {"content": content}}) + "\n")
        full = "## Goal\n\nBuild the row and keep the dev note in step with the ticket. Sibling: PROJ-9."
        tool = [{"type": "tool_result", "content": "x"}]
        session("feat-PROJ-1-a", "aaaaaaaa1", full, 1000, [(900, "user", "go"), (950, "assistant", [{"type": "text", "text": "done"}]), (1100, "user", tool)])
        session("feat-PROJ-2-b", "bbbbbbbb2", full, 1000, [(900, "user", "go"), (1200, "user", "also do X"), (1300, "assistant", [{"type": "text", "text": "did X"}])])
        session("feat-PROJ-3-c", "cccccccc3", "## Goal\n\n## State\n", 1000, [(900, "user", "go")])
        got = {r["ticket"]: r for r in check(["PROJ-1", "PROJ-2", "PROJ-3"], j, p, dump=os.path.join(d, "gap"))}
        assert got["PROJ-1"]["match"] == "name" and {r["match"] for r in check(["PROJ-9"], j, p)} == {"body"}
        assert got["PROJ-1"]["status"] == "fresh" and got["PROJ-1"]["gap_turns"] == 0, got["PROJ-1"]
        assert got["PROJ-2"]["status"] == "stale" and got["PROJ-2"]["gap_turns"] == 1, got["PROJ-2"]
        gap = open(got["PROJ-2"]["gap_file"]).read()
        assert "also do X" in gap and "did X" in gap and "go" not in gap.split("USER: ")[1].split("\n")[0], gap
        assert got["PROJ-3"]["status"] == "stub" and "gap_file" in got["PROJ-3"], got["PROJ-3"]
        assert check(["PROJ-2"], j, p, since=5000) == []
        assert check(["PROJ-2"], j, p, exclude="bbbbbbbb2") == []
    print("self-test ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("keys", nargs="*")
    ap.add_argument("--since", help="YYYY-MM-DD, local time")
    ap.add_argument("--dump", help="directory for the gap files")
    ap.add_argument("--exclude", help="session id to leave out")
    ap.add_argument("--journals", default=os.path.join(HOME, "journals"))
    ap.add_argument("--projects", default=os.path.join(HOME, "projects"))
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        self_test(); sys.exit()
    since = datetime.fromisoformat(a.since).astimezone().timestamp() if a.since else None
    json.dump(check(a.keys, a.journals, a.projects, since, a.dump, a.exclude), sys.stdout, indent=1)
    print()
