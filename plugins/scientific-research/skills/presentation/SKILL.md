---
name: presentation
description: Create editable PowerPoint presentations for research papers and methods, or revise selected objects in an existing PPTX. Draw framework overviews, model architectures, and module details in SVG and export them to PowerPoint. Use native tables and equations. Use table-smith for experimental tables and figure-smith for experimental figures.
---

# Create editable PowerPoint presentations

Read the target project's `presentation/AGENTS.md` and the files the user specifies. If several presentations match, list their paths and ask the user to choose one.

**Use the user's template as the sole layout reference for paper presentations.** If the user supplies none, use the [bundled template](assets/paper-template.pptx). Inspect the corresponding slides in the template directly. Do not consult other presentations, earlier drafts, or previews for layout. Use project records only to locate the target and trace sources. Use figures from the paper and SVG assets only to draw diagrams.

**When editing an existing PPTX**, copy it first. Open the copy in PowerPoint or `python-pptx` and change only the requested objects. Preserve all other slides, slide masters, notes, and media. If `python-pptx` misses native equations after PowerPoint saves a copy, edit those equations in PowerPoint.

## Experimental tables and figures

Check that the PNGs supplied by the user or stored in the project match the current experiment. Reuse them unless they are missing, outdated, or need changes. In those cases, regenerate them from the experiment results with the appropriate skill.

- **Experimental tables**. Use [table-smith](../table-smith/SKILL.md). Select the PNG in `tables/` that matches the current `.tex` file and cropped PDF. If only the `.tex` file exists, use table-smith to compile it.
- **Experimental figures**. Use [figure-smith](../figure-smith/SKILL.md). Follow its examples and the style in the project's `figures/AGENTS.md`. Add gridlines or override the plot style only at the user's explicit request. Use the PNG in `figures/`.

Limit `presentation` to placing and scaling images proportionally, arranging slides, writing captions, interpreting results, and recording sources. Never draw experimental figures or transcribe values to reconstruct experimental tables. If generation fails, explain why and leave out stale images. Use native PowerPoint tables for explanatory material such as symbol tables.

## Methods presentations and the Methodology section

Identify the research objective, the core design, and how the design serves the objective in the current paper or design document. Follow the **hourglass structure** on slides 5 and 6 of the [paper template](assets/paper-template.pptx). Start with a Framework Overview of the entire method. Explain the details in the order the audience needs to understand the contribution. Finish by connecting the design to the objective or experimental results.

Assume the audience knows common operations in the field. Before choosing a diagram for each Method Detail slide, write the research question it answers and state its central claim in one sentence. If the contribution remains clear without an operation's internal details, just label the operation. Check each slide's content and bullets against the [Method Detail criteria](references/method-diagrams.md#method-detail-selection-and-review).

Use `presentation` to draw framework overviews, model architectures, module details, and data transformations directly in SVG. Read the [method diagram guidelines](references/method-diagrams.md) and [Framework Overview guidelines](references/framework-overview.md) first. Choose colors from the [diagram palette](references/diagram-colors.md). Use [diagram-design](../diagram-design/SKILL.md) only for general system architectures, experimental workflows, and conditional logic.

A standalone methods presentation may start with Method Overview. Keep edits to an existing presentation within the user's requested scope.

## Paper presentations

Find the notes for the matching version of the paper. Use [paper-dissector](../paper-dissector/SKILL.md) for close reading, interpreting experimental evidence, or checking official code. Follow its confirmation rules for saving notes. Use the notes or a verified draft to select content, sequence the explanation, and review the slides.

For a new paper presentation, copy the [paper template](assets/paper-template.pptx) into the project's `presentation/` directory. Duplicate or delete example slides as needed. Preserve the slide masters and layouts. Add research content and personal details only to the copy. Keep only prompts and generic examples in the bundled template. Check its slide masters, notes, images, and file properties as well.

### Content slide layouts

Slide numbers refer to the original template. Keep the examples' text and image positions and font sizes. Adjust the number of slides and bullets to fit the content. Remove the blue rectangles after placing artwork in the areas they mark. Replace prompts, example tables and figures, and sample citations.

| Slide | Purpose | Layout and content |
|---|---|---|
| 3 | Preliminaries | Explain the concept in one sentence at the top. Below, place the equation in a light green box on the left and the symbol table on the right. |
| 4 | Related Work | Compare two prior methods on the left. Give each a subheading and two bullets explaining how it works and why it matters. Place the corresponding method diagrams from the papers on the right. Use a bold arrow bullet at the bottom to identify the open problem. Place citations below a thin rule. |
| 5 | Method Overview | Use two bullets at the top for the objective and core design. Place the full Framework Overview below to show how the design works within the method. |
| 6 | Method Detail | Use 2 to 4 slides by default. On each slide, use 2 to 3 bullets at the top to explain the rationale, mechanism, and effect of one design choice. Diagram the key relationship below. Adjust slide and bullet counts to the argument. Avoid filler examples. |
| 7 | Experiments / Results (table) | Use 3 to 4 bullets at the top for the baseline, main differences, and interpretation. Center the experimental table below. |
| 8 | Experiments / Results (figure) | Use 3 bullets at the top for observations and interpretation. Place the experimental figure below. Align multiple panels horizontally for comparison. |

### Slide text

- Write for researchers in the same field. Use the paper's terminology. A title may state a research question, mechanism, or finding. State claims and evidence directly. Label data and operations in diagrams. Avoid copying template prompts, reciting legends, personification, and conversational transitions.
- Focus each slide on one claim. On method slides, state the design principle that holds across inputs and the conditions under which it applies. On results slides, give the baseline, observation, and interpretation. Supply missing evidence when a slide has only labels or conclusions. Avoid repeating information already visible in the figure.
- Match each sentence in the speaker notes to text, a diagram, an equation, or a table on that slide. Summarize claims, assumptions, evidence, and limitations that affect the conclusion on the slide. Keep pointing cues in the notes. Do not cite example coordinates or worked examples as evidence. If space runs out, split the slide and move the notes with the content. Keep production instructions in the work log.
- Limit each paragraph and bullet to 3 lines after PowerPoint wraps the text. Shorten the wording first, then split paragraphs or slides as needed. Keep the specified font sizes.
- On content slides without equations as their focus, use `#BF4520` sparingly for keywords or key conclusions. Highlight short phrases only.
- Summarize key values and differences briefly. Explain when differences arise and which evidence supports the interpretation. Label unverified explanations as hypotheses and describe the patterns they might explain. Avoid inferring causation from correlation.
- Use native PowerPoint lists. Set paragraph spacing after ordinary round bullets to 6 pt, after bullets above experimental tables to 12 pt, and after the single arrow bullet at the bottom of Related Work to 0 pt.

### Slide 1 cover

Fill in the title and keywords on the copy's `Paper Cover` layout.

- Put the full title in one bold placeholder. Center it horizontally and vertically on the slide, using only the title to calculate the center. Break long titles at natural phrase boundaries.
- Keep the white background, thin teal divider, and bottom band. Center the keywords below the divider. Use bold teal for `Keywords:` and gray for the keywords.
- Keep four rows below the keywords. Right-align `Supervisor`, `Presenter`, `Member`, and `Date` in the left column, in that order. Left-align the right column and keep its entries independently editable.
- The template's right column contains `Professor Name`, `Presenter Name`, `Member Name`, and `YYYY/MM/DD`, in that order. When removing personal details, restore only these prompts. Keep all four labels.

### Slide 2 outline

Use the `Paper Outline` layout. Keep the white background and teal top band. Place the bold title `Outline` at the upper left. Below it, list the section names in order using native PowerPoint round bullets. Use one line per section without numbers or subheadings. Show `slide number / total slides` at the lower right. Update the total after adding or deleting slides.

Use the right column only to plan content slides. Omit it from the Outline.

| Section | Content |
|---|---|
| Recap | Review of previous material |
| Introduction | Problem, motivation, main idea, and contributions |
| Preliminaries | Theory, notation, and main objective |
| Related Work | Prior methods and limitations |
| Method | Show Methodology at the upper right of content slides. Start with Method Overview, then explain the design in Method Detail. |
| Experiments / Results | Datasets, baselines, quantitative results, ablations, visualizations, and analysis |
| Conclusion | Summary, future work, and ongoing research |

### Content slide typography

Use Calibri for text and Cambria Math for native equations. Apply these sizes from slide 3 onward. Keep the template's original sizes on the cover and Outline.

| Element | PowerPoint font size and style |
|---|---|
| Title | 36 pt bold |
| Optional results subtitle | 28 pt bold and underlined |
| Method subheadings in Related Work | 26 pt bold |
| Body text and inline or display equations outside symbol tables | 24 pt |
| Symbol table headers and equations in the Symbol column | 20 pt |
| Descriptions in the Meaning column | 18 pt |
| Section name at the right of the top band | 17.25 pt white |
| Footer citations and slide numbers | 12 pt |

Let PowerPoint format subscripts and superscripts automatically. If space runs out, adjust the layout or split the slide. Keep the specified font sizes.

### Content slides and citations

Keep the white background, teal top band, bold left-aligned title, and slide number at the lower right. Show the section name at the upper right. Add a subtitle below the title when a results slide needs to specify experimental conditions.

- Use `Paper With References` for slides with citations. Separate the body from the citations with a thin horizontal rule at the bottom. Left-align each citation on its own line. Use MLA whenever available and APA only as a fallback. Italicize all journal and conference names.
- Use `Paper Without References` for slides without citations. Remove the citation field and bottom rule to make room for the body.

Check in PowerPoint that each citation fits on one line and leaves the slide number visible.

### Equations and symbol tables

If the method has core equations, use them at the end of Method Detail to explain the mechanisms in the preceding diagrams. Use the layout of template slide 3 and keep the Methodology section label.

- **Focus each slide on one claim.** Prefer a single slide when two equations share notation and structure and the point is to compare their differences. Split them if they need separate derivations, answer different questions, or cannot fit clearly at the specified font sizes.
- Preserve the paper's equations and equation numbers. Keep notation and definitions consistent across slides. On a comparison slide, use a title that covers both equations. Stack two aligned light green equation boxes and share one symbol table on the right. Give each equation one sentence explaining what stays fixed and what changes. Keep both original equations so a generalized form does not hide the differences.
- For a single equation, explain its role in one sentence at the top. Put the equation in a light green box on the left and the symbol table on the right. On all equation slides, keep the template's default colors for text, equations, and symbol tables. Avoid extra color emphasis.
- Include only symbols needed to understand the slide. Group related indices where useful. Preserve the template's row heights and spacing as displayed in PowerPoint. Avoid stretching tables to fill space. The current template uses 31.2 pt per row, or 124.8 pt for four rows including the header.
- Use native PowerPoint equations for formulas and inline math. Preserve subscripts, superscripts, fractions, and operator structure. Before delivery, check in PowerPoint that each equation fits its box, explanations and symbol tables remain legible, and nothing overlaps.

Format symbol tables as follows.

- Use bold headers with thin horizontal rules directly above and below the header row. Omit shading, vertical lines, and all other borders.
- Center the `Symbol` column and use a native equation for each symbol.
- Left-align the `Meaning` column. Use Calibri for descriptions and native equations for inline math.

## Export a new presentation from SVG

Use a copy of the template for paper presentations. If only the method diagrams use SVG, place each exported group in the corresponding example slide's image area. Keep the template's title, bullets, and slide number.

First [select and extract reusable SVG components](references/svg.md#reuse-svg-components) in the specified order. Create one SVG per slide following the [SVG specification](references/svg.md). Keep text, shapes, explanatory tables, and equations as native objects. Insert experimental tables and figures as images that users can replace as a whole. Never flatten an entire slide into an image.

Create the project's `presentation/` directory. Use the following commands only for new presentations. `<skill>` is the directory containing this file. Use Python 3.10 or later. Run the first command only if dependencies are missing. Choose a new filename for the export.

```sh
python -m pip install -r "<skill>/requirements.txt"
python "<skill>/scripts/validate.py" "<work>/pages" --json "<work>/validation.json"
```

Follow the [batch validation and visual review procedure](references/review.md) and fix confirmed errors before exporting.

```sh
python "<skill>/scripts/export.py" "<work>/pages" "<project>/presentation/<topic>.pptx"
```

## Delivery

Render the SVGs and PPTX following the [visual review procedure](references/review.md). Have an independent `presentation-reviewer` inspect the images first, then check sources and warnings. The main agent fixes issues and repeats the review. Reopen the PPTX and check slide order, object editability, and text clipping.

- For a new paper presentation, verify that all prompts and examples have been replaced. Hide the slide number on the cover. Keep the PowerPoint slide number field on every other slide. After the slash, enter the actual slide count including the cover.
- For edits to an existing presentation, verify that all other content remains unchanged before saving to the project's `presentation/`. Leave any original file outside the project unchanged.

Update `presentation/AGENTS.md` with the presentation path, edited slides, and source and output paths for each slide's tables and figures. For reused SVGs, record the source path and group ID or indicate that you used the entire image. At delivery, explain that users cannot directly edit text or values inside images and list any checks that remain incomplete.
