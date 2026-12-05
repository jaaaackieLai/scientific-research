# SVG 規格

工作目錄下建立 pages，依序命名 001.svg、002.svg。工具按檔名排序。每頁使用同一個 viewBox，原點為 0 0。座標和尺寸使用無單位數字。匯出工具以 96 dpi 換算。1280 × 720 對應 PowerPoint 寬螢幕。物件依書寫順序堆疊。

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" font-family="Calibri">
  <g id="review">
    <rect x="64" y="180" width="240" height="80" rx="10" fill="#B71032"/>
    <text x="184" y="230" text-anchor="middle" font-size="32" fill="#FFFFFF">Check inputs</text>
  </g>
  <path d="M304 220 H458" fill="none" stroke="#B71032" stroke-width="3"/>
  <polygon points="458,212 474,220 458,228" fill="#B71032"/>
</svg>
```

- 用具名 g 組合節點與標籤。另行命名連線。id 會成為 PowerPoint 選取窗格中的名稱。讓讀者能獨立移動每個步驟。線條不會自動黏附節點。
- 支援 rect、circle、ellipse、line、polygon、polyline、path。路徑支援相對與絕對指令。匯出工具把弧線和二次曲線轉成三次曲線。圓角矩形請使用相同的 rx 和 ry。
- 使用元素屬性設定 fill、stroke 和 stroke-width。顏色使用 #RRGGBB。無填色用 none。開放路徑請明確指定 fill="none"。
- 每行文字各寫一個 text。y 表示基線。支援 font-family、font-size、font-weight 和 text-anchor。公式依[原生方程式規格](equations.md)標記。粗體用 bold。對齊用 start、middle 或 end。工具會估算文字框寬度和基線。請在 PowerPoint 核對實際位置。
- 不支援 CSS、transform、tspan、漸層、濾鏡、透明度、遠端圖片或腳本。請先換算座標，拆開文字，使用純色。箭頭可用線段與三角形組成。

## 色盤和字級檢查

根層 svg 可設 data-pptx-style="S05"，省略時採 S01。色碼見[色盤](../assets/palettes.json)。工具套用背景、預設文字、表格和自動頁碼顏色。明確指定的填色與線色照原值輸出。

匯出時可加 --style S05 統一配色。工具按原色盤角色替換 fill 和 stroke，並同步表格、背景與頁碼。自訂色碼、圖片內容與幾何造型保持原樣。需依[設計指引](design.md)調整構圖與對比。

工具預設檢查文字字級。依[文字排版](typography.md)判定小字資格，僅在適用的 text 設 data-pptx-role="metadata"。自動頁碼免標記。只有歷史預覽可用 --allow-small-text。圖片、語言和匯出後的修改由人員或代理另行驗收。

## 頁碼

匯出工具自動在右下角加入目前頁碼與總頁數。請預留空間。只有需要自訂位置或顏色時，在根層放置唯一的 `<text id="page-number" x="1216" y="693" text-anchor="end" font-size="18" fill="#485664">00 / 00</text>`。工具依最終頁序替換文字。移除範本舊頁碼。若在 PowerPoint 增刪或重排頁面，請同步更新靜態頁碼。

## 放置外部圖表

把成圖複製到該頁 SVG 所在目錄或其子目錄。使用相對路徑。工具支援 PNG 和 JPEG，依原比例置中放入指定範圍，並把原圖嵌入 PPTX。圖說和來源另用 text。不要以此方式放置整頁投影片。

```xml
<image id="provided-figure" href="figures/result.png" x="64" y="160" width="760" height="440"/>
```

若只有舊版 chart 標記或其他圖片格式，請取得成圖。工具不再接受 chart 標記。原生表格仍使用 [table 標記](data.md)。
