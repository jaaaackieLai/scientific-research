# Framework Overview and module detail diagrams

Use `presentation` to draw method diagrams directly in SVG. There is no need to load `diagram-design`. Keep the branches, merges, and repeated structures needed to understand the mechanism. Choose connections based on data relationships. Do not impose a limit on nodes or arrows.

## Before drawing

1. Use the current paper or design document to identify the question readers should be able to answer after seeing the diagram. Write the answer in one sentence. Then choose a visual representation that conveys it.
2. For code-only tasks, trace inputs, branches, return values, and callers in the specified implementation. Do not read the paper, original figures, captions, or earlier drafts. Separate training and inference paths first. If the implementation covers only one, state the scope. For other tasks with an original figure, check it against the caption, notes, or code. Record the relationships the redraw must preserve.
3. Choose one complete output that illustrates the core design. Trace the arrows backward to every required input. Move other tasks and optional outputs that do not affect this result to a detail diagram. Show alternative paths to the same result as short branches.
4. Choose [data icons](diagram-assets.md#data-icons) by data type. Use the sitting dog for image inputs by default. Use the different dog poses or the two cats from the index to distinguish samples, classes, or objects. Code-only tasks still allow all assets and templates bundled with the skill. Use them for visual guidance only. Derive the method from the code.
5. Follow the [method diagram palette](diagram-colors.md) to decide which roles to distinguish. Start with a neutral draft, then color the key roles.

For code-only tasks, use a short title to identify the implementation version and scope. Check which version the caller actually loads and what format it returns. Draw a backbone shared by multiple sources only once. Label each third-party branch with its source where it appears. Keep it distinct from the official path. If an early stage reserves a slot that a later stage fills, use hollow and solid markers to distinguish the two moments.

## Choose what to show in the overview

Sketch the layout without text first. Give most of the space to samples, transformations, and results. When two paths jointly determine one output, put their shared source on the left and their merge point on the right. Run the two paths left to right in separate rows. Put a short condition label at the fork. Keep conditions, legend, and title on separate lines. Label when each optional branch runs.

Evaluate the diagram at slide size. If text dominates the examples, first remove repeated title information, hardware requirements, default values, and sentences that repeat what the diagram shows. When enlarging examples, preserve core operations along the main path and keep both the input and readout of conditioning information connected. Reserve a separate line for the legend or place it next to the relevant module, clear of the results.

For multiple configurations, start with one complete path that can run. Put the switching condition in the block heading and show only the connections active in that configuration. Compare implementations from different sources in adjacent panels. Repeat shared data with identical icons and draw connections within each panel. If a different model supplies supervision, keep the key steps that turn its output into a target.

## Measure the image area first

Choose the dimensions of a standalone SVG to suit the data relationships. Recompose the diagram for the available space on a slide. At 96 dpi, the template provides 1133 × 389 px on slide 5 and 1012 × 302 px on slide 6. Measure other layouts separately.

Use Calibri 24 pt (32 px) for primary text and at least 20 pt for secondary annotations. Check the sizes after placing the diagram. If space runs out, omit the internals of common operations first. Move only the local relationships needed to explain the contribution to Method Detail.

## Choose a layout for the central relationship

The table covers common questions. If the research addresses another relationship, design the layout around it. For a method with several relationships, draw the one that best explains the contribution first. Add the other necessary relationships afterward.

| Reader's question | How to draw it |
|---|---|
| How does the data change? | For elementwise edits or decisions on a sequence, align each original element, intermediate value, result, and decision in one row or column. Use one sample to show both changed and unchanged elements. Mark the effect only where the operation occurs. |
| Which items correspond or undergo comparison? | Align items to a common reference. Use position, outlines, or connections to show matches. Keep shared parts identical across configurations and emphasize the differences. |
| How does information split, merge, or flow through shared components? | Mark the scope of sharing. If each branch independently fuses the same inputs, draw the fork first and show fusion inside each branch. If several roles interact before splitting, use a single group of shapes to show the merge, interaction, and where each output leaves the group. |
| How do repeated blocks change data flow? | Mark the location and count of repetitions in the overview. Expand one complete block in a close-up, or show a pair side by side for alternating blocks. Preserve normalization order, residual paths, and addition points. Illustrate the core operation with a small diagram. |
| How does the system update repeatedly? | Show the state and return path for one update. When the order could be ambiguous, label both ends of the loop with the time steps or layers that produce and consume the state. |
| How do conditions or constraints affect a decision? | Connect each condition to the point where it applies. Mark mutually exclusive branches as a choice at the fork. When one operation can show several outcomes, use one sample and align each input element with its change and decision. |
| How does the training objective guide learning? | Show the source, calculation, and scope of the training signal. If the code saves the backbone separately or downstream tasks use intermediate features, mark what gets retained at the point of use. Separate it from training-only outputs. |

## Draw the core mechanism

- Trace the public entry point to the core module. Work backward from each merge to every required input. If a later stage reuses raw data, draw a bypass from its source. If an intermediate feature serves another purpose, preserve the boundary of the module that produces it. For interchangeable inputs, first show how each becomes a common representation.
- Define what each shape represents. If a physical quantity or layer count changes, label the transformation on the connection. For spatial data, choose one location and show the direction, distance, and target position in the same geometric diagram. Distinguish predicted values from derived values. Label the axes of multidimensional data.
- When several input types share a sequence, show their preprocessing and encoding paths side by side. Mark assembly, tokenization, embedding, and replacement in call order. Label each operation next to the arrow where it occurs. Align short sequences before and after replacement and trace each inserted element to its source.
- Illustrate operations with small images of the same sample. Stagger layers to show multilayer outputs and align corresponding layers before and after each transformation. For multiple views, fix a distant landmark. Let a foreground object obscure it in one view and reveal it in another. Readers should still be able to match the views to camera positions in the overhead diagram with labels hidden. Keep object IDs and colors consistent across frames.
- Trace every scale to its point of use. Show resolution with progressively smaller grids and label downsampling between adjacent stages. If only the final layer supplies features, mark the output as single-scale and show how each layer feeds into the final one.
- When the attention scope changes, show the stages side by side with the same symbols. Outline the elements participating in each operation. Place any operation before the alternation outside the repetition box, even if it matches the first step inside. Put the repetition count next to the box.
- Follow the path to a final result readers can recognize. If the caller can render an intermediate representation as an image, draw the image and its enabling condition beside the representation, even when rendering defaults to off. If training changes the representation, align the layers before and after adjustment.
- Set module boundaries according to parameter groups in the implementation. If the encoder and decoder support independent fine-tuning, box them separately and mark their feature outputs. Use outlines and a short legend to distinguish optional fine-tuning, fixed operations, and learned modules. A default freeze setting does not establish training history.
- Keep colors and markers consistent for each object across diagrams and stages. Never assign one color to different roles on separate branches. Also distinguish roles by **shape, outline, or short label**. Readers should be able to match inputs and outputs without color. Use shading to encode magnitude only when readers need to compare values.
- When one input yields several candidates, draw the different results side by side. Preserve the input's color, position, and markers. Show each candidate's score or selection decision beside it. Avoid depicting only one example and giving the count in prose.
- Keep only **values, indices, or ratios** that affect how readers interpret the mechanism. For code-only tasks, prioritize the effect of each operation and the items it compares. If you include loss functions or hyperparameters, identify implementation choices and defaults. When the user requests a worked example, explain the purpose of illustrative values.
- Use **solid arrows** for data flow. Assign each line style to one condition only. If dashed lines already identify training branches, use sections labeled with conditions for optional outputs and keep their internal lines solid. Place line and border styles together in the legend. Use arrows only for directional relationships.
- Direct model output arrows only to predictions. Draw a separate line from external ground truth to the operation that consumes it. Keep it off the prediction path. A single set of predictions suffices when the only purpose is to illustrate a decision.
- When two prediction paths determine a result together, show how they combine at the same location. For cross-sample matching, mark and connect corresponding positions on the two sample images. If a validity mask applies, show retained and excluded cases side by side. Distinguish excluded cases from negative examples. Draw the quantities being compared nearby against a common reference. Connect them directly to the supervised output.
- For a complex framework, draw one main path from input to a concrete result first. Align encoding, decoding, and correction modules in separate columns. Keep only the module name in each box and show the action on the data. Use recognizable images for predictions whenever possible.
- Attach training branches close to the supervised output. Bring the prediction and target into the same comparison point from opposite sides. For multiple targets, reuse a single prediction in the diagram. Avoid duplicate rows of results. Omit weights and expanded formulas. Place training workflows from other sources in separate sections. Move extra tasks that require new prediction heads out of the overview.

## Review the diagram

1. Answer the initial question using the diagram alone. Trace every result and loss backward along the arrows to the inputs. Add connections or move branches wherever the trace breaks. Show how upper and lower sections connect without relying on matching labels. Make each close-up easy to locate in the original diagram.

   Leave space around merges. When a group of items moves together, connect the two groups with one short, centered arrow. Use alignment and numbering to show correspondence within the groups. Remove redundant dimension tables, code variable names, and deployment details. If the supervision section below the main diagram is crowded, move it to the right and align predictions and targets by row. Use one common comparison symbol and omit row-by-row formulas.
2. Check every object, operation, connection, and condition against the source. For code-only tasks, cross-check the entry point and model implementation. Even if the entry point omits optional arguments such as ground truth, show conditional branches that change the core representation and the paths that bypass them. Remove assumptions introduced solely by the drawing assets.
3. Follow the [SVG specification](svg.md) to preserve editable groups. Give each close-up title a separate line. Keep text backgrounds clear of borders and leader lines. After placing the diagram in the presentation, check that text, arrows, and shapes do not obscure one another.
