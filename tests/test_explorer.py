import difflib
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "visual-reviews"
sys.path.insert(0, str(SKILL / "scripts"))
from render import render


class ExplorerTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((SKILL / "references/checkout.json").read_text(encoding="utf-8"))
        self.graph = self.data["explorer"]

    def test_example_and_stats(self):
        html = render(self.data)
        self.assertEqual(html, (ROOT / "examples/checkout.html").read_text(encoding="utf-8"))
        self.assertIn("3 text files · +7 / −2", html)
        self.assertIn("pricing.py:8 (head)", html)

    def test_fixture_matches_counts_and_annotations(self):
        for node in self.graph["nodes"]:
            def read(revision):
                path = ROOT / "examples/checkout" / revision / node["path"]
                return path.read_text(encoding="utf-8").splitlines() if path.exists() else []
            lines = list(difflib.unified_diff(read("before"), read("after"), n=100))[3:]
            if not lines:
                self.assertNotIn("added", node)
                continue
            self.assertEqual(node["added"], sum(s.startswith("+") for s in lines))
            self.assertEqual(node["removed"], sum(s.startswith("-") for s in lines))
            stop = next(s for s in self.graph["tour"] if s["node"] == node["id"])
            self.assertEqual(stop["diff"].splitlines(), lines)

    def test_contract(self):
        for rev, status in [("before", 0), ("after", 1)]:
            result = subprocess.run([sys.executable, "-B", ROOT / "examples/checkout/check.py", rev],
                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, status)
            if status:
                self.assertIn("failed for [5000]", result.stderr)

    def test_invalid_links(self):
        for group, key in [("edges", "from"), ("sequence", "to"), ("tour", "node"), ("actions", "node")]:
            obj = self.graph[group][0]
            original = obj[key]
            obj[key] = "unknown"
            with self.assertRaises(ValueError):
                render(self.data)
            obj[key] = original

    def test_invalid_line(self):
        self.graph["tour"][0]["line"] = 80
        with self.assertRaises(ValueError):
            render(self.data)

    def test_old_side(self):
        self.graph["tour"][2].update(side="old", line=5)
        self.assertIn("api.py:5 (base)", render(self.data))

    def test_escape(self):
        self.graph["nodes"][0]["name"] = '</button><script>alert(1)</script>'
        self.graph["tour"][0]["note"] = '<svg onload="bad()">'
        html = render(self.data)
        self.assertEqual(html.count("<script>"), 1)
        self.assertNotIn("<svg onload", html)
        self.assertIn("script-src 'sha256-", html)

    def test_migration(self):
        self.data["focus"] = "Retain this earlier note"
        self.assertIn(self.data["focus"], render(self.data))
        for key in ["why", "checklist"]:
            del self.data[key]
        with self.assertRaisesRegex(ValueError, "why, checklist"):
            render(self.data)

    def test_prose_excludes_code(self):
        from prose import prose
        report = "\n".join(prose(self.data))
        self.assertIn(self.data["risk"], report)
        self.assertNotIn("python3 examples/", report)
        for stop in self.graph["tour"]:
            self.assertIn(stop["note"], report)
            self.assertNotIn(stop["diff"], report)
            if "fix" in stop:
                self.assertNotIn(stop["fix"], report)

    def test_primary_beats_first_flagged_node(self):
        self.graph["nodes"][2]["risk"] = True
        self.assertIn('id="jump" data-step="1"', render(self.data))
        self.graph["tour"][0]["primary"] = True
        with self.assertRaises(ValueError):
            render(self.data)

    def test_legacy_documentation_fallback(self):
        self.graph["nodes"][2].update(risk=True, path="README.md")
        del self.graph["tour"][1]["primary"]
        self.assertIn('id="jump" data-step="1"', render(self.data))

    def test_korean_controls_keep_source_intact(self):
        self.data.update(lang="ko-KR", title="할인 후 배송비가 추가됩니다")
        html = render(self.data)
        for label in ("핵심 요약", "변경 전후 비교", "상세 검토", "확인 목록", "위험 코드로 이동",
                      "pricing.py:8 (변경 후)", "shipping = fee(net)", "탐색기 접기"):
            self.assertIn(label, html)
        self.assertNotIn(">Jump to risk", html)

    def test_custom_language(self):
        self.data["lang"] = "fr"
        with self.assertRaisesRegex(ValueError, "translated ui"):
            render(self.data)
        keys = json.loads((SKILL / "assets/ko.json").read_text(encoding="utf-8"))
        labels = {k: k for k in keys}
        labels.update({"Quick Scan": "Aperçu", "Open": '"><script>test</script>'})
        self.data["ui"] = labels
        html = render(self.data)
        self.assertIn("Aperçu", html)
        self.assertNotIn("<script>test", html)
