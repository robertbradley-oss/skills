"""Read-only, local comparison for several explicitly named Git worktrees."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys


def snapshot(directory):
    root = Path(directory).resolve(strict=True)
    if not (root / ".git").exists():
        raise ValueError("Select a Git worktree root, not a subdirectory.")

    # An inherited GIT_DIR or index override can silently select a different project.
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env.update(GIT_TERMINAL_PROMPT="0", GIT_ALLOW_PROTOCOL="")

    def git(*args, optional=False):
        cmd = ["git", "--no-optional-locks", "--no-lazy-fetch",
               "-c", "core.fsmonitor=false", "-c", "core.untrackedCache=false", *args]
        p = subprocess.run(cmd, cwd=root, env=env, stdin=subprocess.DEVNULL,
                           capture_output=True, timeout=25)
        if p.returncode:
            if optional and p.returncode == 1:
                return None
            raise ValueError("Cannot read Git " + args[0] + " for this worktree.")
        return p.stdout.decode("utf-8", "replace").rstrip("\n")

    if git("rev-parse", "--show-prefix") != "":
        raise ValueError("Git resolved a different worktree.")
    records = git("status", "--porcelain=v2", "--branch", "--no-renames", "-z",
                  "--untracked-files=all", "--ignore-submodules=none").split("\0")
    headers = dict(r[2:].split(" ", 1) for r in records if r.startswith("# branch."))
    head = headers["branch.oid"]
    changed = [r[2:4] for r in records if r.startswith("1 ")]
    item = dict(path=str(root), branch=headers["branch.head"], head=head,
                staged=sum(x[0] != "." for x in changed),
                unstaged=sum(x[1] != "." for x in changed),
                untracked=sum(r.startswith("? ") for r in records),
                conflicted=sum(r.startswith("u ") for r in records))
    ref = git("symbolic-ref", "-q", "refs/remotes/origin/HEAD", optional=True)
    item["cached_default"] = None
    if ref and ref.startswith("refs/remotes/origin/"):
        tip = git("rev-parse", "--verify", "-q", ref + "^{commit}", optional=True)
        if tip:
            base = item["cached_default"] = dict(ref=ref, commit=tip)
            if head != "(initial)" and git("rev-parse", "--is-shallow-repository") == "false":
                ahead, behind = git("rev-list", "--left-right", "--count", head + "..." + tip).split()
                base.update(ahead=int(ahead), behind=int(behind))
    if git("rev-parse", "--verify", "-q", "HEAD", optional=True) != (None if head == "(initial)" else head):
        raise ValueError("HEAD changed during inspection. Check again.")
    return item


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roots", nargs="+", help="Trusted local Git worktree roots")
    projects = []
    for path in parser.parse_args().roots:
        try:
            projects.append(snapshot(path))
        except (KeyError, OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as exc:
            projects.append(dict(path=path, error=str(exc)))
    print(json.dumps(dict(evidence="Local only. Cached refs cannot establish release or deployment.",
                          projects=projects), indent=2))
    return int(any("error" in p for p in projects))


if __name__ == "__main__":
    sys.exit(main())
