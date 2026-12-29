# 26-skills

Code review skills for Claude Code and Codex.

## Visual Reviews

Turn a pull request, commit range or local diff into a one-minute HTML code review. Start with the change and its purpose. Follow the affected path, check the risks, then expand the evidence when needed.

![Six sections of a pagination review showing a duplicate row, the affected caller and three checks](examples/preview.png)

| Section | What to look for | Reading target |
| --- | --- | --- |
| Summary | What changed and why | 10s |
| Before & After | Same input, two outcomes | 15s |
| Architecture | Call path and affected contracts | 15s |
| Risk | Trigger, source location and consequence | 10s |
| Checklist | Concrete expectations to verify | 10s |
| Detailed analysis | Diff, proposed fix, reproduction and test evidence | Optional |

Open the HTML locally to tick the checkboxes and expand **Detailed analysis**. The screenshot above is static. The time labels are estimates.

[Download the HTML review](https://raw.githubusercontent.com/alzkdpf/26-skills/main/examples/pagination.html) · [Skill instructions](skills/visual-reviews/SKILL.md) · [Design references](skills/visual-reviews/references/sources.md)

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

The skill produces an English report. It distinguishes reproduced failures from inferred risks and records gaps in test coverage. If there are no actionable findings, it summarizes what was checked. It leaves the reviewed code unchanged.

## Worked example · An off-by-one error in pagination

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

The agent inspects code and prepares [review JSON](skills/visual-reviews/references/example.json). For older JSON reports, add why, architecture, risk and checklist as shown in the sample, and use Before and After as the two flow labels. The renderer converts that data into standalone HTML using the Python standard library. Try the example with Python 3.9+.

```sh
python3 skills/visual-reviews/scripts/render.py skills/visual-reviews/references/example.json review.html
python3 -m unittest discover -s tests
```

Open the file locally and expand the evidence sections. Choose a new output filename on each run. Reports can contain private source code, so inspect them before sharing.

## Inspiration

[Warp PR Walkthrough](https://skills.sh/warpdotdev/common-skills/pr-walkthrough), [Trail of Bits Review Walkthrough](https://github.com/trailofbits/skills/tree/main/plugins/review-walkthrough) and [CodeRabbit PR Walkthroughs](https://docs.coderabbit.ai/pr-reviews/walkthroughs) inspired the review structure. No external review service is required.
