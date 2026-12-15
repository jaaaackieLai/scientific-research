---
name: experiment-decisions
description: "Compare experiment results with the original plan, assess each hypothesis and record whether to adopt, reject or retest each experimental branch. Use for post-run decisions (實驗分支是否採用), revisiting a decision with new evidence, or looking up why a direction was dropped. Use observe for exploratory analysis alone."
---

# Experiment Decisions

Answer two questions separately. Did the results support the hypothesis? Should the project adopt the change under its constraints?

## Recover the question

- Read the chosen plan, normally `docs/grill/<slug>/plan.md`, and its sibling `decisions.md` if present. For a history lookup, search relevant plans and report the latest decision, evidence and scope without writing.
- Map each requested experimental branch (`B1`, `B2`, …) to its planning decision(s) (`D1`, …), change, hypothesis, control and adoption criteria. A branch is one option under test. Repeated seeds are runs of the same branch. Use the plan path with the ID across plans.
- For an older plan, reuse its labels or assign stable B IDs in the decision log and cite the original section. Label unplanned variants and criteria chosen after seeing results as exploratory. Never rewrite the plan to fit the outcome. If several plans or run mappings fit, ask the user to choose among them.

## Check the evidence

Use the supplied observations, chat or `observations.md` beside the plan. Check the cited data and configurations where available. When starting from raw runs, follow [observe](../observe/SKILL.md) directly. A separate invocation or saved report is optional.

For each branch, compare against its own control under matched conditions. Give both values, the change with units and direction, run IDs, source and variation across repeats. Identify deviations from the plan, counterexamples and missing comparisons. Keep estimates and unverified claims explicit. Never substitute a paper result for a missing local control.

## Decide per branch

1. Judge the original prediction as **supported**, **contradicted** or **inconclusive** within the tested scope. A gain below the adoption threshold can still support the predicted direction. An inconclusive comparison cannot establish no effect.
2. Apply the original criteria, including costs and regressions. **Adopt** when evidence meets them. **Reject** when reliable evidence rules out the required benefit or violates a hard constraint. **Retest** when missing or conflicting evidence could change the choice. For a missing decision rule, explain the trade-off and identify the choice still needed. Never invent a threshold.
3. State what changes next. For retesting, specify the smallest comparison that could resolve the uncertainty and what result would change the decision. For rejection, say when reconsideration would make sense. Account for unrun or failed branches explicitly without treating them as negative results.

## Preserve the decision

When asked to record decisions or explicitly invoked for a decision review, append to `decisions.md` beside the plan using [the record format and example](references/records.md). For advice alone, answer in chat. Mark recommendations `proposed`. Use `decided` only for choices the user made, confirmed or explicitly delegated. Recording a decision does not authorize changing code or launching runs.

Reply in the user's language. Give one row per branch with the result, hypothesis assessment, recommendation or decision, reason and next step. Then answer the original D question across branches. If only one option can win, apply the planned tie-breaker or flag the unresolved choice. Do not infer that separately successful changes work together.
