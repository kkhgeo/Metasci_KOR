---
name: meta-writing-korean
description: |
  Writes professional Korean text that does not exist yet (journal papers, research reports, policy and
  institutional texts, proposals) from the author's own data and the literature, then compares the draft with
  passages from related real texts and adjusts it. Use for "국문으로 써줘", "국문 결과 써줘", "국문 고찰 써줘",
  "보고서 이 절 써줘", "이 그림으로 국문 초안", "선행연구 국문으로 정리", "이 주제로 전문적인 글 써줘", "맵핑대로
  국문으로 써줘", "예시랑 비교해서 써줘". This is the meta-writing-korean of the metasci-kor plugin; when an
  older skill of the same name is also installed, use this one. Not for proofreading a finished text
  (meta-clarity-korean), restyling it against a corpus (meta-styling-korean), or English manuscripts
  (meta-writing-v2).
allowed-tools:
  - Read
  - Write
  - Edit
  - Glob
  - Grep
  - WebSearch
  - WebFetch
  - Bash(python "${CLAUDE_SKILL_DIR}/scripts/derive.py" *)
  - Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/derive.py" *)
  - Bash(python "${CLAUDE_SKILL_DIR}/../extraction-style-korean/scripts/style.py" lookup *)
  - Bash(python3 "${CLAUDE_SKILL_DIR}/../extraction-style-korean/scripts/style.py" lookup *)
---

# Meta-Writing-Korean

Write a piece of professional Korean from what the author has found and what others have published. The
reader should come away with one clear claim, see what it rests on, and never stop to wonder whether a person
in the field wrote it.

Two kinds of material go in, and the text keeps them apart. **The author's material** is their figures,
tables, data, and notes: describe it directly. **Knowledge** is what others published: papers, reports, laws,
Knowledge files. Cite it. A Knowledge file is an index to a source, not the source, so open the original for
anything a paragraph rests on.

Talk to the author in Korean.

## 1. Settle what is being written

From the request, the working folder, and `outline.md` if there is one, establish what kind of text this is,
which part of it, who reads it, and the one sentence it has to get across. Read the one file
in `references/manual/` for what is being written, before the sources, because it says what to look for:

| Being written | File |
|---|---|
| 제목, 초록, 요약, 키워드 | `01_title_abstract.md` |
| 서론 | `02_introduction.md` |
| 연구 방법 | `03_methods.md` |
| 결과 | `04_results.md` |
| 고찰, 논의 | `05_discussion.md` |
| 결과 및 고찰 | `04_results.md` and `05_discussion.md` |
| 결론 | `06_conclusion.md` |
| 보고서, 정책 글, 제안서 | `07_reports_proposals.md` |

Open only that file, not the folder. A journal's or an institution's rules come before it.

- **With an `outline.md`**, it is the plan. The latest decision in it wins. Write one paragraph at a time and
  wait for the author after each, unless they ask for the whole. What follows `집필 메모:` is a note, and what
  is under `쓰지 않기로 한 것` stays out.
- **With a topic only**, narrow it to a question the material can answer.

Ask, in one message, only what would change the text and only the author knows. Otherwise go on and mark a
gap in the text as `[확인: …]`.

## 2. Read, then plan

Read the material until every claim you intend to make has a value or a source behind it. When a pattern in
the data needs explaining, think of the competing explanations and compute what separates them with
`scripts/derive.py`, never in your head. Search the web for what the folder lacks.

Then plan: for each paragraph, one line of claim and what supports it, in the order that lets each rest on the
one before. If the evidence contradicts a claim the author gave, show them before writing it.

## 3. Draft

Read `references/manual/00_universal.md`, the principles that hold everywhere. They are for judging a sentence that
does not work, not a list to satisfy one by one.

Write in Korean from the start, not in translated English. Carry one line of argument through the paragraph,
so that each sentence answers the question the last one raised. Use the words the field uses in print. A
sentence can be simple without being conversational: papers and reports speak of `자료 축적`, not of `자료를
쌓는 일`.

Say things as strongly as the evidence allows and no more, and let the reader tell what was observed from what
you conclude. Leave out what does not serve the claim, but not a result or a source that speaks against it.

## 4. Compare with real examples, and adjust

A draft is written from a general idea of how such texts sound, and that idea is where it goes wrong. Now look
at how people who write these texts handled the same thing. Do this once, for each paragraph.

**Find.** Ask what the paragraph is doing: reporting a trend, saying what a law lacks, weighing two
explanations. Look for two to five passages that do the same job, best on the same subject and in the same
kind of text. Look first in what the author names, then in their own earlier writing, the Knowledge files and
the papers and reports behind them, a corpus made by `extraction-style-korean` (its `lookup` finds sentences),
and then the web. Read each in its original, with the sentences around it. A summary or a passage you remember
is not an example. Web tools often return only a line or two: enough to confirm a wording, not to see how a
passage is built, so prefer files you can open whole. English papers can show what is said and in what order,
but not how to say it in Korean. A published text can be badly written too; follow what it does well.

**Compare.** Put the draft beside them and read both as an editor would. What do they tell the reader at this
point that the draft leaves out, and what does the draft say that none of them needs? In what order? How firmly?
In what words and sentence endings do they do what this sentence does?

**Adjust.** Change the draft where the examples show a better way, sentence by sentence rather than word by
word. Fill a gap only from the material. Do not carry over their claims without citing them, or their
sentences at all. If the draft differs for a good reason, leave it. The adjusted text should be better, not
longer.

If you find no Korean example, say so, hand over the draft as not compared, and ask for two or three texts the
author would be glad to have written.

## 5. Check

Go back to the sources with the finished text:

- Every number, unit, name, article, and figure or table number is as the source has it. Recompute derived
  values. A value read off a figure carries `약`.
- Every cited work says what it is cited for, as strongly and as widely. If you could not open the original,
  write `[원문 미확인]`. Never fill in a missing year, page, or DOI.
- Each statement of cause names what supports it.
- The text does what the section file asks, and nothing in it goes against the universal principles.
- The adjustment changed how the claim is put, not what is claimed.

## Hand over

1. **본문.** The text, clean.
2. **참고문헌.** What the text cites, in the style of the journal or institution, otherwise APA 7.
3. **비교하고 조정한 것.** The examples used, each with its source, page or address, and one short real
   sentence. Then what changed because of it: the sentence before, and after. State what you looked at and left
   as it was only if the author would wonder.
4. **확인해 주실 것.** Only what needs the author: gaps marked in the text, and choices that change the claim.

Save to the author's file when they accept the text.

---

**Version**: 1.1.0 (2026-12-31). See `CHANGELOG.md`.
