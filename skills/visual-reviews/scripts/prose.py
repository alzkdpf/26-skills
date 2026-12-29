"""Extract reviewer-facing English for optional readability checks, without code."""
import json
import sys
from pathlib import Path


def prose(report):
    for key in ("title", "summary", "why", "risk", "focus"):
        if report.get(key):
            yield report[key]
    yield report["architecture"]["impact"]
    for check in report["checklist"]:
        yield check["text"]
    for section in report["sections"]:
        for row in section["rows"]:
            yield row["text"]
    graph = report.get("explorer", {})
    for node in graph.get("nodes", []):
        if "role" in node:
            yield node["role"]
        yield node["description"]
    for step in graph.get("tour", []):
        yield step["note"]
    for action in graph.get("actions", []):
        yield action["text"]


if __name__ == "__main__":
    report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print("\n\n".join(prose(report)))
