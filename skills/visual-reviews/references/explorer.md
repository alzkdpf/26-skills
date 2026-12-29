# Building a linked review

Use [checkout.json](checkout.json) for an executable example. Keep the six summary sections in the top-level object. Add an `explorer` object with the fields below. Read and verify each cited source. The renderer displays supplied evidence and validates references. It cannot infer program semantics.

## Files and relationships

1. Use the same base, head and exclusions for the patch and `git diff --numstat BASE HEAD`. For local work include both index and worktree; count non-ignored untracked text separately. Never count the same path twice. Describe omissions, renames, binary files or unavailable statistics in scope. Do not treat unknown counts as zero.
2. Use one entry in `nodes` per reviewed file. Give it a unique short `id`, a short component `name`, a repository-relative `path`, a neutral `role` for the System view, a one-sentence `description` of the contract or delta, and unique nonnegative grid coordinates `col` and `row`. Add integer `added` and `removed` to each changed text file, including zero for an unchanged side. Omit both for unchanged context. The renderer totals only counted files. Mark a risk-bearing node with boolean `risk` and include its evidence in the tour. Omit risk flags if unsubstantiated.
3. In `edges`, use objects with `from`, `to` (node IDs) and `label` (the verified symbol or relation). Draw caller to dependency. Use adjacent columns for direct calls and different rows for siblings. Keep the grid compact and avoid routing through unrelated nodes. Inspect the graph. For a large change, scope it to a reviewable subsystem and identify the remaining files in the evidence. Use an empty list when no relation is established.
4. Use `actions` to connect a user's intent to a visible outcome. Each entry has `node` and `text`. Use `sequence` for ordered calls, payloads and responses, with the same keys as edges. Include distinct participants and explicit return messages. State whether the trace is static or observed. Omit a view when its facts are unavailable. Never invent a frontend, service or actor.

## Walkthrough

Order the nonempty `tour` by the reasoning a reviewer needs. Establish the contract, inspect the risk, then follow downstream effects. Multiple stops can point to the same node. Each stop needs:

- `node`, `title` and a contiguous `diff` excerpt. Preserve one prefix per line (space for context, + for addition, - for deletion). Keep blank context prefixes. Exclude file and hunk headers.
- `old` and `new` as the first base and head line numbers in this excerpt, adjusted for any omitted leading context. Use 0 for an absent side. Set `line` to the line being reviewed, and `side` to new (default) or old for a deletion.
- `note` explaining this line's effect, with any trigger, consequence and relevant test. Set optional `severity` only when the impact supports it. Add `fix` only for a specific suggestion. Ensure the highlighted line matches the claim.

Use top-level `sections` for reproduction, unresolved questions and further evidence. Do not repeat the same diff in top-level `patch`. Open the offline HTML, check at least one graph-to-code jump and compare the highlighted location against the source. If no browser is available, report what remains unverified.

Supply priority P1, P2 or P3 on each checklist item. Use primary=true on the single tour stop that shows the root cause, and risk=true on its node. The tour can begin with the contract. The risk shortcut must skip introductory steps and open the causal source line. For a deleted implementation, select the original line and side="old".
