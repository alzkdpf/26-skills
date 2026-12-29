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

    def test_reading_order(self):
        self.assertEqual(self.generate(), 0)
        html = self.output.read_text(encoding="utf-8")
        from html.parser import HTMLParser

        class Outline(HTMLParser):
            def __init__(self):
                super().__init__()
                self.tag, self.text, self.checkboxes = None, [], 0

            def handle_starttag(self, tag, attrs):
                if tag != "span":
                    self.tag = tag
                if tag == "input" and dict(attrs).get("type") == "checkbox":
                    self.checkboxes += 1

            def handle_data(self, data):
                if self.tag in ("h2", "time", "summary", "small", "h3") and data.strip():
                    self.text.append(data.strip())

            def handle_endtag(self, tag):
                if tag != "span":
                    self.tag = None

        outline = Outline()
        outline.feed(html)
        self.assertEqual(outline.text[:14], [
            "01", "Quick Scan", "15s", "Risk", "02", "Understand", "1 min", "Before & After",
            "Architecture", "03", "Deep Review", "On demand", "Checklist", "Detailed analysis",
        ])
        self.assertEqual(outline.checkboxes, len(self.data["checklist"]))
        self.assertLess(html.index('<details id="deep">'), html.index("<figure>"))
        self.assertNotIn("<details open", html)

    def test_priority_order(self):
        self.data["checklist"] = [{"priority": p, "text": p} for p in ["P3", "P1", "P2"]]
        self.assertEqual(self.generate(), 0)
        content = self.output.read_text(encoding="utf-8")
        self.assertLess(content.index(">P1<"), content.index(">P2<"))
        self.assertLess(content.index(">P2<"), content.index(">P3<"))

    def test_legacy_priorities(self):
        self.data["checklist"] = [{"text": "First"}, {"text": "Second"}]
        self.assertEqual(self.generate(), 0)
        content = self.output.read_text(encoding="utf-8")
        self.assertIn(">P1</b><span>First", content)
        self.assertIn(">P2</b><span>Second", content)

    def test_missing_review_content(self):
        for key in ("architecture", "risk", "checklist", "why", "sections"):
            with self.subTest(key=key):
                original = self.data.pop(key, None)
                self.assertNotEqual(self.generate(), 0)
                self.assertFalse(self.output.exists())
                self.data[key] = original
