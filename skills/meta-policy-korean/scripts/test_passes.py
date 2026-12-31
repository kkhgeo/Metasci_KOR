"""python test_passes.py"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import passes

SCRIPT = Path(__file__).with_name("passes.py")
BASE = [f"{w} 지역의 지하수 수위는 해마다 조사한다(제{i}조)." for i, w in
        enumerate(["해안", "산간", "도시", "농촌", "섬"], 1)]


class Passes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.text = Path(self.tmp.name) / "내 초고.md"

    def put(self, sentences, newline="\n"):
        self.text.write_bytes((" ".join(sentences) + newline).encode("utf-8"))

    def run_(self, *a):
        r = subprocess.run([sys.executable, str(SCRIPT), a[0], str(self.text), *a[1:]],
                           capture_output=True)
        return r.returncode, r.stdout.decode("utf-8")

    def go(self, n, sentences, *a):
        (passes.folder(self.text) / f"review{n}.md").write_text("지적", encoding="utf-8")
        self.put(sentences)
        return self.run_("save", *a)

    def test_split(self):
        self.assertEqual(len(passes.sentences(
            "2026. 12. 31. 기준이다. Kim et al. (2023)은 “없다.” 그러나 있다(제3조). 끝이다.\n\n# 제목\n본문이다.")), 6)

    def test_refuses_without_review_or_draft(self):
        self.put(BASE)
        self.assertEqual(self.run_("save")[0], 1)
        self.assertEqual(self.run_("start")[0], 0)
        self.assertEqual(self.run_("start")[0], 1)
        self.assertEqual(self.run_("save")[0], 1)

    def test_three_questions_then_stop_when_unchanged(self):
        self.put(BASE, "\r\n")
        self.run_("start")
        self.assertIn("NEXT 2차", self.go(1, BASE)[1])
        self.assertIn("NEXT 3차", self.go(2, BASE)[1])
        self.assertIn("STOP", self.go(3, BASE)[1])

    def test_limit_growth_return_and_restore(self):
        new = "그러나 상태를 판정하라는 규정은 어디에서도 찾을 수 없다."
        other = "정부도 같은 한계를 기본계획에서 인정하고 있다."
        self.put(BASE)
        self.run_("start")
        self.go(1, BASE[:4] + [new])
        self.go(2, BASE[:4])
        out = self.go(3, BASE[:4] + [new])[1]
        self.assertIn("돌아왔다", out)
        self.assertIn("NEXT 4차", out)
        out = self.go(4, BASE[:4] + [new, other])[1]
        self.assertIn("이어서 길어졌다", out)
        self.assertIn("STOP 상한", out)
        self.assertEqual(self.go(5, BASE)[0], 1)
        self.assertEqual(self.run_("restore", "2")[0], 1)  # unsaved change
        self.put(BASE[:4] + [new, other])
        self.assertEqual(self.run_("restore", "2")[0], 0)
        self.assertEqual(passes.sentences(passes.read(self.text)), BASE[:4])


if __name__ == "__main__":
    unittest.main()
