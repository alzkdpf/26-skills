# 26-skills

Code review skills for Claude Code and Codex.

## Visual Reviews

Review a pull request, commit range or local diff at three levels of detail. See the outcome and risk immediately. Expand the behavior comparison or jump directly to the line that caused the issue.

[Download the interactive checkout review](https://raw.githubusercontent.com/alzkdpf/26-skills/main/examples/checkout.html) · [Input JSON](skills/visual-reviews/references/checkout.json) · [Skill instructions](skills/visual-reviews/SKILL.md)

Save the HTML file and open it in a browser with JavaScript enabled. Everything runs offline. The GitHub preview is static.

![Quick Scan showing the unexpected $52 total and a link to the flagged pricing line](examples/checkout.png)

## Explore a review

- **Dependencies** — Search, zoom or drag the graph. Select a node to see incoming and outgoing calls. Open its annotated code from the inspector.
- **System and Files** — Compare component responsibilities and see per-file additions, deletions and summaries. Click the count at the top to jump to Files.
- **User actions and Sequence** — Trace what the caller experiences and follow calls and responses between components.
- **Code walkthrough** — Step through the relevant hunks in review order. Highlighted lines connect findings, source positions and suggested changes.

Use **Jump to risk** to skip directly to the primary causal line, including a deleted line in the base version when applicable. With focus in the walkthrough, use the arrow keys to change steps. Inside Understand, the explorer starts collapsed on narrow screens and maps with more than six nodes. Tiny changes can use the compact layout.

[Design decisions and research evidence](skills/visual-reviews/references/sources.md)

| Stage | What to look for | Reading target |
| --- | --- | --- |
| 01 Quick Scan | Summary and risk in plain language | 15 seconds |
| 02 Understand | Before & After, architecture and affected callers | 1 minute |
| 03 Deep Review | Prioritized checklist, annotated code and test evidence | On demand |

These are design targets. No timed user study has verified them. Open either stage independently. Checklist labels indicate review order. P1 is the main check, P2 covers related regressions and P3 is optional. Earlier reports without priorities default to P1 for the first item and P2 for the rest.

![Expanded dependency map in Understand](examples/understand.png)

## Worked example · A discount that raises the price

The [shared check](examples/checkout/check.py) defines free shipping at $50 **before** discounts. In the [new implementation](examples/checkout/after/pricing.py#L8), pricing passes the discounted amount into the unchanged shipping rule. A $50 cart becomes $45 plus $7 shipping. The buyer pays $52. The expected total is $45.

Select **Jump to risk** or open **Understand → Pricing → Open pricing.py:8**. Compare how the discount is computed, how the shipping argument is selected and what the API returns. Switch to **Sequence** to follow the amounts in cents.

![Request and response sequence](examples/sequence.png)

![The review note is attached to line 8 of pricing.py](examples/tour.png)

Run these from the repository root. The first command passes all three inputs. The second deliberately fails at $50 while $49 and $60 pass.

```sh
python3 -B examples/checkout/check.py before
python3 -B examples/checkout/check.py after
```

## Install

Run this in your project with Node.js and npx available.

```sh
npx skills add alzkdpf/26-skills --skill visual-reviews -a claude-code codex
```

Append `-g` to install for all your projects. For manual setup, copy the entire `skills/visual-reviews` directory into `.claude/skills/` for Claude Code or `.agents/skills/` for Codex.

## Review your code

**Claude Code**

```text
/visual-reviews Review this branch against main. Show the highest-impact regression, the relevant diff and a test that would catch it.
```

**Codex**

```text
$visual-reviews Review my staged and unstaged changes. Trace an edge case through both versions and flag missing tests.
```

The skill asks which language to use before it inspects the repository. Reply in the same conversation. You can also specify the output language in the initial request, for example `$visual-reviews Review HEAD in Korean` or `/visual-reviews Review HEAD in English`. In non-interactive runs, provide the language in the request or the run ends with the question.

English and Korean controls are built in. For other languages, the agent supplies a translated label map. The renderer uses the language recorded in the JSON. It never prompts while rendering a saved report.
The skill distinguishes reproduced failures from inferred risks and records gaps in test coverage. If there are no actionable findings, it summarizes what was checked. It leaves the reviewed code unchanged.

## Compact example · An off-by-one error in pagination

[HTML](examples/pagination.html) · [Preview](examples/preview.png) · [Input](skills/visual-reviews/references/example.json)

The [new implementation](examples/pagination/after.py#L2-L4) reads one extra row to decide whether another page exists. It returns that row to the caller, too. With input `[1, 2, 3, 4]`, a limit of two and offsets of zero and two, the client sees ID 3 twice.

| Revision | First page | Second page | Check |
| --- | --- | --- | --- |
| [Original](examples/pagination/before.py) | [1, 2] | [3, 4] | Pass |
| [Under review](examples/pagination/after.py) | [1, 2, 3] | [3, 4] | Fail |
| [Suggested fix](examples/pagination/fixed.py) | [1, 2] | [3, 4] | Pass |

Compute `has_more` before trimming the page, then return `rows[:limit], has_more`. Run the [same check](examples/pagination/check.py) against all three versions from the repository root. The middle command intentionally exits with status 1.

```sh
python3 examples/pagination/check.py before
python3 examples/pagination/check.py after
python3 examples/pagination/check.py fixed
```

## Render and test locally

The agent inspects code and prepares [linked review JSON](skills/visual-reviews/references/explorer.md). The renderer validates the supplied graph and line references. It does not parse the source tree or verify claims independently. For older JSON reports, add why, architecture, risk and checklist as shown in the sample, and use Before and After as the two flow labels. The renderer converts that data into standalone HTML using the Python standard library. Try the example with Python 3.9+.

```sh
python3 skills/visual-reviews/scripts/render.py skills/visual-reviews/references/checkout.json review.html
python3 -m unittest discover -s tests
```

Open the file locally and expand the evidence sections. Choose a new output filename on each run. Reports can contain private source code, so inspect them before sharing.

## Inspiration

[Warp PR Walkthrough](https://skills.sh/warpdotdev/common-skills/pr-walkthrough), [Trail of Bits Review Walkthrough](https://github.com/trailofbits/skills/tree/main/plugins/review-walkthrough) and [CodeRabbit PR Walkthroughs](https://docs.coderabbit.ai/pr-reviews/walkthroughs) inspired the review structure. No external review service is required.

The [language check](skills/visual-reviews/references/sources.md#english-language-checks) adapts ideas from [asd-ste100-skill](https://github.com/danyuchn/asd-ste100-skill). It is optional and does not verify facts or standards compliance.

Contributors with Chrome and playwright-core available can run `node tests/browser.cjs` to check the interactive example at three viewport widths.
