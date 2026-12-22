# Presentation terminology

| Term | Definition |
|---|---|
| presentation | Skill for creating and revising editable PPTX files. |
| PPTX | PowerPoint presentation file format. |
| Paper Cover | PowerPoint cover layout for a paper presentation. It includes the title, keywords, and four fields for Supervisor, Presenter, Member, and Date. |
| Paper Outline | PowerPoint outline layout with the title Outline and a single-level bulleted list. |
| Paper With References | Content slide layout with a thin horizontal rule separating the body from citations at the bottom. |
| Paper Without References | Content slide layout without a citation field or horizontal rule at the bottom. |
| Methodology | Section name at the upper right of method slides. It corresponds to Method on the Outline slide. |
| Method Overview | Template slide 5. The top explains the objective and core design. The full Framework Overview appears below. |
| Method Detail | Template slide 6. Each slide explains one design choice. The top covers its rationale, mechanism, and effect. A diagram below shows the key relationship. |
| Experimental table | Table of experimental results produced by table-smith. Use the PNG that matches the current LaTeX source. |
| Experimental figure | Plot of experimental results produced by figure-smith. Use its PNG output in the presentation. |
| Paper notes | Record of the method, experimental evidence, inferences, and code checks compiled by paper-dissector. |
| Method diagram | SVG that explains how a research method works. The presentation skill plans, draws, and reviews it. |
| Framework Overview | Diagram on the Method Overview slide that shows the full method and how its core design achieves the research objective. |
| Module detail diagram | Close-up of a key relationship on a Method Detail slide. It uses the same terminology and visual markers as the Framework Overview. |
| Hourglass structure | Start with the Framework Overview, explain the design details needed to understand the contribution, then connect the design to the research objective or experimental results. |
| Model architecture template | Reference SVG that shows how to arrange modules, branches, and connections in a method diagram. |
| Icon | Standalone SVG component that represents data, an operation, or a module in a method diagram. |
| Symbol table | Native table on an equation slide. The Symbol column lists symbols that need explanation. The Meaning column defines them. |
| SVG | Source file the exporter uses to create one slide. |
| Native object | Text, shape, table, or equation that users can edit directly in PowerPoint. |
| Native table | PowerPoint table that users can edit cell by cell. |
| Native equation | Equation that PowerPoint stores in Office Math Markup Language (OMML). |
| External image | PNG or JPEG embedded in a PPTX. Users can move, resize, or replace the entire image. |
| Batch validation | Check each SVG before export and list confirmed errors and warnings that need visual review. |
| Visual review | Inspect rendered images first, then check sources, slides, and the validation report. |
| presentation-reviewer | Independent agent that reads only the specified artwork and supporting material and reports visual review findings for each slide. |

## Maintaining the skill

- Keep only prompts and generic examples in the bundled template. When removing personal details from the cover, restore only the prompts `Professor Name`, `Presenter Name`, `Member Name`, and `YYYY/MM/DD`. Check the slide masters, notes, images, and file properties as well.
- Exclude architectures already in `assets/model-architectures/` when choosing blind test cases.
