---
name: meta-styling-korean
description: |
  Revise a Korean draft so that it reads like the reports or papers in a style corpus built by
  extraction-style-korean, without changing what it says. Finds expressions such texts do not use and takes
  the replacement from their real sentences. Use for "학술 문체로 바꿔줘", "보고서 문체로 고쳐줘", "국문 문체
  교정", "한국어 스타일 맞춰줘", "이 표현 학술적이지 않아", "본보기 글처럼 고쳐줘". For Korean drafts prefer
  this over meta-styling and meta-styling-v2. Not for building the corpus (extraction-style-korean), for
  sentences that are unclear (meta-clarity-korean), for writing text that does not exist yet
  (meta-writing-korean), or for English drafts (meta-styling-v2).
allowed-tools:
  - Read
  - Write
  - Edit
  - Glob
  - Grep
  - Bash(python "${CLAUDE_SKILL_DIR}/../extraction-style-korean/scripts/style.py" *)
  - Bash(python3 "${CLAUDE_SKILL_DIR}/../extraction-style-korean/scripts/style.py" *)
  - Bash(python "${CLAUDE_SKILL_DIR}/../meta-clarity-korean/scripts/check_kept.py" *)
  - Bash(python3 "${CLAUDE_SKILL_DIR}/../meta-clarity-korean/scripts/check_kept.py" *)
---

# Meta-Styling-Korean

A draft can be correct and clear and still not sound like a paper or a report. "자료를 쌓는 일" is understood
by everyone and written by no one in the field. You cannot settle this by taste, and a list of swaps makes
stiff text and wrong meanings. So let the model texts decide: see what they do in the same place, and write
the sentence that way.

Talk to the author in Korean.

## What must not change

What the draft says. That covers values, articles, citations, names, technical and legal terms, and
quotations, and also how sure and how wide a claim is, who does what, and what causes what. `판단된다` for
`보인다`, or `하여야 한다` for `할 수 있다`, is a change of content. If the draft lacks something, tell the
author and leave it out of the text.

The author's own decisions come before the corpus.

## Steps

1. **Find the corpus**, the folder that holds `texts/`, and the genre of the draft: `report` or `paper`. If
   there is none, say that `extraction-style-korean` builds one from the author's texts, and stop. Do not
   restyle from your own idea of academic Korean. Read `profile-<genre>.md` if it is there.
2. **Read the draft as an editor of that genre**, before running anything. Mark every expression that sounds
   like talk, a story, or a textbook. Counting cannot see all of them: `여기에 든다` hides behind `예를 들어`.
3. **Ask the corpus.** Save the prose alone as `before.txt` and run

   ```
   python "${CLAUDE_SKILL_DIR}/../extraction-style-korean/scripts/style.py" check --corpus <folder> --genre report before.txt
   ```

   (`python3` on macOS and Linux.) It lists the draft's words that the model texts never or hardly use. Most
   nouns on it are the draft's subject. A legal or technical term stays, however rare. The list says where to
   look, not what is wrong.
4. **See what they write instead.** For each marked place, think of what the sentence is doing there
   (sorting, reporting what a law says, naming a lack) and look up how the model texts do that:

   ```
   python "${CLAUDE_SKILL_DIR}/../extraction-style-korean/scripts/style.py" lookup --corpus <folder> --genre report 유형 구분 연계
   ```

   Read the sentences. The word has to do the same job there, and two texts or more should use it. If the
   corpus has nothing for this job, either keep the draft's wording or propose one and say that it is your
   suggestion without support.
5. **Rewrite the sentence, not the word.** `세 갈래이다` does not become `세 유형이다` but `세 가지 유형으로
   구분된다`. When one expression changes, the particles, the verb, and the next sentence often have to
   change too. Leave alone every sentence that already fits. Do not make the text heavier than the model
   texts: they use plain verbs as well.
6. **Check.** Save `after.txt` and run

   ```
   python "${CLAUDE_SKILL_DIR}/../meta-clarity-korean/scripts/check_kept.py" before.txt after.txt
   ```

   Correct every `FAIL`. For `REVIEW`, compare the sentences and decide whether the meaning is the same. Then
   run `check` on `after.txt`, and read it once as a whole: it should sound like one author.

## Report

1. **고친 글.** The whole text.
2. **고친 곳.** Before, after, and the support: how many texts, and one short real sentence with its address.
   Mark a change without support as `제안`.
3. **확인해 주실 것.** Places where the new wording might shift the meaning, and expressions the corpus could
   not settle.

Say how many model texts there were. With fewer than five, say that the evidence is thin. Change the author's
file only when they accept the text. If they reject a wording, keep theirs for the rest of the draft.

---

**Version**: 1.0.0 (2026-12-31). See `CHANGELOG.md`.
