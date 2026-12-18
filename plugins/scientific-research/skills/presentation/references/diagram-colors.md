# 方法流程圖配色

本色票只用於方法流程圖及其小圖示。使用者指定的配色優先。局部修改沿用原圖。保留論文已有的角色色標、樣本原色及深度、遮罩、分群等資料編碼。只看程式碼時不查原圖。

## 選色

1. 白底 `#FFFFFF`，文字與細框用 `#161616`，一般箭頭用 `#525252`。共用運算用白底或中性灰。跨圖沿用同一角色的顏色、形狀與短標籤。
2. 只替需要追蹤的角色上色。單一重點用一色。兩路對照可用藍與洋紅（[DINO](../assets/model-architectures/15-dino.svg)）或紫與金黃（[MLP-Mixer](../assets/model-architectures/16-mlp-mixer.svg)）。依資料類別增加色相，避免按步驟輪流換色。
3. 核心模組用實色底，或在白底上突出關鍵資料。亮面與淺面只用於立體表面、輔助區域或有意義的量值。不要整圖套淺底加同色深框，也不要降低不透明度。
4. 若同一方法已在實驗結果圖中指定顏色，沿用該色。保留紅色給主方法及消融變體。不要改動實驗結果圖表、簡報母片或公式頁。

## 白底色票

白字用 `#FFFFFF`，深字用 `#161616`。文字與實際底色的對比至少 4.5:1。必要線條與相鄰底色至少 3:1。亮色圖形在白底上加深色外框。移除顏色後仍須能沿標記辨認各路。

| 色系 | 深色線條 | 實色底配白字 | 實色底配深字 | 亮面 | 淺面 |
|---|---|---|---|---|---|
| 中性灰 | `#161616` | `#525252` | `#8D8D8D` | `#CFCECE` | `#F4F4F4` |
| 藍 | `#163973` | `#23629E` | `#3290CB` | `#6DBFE2` | `#B9EBF6` |
| 綠 | `#014E31` | `#1F7B42` | `#83AA90` | `#ADCCB6` | `#D6E7D9` |
| 金黃 | `#6B380C` | `#995313` | `#F0A928` | `#FFC95C` | `#FFE091` |
| 紫 | `#5D338C` | `#8D56B7` | `#AA94BE` | `#C5B5D5` | `#E5DBEC` |
| 橘 | `#8A3800` | `#BF4520` | `#FF832B` | `#FFAF70` | `#FFD3AF` |
| 洋紅 | `#740937` | `#9F1853` | `#EE5396` | `#FF7EB6` | `#FFAFD2` |
| 青 | `#155E75` | `#0E7490` | `#06B6D4` | `#22D3EE` | `#67E8F9` |

藍、綠、金黃、紫與灰沿用或調整自 [figure-smith](../../figure-smith/scripts/pubstyle.py)。強調橘沿用 [diagram-design](../../diagram-design/references/style-guide.md) 的 `accent`。其餘配色參考 [IBM Design Language](https://www.ibm.com/design/language/color/)、[Tailwind CSS v3](https://v3.tailwindcss.com/docs/customizing-colors) 與 [Radix Colors](https://www.radix-ui.com/colors/docs/palette-composition/understanding-the-scale)。
