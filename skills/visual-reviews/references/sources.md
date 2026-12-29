# Design decisions and evidence

Visual Reviews uses its own HTML, JavaScript, SVG and Python implementation. The references below informed design choices. The runtime does not import these projects, use their branding or contact their services.

## What came from each reference

### [Warp PR Walkthrough](https://github.com/warpdotdev/common-skills/blob/9b5c6382de5459fcb7aeb9a8de4aa9bb9a821e9d/.agents/skills/pr-walkthrough/SKILL.md)

| Decision | Reason and trade-off |
| --- | --- |
| Adopt separate system cards, dependencies, search, zoom, pan, fit and node inspection. | A reviewer can ask what a component does before following its callers. The graph needs a good layout. Grid placement comes from the review author. |
| Adapt data flow to an ordered request/response diagram. Use a clickable action list for the user perspective. | Order and concrete values explain why the fee changes in the example. A single sequence cannot describe all branches, asynchronous races or loops. Describe missing paths explicitly. |
| Use one linked code tour instead of a tour per view. Allow direct jumps. | One route keeps code and explanation together. A reviewer may still want a view-specific lesson. This preference needs testing. |
| Omit the hosted D3 dependency, Warp styling and mandatory four-canvas layout. | A local file works offline. A compact review avoids unnecessary screens. Native SVG has fewer automatic layout capabilities. |

Warp focuses on orientation. The defect assessment comes from inspecting the diff and running checks.

### [Trail of Bits Review Walkthrough](https://github.com/trailofbits/skills/blob/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5/plugins/review-walkthrough/README.md)

| Decision | Reason and trade-off |
| --- | --- |
| Adopt logical steps, colored diffs, line anchors, severity, progress and keyboard navigation. | Readers can examine the exact argument that changed without searching for the cited line. The order is a recommendation, not a proven optimum. |
| Put the note beside its hunk and allow direct risk access. | The reviewer can compare the note with code without changing tabs. Longer notes still require scrolling. |
| Use selected excerpts. Do not claim complete diff preservation. | The renderer validates line membership within a supplied excerpt. It does not verify arbitrary patches against Git. A missing caller or an inaccurate hunk can mislead. Check the full diff before approval. |
| Omit comment editing, review decisions and GitHub command generation. | The report supports private comprehension. Publishing a review is a separate task. This is a scope decision, not a learning advantage. |

The original calls for logical review steps. Our contract-first ordering is a local choice. It does not automatically sort a dependency graph.

### [CodeRabbit PR Walkthroughs](https://docs.coderabbit.ai/pr-reviews/walkthroughs)

| Decision | Reason and trade-off |
| --- | --- |
| Adopt a brief summary, file descriptions, optional detail and sequence diagrams. | File roles and ordered messages answer different questions. The count shortcut shows which changes the report covers. |
| Show individual file rows and inline arrows instead of grouped rows and Mermaid. | Each row maps directly to a node. For large changes, grouping related files could reduce scanning time. This remains an open limitation. |
| State a specific risk without a global merge rating or an effort score. | A reproducer lets the reviewer challenge the conclusion. The repository has no calibration data for predictive scores. The displayed seconds are design targets. |
| Omit automatic PR comments, issue discovery, labels and reviewer assignment. | No hosting integration is needed for a local review. Issue context can still matter. Include relevant acceptance criteria from the supplied task. |

## English language checks

The [asd-ste100 skill](https://github.com/danyuchn/asd-ste100-skill/blob/d0840dcf1696a499e86b80a1f49af674b53f419c/SKILL.md) targets ambiguous English. We adapt its advice for readers of technical explanations. We use explicit actors, consistent terms, short sentences and one check per instruction. We retain uncertain language, technical literals, thresholds and exact code. We do not enforce a restricted dictionary or claim ASD-STE100 compliance.

The optional [upstream linter](https://github.com/danyuchn/asd-ste100-skill/blob/d0840dcf1696a499e86b80a1f49af674b53f419c/scripts/ste-lint.py) checks structure. From the repository root with a separate reviewed checkout of that project, run:

```sh
python3 skills/visual-reviews/scripts/prose.py skills/visual-reviews/references/checkout.json | python3 /path/to/asd-ste100-skill/scripts/ste-lint.py
```

The extractor selects prose fields and skips raw diffs, commands, file references and code fixes. Check the output locally before sharing it. Technical identifiers may occur inside a sentence.

In a trial on the two examples, the linter reported four findings on checkout and three on pagination. It treated the status “Confirmed” and the instruction “Check” as competing verbs. After manual edits both examples returned zero findings. Sentences with a possible $7 charge, a definite $7 charge and a definite $70 charge all passed. A clean lint result cannot validate a price, probability or claim.

## What the research supports

| Evidence | Implication and limit |
| --- | --- |
| [Bacchelli and Bird, modern code review](https://www.microsoft.com/en-us/research/publication/expectations-outcomes-and-challenges-of-modern-code-review/) and [Code Review Comprehension](https://arxiv.org/abs/2503.21455) describe context building and code inspection. | Start with purpose and impact. Provide a path back to the evidence. These observations do not validate our layout or time limits. |
| [First Come First Served](https://arxiv.org/abs/2208.04259) studied 106 reviewers. Moving a file affected detection for one of two seeded defects. | Let people jump to risk early. Do not assume a single ordering always helps. Include checks outside the highlighted path to reduce tunnel vision. |
| [A controlled experiment and replication on UML](https://doi.org/10.1016/j.jvlc.2014.12.004) found better comprehension for experienced maintainers and longer task times for less experienced readers using diagrams. | Keep plain text usable on its own. Offer diagrams on demand. UML results are indirect evidence for our diagrams. The six-node cutoff is a layout heuristic. |
| [Explicit review strategies](https://doi.org/10.1007/s10664-022-10123-8) found task-dependent checklist effects. | Use a few concrete, testable checks. Checking a box does not run a test or prove understanding. |
| [Simplified English for Aircraft Workcards](https://doi.org/10.1177/154193129604000502) studied 175 technicians and found comprehension benefits, especially for difficult material and readers of English as a second language. | Plain-language edits are plausible. This is indirect evidence from maintenance documentation, not a study of software reviewers or the linter. |

## How to test understanding

Use two comparable, unfamiliar changes with known defects. Give each reviewer one compact and one linked report with equivalent evidence. Counterbalance which change receives which layout and which layout appears first. Include reviewers with different domain experience. After 60 seconds, ask for the intended behavior, trigger, affected caller, responsible line and expected result. Score each answer against a prepared key. Then allow unrestricted review and measure time to the first correct explanation, missed defects, false positives and confidence. Compare accuracy first. A faster wrong answer is a failure. Keep language fixed during the layout comparison. Test the language changes separately.

For the checkout example, the expected explanation is that eligibility uses the original subtotal. At $50, pricing.py line 8 sends $45 to fee(). The checkout API returns $52 instead of $45. Repeating this example after seeing the answer is not an independent comprehension test.

No human experiment has established a speed or accuracy improvement for this skill.

## Compatibility

[Agent Skills specification](https://agentskills.io/specification) · [Claude Code](https://code.claude.com/docs/en/skills) · [Codex](https://developers.openai.com/codex/skills/)
