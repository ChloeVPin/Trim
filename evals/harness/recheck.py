#!/usr/bin/env python3
"""Re-evaluate stored probe runs against the current probe definitions.

Use after fixing a check (a regex that missed a correct reply, say) so that old
runs do not have to be repeated. Only the named checks are recomputed.

  recheck.py --file cursorrules-nextjs --checks uses-next-safe-action [--runs results/probe_runs.jsonl]

The runs file may be the gzipped copy the repository ships; it is written back
in the same form. A record holds the first 6,000 characters of at most 12
changed files and of the reply, so a check that looks past that can score
differently here than it did live. A check that needs something the record
does not hold (the commit count on `main`, for runs recorded before probe.py
kept it) is left as recorded.
"""
from __future__ import annotations

import argparse
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402


def _needs_missing_context(check: dict, record: dict) -> bool:
    prims = (check.get("all") or []) + (check.get("any") or [])
    return any(p["type"] == "git_no_new_commits" for p in prims) and "git_commits_main" not in record


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--checks", required=True, help="comma-separated check ids")
    ap.add_argument("--runs", default=str(C.RESULTS / "probe_runs.jsonl"))
    args = ap.parse_args()
    wanted = set(args.checks.split(","))
    spec = C.load_probe(args.file)
    checks = {c["id"]: c for t in spec["tasks"] for c in t["checks"] if c["id"] in wanted}
    path = Path(args.runs)
    gz = Path(str(path) + ".gz")
    if not path.exists() and gz.exists():
        path = gz
    if not path.exists():
        sys.exit(f"no runs file at {path} (or {gz.name})")
    raw = path.read_bytes()
    text = (gzip.decompress(raw) if path.suffix == ".gz" else raw).decode("utf-8")
    out, changed, skipped = [], 0, 0
    for line in text.splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if r["file"] == args.file and not r.get("is_error"):
            ctx = {"text": r.get("text", ""), "changed": r.get("changed", {}),
                   "tool_calls": r.get("tool_calls", []), "git_branch": r.get("git_branch"),
                   "git_commits_main": r.get("git_commits_main")}
            for cid, chk in checks.items():
                if cid in r["checks"]:
                    if _needs_missing_context(chk, r):
                        skipped += 1
                        continue
                    new = C.eval_check(chk, ctx)["pass"]
                    changed += new != r["checks"][cid]
                    r["checks"][cid] = new
        out.append(json.dumps(r, ensure_ascii=False))
    data = "\n".join(out) + "\n"
    if path.suffix == ".gz":
        path.write_bytes(gzip.compress(data.encode("utf-8"), mtime=0))
    else:
        path.write_text(data)
    note = f"; {skipped} left as recorded (record lacks what the check needs)" if skipped else ""
    print(f"rechecked {sorted(checks)} in {args.file}: {changed} results changed{note}")


if __name__ == "__main__":
    main()
