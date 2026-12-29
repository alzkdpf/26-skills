"""Build a linked, offline review from verified code locations."""
from html import escape


def text(obj, key):
    value = obj[key]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Expected text for {key}")
    return escape(value)


def number(obj, key, minimum=0):
    value = obj[key]
    if type(value) is not int or value < minimum:
        raise ValueError(f"Invalid {key}")
    return value


def group(obj, key):
    rows = obj[key]
    if not isinstance(rows, list) or not rows or not all(isinstance(r, dict) for r in rows):
        raise ValueError(f"Expected nonempty {key}")
    return rows


def annotated(step):
    """Resolve the annotation against one side of a contiguous diff excerpt."""
    old, new = number(step, 'old'), number(step, 'new')
    target = number(step, 'line', 1)
    side = step.get('side', 'new')
    if side not in ('old', 'new'):
        raise ValueError("side must be old or new")
    lines = []
    matched = False
    for row in text(step, 'diff').splitlines():
        if not row or row[0] not in ' +-':
            raise ValueError("Prefix every diff line with space, + or -")
        sign = row[0]
        left = old if sign != '+' else ''
        right = new if sign != '-' else ''
        old += sign != '+'
        new += sign != '-'
        selected = (right if side == 'new' else left) == target
        cls = {'+': 'add', '-': 'del', ' ': 'context'}[sign]
        if selected:
            matched = True
            cls += ' anchor'
        lines.append(f'<span class="{cls}"><i>{left}</i><i>{right}</i>{row}</span>')
    if not matched:
        raise ValueError("Review line is outside the supplied hunk")
    return '<pre>' + ''.join(lines) + '</pre>'


def build(data):
    nodes = group(data, 'nodes')
    index, positions, files = {}, set(), set()
    added = removed = 0
    cards, table, graph, steps, actions = [], [], [], [], []
    for i, node in enumerate(nodes):
        key = text(node, 'id')
        col, row = number(node, 'col'), number(node, 'row')
        if key in index or (col, row) in positions or max(col, row) > 100:
            raise ValueError("Use unique node IDs and grid positions within 0–100")
        index[key] = i
        positions.add((col, row))
        name, source, desc = (text(node, k) for k in ('name', 'path', 'description'))
        state = 'Context'
        if 'added' in node or 'removed' in node:
            a, r = number(node, 'added'), number(node, 'removed')
            if source in files:
                raise ValueError('Count each changed path only once')
            files.add(source)
            added += a
            removed += r
            state = f'+{a} / −{r}'
            table.append(f'<button data-node="{i}"><code>{source}</code><b>{state}</b>'
                         f'<span>{desc}</span></button>')
        risk = node.get('risk', False)
        if type(risk) is not bool:
            raise ValueError('risk flag must be boolean')
        tag = 'Risk · ' if risk else ''
        role = text(node, "role") if "role" in node else desc
        cards.append(f'<button data-node="{i}"><b>{name}</b>'
                     f'<code>{source}</code><span>{role}</span></button>')
        graph.append(f'<button class="vertex{" danger" if risk else ""}" data-node="{i}" '
                     f'data-description="{desc}" data-col="{col}" data-row="{row}"><small>{tag}{state}</small>'
                     f'<b>{name}</b></button>')
    if not files:
        raise ValueError("Include at least one changed file")

    def ref(obj, key='node'):
        ident = text(obj, key)
        if ident not in index:
            raise ValueError(f"Unknown {key}: {ident}")
        return index[ident]

    edges = []
    for edge in data.get('edges', []):
        a, b = ref(edge, 'from'), ref(edge, 'to')
        if a == b:
            raise ValueError('Use distinct nodes for graph edges')
        edges.append(f'<div data-a="{a}" data-b="{b}">{text(nodes[a],"name")} → '
                     f'{text(nodes[b],"name")} · {text(edge,"label")}</div>')
    for j, step in enumerate(group(data, 'tour')):
        i = ref(step)
        note = text(step, 'note')
        if 'severity' in step:
            note = '<b>' + text(step, 'severity') + '</b> · ' + note
        location = f'{text(nodes[i],"path")}:{number(step,"line",1)}'
        side = 'base' if step.get('side') == 'old' else 'head'
        body = annotated(step)
        fix = f'<p>Suggested change <code>{text(step,"fix")}</code></p>' if 'fix' in step else ''
        steps.append(f'<figure id="stop-{j}" data-owner="{i}"><figcaption>{j+1} · '
                     f'{text(step,"title")}</figcaption><code>{location} ({side})</code>'
                     f'{body}<div class="annotation"><b>Line {step["line"]}</b> · {note}{fix}</div></figure>')
    for j, action in enumerate(data.get('actions', [])):
        i = ref(action)
        actions.append(f'<button data-node="{i}"><small>Step {j+1} · {text(nodes[i],"name")}</small>'
                       f'<b>{text(action,"text")}</b></button>')

    views = [('Dependencies', f"""<div class="tools"><input type="search" aria-label="Find a component"
        placeholder="Find a component"><button id="minus" aria-label="Zoom out">−</button>
        <button id="fit">Fit</button><button id="plus" aria-label="Zoom in">+</button></div>
        <div id="viewport" tabindex="0" aria-label="Dependency graph"><div id="canvas">
        <svg aria-hidden="true"></svg>{''.join(graph)}</div></div>
        <div id="info" aria-live="polite"></div><div id="relations">{''.join(edges)}</div>"""),
        ('System', f'<div id="cards">{"".join(cards)}</div>'),
        ('Files', f'<div id="files">{"".join(table)}</div>')]
    if actions:
        views.append(('User actions', f'<div id="actions">{"".join(actions)}</div>'))
    if data.get('sequence'):
        messages = [(ref(m, 'from'), ref(m, 'to'), text(m, 'label')) for m in group(data, 'sequence')]
        participants = list(dict.fromkeys(i for a, b, _ in messages for i in (a, b)))
        n = len(participants)
        seq = [f'<div class="sequence"><div style="grid-template-columns:repeat({n},minmax(152px,1fr))">']
        for i in participants:
            seq.append(f'<button data-node="{i}">{text(nodes[i],"name")}</button>')
        for col in range(1, n+1):
            seq.append(f'<div class="lane" style="grid-column:{col};grid-row:2/{len(messages)+2}"></div>')
        for j, (a, b, label) in enumerate(messages, 2):
            x, y = participants.index(a), participants.index(b)
            if x == y:
                raise ValueError("Use different sequence participants")
            seq.append(f'<div class="message" style="grid-row:{j};grid-column:{min(x,y)+1}/{max(x,y)+2}">'
                       f'<span>{j-1} · {label}</span><div class="{"right" if x<y else "left"}" '
                       f'style="margin-inline:{50/(abs(x-y)+1)}%"></div></div>')
        views.append(('Sequence', ''.join(seq) + '</div></div>'))
    tabs = ''.join(f'<button data-view="{i}">{title}</button>' for i, (title, _) in enumerate(views))
    panels = ''.join(f'<div class="panel">{body}</div>' for _, body in views)
    explorer = ('<div id="explorer"><button id="fold" aria-controls="maps" aria-expanded="true">'
                'Hide explorer</button><div id="maps"><nav>' + tabs + '</nav>' + panels + '</div></div>')
    stats = (f'<div class="stats"><button data-open="Files">{len(files)} text '
             f'{"file" if len(files)==1 else "files"} · +{added} / −{removed}</button>'
             '<button data-step="0">Start code tour →</button></div>')
    primary = []
    candidates = []
    for j, stop in enumerate(data['tour']):
        node = nodes[ref(stop)]
        if type(stop.get("primary", False)) is not bool:
            raise ValueError("primary must be boolean")
        if stop.get("primary"):
            if not node.get("risk"):
                raise ValueError("Mark the primary stop's node as a risk")
            primary.append(j)
        if node.get("risk"):
            # Older inputs used file-level flags, including the migration guide.
            doc = node["path"].lower().endswith((".md", ".rst", ".txt", ".adoc"))
            candidates.append((doc, not bool(stop.get("severity")), j))
    if len(primary) > 1:
        raise ValueError("Choose one primary risk line")
    if candidates:
        flagged = primary[0] if primary else min(candidates)[2]
        stats = stats[:-6] + f'<button id="jump" data-step="{flagged}">Jump to risk →</button></div>'
    tour = ('<div id="tour" tabindex="0" aria-label="Code tour. Use left and right arrows to move."><div class="tools"><b>Code walkthrough</b><button id="prev">Previous</button>'
            '<output></output><button id="next">Next</button></div>'
            f'<progress aria-label="Tour progress" value="1" max="{len(steps)}"></progress>' + ''.join(steps) + '</div>')
    risk = ''
    for i, node in enumerate(nodes):
        if node.get('risk'):
            risk += f'<button data-node="{i}">Inspect {text(node,"name")} →</button>'
    return stats, explorer, risk, tour
