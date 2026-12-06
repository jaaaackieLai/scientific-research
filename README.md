# scientific-research

A skill pack for deep learning research. It can be installed as a Claude Code plugin, or copied into a single project.

Research is hard enough without fighting everything around it. You spend hours digging for papers, then still wonder which ones are actually worth your time. You finish a draft and have no one to read it critically. You make a figure, and it still looks like matplotlib's defaults.

This skill pack is here to help with exactly that. It helps you find papers and judge which ones are solid, gives you honest section-by-section feedback on your writing, and turns your results into clean, publication-ready figures and tables.

## Skills

| Skill | Description |
| --- | --- |
| paper-search | Search and filter papers by fixed quality criteria; outputs a list of qualifying papers with the reason for each decision |
| paper-dissector | Deep-read one paper (insight, motivation, problem, method, why it works), always check it against the official code, and write a note into the project's `docs/papers/` |
| idea-forge | Turn a research problem into one grounded proposal: isolated sub-agents map method-level gaps, freeze the obvious solutions, transfer a mechanism from another field, review it adversarially against those obvious solutions, and write it up; every cited paper must have been read. Adapted from IdeaScientist (arXiv:2610.04074) |
| article-advice | Review, rewrite, or draft paper sections from your own material, plus cross-section consistency checks; AI-written text always carries an academic-ethics notice |
| figure-smith | Make or review paper data figures with matplotlib, from templates for bar charts (method comparisons, ablations), line charts (hyperparameter sensitivity), heatmaps (two-hyperparameter sweeps), and scatter plots (overlapping groups, one distribution split into subgroups). Records each project's drawing conventions in `figures/AGENTS.md` when the first figure is made and follows them for every later figure, so one project keeps one style |
| table-smith | Make or review LaTeX tables of experimental results. Save the source in `tables/`, compile with Tectonic, crop the PDF with 2 mm margins, and render a PNG at configurable DPI (default 200). Supports Windows and Linux. |
| diagram-design | Make editorial diagrams (architecture, flowchart, sequence, timeline, layer stack, and 40 more types) as self-contained HTML/SVG, exportable to SVG/PNG, with draw.io, Mermaid, and Excalidraw import. Vendored unchanged from [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) (MIT) |
| [presentation](plugins/scientific-research/skills/presentation/SKILL.md) | Create an editable PowerPoint deck or revise the matching existing deck. Save it in the project's `presentation/` folder and update `presentation/AGENTS.md`. Use experimental figures from figure-smith and rendered tables from table-smith. |
| theory-auditor | Audit a formula derivation step by step and verify it with Lean 4 + Mathlib (PhysLib for physics definitions); first checks whether this machine can run Lean, otherwise labels results as agent checks not verified by Lean |
| grill-with-docs | Invoke with `/grill-with-docs`. Grills you round by round about a plan in the current repo (every question has a recommended answer), logs each decision to `docs/grill/<slug>/plan.md`, draws the current flow against the planned flow with diagram-design (an Artifact when the host supports it), and ends with an isolated reviewer agent that checks the plan against the code. Adapted from [mattpocock/skills](https://github.com/mattpocock/skills) (MIT) |
| retro | Invoke with `/retro`. Reviews a coding session, traces each problem to the decision that caused it and the project rule (AGENTS.md, a SKILL.md, a plan file) behind that decision, classifies the rule (wrong, ambiguous, conflict, unreached, ignored, missing), and proposes environment fixes in the chat, most severe first. Edits nothing until you pick. Adapted from [mattpocock/skills](https://github.com/mattpocock/skills) with ideas from [pstack](https://github.com/cursor/plugins/tree/main/pstack) (MIT) |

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
- idea-forge's and grill-with-docs's sub-agents ship as plugin agents (`plugins/scientific-research/agents/`), which only load with Option 1. A copied skill falls back to general-purpose sub-agents that follow its `roles/` files.
