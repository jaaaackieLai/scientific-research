# scientific-research

A skill pack for deep learning research. It can be installed as a Claude Code plugin, or copied into a single project.

Research is hard enough without fighting everything around it. You spend hours digging for papers, then still wonder which ones are actually worth your time. You finish a draft and have no one to read it critically. You make a figure, and it still looks like matplotlib's defaults.

This skill pack is here to help with exactly that. It helps you find papers and judge which ones are solid, gives you honest section-by-section feedback on your writing, and turns your results into clean, publication-ready figures and tables.

## Skills

| Skill | Description |
| --- | --- |
| paper-search | Search papers by year and keyword families; verify acceptance, PDF first-page affiliations, current QS top 200 universities, and official code; report qualifying, excluded, and unresolved papers |
| paper-dissector | Deep-read one paper (insight, motivation, problem, method, why it works), always check it against the official code, and write a note into the project's `docs/papers/` |
| [observe](plugins/scientific-research/skills/observe/SKILL.md) | Examine each variable in a paper's results, your experiments, or both. Compare gains across conditions, find exceptions and suggest an experiment to test the most promising explanation. |
| [verdict](plugins/scientific-research/skills/verdict/SKILL.md) | Check each experimental branch against the original plan. Record the evidence, whether it supports the hypothesis, and whether to adopt, reject or retest the change. Preserve earlier decisions when new results arrive. |
| article-advice | Review, rewrite, or draft paper sections from your own material, plus cross-section consistency checks; AI-written text always carries an academic-ethics notice |
| figure-smith | Make or review matplotlib figures for papers and slides. Templates cover vertical, horizontal and stacked bars, line and area charts, heatmaps, scatter plots, bubble charts, radar charts and beeswarm plots. All data panels have a four-sided frame. Only radar charts use dashed scale guides. Project conventions live in `figures/AGENTS.md`. |
| table-smith | Make or review LaTeX tables of experimental results. Save the source in `tables/`, compile with Tectonic, crop the PDF with 2 mm margins, and render a PNG at configurable DPI (default 200). Supports Windows and Linux. |
| diagram-design | Make editorial diagrams (architecture, flowchart, sequence, timeline, layer stack, and 40 more types) as self-contained HTML/SVG, exportable to SVG/PNG, with draw.io, Mermaid, and Excalidraw import. Vendored unchanged from [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) (MIT) |
| [presentation](plugins/scientific-research/skills/presentation/SKILL.md) | Draw [research framework diagrams](plugins/scientific-research/skills/presentation/references/framework-overview.md) and module details directly in SVG. Export editable PowerPoint text, shapes, symbol tables and equations, or revise an existing PPTX. For experimental results, place PNGs from `table-smith` and `figure-smith`. Save the deck in `presentation/` and record the sources in `presentation/AGENTS.md`. |
| theory-auditor | Audit a formula derivation step by step and verify it with Lean 4 + Mathlib (PhysLib for physics definitions); first checks whether this machine can run Lean, otherwise labels results as agent checks not verified by Lean |
| grill-with-docs | Invoke with `/grill-with-docs`. Grills you round by round about a plan in the current repo (every question has a recommended answer), logs each decision to `docs/grill/<slug>/plan.md`, draws the current flow against the planned flow with diagram-design (an Artifact when the host supports it), and ends with an isolated reviewer agent that checks the plan against the code. Adapted from [mattpocock/skills](https://github.com/mattpocock/skills) (MIT) |
| [tdd](plugins/scientific-research/skills/tdd/SKILL.md) | Agree on the public interface, write one failing test and make the smallest change that passes it. Review behavior and regressions before refactoring. This standalone adaptation includes interface design and review guidance from [mattpocock/skills](https://github.com/mattpocock/skills/tree/5bcbabacf49c8158152a05ce361e0b5b846dd888/skills/engineering/tdd) ([MIT](plugins/scientific-research/skills/tdd/LICENSE)). |
| retro | Invoke with `/retro`. Reviews a coding session, traces each problem to the decision that caused it and the project rule (AGENTS.md, a SKILL.md, a plan file) behind that decision, classifies the rule (wrong, ambiguous, conflict, unreached, ignored, missing), and proposes environment fixes in the chat, most severe first. Edits nothing until you pick. Adapted from [mattpocock/skills](https://github.com/mattpocock/skills) with ideas from [pstack](https://github.com/cursor/plugins/tree/main/pstack) (MIT) |

## From an experiment plan to a decision

These skills run within `scientific-research` without installing `mattpocock-skills`. Use `$` in Codex or `/` in Claude Code.

1. `$grill-with-docs` records the question (D1), options (B1, B2), matched control and adoption criteria in `docs/grill/<slug>/plan.md`. Keep the B ID with each run.
2. After the runs, `$observe` compares each branch with its control. Ask it to save the evidence in `observations.md` beside the plan if you want to resume later.
3. `$verdict` reads the plan and observations. You can also give it raw runs directly. It appends [branch decisions](plugins/scientific-research/skills/verdict/references/records.md) to `decisions.md` beside the plan. A new assessment of B2 becomes B2-v2 and links back to B2-v1. The next planning session checks these decisions before proposing another experiment.

Example after training

```text
$verdict Compare docs/grill/encoder-depth/plan.md with runs.csv.
Apply the agreed criteria and decide for each branch. Record why and what to do next.
```

## Usage
### Option 1: Install as a plugin (available in all projects)

Claude Code (run inside Claude Code):

```
/plugin marketplace add jaaaackieLai/scientific-research
/plugin install scientific-research@scientific-research
```

Update: `/plugin marketplace update scientific-research`, then reinstall or restart Claude Code.

Codex (run in a terminal):

```bash
codex plugin marketplace add jaaaackieLai/scientific-research
codex plugin add scientific-research@scientific-research
```

Update: `codex plugin marketplace upgrade scientific-research`, then run `codex plugin add scientific-research@scientific-research` again.

Installed before 0.9.2 (when the plugin had no Codex manifest)? Delete `~/.codex/plugins/cache/scientific-research/` once, then run the two update commands above.


### Option 2: Use in a single project only

Copy the whole folder of each skill you need into the target project. Copy each skill folder completely (including subfolders such as `scripts/` and `references/`); copying only `SKILL.md` leaves files missing.

| Tool | Target location |
| --- | --- |
| Claude Code | `<target project>/.claude/skills/<skill name>/` |
| Codex | `<target project>/.agents/skills/<skill name>/` |


Copy all skills (replace `/path/to/my-project` with your project path):

```bash
cd /path/to/my-project
git clone https://github.com/jaaaackieLai/scientific-research.git

# claude code
mkdir -p ".claude/skills"
cp -rf "scientific-research/plugins/scientific-research/skills/"* ".claude/skills/"

# codex
mkdir -p ".agents/skills"
cp -rf "scientific-research/plugins/scientific-research/skills/"* ".agents/skills/"
```

Notes:
- This copies the current version. After the skills here are updated, copy them again to sync.
- With this method, skill names have no prefix.
- The `grill-with-docs` and `presentation` reviewers ship in `plugins/scientific-research/agents/`. When a named agent is unavailable, the skill delegates to a fresh general-purpose agent using the same role file. See [batch validation and visual review](plugins/scientific-research/skills/presentation/references/review.md) for the SVG and PowerPoint workflow.
