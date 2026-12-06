# 原生表格

本規格用於符號、設定或方案比較等說明用表格。實驗結果表依[技能分工](../SKILL.md)由 `table-smith` 製作。

實驗結果表使用 `table-smith` 產生的 PNG。編譯與裁切流程見 [table-smith](../../table-smith/SKILL.md#compile-and-preview)。目前匯出工具接受 PNG 和 JPEG。

把比較條件和對應結果排在一起。共同條件寫在表旁。正文解釋差異與限制。用對齊、留白和淡色表頭區分欄列。若長表跨頁，重列欄名、單位和基準。

在 SVG 根層放置一個表格群組。匯出工具會用原生表格替換整個群組。圖說和來源放在群組外。一般 SVG 檢視器不顯示 metadata。

```xml
<g id="terms" data-pptx-replace-with="table">
  <metadata type="application/json">
    {"x":64,"y":160,"width":1152,"height":240,
     "columns":["Symbol","Role"],"widths":[1,3],
     "rows":[["Query","Selects relevant keys"],["Value","Supplies content"]]}
  </metadata>
</g>
```

每列欄數須一致。選用的 widths 是正數比例，省略時均分。先格式化單位與百分比。公式標記見[方程式](equations.md)。表格自動使用正文最低字級與當頁色盤。依成品調整欄寬、列高和表外間距。
