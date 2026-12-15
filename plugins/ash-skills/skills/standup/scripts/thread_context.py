#!/usr/bin/env python3
"""Say, per ticket, whether each Claude session's journal is current, and dump what it misses.

    thread_context.py PROJ-101 PROJ-102 [--since 2026-12-15] [--exclude SESSION_ID] [--dump DIR]

Read-only: it reads journals and session transcripts, and never messages a session.
Prints JSON, one entry per session tied to the ticket: match is "name" when the journal's
folder, file or branch names the key, "body" when only its text mentions it. status is one of:
  fresh      nothing was said in the session after the journal was last written
  stale      messages followed it (`gap_turns` of them from the user); --dump writes that slice
  stub       the journal was never filled in; --dump writes the thread (last MAX_CHARS)
  unchecked  the journal has content but no readable transcript, so it may be behind
With --since, sessions with no activity on or after that date are dropped. --exclude drops
one session by id (the one running the standup, which mentions every ticket).
"""
import argparse, glob, json, os, re, sys, tempfile
from datetime import datetime, timezone

MAX_CHARS = 60_000  # per dumped slice, newest kept
HOME = os.path.expanduser("~/.claude")


def ts(s):
    """Epoch seconds, or None when s isn't an ISO timestamp."""
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    except (AttributeError, TypeError, ValueError):
        return None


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
    try:
        fh = open(path, errors="ignore")
    except (OSError, TypeError):  # no transcript, or one that can't be read
        return out
    with fh:
        for line in fh:
            try:
                e = json.loads(line)
                m, t = text_of(e), ts(e.get("timestamp"))
            except (ValueError, AttributeError):
                continue
            if m and t is not None:
                out.append((t, *m))
    return out


def mentions(key, text):
    """True when text holds key as a whole token: PROJ-1 is not in PROJ-10."""
    return re.search(rf"(?<![A-Za-z0-9]){re.escape(key)}(?![A-Za-z0-9])", text, re.I)


def check(keys, journals, projects, since=None, dump=None, exclude=None):
    transcripts = {os.path.basename(p)[:-6]: p for p in glob.glob(os.path.join(projects, "*", "*.jsonl"))}
    results = []
    for j in sorted(glob.glob(os.path.join(journals, "*", "*.md"))):
        written = os.path.getmtime(j)  # before the read: a write in between then shows as stale, never fresh
        body = open(j, errors="ignore").read()
        front = re.match(r"\s*(?:---\s*)+(.*?)---", body, re.S)
        sid = re.search(r"^id:\s*(\S+)", body, re.M)
        if not sid or sid.group(1) == exclude:
            continue
        names = os.path.relpath(j, journals) + " " + (front.group(1) if front else "")
        prose = re.sub(r"\A\s*(?:---\s*)+.*?\n---\s*\n", "", body, count=1, flags=re.S)  # drop frontmatter
        filled = bool(re.sub(r"(?m)^#.*$|^\s*\(.*\)\s*$|\s", "", prose))  # headings and (placeholder) lines are a stub
        path = transcripts.get(sid.group(1))
        thread = None  # read once, and only for a journal that matches a key
        for key in keys:
            match = "name" if mentions(key, names) else "body" if mentions(key, body) else None
            if not match:
                continue
            if thread is None:
                thread = read_thread(path)
            last = max((t for t, _, _ in thread), default=written if filled else None)
            if last is None or (since and last < since):
                continue
            gap = thread if not filled else [m for m in thread if m[0] > written]
            turns = sum(1 for _, role, _ in gap if role == "user")
            status = "unchecked" if not thread else "stub" if not filled else "stale" if gap else "fresh"
            r = {"ticket": key, "match": match, "status": status, "gap_turns": turns, "journal": j, "journal_written": iso(written),
                 "last_activity": iso(last), "transcript": path}
            if dump and gap:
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
            if msgs is None:
                return  # a journal whose transcript is gone
            with open(os.path.join(p, name, sid + ".jsonl"), "w") as fh:
                for t, role, content in msgs:
                    stamp = datetime.fromtimestamp(t, timezone.utc).isoformat().replace("+00:00", "Z") if isinstance(t, int) else t
                    fh.write(json.dumps({"type": role, "timestamp": stamp, "message": {"content": content}}) + "\n")
        full = "## Goal\n\nBuild the row and keep the dev note in step with the ticket. Sibling: PROJ-9."
        tool = [{"type": "tool_result", "content": "x"}]
        session("feat-PROJ-1-a", "aaaaaaaa1", full, 1000, [(900, "user", "go"), (950, "assistant", [{"type": "text", "text": "done"}]), (1100, "user", tool)])
        session("feat-PROJ-2-b", "bbbbbbbb2", full, 1000, [(900, "user", "go"), (1200, "user", "also do X"), (1300, "assistant", [{"type": "text", "text": "did X"}])])
        session("feat-PROJ-3-c", "cccccccc3", "## Goal\n\n(not set yet)\n\n## State\n", 1000, [(900, "user", "go")])
        session("feat-PROJ-4-d", "dddddddd4", full, 1000, None)
        session("feat-PROJ-10-e", "eeeeeeee5", "## State\n\nShort.", 1000, [(900, "user", "go"), ("not a time", "user", "lost"), (12, "user", "lost"), (1100, "assistant", "found Y")])
        got = {r["ticket"]: r for r in check(["PROJ-1", "PROJ-2", "PROJ-3", "PROJ-4", "PROJ-10"], j, p, dump=os.path.join(d, "gap"))}
        assert [r["journal"] for r in check(["PROJ-1"], j, p)] == [got["PROJ-1"]["journal"]], "PROJ-1 must not match PROJ-10"
        assert got["PROJ-1"]["match"] == "name" and {r["match"] for r in check(["PROJ-9"], j, p)} == {"body"}
        assert got["PROJ-1"]["status"] == "fresh" and got["PROJ-1"]["gap_turns"] == 0, got["PROJ-1"]
        assert got["PROJ-2"]["status"] == "stale" and got["PROJ-2"]["gap_turns"] == 1, got["PROJ-2"]
        gap = open(got["PROJ-2"]["gap_file"]).read()
        assert "also do X" in gap and "did X" in gap and "USER: go" not in gap and "done" not in gap, gap
        assert got["PROJ-3"]["status"] == "stub" and "USER: go" in open(got["PROJ-3"]["gap_file"]).read(), got["PROJ-3"]
        assert got["PROJ-4"]["status"] == "unchecked" and "gap_file" not in got["PROJ-4"], got["PROJ-4"]
        gap = open(got["PROJ-10"]["gap_file"]).read()  # a short journal is filled; an assistant message alone makes it stale
        assert got["PROJ-10"]["status"] == "stale" and got["PROJ-10"]["gap_turns"] == 0 and "found Y" in gap and "lost" not in gap, got["PROJ-10"]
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
