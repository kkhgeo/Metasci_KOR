---
name: extraction-style-korean
description: |
  Build a style corpus from Korean reports or papers (PDF or text) that the author wants to write like:
  which words they use, how sentences end and connect, how laws and sources are cited, counted per text and
  kept with the real sentences. Use for "한국어 스타일 추출", "국문 문체 추출", "이 보고서들 문체 뽑아줘",
  "본보기 글 추가해줘", "한국어 코퍼스 만들어줘", "이 표현 실제로 쓰는지 찾아줘". meta-styling-korean reads
  the result. For Korean texts prefer this over extraction-style and extraction-style-v2. Not for English
  papers (extraction-style-v2), for what a text claims (extraction-knowledge-v2), or for changing a draft
  (meta-styling-korean).
allowed-tools:
  - Read
  - Write
  - Edit
  - Glob
  - Grep
  - Bash(python "${CLAUDE_SKILL_DIR}/scripts/style.py" *)
  - Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/style.py" *)
---

# Extraction-Style-Korean

Whether an expression belongs in Korean academic or policy writing is a question of fact: do such texts use
it, and what do they use instead? This skill collects the texts and makes the question answerable. The script
counts. You read.

Talk to the author in Korean.

## The corpus

It is a folder on the author's computer. Use the one they name, or one in the working folder that holds
`texts/`. Otherwise ask where to make it, and suggest the name `KOR_style_corpus`. Never put it or its
sentences in a public repository, because the texts are other people's.

```
KOR_style_corpus/
├── texts/<slug>/           sentences.tsv, tokens.json, source.json
├── counts/<genre>/         words, endings, openers, clause-endings (.tsv)
└── profile-<genre>.md      what you found by reading
```

Two genres, `report` and `paper`, are counted apart, because they are written differently. Put a text where
its readers would put it: an institute's policy review is a `report`.

Two or three texts are too few. Ordinary words are then missing by chance and look foreign. Ask for five or
more of a genre, by different authors, that the author would be glad to have written.

## Add texts

Look first, then save by leaving out `--dry-run`:

```
python "${CLAUDE_SKILL_DIR}/scripts/style.py" add report.pdf --corpus <folder> --slug kei-2022-climate --genre report --dry-run
```

(`python3` on macOS and Linux.) If a package is missing, the script says what to install. Ask before
installing. `kiwipiepy` is the Korean word analyser, about 100 MB.

Look at the first and last sentence and the headings it prints. Cover pages, a foreword in `-습니다`, and
appendices are not the prose to imitate: cut them with `--start "text"` and `--end "text"`, copied from a
single line of the file. References are cut by themselves. Then read thirty or so sentences in
`sentences.tsv`. If words are broken or tables are mixed in, tell the author. If the text is badly damaged,
leave it out.

## Count and read

```
python "${CLAUDE_SKILL_DIR}/scripts/style.py" count --corpus <folder> --genre report
```

Then write `profile-<genre>.md`, one page in Korean, from the tables and from reading two or three texts at
some length. Write what someone would need to sound like these texts and could not guess:

- how they report what a law, a plan, or another study says, and how they cite it
- how firmly they state a finding, a judgment, and a proposal, and how those sentences end
- how a paragraph opens and closes, and how sentences are joined
- what they do not do
- where the texts differ from each other

Support each point with one or two sentences and their address (`kei-2022-climate S3`), and give the number
of texts. A habit of one text is that author's, so say so. Counts come from the script, never from memory. Do
not list words to replace with other words.

## Look something up

```
python "${CLAUDE_SKILL_DIR}/scripts/style.py" lookup --corpus <folder> --genre report 축적 "에 해당"
```

One spelling can have several meanings: `들다` is mostly `예를 들어`, and `적다` is also "few". Read the
sentences before you say that an expression is or is not used.

## Report

Say which texts went in and how many sentences each gave, what looked damaged or was cut, three to five
findings with a real sentence each, and what the corpus is still too small to tell.

---

**Version**: 1.0.0 (2026-12-31). See `CHANGELOG.md`.
