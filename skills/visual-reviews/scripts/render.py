"""Render a self-contained visual review using only the Python standard library."""
import argparse
import json
from html import escape
from pathlib import Path

CSS = """
*{box-sizing:border-box}
body{margin:0;background:#f1f5f8;color:#12263d;font:16px/1.6 system-ui,sans-serif;overflow-wrap:anywhere}
main{width:min(920px,94%);margin:4vh auto}
header,aside,summary,.meta{display:flex;align-items:center;gap:14px}
header,.meta{justify-content:space-between;flex-wrap:wrap}
header{border-bottom:1px solid #c9d5dd;padding-bottom:14px;font-weight:800;letter-spacing:.08em}
header:before{content:"";width:14px;height:14px;background:#087766;box-shadow:5px 5px #aadcd2}
header{justify-content:flex-start}
.meta{margin-top:22px;color:#475f75;font-size:14px}
.meta b{border:1px solid #c6d3dc;padding:3px 10px;border-radius:16px}
h1{font-size:clamp(25px,3.7vw,36px);line-height:1.3;letter-spacing:-.045em;margin:12px 0}
p{margin:6px 0;color:#425970}
section,details{background:white;border:1px solid #dbe3e9;border-radius:14px;padding:18px 24px;margin:12px 0}
section{margin-top:24px}
article{display:grid;grid-template-columns:86px 1fr;align-items:center;margin:12px 0}
ol{margin:0;padding:0;display:flex;gap:28px;list-style:none}
li{position:relative;flex:1;display:grid;place-items:center;text-align:center;padding:14px 7px;border-radius:8px;background:#eef2f7;font-weight:600}
li+li:before{content:"→";position:absolute;left:-28px;width:28px;color:#64798e}
.changed{background:#e9efff;color:#21479a;box-shadow:inset 0 -3px #829ee6}
aside{margin:22px 0 3px;background:#fff3db;color:#78410a;padding:14px;border-radius:8px}
aside:before{content:"!";font-weight:bold;border:2px solid;border-radius:50%;min-width:24px;text-align:center;line-height:20px}
summary{cursor:pointer;font-weight:700;justify-content:space-between}
summary::-webkit-details-marker{display:none}
summary:after{content:"+";color:#087766;font-size:20px}
details[open] summary:after{content:"−"}
div.row{border-top:1px solid #dae4ea;margin-top:14px;padding-top:14px}
code{color:#076757;white-space:pre-wrap}
figure{margin:0 0 18px;font-size:14px}
figcaption{font-weight:650;margin-bottom:9px}
pre{background:#102238;color:#e0e8f4;padding:10px 0;border-radius:9px;overflow:auto;margin:0}
pre span{display:block;padding:1px 14px;min-width:max-content}
pre .add{color:#a8f4d4;background:#163e40}
pre .del{color:#ffc3c5;background:#482c3c}
.fix{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-top:12px;font-size:14px}
.fix code{padding:4px 8px;background:#dcf6eb;border-radius:5px}
@media(max-width:680px){
section,details{padding:14px}
article{display:block}
ol{flex-direction:column;gap:22px;margin:8px 0 18px}
li{padding:9px}
li+li:before{content:"↓";top:-23px;left:calc(50% - 14px)}
}
@media print{details>div.row{display:block}section,.row{break-inside:avoid}}
"""


def field(obj, key):
    value = obj[key]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Expected nonempty text for {key}")
    return escape(value)


def items(obj, key):
    values = obj[key]
    if not isinstance(values, list) or not values or not all(isinstance(v, dict) for v in values):
        raise ValueError(f"Expected nonempty list of objects for {key}")
    return values


def render(data):
    title = field(data, "title")
    parts = [
        f'<!doctype html><html lang="{field(data, "lang")}"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">""",
        f'<title>{title}</title><style>{CSS}</style></head><body><main>',
        '<header>VISUAL REVIEWS</header>',
        f'<div class="meta">{field(data, "scope")}<b>{field(data, "status")}</b></div>',
        f'<h1>{title}</h1><p>{field(data, "summary")}</p><section>',
    ]
    patch = data.get("patch")
    if patch is not None:
        parts.append(f'<figure><figcaption>{field(patch, "source")}</figcaption>')
        lines = []
        for line in field(patch, "diff").splitlines():
            color = {"+": "add", "-": "del"}.get(line[:1], "context")
            lines.append(f'<span class="{color}">{line}</span>')
        parts.append("<pre>" + "".join(lines) + "</pre></figure>")
    for flow in items(data, "flows"):
        parts.append(f'<article><strong>{field(flow, "label")}</strong><ol>')
        for step in items(flow, "steps"):
            if not isinstance(step.get("changed", False), bool):
                raise ValueError("changed must be boolean")
            style = ' class="changed"' if step.get("changed") else ''
            parts.append(f'<li{style}>{field(step, "text")}</li>')
        parts.append('</ol></article>')
    parts.append(f'<aside>{field(data, "focus")}</aside>')
    if patch is not None and "fix" in patch:
        parts.append(f'<div class="fix"><b>Suggested change</b><code>{field(patch, "fix")}</code></div>')
    parts.append('</section>')
    for section in items(data, "sections"):
        parts.append(f'<details><summary>{field(section, "title")}</summary>')
        for row in items(section, "rows"):
            parts.append(f'<div class="row"><b>{field(row, "label")}</b><p>{field(row, "text")}</p>')
            if "source" in row:
                parts.append(f'<code>{field(row, "source")}</code>')
            parts.append('</div>')
        parts.append('</details>')
    return '\n'.join(parts + ['</main></body></html>'])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        html = render(json.loads(args.input.read_text(encoding="utf-8")))
        with args.output.open("x", encoding="utf-8") as output:
            output.write(html)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.error(str(exc))
    print(args.output)
