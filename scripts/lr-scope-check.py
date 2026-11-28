#!/usr/bin/env python3
"""Scope check for LR auto-fix (decisió de la Coco 28/11/2026).

A fix may only change the items that the issue names. For every changed JSON
file under src/data/practice/ or src/data/quizzes/ this script compares the
base version with the working tree and lists the changed «units» (an item of a
list: question / sentence / pair / item, or a section-level field such as a
subtitle). A unit is «referenced» when the issue (title + body) names it:

  * item units: the section is named (practice files only) AND either the item
    number appears in the issue (1-based; «Q17», «17–20», «2, 6 i 8» all count)
    or a quoted text of the issue (>= 8 chars) occurs in the old item (or an
    old string of the item >= 12 chars occurs in the issue);
  * section-level units (title, subtitle, labels...): the section is named, or
    an old string of the field (>= 12 chars) occurs in the issue.

Anything else is out of scope: exit 1 and the workflow hands the issue to
Coco (lr-needs-coco). Lesson .md files and components are not checked here
(prompt rule only).

Usage: lr-scope-check.py --base <sha> --issue-file <file> --files <file-with-paths>
       lr-scope-check.py --self-test
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys

SECTION_WORDS = {
    "gapFill": ["fill the gap", "fill in the gap", "gap-fill", "gap fill", "gapfill", "omplir"],
    "wordOrder": ["put it in order", "word order", "word-order", "order"],
    "matching": ["match"],
    "timedMC": ["beat the clock", "timed", "contrarellotge"],
    "errorCorrection": ["find the mistake", "spot the mistake", "error correction", "troba l"],
    "levelCheck": ["level check", "level-check"],
    "grammar": ["grammar", "orderaux"],
}


def norm(s: str) -> str:
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("«", '"').replace("»", '"').replace("\u00a0", " ")
    return re.sub(r"\s+", " ", s).strip().lower()


def issue_numbers(text: str) -> set[int]:
    t = re.sub(r"https?://\S+", " ", text)
    t = re.sub(r"HQ-\d+", " ", t)
    t = re.sub(r"#\d+", " ", t)
    t = re.sub(r"\b\d{1,2}/\d{1,2}(/\d{2,4})?\b", " ", t)  # dates and ~14/20
    t = re.sub(r"\b\d{4}\b", " ", t)
    nums: set[int] = set()
    pre = r"(?:(?<![A-Za-z\d.])|(?<=[Qq]))"
    for a, b in re.findall(pre + r"(\d{1,3})\s*[–—-]\s*[Qq]?(\d{1,3})(?!\d)", t):
        a, b = int(a), int(b)
        if 0 < a <= b <= 60:
            nums.update(range(a, b + 1))
    nums.update(int(x) for x in re.findall(pre + r"(\d{1,3})(?![\d]|\.\d)", t))
    return nums


def quoted(text: str) -> list[str]:
    out = []
    for m in re.finditer(r"«([^»]+)»|“([^”]+)”|\"([^\"]+)\"|‘([^’]{8,})’", text):
        q = next(g for g in m.groups() if g)
        q = norm(q).strip(" .…")
        q = q.replace("…", "").replace("...", "")
        for part in re.split(r"\s*…\s*|\s*\.\.\.\s*", q):
            part = part.strip(" .")
            if len(part) >= 8:
                out.append(part)
    return out


def strings(x) -> list[str]:
    if isinstance(x, str):
        return [x]
    if isinstance(x, list):
        return [s for v in x for s in strings(v)]
    if isinstance(x, dict):
        return [s for v in x.values() for s in strings(v)]
    return []


def diff_paths(a, b, path=()):
    if type(a) != type(b):
        yield path
    elif isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                yield path + (k,)
            else:
                yield from diff_paths(a[k], b[k], path + (k,))
    elif isinstance(a, list):
        if len(a) != len(b):
            yield path + ("<length>",)
        for i, (x, y) in enumerate(zip(a, b)):
            yield from diff_paths(x, y, path + (i,))
    elif a != b:
        yield path


def get(obj, path):
    for p in path:
        if p == "<length>":
            return obj
        obj = obj[p]
    return obj


def check_file(path: str, old, new, issue: str):
    findings = []
    nissue = norm(issue)
    nums = issue_numbers(issue)
    quotes = quoted(issue)
    is_practice = "/practice/" in path
    units = {}
    for p in diff_paths(old, new):
        cut = next((i for i, x in enumerate(p) if isinstance(x, int)), None)
        unit = p[: cut + 1] if cut is not None else p
        if p and p[-1] == "<length>" and cut is None:
            unit = p[:-1]
        units.setdefault(unit, []).append(p)
    for unit in sorted(units, key=lambda u: tuple(str(x) for x in u)):
        top = unit[0] if unit else ""
        try:
            old_part = get(old, unit)
        except (KeyError, IndexError, TypeError):
            old_part = None
        old_strs = [norm(s) for s in strings(old_part)] if old_part is not None else []
        old_blob = " | ".join(old_strs)
        text_hit = any(q in old_blob for q in quotes) or any(len(s) >= 12 and s in nissue for s in old_strs)
        section_named = (not is_practice) or any(w in nissue for w in SECTION_WORDS.get(top, [top.lower()]))
        idx = unit[-1] if unit and isinstance(unit[-1], int) else None
        if idx is not None:
            num_hit = (idx + 1) in nums
            ok = (section_named and num_hit) or (text_hit and section_named)
            why = f"{'.'.join(map(str, unit[:-1]))} item {idx + 1}"
        else:
            ok = section_named or text_hit
            why = ".".join(map(str, unit)) or "(root)"
        if not ok:
            findings.append(why)
    return findings


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base")
    ap.add_argument("--issue-file")
    ap.add_argument("--files")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--worktree-rev", help="compare base with this git rev instead of the working tree (backtests)")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    issue = open(a.issue_file, encoding="utf-8").read()
    files = [l.strip() for l in open(a.files, encoding="utf-8") if l.strip()]
    bad = []
    checked = 0
    for f in files:
        if not re.match(r"^src/data/(practice|quizzes)/[^/]+\.json$", f):
            continue
        checked += 1
        old = json.loads(subprocess.check_output(["git", "show", f"{a.base}:{f}"]))
        if a.worktree_rev:
            new = json.loads(subprocess.check_output(["git", "show", f"{a.worktree_rev}:{f}"]))
        else:
            new = json.load(open(f, encoding="utf-8"))
        for w in check_file(f, old, new, issue):
            bad.append(f"{f}: {w}")
    print(f"scope-check: {checked} JSON file(s) checked")
    if bad:
        print("OUT OF SCOPE (changed but not named by the issue):")
        for b in bad:
            print("  -", b)
        return 1
    print("scope-check: OK")
    return 0


def self_test() -> int:
    old = {"errorCorrection": {"subtitle": "Tap the word you think is wrong.", "items": [{"tokens": ["I", "go"], "message": "Use went."}, {"tokens": ["She", "done"], "message": "Done is a participle."}]}}
    new = json.loads(json.dumps(old))
    new["errorCorrection"]["items"][1]["message"] = "Changed."
    assert check_file("src/data/practice/x.json", old, new, "Find the mistake 2: feedback is wrong") == []
    assert check_file("src/data/practice/x.json", old, new, "Find the mistake 1: feedback is wrong") != []
    assert check_file("src/data/practice/x.json", old, new, "Fill the gaps 2") != []
    assert check_file("src/data/practice/x.json", old, new, "Find the mistake: «Done is a participle.» no explica") == []
    new2 = json.loads(json.dumps(old)); new2["errorCorrection"]["subtitle"] = "x"
    assert check_file("src/data/practice/x.json", old, new2, "Find the mistake intro") == []
    assert check_file("src/data/practice/x.json", old, new2, "Level check 2") != []
    assert issue_numbers("Fill the gaps 2, 6, 8, 14 i 20 (~14/20, #603, HQ-470)") >= {2, 6, 8, 14, 20}
    assert 603 not in issue_numbers("#603 HQ-470")
    assert issue_numbers("Q17–Q20") == {17, 18, 19, 20}
    print("self-test OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
