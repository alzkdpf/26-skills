"""Render a self-contained visual review using only the Python standard library."""
import argparse
import base64
import hashlib
import explorer
import json
from html import escape
from pathlib import Path

CSS = """
*{box-sizing:border-box}
body{margin:0;background:#f1f5f8;color:#12263d;font:16px/1.6 system-ui,sans-serif;overflow-wrap:anywhere}
main{width:min(920px,94%);margin:22px auto}
header,summary,.meta{display:flex;align-items:center;gap:14px}
header,.meta{justify-content:space-between;flex-wrap:wrap}
header{border-bottom:1px solid #c9d5dd;padding-bottom:14px;font-weight:800;letter-spacing:.08em}
header:before{content:"";width:14px;height:14px;background:#087766;box-shadow:5px 5px #aadcd2}
header{justify-content:flex-start}
.meta{margin-top:12px;color:#475f75;font-size:14px}
.meta b{border:1px solid #c6d3dc;padding:3px 10px;border-radius:16px}
h1{font-size:clamp(25px,3.7vw,36px);line-height:1.3;letter-spacing:-.045em;margin:8px 0}
p{margin:6px 0;color:#425970}
section,details{background:white;border:1px solid #dbe3e9;border-radius:14px;padding:14px 22px;margin:10px 0}
h2,summary{display:flex;align-items:center;gap:12px;font-size:17px;margin:0;color:#086759}
time,summary small{margin-left:auto;color:#536779;font-size:13px;font-weight:500}
label{display:flex;align-items:baseline;gap:10px;margin:5px 0;cursor:pointer}
input{accent-color:#087766;width:16px;height:16px;flex-shrink:0}
input:checked~span{color:#536779;text-decoration:line-through}
div.risk{padding:12px 16px;margin:16px 0 4px;border-left:4px solid #e89525;border-radius:6px;background:#fff6e4;border-color:#e89525}
.risk h2,.risk p{color:#814311}
.path{margin:10px 0}
h3{margin-bottom:6px}
article{display:grid;grid-template-columns:86px 1fr;align-items:center;margin:8px 0}
ol{margin:0;padding:0;display:flex;gap:28px;list-style:none}
li{position:relative;flex:1;display:grid;place-items:center;text-align:center;padding:9px 6px;border-radius:8px;background:#eef2f7;font-weight:600}
li+li:before{content:"→";position:absolute;left:-28px;width:28px;color:#64798e}
.changed{background:#e9efff;color:#21479a;box-shadow:inset 0 -3px #829ee6}
summary{cursor:pointer;font-weight:700;justify-content:space-between}
summary::-webkit-details-marker{display:none}
summary:after{content:"+";color:#087766;font-size:20px}
details[open]>summary:after{content:"−"}
div.row{border-top:1px solid #dae4ea;margin-top:14px;padding-top:14px}
code{color:#076757;white-space:pre-wrap}
figure{margin:16px 0 12px;font-size:14px}
figcaption{font-weight:650;margin-bottom:9px}
pre{background:#102238;color:#e0e8f4;padding:10px 0;border-radius:9px;overflow:auto;margin:0}
pre span{display:block;padding:1px 14px;min-width:max-content}
pre .add{color:#a8f4d4;background:#163e40}
pre .del{color:#ffc3c5;background:#482c3c}
.fix{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-top:12px;font-size:14px}
.fix code{padding:4px 8px;background:#dcf6eb;border-radius:5px}
#quick{padding:22px 26px}
#quick h1{margin:16px 0 8px}
#quick h3{margin:0;font-size:16px;color:#814311}
#quick .risk p{margin:3px 0}
#quick .stats{margin:15px 0 0}
.stage{font-variant-numeric:tabular-nums;font-size:12px;color:#076757;background:#e0f5ed;border-radius:6px;padding:4px 8px}
summary small,time{font-variant-numeric:tabular-nums}
details>section{border:0;border-top:1px solid #dae4ea;border-radius:0;padding:14px 0 0;margin:12px 0}
details h3{margin-top:12px}
.priority{font-size:13px;font-weight:700;letter-spacing:.02em;border-radius:5px;background:#eef2fa;color:#304d7c;padding:2px 7px}
.priority.P1{background:#ffead0;color:#864315}
.priority.P3{background:#eff2f4;color:#4c5d70}
@media(max-width:680px){
#quick{padding:14px}
summary{gap:8px;font-size:16px}
summary small{font-size:12px}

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


def path(flow):
    nodes = []
    for step in items(flow, "steps"):
        if not isinstance(step.get("changed", False), bool):
            raise ValueError("changed must be boolean")
        style = ' class="changed"' if step.get("changed") else ''
        nodes.append(f'<li{style}>{field(step, "text")}</li>')
    return '<ol>' + ''.join(nodes) + '</ol>'


def checklist(data):
    checks = []
    for i, check in enumerate(items(data, "checklist")):
        # Older reports listed their most important check first.
        priority = check.get("priority", "P1" if i == 0 else "P2")
        if priority not in ("P1", "P2", "P3"):
            raise ValueError("Checklist priority must be P1, P2 or P3")
        checks.append((priority, field(check, "text")))
    return [f'<label><input type="checkbox"><b class="priority {key}">{key}</b><span>{body}</span></label>'
            for key, body in sorted(checks, key=lambda item: item[0])]


def translator(data):
    language = field(data, "lang").lower().split("-")[0]
    if language == "en":
        return escape
    korean = json.loads((Path(__file__).resolve().parents[1] / "assets/ko.json").read_text(encoding="utf-8"))
    labels = korean if language == "ko" else data.get("ui")
    if not isinstance(labels, dict) or korean.keys() - labels.keys():
        raise ValueError("Provide translated ui labels for every key in assets/ko.json")
    return lambda key: field(labels, key)


def render(data):
    tr = translator(data)
    missing = [k for k in ("why", "architecture", "risk", "checklist") if k not in data]
    if missing:
        raise ValueError("Missing " + ", ".join(missing) + ". See references/example.json")
    stats = graph = risk = tour = js = styles = policy = ""
    if "explorer" in data:
        stats, graph, risk, tour = explorer.build(data["explorer"], tr)
        assets = Path(__file__).resolve().parents[1] / "assets"
        styles = (assets / "explorer.css").read_text(encoding="utf-8")
        script = (assets / "explorer.js").read_text(encoding="utf-8")
        digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
        policy = f"script-src 'sha256-{digest}';"
        js = f'<script>{script}</script>'
    title = field(data, "title")
    parts = [
        f'<!doctype html><html lang="{field(data, "lang")}"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        f"""<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; {policy}">""",
        f'<title>{title}</title><style>{CSS}{styles}</style></head><body><main>',
        '<header>VISUAL REVIEWS</header>',
        f'<div class="meta">{field(data, "scope")}<b>{field(data, "status")}</b></div>',
        f'<section id="quick"><h2><span class="stage">01</span>{tr("Quick Scan")}<time datetime="PT15S">{tr("15s")}</time></h2>',
        f'<h1>{title}</h1><p>{field(data, "summary")} {field(data, "why")}</p>',
        f'<div class="risk"><h3>{tr("Risk")}</h3><p>{field(data, "risk")}</p></div>{stats}</section>',
        f'<details id="understand"><summary><span class="stage">02</span>{tr("Understand")}<small>{tr("1 min")}</small></summary>',
        f'<section><h2>{tr("Before & After")}</h2>',
    ]
    flows = items(data, "flows")
    if [flow.get("label") for flow in flows] != ["Before", "After"]:
        raise ValueError("Provide Before and After flows in that order")
    for flow in flows:
        parts.append(f'<article><strong>{tr(flow["label"])}</strong>{path(flow)}</article>')
    architecture = data["architecture"]
    parts.extend([
        f'</section><section><h2>{tr("Architecture")}</h2>',
        f'<div class="path">{path(architecture)}</div><p>{field(architecture, "impact")}</p>{risk}{graph}</section>',
        f'</details><details id="deep"><summary><span class="stage">03</span>{tr("Deep Review")}<small>{tr("On demand")}</small></summary>',
        f'<section><h2>{tr("Checklist")}</h2>', *checklist(data), '</section>',
        f'<h3>{tr("Detailed analysis")}</h3>',
    ])
    parts.append(tour)
    if data.get("focus") and data["focus"] != data["risk"]:
        parts.append(f'<p><b>{tr("Review note")}</b> · {field(data, "focus")}</p>')
    patch = data.get("patch")
    if patch is not None:
        parts.append(f'<figure><figcaption>{field(patch, "source")}</figcaption>')
        lines = []
        for line in field(patch, "diff").splitlines():
            color = {"+": "add", "-": "del"}.get(line[:1], "context")
            lines.append(f'<span class="{color}">{line}</span>')
        parts.append("<pre>" + "".join(lines) + "</pre></figure>")
    if patch is not None and "fix" in patch:
        parts.append(f'<div class="fix"><b>{tr("Suggested change")}</b><code>{field(patch, "fix")}</code></div>')
    for section in items(data, "sections"):
        parts.append(f'<h3>{field(section, "title")}</h3>')
        for row in items(section, "rows"):
            parts.append(f'<div class="row"><b>{field(row, "label")}</b><p>{field(row, "text")}</p>')
            if "source" in row:
                parts.append(f'<code>{field(row, "source")}</code>')
            parts.append('</div>')
    parts.append('</details>')
    return '\n'.join(parts + [f'</main>{js}</body></html>'])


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
