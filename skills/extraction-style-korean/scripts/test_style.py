#!/usr/bin/env python3
"""Tests for style.py. Every sentence here was written for the tests. Needs kiwipiepy."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import style

REPORT = """1. 서론
본 연구는 관측 자료를 축적하기 위한 방안을 제시하
였다. 지하수의 이용 현황은 세 가지 유형으로 구분된다.
그림 1. 관측정의 위치와 지질
이 방안은 유역 관리와 연계할 필요가 있다(환경부, 2020).
주민은 “우리 마을에서는 물을 길어다 쓴 지가 아주 오래되었다고 봐야지요”라고 답하였다.
2. 결론
관측 자료의 축적이 필요하다. 「지하수법」에서는 이를 규정하고 있다. 예를 들어 수위 자료는 비교적 많다.
따라서 관측망을 확대하여야 한다. 수질은 지역별로 비교하였다.
참고문헌
홍길동, 2019, 지하수를 쌓는 방법에 관한 연구이다.
"""


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = style.main([str(a) for a in args])
    return code, out.getvalue()


class Corpus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name) / "한글 폴더"
        cls.root.mkdir()
        cls.where = ("--corpus", cls.root, "--genre", "report")
        cls.file = cls.root / "글.txt"
        cls.file.write_text(REPORT, encoding="utf-8")
        cls.code, cls.out = run("add", cls.file, *cls.where, "--slug", "one")
        cls.rows = [l.split("\t") for l in
                    (cls.root / "texts/one/sentences.tsv").read_text(encoding="utf-8").splitlines()[1:]]
        cls.text = " ".join(r[2] for r in cls.rows)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_only_prose_is_kept(self):
        self.assertEqual(self.code, 0, self.out)
        self.assertIn("제시하였다", self.text)      # a word broken at the line end is rejoined
        self.assertIn("「지하수법」에서는 이를 규정하고 있다.", [r[2] for r in self.rows])
        self.assertNotIn("그림 1", self.text)
        self.assertNotIn("쌓는", self.text)         # references
        self.assertNotIn("길어다", self.text)       # quoted speech
        self.assertEqual({r[1] for r in self.rows}, {"1. 서론", "2. 결론"})

    def test_lookup_matches_words_not_letters(self):
        self.assertIn("■ 비교: 1회", run("lookup", *self.where, "비교")[1])       # not 비교적
        self.assertIn("■ 비교적: 1회", run("lookup", *self.where, "비교적")[1])
        self.assertIn("■ 축적하다: 2회", run("lookup", *self.where, "축적하다")[1])
        self.assertIn("■ 쌓다: 0회", run("lookup", *self.where, "쌓다")[1])
        self.assertIn("■ 유형으로 구분: 1회", run("lookup", *self.where, "유형으로 구분")[1])

    def test_check_lists_what_the_corpus_lacks(self):
        draft = self.root / "draft.txt"
        draft.write_text("자료를 쌓는 일이다. 자료의 축적이 필요하다.", encoding="utf-8")
        code, out = run("check", *self.where, draft)
        self.assertEqual(code, 0)
        self.assertIn("동사: 쌓다 0", out)
        self.assertIn("1편뿐", out)

    def test_count_writes_tables(self):
        code, out = run("count", *self.where)
        self.assertEqual(code, 0)
        words = (self.root / "counts/report/words.tsv").read_text(encoding="utf-8")
        self.assertIn("축적\t명사\t2\t1", words)
        self.assertIn("필요하다", out)

    def test_genres_stay_apart(self):
        code, out = run("lookup", "--corpus", self.root, "--genre", "paper", "축적")
        self.assertEqual(code, 2)

    def test_dry_run_saves_nothing(self):
        code, _ = run("add", self.file, *self.where, "--slug", "two", "--dry-run")
        self.assertEqual((code, (self.root / "texts/two").exists()), (0, False))

    def test_missing_mark_and_bad_slug_stop(self):
        self.assertEqual(run("add", self.file, *self.where, "--slug", "x", "--start", "없는 글")[0], 2)
        self.assertEqual(run("add", self.file, *self.where, "--slug", "../x")[0], 2)

    def test_source_records_genre(self):
        info = json.loads((self.root / "texts/one/source.json").read_text(encoding="utf-8"))
        self.assertEqual((info["genre"], info["file"]), ("report", "글.txt"))


class Reading(unittest.TestCase):
    def test_running_headers_are_dropped(self):
        pages = [f"지하수 관리 방안 연구 {i}\n본문 {'가나다'[i % 3]} 문장이다.\n- {i} -" for i in range(6)]
        lines = style.lines_of(pages)
        self.assertEqual(len(lines), 6)
        self.assertTrue(all(l.startswith("본문") for l in lines))

    def test_endings(self):
        for sentence, expected in [("이용량이 증가하고 있다.", "~하고 있다"), ("대책이 필요하다(환경부, 2020).", "~필요하다"),
                                   ("계획을 수립하여야 한다.", "~하여야 한다")]:
            with self.subTest(sentence):
                self.assertEqual(style.ending(sentence, style.tokens(sentence)), expected)


if __name__ == "__main__":
    unittest.main()
