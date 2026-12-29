import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "visual-reviews"


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = Path(tmp.name) / "data.json"
        self.output = Path(tmp.name) / "review.html"
        self.data = json.loads((SKILL / "references/example.json").read_text(encoding="utf-8"))

    def generate(self):
        self.source.write_text(json.dumps(self.data), encoding="utf-8")
        return subprocess.run([sys.executable, SKILL / "scripts/render.py", self.source, self.output],
                              capture_output=True).returncode

    def test_sample(self):
        self.assertEqual(self.generate(), 0)
        self.assertEqual(self.output.read_bytes(), (ROOT / "examples/pagination.html").read_bytes())

    def test_escape(self):
        self.data["title"] = "<script>alert(1)</script>"
        self.assertEqual(self.generate(), 0)
        result = self.output.read_text(encoding="utf-8")
        self.assertNotIn("<script>", result)
        self.assertIn("&lt;script&gt;", result)

    def test_preserve_existing(self):
        self.output.write_bytes(b"existing")
        self.assertNotEqual(self.generate(), 0)
        self.assertEqual(self.output.read_bytes(), b"existing")

    def test_empty_path(self):
        self.data["flows"][0]["steps"] = []
        self.assertNotEqual(self.generate(), 0)
        self.assertFalse(self.output.exists())

    def test_patch_escaping(self):
        self.data["patch"]["diff"] = "+<script>alert(1)</script>"
        self.assertEqual(self.generate(), 0)
        html = self.output.read_text(encoding="utf-8")
        self.assertIn('<span class="add">+&lt;script&gt;', html)
        self.assertNotIn("<script>", html)

    def test_no_patch(self):
        del self.data["patch"]
        self.assertEqual(self.generate(), 0)
        self.assertNotIn("<figure>", self.output.read_text(encoding="utf-8"))

    def test_example_diff_matches_files(self):
        folder = ROOT / "examples/pagination"
        lines = self.data["patch"]["diff"].splitlines()
        for name, prefix in [("before", "-"), ("after", "+")]:
            actual = (folder / (name + ".py")).read_text(encoding="utf-8").splitlines()
            self.assertEqual([line[1:] for line in lines if line[0] in (" ", prefix)], actual)

    def test_regression(self):
        script = ROOT / "examples/pagination/check.py"
        for revision, status in [("before", 0), ("after", 1), ("fixed", 0)]:
            with self.subTest(revision=revision):
                result = subprocess.run([sys.executable, script, revision], capture_output=True)
                self.assertEqual(result.returncode, status)
                if status:
                    self.assertIn(b"FAIL: page contents", result.stderr)
