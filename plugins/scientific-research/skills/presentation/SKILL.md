---
name: presentation
description: 製作論文簡報、將 SVG 匯出為可編輯的 PowerPoint 簡報，或局部修改既有 PPTX。支援原生表格與方程式。實驗結果表由 table-smith 製作，實驗結果圖由 figure-smith 製作。
---

# 製作可編輯的 PPTX

先查看目標專案的 `presentation/AGENTS.md` 和使用者指定的檔案。多份簡報符合時，列出路徑請使用者選擇。

**修改既有 PPTX** 時，先複製原檔。用 PowerPoint 或 `python-pptx` 開啟副本，只改指定物件。保留其餘頁面、母片、備註和媒體。PowerPoint 另存後，`python-pptx` 可能漏列原生方程式。遇到這種情況，請用 PowerPoint 編輯公式。

## 實驗結果圖表

先核對使用者指定或專案內的 PNG 是否符合本次實驗。若成品缺漏、過期或需要修改，請用以下技能從實驗結果檔產生新版。其餘情況直接沿用成品。

- **實驗結果表**由 [table-smith](../table-smith/SKILL.md) 製作。使用 `tables/` 中與目前 `.tex` 和裁切後 PDF 同版的 PNG。只有 `.tex` 時也由該技能編譯。
- **實驗結果圖**由 [figure-smith](../figure-smith/SKILL.md) 製作。使用該技能輸出至 `figures/` 的 PNG。

`presentation` 只負責等比例置入、排版、圖說、結果解讀與來源記錄。不得自行繪製實驗結果圖或抄錄數值重建實驗結果表。若產出失敗，說明原因，不沿用過期圖片。符號表等說明用表格仍使用 PowerPoint 原生表格。

## 論文簡報

先找對應版本的論文筆記。若需要精讀論文、判讀實驗證據或核對官方程式碼，使用 [paper-dissector](../paper-dissector/SKILL.md)。`presentation` 根據筆記或已核對的草稿安排講解順序、選擇內容及審查簡報。筆記的存檔確認依該技能辦理。

需要解釋論文方法、自訂方法或論文未畫出的流程時，先讀[方法流程圖規則](references/method-diagrams.md)。由 `presentation` 決定每個元素的用途，再調用 [diagram-design](../diagram-design/SKILL.md) 繪製。

新建論文簡報時，複製[論文簡報模板](assets/paper-template.pptx)到專案的 `presentation/`。只在副本填入研究內容與個人資訊。模板只保留提示文字和通用範例，母片、備註、圖片與檔案屬性也要檢查。

一般文字使用 Calibri，原生方程式使用 Cambria Math。

### 內文撰寫

- 使用研究領域的標準術語，全文用詞一致。每段只說明一個論點，用短句交代研究對象、條件與發現。
- 每段內文及每個條列項目在 PowerPoint 排版後最多 3 行，包含自動換行。超過時先精簡文字，再分段或拆頁，保留指定字級。
- 用 `#BF4520` 字色標記關鍵詞或核心結論，與 `diagram-design` 淺色模式的 `accent` 一致。只標記重點短語，避免整段上色。
- 實驗結果只簡述關鍵數值與差距。重點說明哪些條件下出現差異、哪些證據支持解釋。若原因尚未驗證，明確標示為假設，說明可能的現象，勿把相關性寫成因果關係。
- 使用 PowerPoint 原生條列清單。每個項目的段後間距至少 6 pt，包含末項與下一段之間的間距。

### 第 1 頁封面

在副本的 `Paper Cover` 版面填入題名與關鍵字。

- 題名使用粗體。將完整題名放在同一個預留位置，水平和垂直置中於投影片。長題名可依語意分行。計算中心時只計入題名。
- 保留白底、青綠色細分隔線和底部色帶。關鍵字置中排在分隔線下方。`Keywords:` 使用青綠色粗體，關鍵字使用灰色。
- 關鍵字下方保留四列。左欄依序為 `Supervisor`、`Presenter`、`Member`、`Date`，靠右對齊。右欄靠左對齊，可獨立編輯。
- 模板右欄依序填入 `Professor Name`、`Presenter Name`、`Member Name`、`YYYY/MM/DD`。移除個人資訊時只還原右欄的提示文字，保留四個欄位名稱。

### 第 2 頁 Outline

使用 `Paper Outline` 版面。保留白底與頂端青綠色色帶。左上方放粗體標題 `Outline`，下方用 PowerPoint 原生圓點清單依序列出章名。每章一行，不加編號或小標。右下角顯示「頁碼 / 總頁數」，增刪頁面後更新總頁數。

下表右欄供規劃內頁時參考，不顯示在 Outline。

| 章名 | 內頁內容 |
|---|---|
| Recap | 回顧先前內容 |
| Introduction | 問題、動機、主要想法與貢獻 |
| Preliminaries | 理論、符號、主要目標 |
| Related Work | 既有方法與限制 |
| Method | 提出的方法架構、損失函數設計、訓練流程 |
| Experiments / Results | 資料集、基準方法、量化結果、消融實驗、視覺化與分析 |
| Conclusion | 摘要、未來工作與進行中的研究 |

### 內頁字級

以下字級從第 3 頁起適用。封面和 Outline 保留模板原有字級。

| 元素 | PowerPoint 字級 |
|---|---|
| 標題 | 36 pt |
| 副標 | 28 pt |
| 內文、行內公式與獨立公式 | 24 pt |
| 符號表的表頭、說明與所有方程式 | 18 pt |
| 頁底引用 | 12 pt |

公式的上下標由 PowerPoint 自動排版。空間不足時調整版面或拆頁，保留指定字級。

### 內頁與引用

內頁沿用白底、頂端青綠色色帶、靠左粗體標題和右下角頁碼。依每頁的引用情況選擇版面。

- **有引用**時使用 `Paper With References`。在頁底用一條細橫線分隔正文與引用。每筆引用獨立一行，靠左排列。優先使用 MLA，無法取得 MLA 時才用 APA。期刊名與會議名一律用斜體。
- **無引用**時使用 `Paper Without References`。移除引用欄和頁底細橫線，將空間留給正文。

用 PowerPoint 核對每筆引用都在同一行，且不遮住頁碼。

### 公式與符號表

有公式的頁面都要在同頁附上 `Symbol`、`Meaning` 兩欄的原生表格。可複製模板第 3 頁的方程式和表格。公式及行內數學符號都用 PowerPoint 原生方程式，保留上下標、分數與運算結構。

- 表頭用粗體。只在表頭上、下方加細橫線。表格不加底色、直線或其他框線。
- `Symbol` 欄置中，每個符號使用原生方程式。
- `Meaning` 欄靠左。說明使用 Calibri，行內數學符號使用原生方程式。

## 從 SVG 匯出新簡報

依 [SVG 規格](references/svg.md) 每頁建立一個 SVG。文字、圖形、說明用表格和方程式保留為原生物件。實驗結果圖表以外部圖片置入，可整張替換。不要將整頁轉成圖片。

建立專案的 `presentation/` 目錄。以下指令僅用於新簡報。`<skill>` 指本檔所在目錄。使用 Python 3.10 以上版本，缺少套件時才執行第一行。匯出時指定新檔名。

```sh
python -m pip install -r "<skill>/requirements.txt"
python "<skill>/scripts/export.py" "<work>/pages" "<project>/presentation/<topic>.pptx"
```

## 交付

重新開啟 PPTX，核對頁序、物件可編輯性和文字裁切。修改既有簡報時，核對其餘內容未變後再存回專案的 `presentation/`。保留專案外的原檔。

更新 `presentation/AGENTS.md`，記錄簡報路徑、修改頁面與各頁圖表的來源檔及成品路徑。交付時說明圖片內的文字與數值無法直接編輯，並列出未驗證項目。
