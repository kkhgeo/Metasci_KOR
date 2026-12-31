#!/usr/bin/env python3
"""Count how a set of Korean model texts is written, and compare a draft with them.

    style.py add <file.pdf|.txt> --corpus DIR --slug NAME --genre report|paper [--start TEXT] [--end TEXT] [--dry-run]
    style.py count  --corpus DIR --genre report|paper
    style.py lookup --corpus DIR --genre report|paper WORD [WORD ...] [--show 3]
    style.py check  --corpus DIR --genre report|paper draft.txt

add     read one text, keep its prose sentences, number them
count   write words, sentence endings, openers, and clause endings, per text
lookup  how often a word or phrase occurs in each text, with the sentences
check   the draft's words that the model texts never or hardly use

Needs: pip install kiwipiepy pypdfium2. Exit codes: 0 done, 2 could not run.
"""

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

GENRES = ("report", "paper")
ENOUGH = 5  # texts of one genre below which many ordinary words are still missing
HANGUL = re.compile(r"[가-힣]")
HEADING = re.compile(
    r"^(?:제\s*\d+\s*[장절]|[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩIVX]+\s*\.|\d{1,2}(?:\.\d{1,2}){0,3}\.?(?=\s))\s*\S"
    r"|^(?:국문\s*)?(?:요약|초록|서\s*론|서\s*언|개\s*요|결\s*론|맺음말|고\s*찰)$")
ITEM = re.compile(r"^[가나라마바사아자차카타파하]\.\s*\S")  # not 다., which may end the sentence above
BULLET = re.compile(r"^[￭■□▪•○●◦❍▶※①-⑳]\s*")
REFERENCES = re.compile(r"^(?:[\dⅠ-ⅩIVX]+\s*\.?\s*)?(?:참\s*고\s*문\s*헌|References|REFERENCES|Bibliography)$")
CAPTION = re.compile(r"^[<\[(]?\s*(?:그림|표|사진|부표|Fig(?:ure)?\.?|Table)\s*[\dⅠ-Ⅹ<]")
LEADER = re.compile(r"[·.․‥…]{4,}|(?:[·.․]\s){4,}")
QUOTED = re.compile(r"“[^”]{15,400}”|\"[^\"]{15,400}\"")
SENTENCE_END = re.compile(r"다\s*(?:\([^()]*\)|\[[\d,\s~–-]+\])?\s*[.]?$|[함임음됨]\.?$")
KIND = {"NNG": "명사", "XR": "명사", "VV": "동사", "VA": "형용사", "MAG": "부사"}


class Problem(Exception):
    pass


_kiwi = None


def kiwi():
    global _kiwi
    if _kiwi is None:
        try:
            from kiwipiepy import Kiwi
        except ImportError:
            raise Problem("kiwipiepy가 없습니다. 먼저 실행하십시오: pip install kiwipiepy")
        _kiwi = Kiwi()
    return _kiwi


# --- reading -------------------------------------------------------------------------------------

def read_pages(path):
    if path.suffix.lower() != ".pdf":
        return [path.read_text(encoding="utf-8-sig")]
    try:
        import pypdfium2
    except ImportError:
        raise Problem("pypdfium2가 없습니다. 먼저 실행하십시오: pip install pypdfium2")
    pdf = pypdfium2.PdfDocument(str(path))
    return [page.get_textpage().get_text_range() for page in pdf]


def lines_of(pages):
    """Lines without page numbers and running headers."""
    pages = [[re.sub(r"\s+", " ", unicodedata.normalize("NFC", l)).strip() for l in p.splitlines()] for p in pages]
    pages = [[l for l in p if l] for p in pages]
    shape = lambda l: re.sub(r"\d+", "#", l)
    edges = Counter(s for p in pages for s in {shape(l) for l in p[:2] + p[-2:]})
    running = {s for s, n in edges.items() if n >= 3}
    often = Counter(shape(l) for p in pages for l in p if len(l) > 8 and re.search(r"\d", l) and not l.endswith("."))
    running |= {s for s, n in often.items() if n >= 5}
    out = []
    for p in pages:
        last = len(p) - 1
        out += [l for i, l in enumerate(p)
                if not (shape(l) in running and (i < 2 or i > last - 2 or shape(l) in often))]
    return [l for l in out if not re.fullmatch(r"[-–\s\d]+", l)]


def cut(lines, start, end):
    def find(mark, after=0):
        hits = [i for i, l in enumerate(lines) if i >= after and mark in l]
        if not hits:
            raise Problem(f"표시한 글을 찾지 못했습니다: {mark}")
        return hits[0]
    first = find(start) if start else 0
    if end:
        return lines[first:find(end, first + 1)]
    refs = [i for i, l in enumerate(lines) if REFERENCES.match(l) and i > first + (len(lines) - first) * 0.4]
    return lines[first:refs[0]] if refs else lines[first:]


def sentences(lines):
    """[(section, sentence)] : prose only. Lines are rejoined, because a PDF breaks words at a line end."""
    blocks, section, buffer = [], "", []
    for line in lines:
        closed = bool(re.search(r"[.다]$|다\.\s*\S{0,4}$", line))
        if LEADER.search(line) or (CAPTION.match(line) and not closed):
            continue
        if HEADING.match(line) and len(line) <= 45 and not closed and HANGUL.search(line):
            blocks.append((section, buffer))
            section, buffer = line, []
        elif BULLET.match(line):
            blocks.append((section, buffer))
            buffer = [BULLET.sub("", line)]
        elif ITEM.match(line) and len(line) <= 45 and not closed:
            blocks.append((section, buffer))
            buffer = []
        elif closed or len(HANGUL.findall(line)) >= 10:
            buffer.append(line)
    blocks.append((section, buffer))
    found = []
    for section, buffer in blocks:
        if not buffer:
            continue
        text = kiwi().glue(buffer) if len(buffer) > 1 else buffer[0]
        text = QUOTED.sub("“”", text)  # what someone else said is not the author's style
        pieces = []
        for s in kiwi().split_into_sents(text):
            s = s.text.strip()
            if pieces and re.search(r"[」』”\"')]$", pieces[-1]) and re.match(r"(?:에|은|는|이|가|을|를|의|으로|로|과|와)", s):
                pieces[-1] += s  # 「…법」 | 에서는
            else:
                pieces.append(s)
        for s in (part for piece in pieces for part in re.split(r"(?<=다\.)\s+(?=[「『“가-힣])", piece)):
            letters = len(re.findall(r"[A-Za-z]", s))
            if 12 <= len(s) <= 400 and SENTENCE_END.search(s) and len(HANGUL.findall(s)) > letters:
                found.append((section, s))
    return found


# --- words ---------------------------------------------------------------------------------------

def tokens(sentence):
    return [(t.form, t.tag.split("-")[0], t.start, t.start + t.len) for t in kiwi().tokenize(sentence)]


def words(toks):
    """[(word, kind)]. 조사하다 counts as the noun 조사. Verb and adjective stay apart (적다)."""
    out = []
    for i, (form, tag, *_) in enumerate(toks):
        if tag == "NNG" and i + 1 < len(toks) and toks[i + 1][:2] == ("적", "XSN"):
            out.append((form + "적", "명사"))  # 비교적 is not 비교
        elif tag in KIND:
            out.append((form + "다" if tag in ("VV", "VA") else form, KIND[tag]))
    return out


def ending(sentence, toks):
    """The closing expression, with what comes before it as '~'."""
    toks = [t for t in toks if t[1][0] != "S"]
    depth = 0
    paren = []
    for i, ch in enumerate(sentence):  # drop a citation after the verb
        depth += ch == "("
        paren.append(depth > 0)
        depth -= ch == ")" and depth > 0
    toks = [t for t in toks if not paren[t[2]]]
    if not toks:
        return ""
    i = len(toks) - 1
    light = {"있", "없", "하", "되", "않"}
    while i >= 0 and (toks[i][1][0] == "E" or toks[i][1] in ("VX", "XSV", "XSA", "VCP", "VCN", "NNB")
                      or (toks[i][1] in ("VV", "VA") and toks[i][0] in light)):
        i -= 1
    if i >= 0 and i + 1 < len(toks) and toks[i + 1][1] == "XSA":
        i -= 1  # 필요하다, 가능하다: the adjective is the ending
    start = toks[i + 1][2] if i + 1 < len(toks) else toks[-1][2]
    return "~" + sentence[start:max(t[3] for t in toks)]


def clause_endings(toks):
    """Endings that join clauses, without those that join a helping verb (하고 있다)."""
    return ["~" + form.translate({0x11AB: "ㄴ", 0x11AF: "ㄹ", 0x11B7: "ㅁ"}) for i, (form, tag, *_) in enumerate(toks)
            if tag == "EC" and not (i + 1 < len(toks) and (toks[i + 1][1] == "VX" or toks[i + 1][0] == "있"))]


# --- corpus --------------------------------------------------------------------------------------

def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def load(corpus, genre):
    texts = {}
    for info in sorted((corpus / "texts").glob("*/source.json")):
        if json.loads(info.read_text(encoding="utf-8"))["genre"] != genre:
            continue
        rows = [l.split("\t") for l in (info.parent / "sentences.tsv").read_text(encoding="utf-8").splitlines()[1:]]
        toks = json.loads((info.parent / "tokens.json").read_text(encoding="utf-8"))
        texts[info.parent.name] = [(r[0], r[1], r[2], [tuple(t) for t in tk]) for r, tk in zip(rows, toks)]
    if not texts:
        raise Problem(f"{corpus}에 {genre} 글이 없습니다. 먼저 add로 글을 넣으십시오.")
    return texts


def thin(texts):
    if len(texts) < ENOUGH:
        print(f"주의: 본보기 글이 {len(texts)}편뿐입니다. 정상적인 말도 '없음'으로 나올 수 있습니다.\n")


def add(args):
    path = Path(args.file)
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", args.slug):
        raise Problem("--slug는 영문 소문자, 숫자, 하이픈만 씁니다. 예: kei-2022-climate")
    found = sentences(cut(lines_of(read_pages(path)), args.start, args.end))
    if len(found) < 5:
        raise Problem("한국어 문장을 거의 읽지 못했습니다. 스캔한 PDF이거나 글자가 깨진 파일일 수 있습니다.")
    print(f"문장 {len(found)}개, 어절 {sum(len(s.split()) for _, s in found)}개")
    sections = Counter(sec or "(제목 없음)" for sec, _ in found)
    for name, n in sections.items():
        print(f"  {n:4d}  {name}")
    print("처음:", found[0][1][:100])
    print("끝:  ", found[-1][1][-100:])
    if args.dry_run:
        return
    folder = Path(args.corpus) / "texts" / args.slug
    rows = ["id\tsection\ttext"] + [f"S{i}\t{sec}\t{s}" for i, (sec, s) in enumerate(found, 1)]
    write(folder / "sentences.tsv", "\n".join(rows).replace("\r", "") + "\n")
    write(folder / "tokens.json", json.dumps([tokens(s) for _, s in found], ensure_ascii=False))
    write(folder / "source.json", json.dumps(
        {"genre": args.genre, "file": path.name, "sentences": len(found), "start": args.start, "end": args.end},
        ensure_ascii=False, indent=1) + "\n")
    print("저장:", folder)


def table(texts, extract):
    counts = {name: Counter(x for row in rows for x in extract(row)) for name, rows in texts.items()}
    items = {x for c in counts.values() for x in c}
    rows = [(x, sum(c[x] for c in counts.values()), sum(c[x] > 0 for c in counts.values()),
             [c[x] for c in counts.values()]) for x in items]
    return sorted(rows, key=lambda r: (-r[2], -r[1], str(r[0])))


def opener(row):
    first = row[2].split()[0]
    return [first] if len(first) > 1 or first in ("즉", "또") else []


def count(args):
    texts = load(Path(args.corpus), args.genre)
    thin(texts)
    total = sum(len(r) for r in texts.values())
    out = Path(args.corpus) / "counts" / args.genre
    print(f"글 {len(texts)}편, 문장 {total}개: " + ", ".join(f"{k}({len(v)})" for k, v in texts.items()))
    jobs = {
        "words": lambda r: words(r[3]),
        "endings": lambda r: [ending(r[2], r[3])],
        "openers": opener,
        "clause-endings": lambda r: clause_endings(r[3]),
    }
    for name, extract in jobs.items():
        rows = table(texts, extract)
        head = ["item", "kind"] if name == "words" else ["item"]
        lines = ["\t".join(head + ["total", "texts"] + list(texts))]
        for item, n, k, per in rows:
            lines.append("\t".join(list(item if name == "words" else [item]) + [str(n), str(k)] + [str(x) for x in per]))
        write(out / f"{name}.tsv", "\n".join(lines) + "\n")
        if name != "words":
            print(f"\n{name} (횟수, 글 수)")
            print("  " + ", ".join(f"{i} {n}/{k}" for i, n, k, _ in rows[:18]))
    print("\n저장:", out)


def hits(texts, word):
    """Sentences with this word. A single word is matched as a word (비교, not 비교적), a phrase as written."""
    word, key = word.strip(), None
    if " " not in word:
        parts = [t for t in tokens(word) if t[1][0] != "E"]
        if len(parts) == 1:
            key = parts[0][0] + ("다" if parts[0][1] in ("VV", "VA") else "")
        elif word.endswith("다") and len(parts) == 2 and parts[1][1] in ("XSV", "XSA"):
            key = parts[0][0]  # 축적하다 is counted as 축적
        elif len(parts) == 2 and parts[1][:2] == ("적", "XSN"):
            key = word
        elif word.endswith("다"):
            key = word
    found = defaultdict(list)
    for name, rows in texts.items():
        for sid, _, s, toks in rows:
            n = sum(w == key for w, _ in words(toks)) if key else s.count(word)
            if n:
                found[name].append((sid, s, n))
    return found


def lookup(args):
    texts = load(Path(args.corpus), args.genre)
    for word in args.words:
        found = hits(texts, word)
        n = sum(x[2] for v in found.values() for x in v)
        print(f"\n■ {word}: {n}회, {len(texts)}편 중 {len(found)}편")
        for name, rows in found.items():
            print(f"  {name} {sum(x[2] for x in rows)}회")
            for sid, s, _ in rows[:args.show]:
                print(f"    [{sid}] {s}")


def check(args):
    texts = load(Path(args.corpus), args.genre)
    thin(texts)
    seen = {item: (n, k) for item, n, k, _ in table(texts, lambda r: words(r[3]))}
    draft = Path(args.draft).read_text(encoding="utf-8-sig")
    where = {}
    for s in kiwi().split_into_sents(QUOTED.sub("“”", unicodedata.normalize("NFC", draft))):
        for w in words(tokens(s.text)):
            where.setdefault(w, s.text.strip())
    groups = defaultdict(list)
    for (w, kind), s in where.items():
        n, k = seen.get((w, kind), (0, 0))
        if k <= 1 and n <= 2:
            groups[kind].append((w, n, s))
    print("본보기 글에 없거나 한두 번뿐인 말. 고칠 목록이 아니라 확인할 목록이다.\n")
    for kind in ("동사", "형용사", "부사", "명사"):
        if groups[kind]:
            print(f"{kind}: " + ", ".join(f"{w} {n}" for w, n, _ in sorted(groups[kind], key=lambda x: x[1])))
    print("\n위의 동사, 형용사, 부사가 있는 문장")
    lines = defaultdict(list)
    for kind in ("동사", "형용사", "부사"):
        for w, _, sentence in groups[kind]:
            lines[sentence].append(w)
    for sentence, found in lines.items():
        print(f"  [{', '.join(found)}] {sentence}")


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, run in (("add", add), ("count", count), ("lookup", lookup), ("check", check)):
        p = sub.add_parser(name)
        p.set_defaults(run=run)
        p.add_argument("--corpus", required=True)
        p.add_argument("--genre", required=True, choices=GENRES)
        if name == "add":
            p.add_argument("file")
            p.add_argument("--slug", required=True)
            p.add_argument("--start")
            p.add_argument("--end")
            p.add_argument("--dry-run", action="store_true")
        if name == "lookup":
            p.add_argument("words", nargs="+")
            p.add_argument("--show", type=int, default=3)
        if name == "check":
            p.add_argument("draft")
    args = parser.parse_args(argv)
    try:
        args.run(args)
    except (Problem, OSError, UnicodeError) as error:
        print(f"멈춤: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
