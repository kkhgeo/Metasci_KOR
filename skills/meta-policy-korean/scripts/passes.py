#!/usr/bin/env python3
"""passes.py: keep every version of a text under revision, and say whether to go on.

    python passes.py start draft.md      keep the draft as v0
    python passes.py save  draft.md      after a pass: keep v1, v2, ... and judge
    python passes.py restore draft.md 2  put v2 back into draft.md

Files go to `draft_passes/` beside the text: v0.md, v1.md, ..., review1.md, ..., log.md.
`save` refuses to keep version N until reviewN.md exists, so a pass cannot be skipped
without leaving a gap. The model writes reviewN.md; this script only reads that it is there.

`save` compares the text with the version before it, sentence by sentence, and prints NEXT
or STOP:

  NEXT   the three questions (argument, evidence, reading) are not all asked yet, or the
         last pass still changed the text by SMALL or more, or brought back a cut sentence
  STOP   the change was smaller than SMALL, or LIMIT passes are done

It warns when the text grew in two passes running, and when a sentence that an earlier pass
cut has come back. It cannot tell whether a version is better. That is for a reader.

Standard library only. Exit 0 when a version was kept, 1 when refused.
"""

from __future__ import annotations

import argparse
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

__version__ = "1.0.0"

QUESTIONS = ["논증", "근거", "읽기"]
SMALL = 0.10   # share of the text changed, below which another pass is not worth it
LIMIT = 4      # passes
SAME = 0.5     # two sentences at least this alike are one sentence, reworded
BACK = 0.85    # an added sentence this like an old one has come back

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")


def write(path: Path, text: str) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def sentences(text: str) -> list[str]:
    """Split Korean prose. A full stop after a digit or a Latin letter does not end a
    sentence, so `2026. 12. 31.` and `et al. (2023)` stay whole."""
    out: list[str] = []
    block: list[str] = []

    def flush() -> None:
        joined = " ".join(" ".join(block).split())
        block.clear()
        for part in re.split(r"(?<=[^\sA-Za-z0-9][.?!])\s+|(?<=[.?!][”’\"'」』)])\s+", joined):
            if part:
                out.append(part)

    for line in text.split("\n"):
        s = line.strip()
        if not s:
            flush()
        elif re.match(r"(#{1,6}\s|\||[-*+]\s|\d+[.)]\s)", s):
            flush()
            block.append(s)
            if s[0] in "#|":
                flush()
        else:
            block.append(s)
    flush()
    return out


def alike(a: str, b: str) -> float:
    m = SequenceMatcher(None, a, b, autojunk=False)
    return m.ratio() if m.quick_ratio() >= SAME else 0.0


def compare(old: list[str], new: list[str]) -> dict:
    rest = list(new)
    kept, cut = [], []
    for s in old:
        if s in rest:
            rest.remove(s)
            kept.append(s)
        else:
            cut.append(s)
    pairs = sorted(((alike(a, b), i, j) for i, a in enumerate(cut) for j, b in enumerate(rest)),
                   reverse=True)
    used_a, used_b, changed = set(), set(), []
    for r, i, j in pairs:
        if r < SAME:
            break
        if i not in used_a and j not in used_b:
            used_a.add(i)
            used_b.add(j)
            changed.append((r, cut[i], rest[j]))
    added = [s for j, s in enumerate(rest) if j not in used_b]
    cut = [s for i, s in enumerate(cut) if i not in used_a]
    # kept sentences that stand in another order than before
    order = [s for s in new if s in kept]
    in_order = sum(b.size for b in SequenceMatcher(None, kept, order, autojunk=False)
                   .get_matching_blocks())
    size = sum(map(len, old)) + sum(map(len, new))
    diff = (sum(map(len, added)) + sum(map(len, cut))
            + sum((1 - r) * (len(a) + len(b)) for r, a, b in changed))
    return {"added": added, "cut": cut, "changed": changed,
            "moved": len(kept) - in_order, "share": diff / size if size else 0.0}


def folder(text: Path) -> Path:
    return text.with_name(text.stem + "_passes")


def last(d: Path) -> int:
    ns = [int(m[1]) for p in d.glob("v*.md") if (m := re.fullmatch(r"v(\d+)\.md", p.name))]
    return max(ns, default=-1)


def length(ss: list[str]) -> int:
    return sum(map(len, ss))


def question(n: int) -> str:
    return QUESTIONS[n - 1] if n <= len(QUESTIONS) else "전체 다시"


def start(text: Path) -> int:
    d = folder(text)
    if last(d) >= 0:
        print(f"거절: {d} 에 이미 기록이 있다. 이어서 하려면 save, 새로 하려면 폴더 이름을 바꾼다.")
        return 1
    d.mkdir(exist_ok=True)
    body = read(text)
    ss = sentences(body)
    write(d / "v0.md", body)
    write(d / "log.md", f"# 반복 기록: {text.name}\n\n초고(v0): {len(ss)}문장, {length(ss)}자\n")
    print(f"v0 저장: {len(ss)}문장, {length(ss)}자\nNEXT 1차 ({question(1)})")
    return 0


def save(text: Path, limit: int) -> int:
    d = folder(text)
    n = last(d) + 1
    if n == 0:
        print("거절: 초고가 없다. 먼저 start 를 실행한다.")
        return 1
    if n > limit:
        print(f"거절: 상한 {limit}차를 이미 마쳤다.")
        return 1
    review = d / f"review{n}.md"
    if not review.is_file() or not read(review).strip():
        print(f"거절: {review} 가 없다. {n}차 검토를 먼저 하고 적는다.")
        return 1

    body = read(text)
    vs = [sentences(read(d / f"v{i}.md")) for i in range(n)] + [sentences(body)]
    c = compare(vs[-2], vs[-1])
    older = [s for v in vs[:-2] for s in v]
    back = [s for s in c["added"] if any(alike(s, o) >= BACK for o in older)]
    size = [length(v) for v in vs]

    notes = []
    if n >= 2 and size[-1] > size[-2] > size[-3]:
        notes.append(f"두 차례 이어서 길어졌다 ({size[-3]}자, {size[-2]}자, {size[-1]}자). 덜어 낼 것을 찾는다.")
    if back:
        notes.append("앞 판에 있던 문장이 돌아왔다. 되살릴 이유가 있었는지 본다: " + " / ".join(back))

    small = c["share"] < SMALL
    if n < len(QUESTIONS):
        verdict = f"NEXT {n + 1}차 ({question(n + 1)})"
    elif n >= limit:
        verdict = f"STOP 상한 {limit}차에 이르렀다."
        if not small:
            verdict += " 마지막 회차에도 많이 바뀌었으니, 이 판은 아직 새 검토자가 읽지 않은 글이다."
    elif small and not back:
        verdict = f"STOP 이번에 바뀐 비율이 {SMALL:.0%}보다 작다."
    else:
        verdict = f"NEXT {n + 1}차 ({question(n + 1)})"

    lines = [f"## {n}차 ({question(n)})", "",
             f"- 문장: {len(vs[-2])} → {len(vs[-1])}, 글자: {size[-2]} → {size[-1]}",
             f"- 바뀐 비율: {c['share']:.0%}"
             + (f", 자리를 옮긴 문장 {c['moved']}" if c["moved"] else "")]
    lines += [f"- 더함: {s}" for s in c["added"]]
    lines += [f"- 덜어 냄: {s}" for s in c["cut"]]
    lines += [f"- 고침: {a} ⇒ {b}" for _, a, b in c["changed"]]
    lines += [f"- 주의: {s}" for s in notes]
    lines += [f"- 판정: {verdict}"]
    report = "\n".join(lines)

    write(d / f"v{n}.md", body)
    write(d / "log.md", read(d / "log.md").rstrip("\n") + "\n\n" + report + "\n")
    print(report)
    return 0


def restore(text: Path, n: int) -> int:
    d = folder(text)
    if not (d / f"v{n}.md").is_file():
        print(f"거절: v{n}.md 가 없다.")
        return 1
    k = last(d)
    if read(text) != read(d / f"v{k}.md"):
        print(f"거절: {text.name} 에 저장하지 않은 변경이 있다. 먼저 save 하거나 따로 둔다.")
        return 1
    write(text, read(d / f"v{n}.md"))
    write(d / "log.md", read(d / "log.md").rstrip("\n") + f"\n\nv{n}으로 되돌렸다.\n")
    print(f"v{n}으로 되돌렸다.")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="Keep versions of a text under revision.")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("start", "save", "restore"):
        q = sub.add_parser(name)
        q.add_argument("text", type=Path)
        if name == "save":
            q.add_argument("--limit", type=int, default=LIMIT)
        if name == "restore":
            q.add_argument("version", type=int)
    a = p.parse_args()
    if not a.text.is_file():
        print(f"거절: {a.text} 파일이 없다.")
        return 1
    try:
        if a.cmd == "start":
            return start(a.text)
        if a.cmd == "save":
            return save(a.text, a.limit)
        return restore(a.text, a.version)
    except UnicodeDecodeError as e:
        print(f"거절: UTF-8이 아닌 파일이 있다 ({e.reason}). UTF-8로 저장한 뒤 다시 한다.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
