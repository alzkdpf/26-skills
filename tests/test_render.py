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
        self.assertEqual(self.output.read_bytes(), (ROOT / "examples/orders.html").read_bytes())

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
