# SVG 匯出規格

匯出工具依檔名排序，每個 SVG 對應一頁。請依序命名為 `001.svg`、`002.svg`。各頁使用相同的 `viewBox="0 0 寬 高"`。座標和尺寸用無單位數字，96 px 等於 1 英吋。

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720">
  <g id="input">
    <rect x="40" y="40" width="180" height="80" fill="none" stroke="#000000"/>
    <text x="60" y="90">輸入</text>
  </g>
  <text id="formula" x="40" y="200" data-pptx-width="400" data-pptx-height="100">\(y=\frac{x}{2}\)</text>
  <g id="values" data-pptx-replace-with="table">
    <metadata type="application/json">
      {"x":40,"y":280,"width":600,"height":120,
       "columns":["變數","值"],"rows":[["x","4"],["y","2"]]}
    </metadata>
  </g>
</svg>
```

## 文字、圖形和外部圖片

[模型架構範本與小圖示](diagram-assets.md)是獨立 SVG。將所需元件複製到工作副本，依原始 `viewBox` 的起點和比例換算座標。展開 `use`、`transform` 與 `tspan`，將虛線或裁切效果改畫成可見線段與圖形。把元件放進具有唯一 `id` 的 `g`，保留可編輯文字。不要在頁面中嵌套 `svg` 或用 `image` 連到 SVG。

- 匯出工具依書寫順序堆疊物件。用 `g` 群組物件，用 `id` 設定選取窗格中的名稱。
- 每行文字使用一個 `text`，`y` 代表基線。可指定 `font-family`、`font-size`、`font-weight="bold"` 和 `text-anchor`（`start`、`middle`、`end`）。工具會估算文字框尺寸，也可用 `data-pptx-width` 和 `data-pptx-height` 指定。
- 圖形支援 `rect`、`circle`、`ellipse`、`line`、`polygon`、`polyline` 和 `path`。用 `fill`、`stroke` 和 `stroke-width` 指定填色和線條。色碼使用 `#RRGGBB`，無填色使用 `fill="none"`。
- 外部圖片使用 `<image href="figures/result.png" x="40" y="80" width="600" height="400"/>`。PNG 或 JPEG 須位於 SVG 目錄或子目錄。工具會保持比例並置中。圖說另用 `text`。
- 匯出實驗結果圖表時，先按[實驗結果圖表規則](../SKILL.md#實驗結果圖表)核對實驗與版本。將對應的 PNG 複製到 SVG 目錄下的 `tables/` 或 `figures/`，用相對路徑置入。實驗結果表也使用 `image`，不使用下方的原生表格語法。
- 工具不支援 CSS、`transform`、`tspan`、漸層、濾鏡或遠端圖片。

## 原生表格與原生方程式

工具會將範例中的 `values` 群組轉成原生表格。`columns` 和每列的欄數須相同。選用的 `"widths":[1,3]` 指定欄寬比例，每欄對應一個正數。省略時各欄等寬。

在 `text` 或儲存格中用 `\(…\)` 標示原生方程式。JSON 字串須寫成 `"\\(x^2\\)"`。匯出工具只解析部分數學語法。

- 上下標、分數和根號可寫成 `x_i^2`、`\frac{a}{b}` 和 `\sqrt{x}`。
- 加總和積分可寫成 `\sum_{i=1}^{n}{x_i}` 和 `\int_0^1{x}`。
- 矩陣可寫成 `\matrix{a&amp;b\\c&amp;d}`。每列的欄數須相同。
- 函數和符號支援 `\mathrm{FFN}`、`\operatorname{ReLU}`、`\softmax`、`\log`、`\alpha`、`\times` 等。

請在匯出後核對表格和方程式。一般 SVG 檢視器會略過表格資料並顯示方程式原始碼。
