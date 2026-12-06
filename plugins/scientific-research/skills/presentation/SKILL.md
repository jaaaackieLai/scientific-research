---
name: presentation
description: 製作研究與技術報告的靜態 PowerPoint 簡報，或局部修改專案既有簡報。支援可編輯示意圖、原生方程式與實驗結果圖表排版。
---

# 製作簡報

將成品存入目標專案的 `presentation/`。本檔內的工具與範本路徑以技能目錄為準。

## 先找專案紀錄與既有簡報

1. 先讀取專案的 `presentation/AGENTS.md`。依使用者指定的檔案、紀錄中的路徑或專案內的同主題簡報，找出本次要修改的檔案。略過技能附帶的範例。若有多份符合且無法辨識，列出候選路徑，請使用者選擇。
2. **已有簡報**時，以該檔的內容、母片、版面與格式為準。開啟原檔，只修改指定頁面與物件。若使用 Python，使用 `Presentation(既有檔案路徑)` 載入 PPTX。保留未指定的頁面、備註與媒體。即使有 SVG 來源，也不要用 `export.py` 重建整份簡報。若原檔是舊版 `.ppt`，用 PowerPoint 開啟並另存為 PPTX 後再修改。
3. **沒有對應簡報**時，依下方流程建立新簡報。已有專案風格時直接沿用。
4. 每次新增或修改簡報，都要同步更新 `presentation/AGENTS.md`。首次使用時依[紀錄範本](references/presentation-agents.md)建立。若已有簡報，從實際檔案整理慣例。保留既有紀錄，更新該簡報的路徑、來源、修改頁面與新增決策。

## 新簡報的預設規則

使用者明確要求優先。其餘依序遵循下列規則、報告目的、可讀性、視覺風格和範例。

- 預設採科技公司或研究所報告深度。只有明訂教學或科普時才採入門敘事。讀者只看主文就能理解問題、方法、證據、限制和結論。
- 封面後列大綱。結論用完整句回答開場問題。每頁顯示目前頁碼與總頁數，包含封面及附錄。
- 自製內容與備註一律用英文。一般文字使用 Calibri。必要閱讀內容至少 24 pt。引用原圖和小字例外依[文字排版](references/typography.md)處理。
- 自製公式一律用 PowerPoint 原生方程式（OMML）與 Cambria Math，包含行內、示意圖及表格。文字、示意圖和表格須可編輯。
- 交付靜態 PPTX，不加入影片、動畫或轉場。

## 實驗結果圖表分工

- `figure-smith` 依實驗資料製作實驗結果圖。簡報沿用 `figures/` 的成圖。
- `table-smith` 依實驗資料製作實驗結果表，將 LaTeX 原始檔存入 `tables/`。簡報使用與目前 `.tex` 一致的 PNG。若只有 `.tex` 或原始檔已更新，呼叫 [table-smith](../table-smith/SKILL.md#compile-and-preview) 產生 PNG，再置入簡報。
- `presentation` 負責圖表排版、圖說與來源。概念示意圖和說明用原生表格可直接製作。實驗結果表交由 `table-smith`，不另行抄寫數值。

## 建立新簡報

1. 讀取[內容規劃](references/content.md)與[文字排版](references/typography.md)。論文報告以研究問題、機制和證據安排內容。依來源整理每頁問題、依據和用途。只追問會影響正確性的缺口。
2. 新簡報先展示[風格總覽](style-review/styles.png)，請使用者選一種風格。介面支援時使用問題視窗。若已指定、授權代選或延續原風格，直接沿用。依[設計指引](references/design.md)自由安排版面。
3. 依需要讀取[示意圖](references/diagrams.md)、[方程式](references/equations.md)和[表格](references/data.md)。依[SVG 規格](references/svg.md)建立各頁。不要把整頁轉成圖片。
4. 建立專案的 `presentation/` 目錄。使用下列指令匯出至新檔。

```sh
python "<skill>/scripts/export.py" "<work>/pages" "<project>/presentation/<topic>.pptx"
```

## 交付

修改既有簡報時，先另存工作副本並重新開啟核對。若原檔是專案 `presentation/` 內的 PPTX，驗證後將修改存回該檔。若原檔位於其他位置或是舊版 `.ppt`，保留原檔，將修改版存入專案的 `presentation/`。確認檔名不會覆寫另一份簡報。

依[驗收清單](references/checklist.md)檢查成品。交付 PPTX 的路徑，說明外部圖片的編輯限制與未完成的檢查。

環境與維護方式見 [README](README.md)。術語見 [CONTEXT](CONTEXT.md)。
