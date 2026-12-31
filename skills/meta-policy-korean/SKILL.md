---
name: meta-policy-korean
description: |
  Writes Korean policy text (institute reports, policy briefs, policy papers) from an outline.md (맵핑), a
  topic, or a draft to develop, then improves it over several passes that add what the reader needs and
  cut what they do not. Use for "정책 보고서 써줘", "이 주제로 정책 보고서 써줘", "맵핑대로 정책 보고서 써줘",
  "개선방안 절 써줘", "정책 제언 써줘", "정책 브리프 써줘", "정책 논문 써줘", "이 정책 단락 발전시켜줘", "반복해서
  다듬어줘" on policy text, or "write a Korean policy report". Not for scientific papers in Korean
  (meta-writing-korean), sentence proofreading alone (meta-clarity-korean), or English manuscripts
  (meta-writing-v2).
allowed-tools:
  - Read
  - Write
  - Edit
  - Glob
  - Grep
  - WebSearch
  - WebFetch
  - Agent
  - Bash(python "${CLAUDE_SKILL_DIR}/scripts/passes.py" *)
  - Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/passes.py" *)
---

# Meta-Policy-Korean

A scientific paper is judged on whether its answer holds. A policy text is also used to decide something.
Its reader wants to know what is wrong, what should be done and by whom, on what grounds, and how sure that
is. Write what this reader needs, in the order that convinces them, and stop there.

How to say it is left to you. Good policy prose in Korean reads as one line of argument, in the plain `-다`
style, not as a list of requirements that have been met. If the author's own writing or an institution's
format is at hand, follow it.

## Start

- **From an `outline.md`:** it is the plan. Write one paragraph at a time from it, without what stands after
  `집필 메모:` or under `쓰지 않기로 한 것`.
- **From a topic:** narrow it to one question that someone has to decide, and find out what the evidence
  can support. Show the author the question, the main findings, the recommendations they would carry, and the
  order. For a whole report, wait for their answer. For one section, go on with what you recommend.
- **From a draft:** keep its claim. Go straight to the passes.

Say in one line what the piece tells its reader. Everything below is measured against that line.

## What must not go wrong

A policy text can be acted on, so a wrong fact does more harm than a missing one.

- Take figures, statutes, dates, and the body in charge only from the author's material or a source you have
  opened. Laws and ministries change, so check what is in force. Mark what you cannot find as `[확인: …]`.
- Recommend only as strongly as the evidence allows. Let the reader see what is known, what you conclude
  from it, and what is proposed. Ordinary sentences can do this.
- If a source speaks against the claim, the text has to deal with it. Telling the author is not enough.

## Passes

A first draft shows what the text says. Only then can you see what it lacks and what it does not need. But
the one who wrote it reads what they meant. So each pass has a new reader, and a script keeps every version
and says whether to go on.

Put the text alone in a file, without notes, and keep the draft:

```
python "${CLAUDE_SKILL_DIR}/scripts/passes.py" start draft.md
```

(`python3` on macOS and Linux.) Then, for pass 1, 2, 3 and on while the script prints `NEXT`:

1. **Ask a new reader.** Start a fresh subagent. Give it the file, the sources, and the question of this
   pass. Do not tell it how the text came about, what the line above is, or what earlier readers said. It
   quotes the passage, says what is wrong and what that rests on, and does not rewrite. It may find nothing.
   - **Pass 1, the argument.** Read as the person who has to decide, and one who doubts it. What does the
     text tell you, in one sentence? Where do you ask "그래서?", "왜?", or "이미 있지 않은가?" What could go
     without loss?
   - **Pass 2, the evidence.** Open the sources. Is each statement there, as strongly as it is put? What in
     them would weaken the claim?
   - **Pass 3, the reading.** Read it through once. Where did you stop or go back? What is said twice, or
     sounds like a checklist?
   - **Any later pass** asks all three.
2. **Decide.** A reader who is asked for flaws will find some. Take a point only if it rests on the material
   or on a question the real reader would ask. Write each point, whether you take it, and why, in
   `draft_passes/review1.md` (then 2, 3, ...), with what you will add and cut.
3. **Revise the file**, then run `passes.py save draft.md`. It shows what changed and prints `NEXT` or `STOP`.

An addition has to come from the material. When you add, look for something that can now go. Text that only
grows is a sign that the passes are collecting, not improving. And when you shorten, check that no fact
another pass put in for good reason went with it.

At `STOP`, read the last version against the ones before it. The first passes bring most of the gain, and
later ones tend to wear down good sentences, so if an earlier version reads better, return to it with
`passes.py restore draft.md 2`. The script counts changes. It does not know which version is better.

If there is no subagent, reread the text yourself with only the question of the pass in mind. If there is no
Python, keep the same files by hand and stop after three passes. Say so in either case.

For a whole section, make the first pass on the section and its paragraph order, and the others paragraph by
paragraph. If the author wants to steer, stop after each pass and show it.

## Hand over

Give the text first. Then, briefly:

- **바뀐 과정:** for each pass, what was added and what was cut, with the reason, and which points of the
  reader you did not take. Skip a pass that changed nothing. Give the path of `log.md`.
- **자료:** what you used, and what you read only in summary.
- **여쭐 것:** only questions whose answer would change what the text says. Settle spelling of names, citation
  style, and the like by a sensible default, once for the whole manuscript, and mention it in one line.

The first draft stays in `v0.md` in case the author prefers something in it. Work on a copy, and save to their
file when they accept.

---

**Version**: 2.1.0 (2026-12-31). See `CHANGELOG.md`.
