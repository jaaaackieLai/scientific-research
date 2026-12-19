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

## 沿用 SVG 元件

先查使用者指定的圖稿及內部群組，再查專案素材，最後查[模型架構範本及小圖示](diagram-assets.md)。只補畫缺少的元件。只在副本操作。以下指令從技能目錄執行，輸出目錄須已存在。省略 `--group` 可取用整圖。

```sh
python scripts/extract.py assets/ml-visuals-icons/module.svg "<work>/pages/001.svg" --group module-rounded
python scripts/export.py "<work>/pages" "<work>/module.pptx"
```

工具在新 SVG 的 `desc` 記錄來源檔名與指定的群組 ID。工具依原始 `viewBox` 換算原點，保留元件在畫布上的位置。短於 96 px 的邊向右或向下補白。工具會展開巢狀平移與正值等比例縮放，套用繼承的配色、字級與線條樣式。原檔保留無障礙標記。

若只使用元件，將輸出的 `g` 放進頁面副本，確保 ID 唯一。保留文字與可編輯圖形。用 PowerPoint 對照原圖，檢查位置、形狀、配色與群組內物件能否分別編輯。

遇到斜切、裁切、虛線、`use`、`tspan` 或其他不支援的效果時，依錯誤訊息定位元件。可改選不受影響的群組，或在副本展開效果後重試。不要直接刪除效果，或將整圖轉成點陣圖。

## 文字、圖形和外部圖片

不要在頁面中嵌套 `svg` 或用 `image` 連到 SVG。線端 `stroke-linecap` 支援 `butt`、`round`、`square`。轉角 `stroke-linejoin` 支援 `miter`、`round`、`bevel`。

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
