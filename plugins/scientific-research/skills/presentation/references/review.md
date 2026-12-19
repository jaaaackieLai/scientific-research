# 批次驗證與視覺審查

主 agent 負責執行工具和修正圖稿。以下指令從技能目錄執行。每次修正後重新驗證、匯出與渲染受影響的頁面，再請審查員複核。

## 1. 檢查匯出用 SVG

先依 [SVG 規格](svg.md)準備頁面。工具依檔名排序，檢查指定目錄第一層的 SVG。同一批頁面使用相同的畫布，每邊 96 至 5376 px。方法流程圖預設以次要註記的 20 pt 為下限。整頁含引用與頁碼時，依版面使用 `--min-font-pt 12`。另按元素用途核對最終字級。

```sh
python scripts/validate.py "<work>/pages" --json "<work>/validation.json"
```

只檢查明確指定的對齊關係。有要求時加上 `--align "<work>/align.json"`。例如以下規則逐欄核對兩排方格的水平中心。單位是 SVG px，容許差距預設為 0。可選 `left`、`cx`、`right`、`top`、`cy`、`bottom`。

```json
{
  "001.svg": [
    {"axis":"cx", "reference":"a", "targets":["c"], "tolerance":1},
    {"axis":"cx", "reference":"b", "targets":["d"], "tolerance":1}
  ]
}
```

- 工具以檔名及元件 ID 回報。沒有 ID 時，工具用標籤及文件順序定位。先修正 ERROR 再匯出，包括空白或重複 ID、缺圖、不支援的匯出格式、圖形越界和指定對齊失敗。
- WARNING 交給審查員核對。文字框、曲線控制點、筆畫越界和遮擋都依外框估算。線條對比以包住元件的最近下層實色矩形或白底估算，低於 3:1 時警告。遇到圖片或複雜背景時另看實際渲染圖。
- 結束碼 0 代表沒有明確錯誤，仍可能有警告。1 代表檔案有錯，2 代表參數或規則有錯。修正後可重用報告路徑。

## 2. 渲染

用 `requirements.txt` 安裝相依套件。SVG 使用 resvg-py。PPTX 需要 Windows、PowerPoint 和 pywin32。只有逐頁 SVG 與 PPTX 順序相同時才使用 `--pair`。

```sh
python scripts/render.py "<work>/pages" "<work>/review" --pptx "<work>/deck.pptx" --pair
```

只審 SVG 時省略 `--pptx` 和 `--pair`。只有既有簡報時省略頁面目錄與 `--pair`。局部修改僅送審指定頁面。圖稿放進模板時，依工作紀錄指定圖稿與頁碼的對應關係。

每次執行建立新目錄。只使用本次 `render.json` 列出的 PNG，路徑相對於報告。檢查渲染工具、頁碼、失敗紀錄和 `unverified`。缺少渲染工具時，保留成功的結果並列出未驗證項目。原生表格與方程式須看 PowerPoint 成品。

## 3. 交給獨立審查員

1. 啟動 `scientific-research:presentation-reviewer`，不傳對話歷史。Codex 或沒有此角色的環境用全新通用 sub-agent，指定唯讀並依 [審查角色](../roles/presentation-reviewer.md) 執行。第一輪只提供圖號及 PNG 路徑。優先給投影片，沒有投影片時給 SVG 渲染圖。請它先回報讀圖結果。
2. 將兩種渲染圖、頁碼對照、驗證報告與允許查閱的依據交給同一位審查員。純排版審查不提供研究資料。請它執行第二輪，逐頁回報。主 agent 修正後重跑，涉及圖意變更時另開新審查員重新讀圖。
3. 若環境不能啟動 sub-agent，主 agent 依角色檔自行複核，交付時註明未經獨立審查。記錄渲染工具、審查頁面、修正結果及未驗證項目。
