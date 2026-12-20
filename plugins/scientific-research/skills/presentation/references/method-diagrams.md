# Method diagrams

## Hourglass structure

Use `presentation` to identify the question the audience needs to understand. Follow [template slides 5 and 6](../SKILL.md#content-slide-layouts) to arrange bullets at the top and artwork below.

1. **Method Overview**. Show the entire method in the Framework Overview. Identify the relationship readers need to explain the paper's contribution. Give that relationship a prominent position and retain enough context on either side to make it clear.
2. **Method Detail**. Choose which relationships to enlarge based on the paper's contribution. Keep modules together on one slide when they jointly explain a design choice. Reuse the names, colors, and relative positions from the Framework Overview.
3. If the method has core equations, finish by [linking the equations and symbol tables](../SKILL.md#equations-and-symbol-tables) to the preceding diagrams. Organize slides by claim. Put similar equations together when readers need to compare them directly. Connect the core design to the research objective or identify what the next experiments will test.

If the user wants a single diagram, keep the core mechanism in the overview. Add a close-up only when needed and mark its location in the overview. If the user asks to change a specific module, leave everything else intact.

## Method Detail selection and review

- **Which design choice does this slide explain?** Explain why the authors chose it and what it changes. For a common operation, describe only its role in the design. If the paper modifies that operation, show what changed and how it affects the result. Give a step-by-step demonstration only when the user requests a basic tutorial or worked example.
- **Does the claim hold for a different input?** Name the core mechanism in the title. Use bullets to explain the rationale, conditions, or effect. If changing only the sample indices, length, or values invalidates a statement, rewrite it as a general relationship. Replace vague claims such as "uses a module" or "improves performance" with the specific mechanism.
- **Can readers explain the claim by pointing to the diagram?** Show where the design takes effect and how it works. If the diagram contains only step names or example values, follow the [Framework Overview guidelines](framework-overview.md#draw-the-core-mechanism) to add the key relationship.

## Verify the sources

- For a published method, use the notes checked by [paper-dissector](../../paper-dissector/SKILL.md). Cite the relevant section, equation, or figure number. If the paper has no original diagram, identify the sources and which parts you drew from them. Distinguish the authors' claims, experimental evidence, and inferences.
- For a custom method, use the user's explanation, design documents, or code. If the user restricts the task to code, verify the actual call order and record the version, files, and line numbers. Resolve conflicting evidence that changes the flow before drawing. Never invent operations, parameter sharing, or gradient paths.

## Draw and export

1. Use `presentation` to plan the layout according to the [Framework Overview guidelines](framework-overview.md). Select components in the [reuse order](svg.md#reuse-svg-components). Check that inputs and derived samples use the corresponding source assets.
2. Group objects by module according to the [export specification](svg.md). Preserve the original artwork. Resolve styles and coordinate transforms explicitly and convert arrows to editable shapes. Use native equations and symbol tables. Use figure-smith for experimental figures and table-smith for experimental tables.
3. Run [batch validation and visual review](review.md). Check data flow, correspondence across slides, actual font sizes, and clipping in PowerPoint. Keep objects editable and explain any limitations. Record layout decisions in the work log.
