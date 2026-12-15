---
name: observe
description: "Find trends, reversals and interactions worth investigating in a paper's experimental results, the user's own runs, or both. Use for exploratory analysis of ablations, sweeps, tables, curves or logs, especially when asked to examine each variable (逐一觀察變因), find unexpected patterns (值得深究的現象), or identify when a method helps most."
---

# observe

Look for patterns the authors or the user may have missed. Treat any proposed trend as a hypothesis and actively look for exceptions.

## Reconstruct the comparisons

- When analyzing a project plan, read its experiment branches and preserve the plan path, D decision and B branch IDs. Group repeats under the same branch. Flag departures from the planned control, protocol or metric. Keep unplanned findings separate.
- Read the results, captions and experimental setup, including relevant appendices. For project runs, use the actual logs, result files and configurations. Either source is sufficient.
- Record the factors and their tested levels, fixed conditions, metric definitions, units, direction of improvement and uncertainty. Keep a pointer to each result (table and row, figure and panel, file and run ID). Mark estimates from plots and claims supported only by prose.
- Identify what changes together. For example, a fixed participation rate can mean more participants per round as the population grows. Describe the joint change and flag what cannot be isolated.

## Inspect every factor

1. Compare levels within matched conditions for each metric. For ordered levels, inspect intermediate points for plateaus, peaks or reversals. With two levels, report the contrast. For categories, look for ranking changes. Account for factors with no clear pattern or no valid comparison.
2. Ask **when does the treatment help most?** Compare against a matched control within each condition. Compute gain as treatment minus control for higher-is-better metrics and reverse the subtraction for lower-is-better metrics. Express differences between percentages in percentage points. Without a control, describe the raw pattern and leave the gain unknown.
3. Compare those gains across levels of another factor. A changing gain suggests an interaction. When two components change together, also switch each one separately with the other fixed wherever the data permit. Check alternative settings, metrics and subgroups for counterexamples, including cases where the sign flips.
4. Check the pattern against run-to-run variation. Use paired differences only for genuinely matched runs. Distinguish standard errors from standard deviations. Means alone cannot establish significance, necessity or a causal mechanism.

When both sources are available, calculate gains separately. Match the dataset, split, training budget, evaluation procedure and baseline before comparing the same contrast. Say where the results agree, differ or cannot be compared. Never fill a missing control from another source or split.

## Report what deserves investigation

Answer in the user's language, in chat unless asked to save a report. Lead with the most informative finding. Prefer a reproducible effect, a reversal or an exception that would change a research decision. Say when none stands out.

- Separate **author statements**, **observations calculated from results** and **hypotheses**. Cite the evidence beside each observation. Include a compact table covering every factor, its comparison, measured change and limits.
- For the strongest observation, explain why it matters. Give a plausible alternative explanation and the smallest follow-up that distinguishes them. Name what to change, what to hold fixed, what to measure and which outcome would weaken the hypothesis.

For a plan, group evidence by B ID with the control and treatment values, gain, variation, constraints, run IDs and source paths. If asked to save it, append a dated section to `observations.md` beside the plan unless the user names another path. Leave adoption decisions to `experiment-decisions`, which can also use the chat report directly.
