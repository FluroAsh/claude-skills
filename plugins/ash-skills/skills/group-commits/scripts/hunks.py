#!/usr/bin/env python3
"""Stage selected hunks of a file and check that a regrouping lost nothing.

Used by the group-commits skill.

  hunks.py show <file>             number the unstaged hunks of <file> (zero context)
  hunks.py stage <file> <ids>      stage only those hunks, e.g. 1,3-4
  hunks.py snapshot                record the full working tree (tracked + untracked) as a tree
  hunks.py verify                  compare HEAD's tree with the snapshot

`stage` builds the new index blob itself rather than going through `git apply`, so
hunks can be picked in any combination without line offsets drifting.
"""
import os
import re
import subprocess
import sys
import tempfile

HUNK_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
NO_EOL = "\\ No newline at end of file"


def git(*args, env=None, input=None):
    r = subprocess.run(["git", *args], capture_output=True, env=env, input=input)
    if r.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed:\n{r.stderr.decode()}")
    return r.stdout


def parse_hunks(path):
    """Unstaged hunks of path, index → working tree, with zero context."""
    out = git("diff", "-U0", "--no-color", "--no-ext-diff", "--", path).decode()
    if not out:
        return []
    if "Binary files" in out:
        sys.exit(f"{path} is binary: stage it whole with git add")
    hunks, cur, last = [], None, None
    for line in out.splitlines():
        m = HUNK_RE.match(line)
        if m:
            old_start, old_len = int(m[1]), int(m[2] if m[2] is not None else 1)
            cur = {"old_start": old_start, "old_len": old_len, "header": line,
                   "minus": [], "plus": [], "plus_no_eol": False, "minus_no_eol": False}
            hunks.append(cur)
            continue
        if cur is None:
            continue  # file header lines
        if line.startswith("-"):
            cur["minus"].append(line[1:]); last = "minus"
        elif line.startswith("+"):
            cur["plus"].append(line[1:]); last = "plus"
        elif line == NO_EOL:
            cur[f"{last}_no_eol"] = True
    return hunks


def parse_ids(spec, n):
    ids = set()
    for part in spec.split(","):
        a, _, b = part.partition("-")
        lo, hi = int(a), int(b or a)
        ids.update(range(lo, hi + 1))
    bad = [i for i in ids if not 1 <= i <= n]
    if bad:
        sys.exit(f"hunk ids out of range 1..{n}: {sorted(bad)}")
    return ids


def show(path):
    hunks = parse_hunks(path)
    if not hunks:
        print(f"{path}: no unstaged hunks (new, deleted or unchanged file? stage it whole)")
        return
    for i, h in enumerate(hunks, 1):
        print(f"[{i}] {h['header']}")
        for l in h["minus"]:
            print(f"  -{l}")
        for l in h["plus"]:
            print(f"  +{l}")
    print(f"\n{len(hunks)} hunk(s)")


def stage(path, spec):
    hunks = parse_hunks(path)
    if not hunks:
        sys.exit(f"{path}: no unstaged hunks")
    chosen = parse_ids(spec, len(hunks))
    entry = git("ls-files", "-s", "--", path).decode().split()
    if not entry:
        sys.exit(f"{path} is not in the index: stage it whole with git add")
    mode = entry[0]
    old = git("show", f":{path}").decode()
    ends_nl = old.endswith("\n")
    lines = old.split("\n")
    if ends_nl:
        lines.pop()

    result, pos, final_no_eol = [], 0, not ends_nl  # pos = old lines consumed (0-based)
    for i, h in enumerate(hunks, 1):
        # zero-length old side means "insert after line old_start"
        start = h["old_start"] if h["old_len"] == 0 else h["old_start"] - 1
        result.extend(lines[pos:start])
        pos = start
        if i in chosen:
            result.extend(h["plus"])
            if pos + h["old_len"] == len(lines):
                final_no_eol = h["plus_no_eol"]
        else:
            result.extend(lines[pos:pos + h["old_len"]])
        pos += h["old_len"]
    result.extend(lines[pos:])

    content = "\n".join(result) + ("" if final_no_eol or not result else "\n")
    sha = git("hash-object", "-w", "--stdin", "--path", path, input=content.encode()).decode().strip()
    git("update-index", "--cacheinfo", f"{mode},{sha},{path}")
    print(f"staged hunks {sorted(chosen)} of {len(hunks)} in {path}")


def snapshot_ref():
    return git("rev-parse", "--git-path", "group-commits-snapshot").decode().strip()


def snapshot():
    index = git("rev-parse", "--git-path", "index").decode().strip()
    with tempfile.TemporaryDirectory() as d:
        tmp = os.path.join(d, "index")
        if os.path.exists(index):
            with open(index, "rb") as src, open(tmp, "wb") as dst:
                dst.write(src.read())
        env = {**os.environ, "GIT_INDEX_FILE": tmp}
        git("add", "-A", env=env)
        tree = git("write-tree", env=env).decode().strip()
    with open(snapshot_ref(), "w") as f:
        f.write(tree + "\n")
    print(f"snapshot tree {tree}")


def verify():
    try:
        tree = open(snapshot_ref()).read().strip()
    except FileNotFoundError:
        sys.exit("no snapshot: run `hunks.py snapshot` before regrouping")
    head = git("rev-parse", "HEAD^{tree}").decode().strip()
    if head == tree:
        print("OK: HEAD matches the snapshot exactly")
        return
    print("HEAD differs from the snapshot (left out, or changed while committing):")
    print(git("diff", "--stat", "HEAD", tree).decode())
    sys.exit(1)


def main(argv):
    cmds = {"show": (show, 1), "stage": (stage, 2), "snapshot": (snapshot, 0), "verify": (verify, 0)}
    if not argv or argv[0] not in cmds or len(argv) - 1 != cmds[argv[0]][1]:
        sys.exit(__doc__)
    fn, _ = cmds[argv[0]]
    fn(*argv[1:])


if __name__ == "__main__":
    main(sys.argv[1:])
