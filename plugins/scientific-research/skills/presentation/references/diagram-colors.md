# Method diagram colors

Use this palette only for method diagrams and their icons. Give the user's color choices priority. For local edits, follow the original diagram. Preserve the paper's existing colors for roles, original sample colors, and data encodings such as depth, masks, and clusters.

## Choose colors

1. Use white `#FFFFFF` for the background, `#161616` for text and thin outlines, and `#525252` for ordinary arrows. Use white or neutral gray for shared operations. Give each role the same color, shape, and short label across diagrams and stages. Never assign one color to different roles on separate branches.
2. Color only the roles readers need to track. Use one color for a single focus. To compare two paths, use blue and magenta as in [DINO](../assets/model-architectures/15-dino.svg) or purple and gold as in [MLP-Mixer](../assets/model-architectures/16-mlp-mixer.svg). Add hues by data category. Avoid cycling through colors by step.
3. Use solid fills for core modules or highlight key data on white. Reserve bright and pale shades for 3D surfaces, supporting regions, or meaningful values. Avoid applying pale fills with darker outlines of the same hue throughout the diagram. Keep ordinary colors fully opaque. Use transparency only to convey a state, such as a masked region or a removed element. Use shading to encode magnitude only when readers need to compare values.
4. Reuse the method's color from experimental figures when available. Reserve red for the main method and its ablation variants. Leave experimental tables and figures, slide masters, and equation slides unchanged.

## Palette for white backgrounds

Use `#FFFFFF` for white text and `#161616` for dark text. Require at least 4.5:1 contrast between text and its actual background, and 3:1 between essential lines and adjacent backgrounds. Add dark outlines to bright shapes on white. Also distinguish roles by shape, outline, or short label so readers can match inputs and outputs and follow each path without color.

| Hue | Dark lines | Solid fill with white text | Solid fill with dark text | Bright shade | Pale shade |
|---|---|---|---|---|---|
| Neutral gray | `#161616` | `#525252` | `#8D8D8D` | `#CFCECE` | `#F4F4F4` |
| Blue | `#163973` | `#23629E` | `#3290CB` | `#6DBFE2` | `#B9EBF6` |
| Green | `#014E31` | `#1F7B42` | `#83AA90` | `#ADCCB6` | `#D6E7D9` |
| Gold | `#6B380C` | `#995313` | `#F0A928` | `#FFC95C` | `#FFE091` |
| Purple | `#5D338C` | `#8D56B7` | `#AA94BE` | `#C5B5D5` | `#E5DBEC` |
| Orange | `#8A3800` | `#BF4520` | `#FF832B` | `#FFAF70` | `#FFD3AF` |
| Magenta | `#740937` | `#9F1853` | `#EE5396` | `#FF7EB6` | `#FFAFD2` |
| Cyan | `#155E75` | `#0E7490` | `#06B6D4` | `#22D3EE` | `#67E8F9` |

Blue, green, gold, purple, and gray come from [figure-smith](../../figure-smith/scripts/pubstyle.py), with some adjustments. The orange accent uses the `accent` color from [diagram-design](../../diagram-design/references/style-guide.md). Other colors draw on [IBM Design Language](https://www.ibm.com/design/language/color/), [Tailwind CSS v3](https://v3.tailwindcss.com/docs/customizing-colors), and [Radix Colors](https://www.radix-ui.com/colors/docs/palette-composition/understanding-the-scale).
