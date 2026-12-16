---
name: presentation
description: 將 SVG 頁面匯出為可編輯的 PowerPoint 簡報，或局部修改既有 PPTX。支援文字、圖形、原生表格與原生方程式。
---

# 製作可編輯的 PPTX

先查看目標專案的 `presentation/AGENTS.md` 和使用者指定的檔案。多份簡報符合時，列出路徑請使用者選擇。

**修改既有 PPTX** 時，先複製原檔。用 PowerPoint 或 `python-pptx` 開啟副本，只改指定物件。保留其餘頁面、母片、備註和媒體。PowerPoint 另存後，`python-pptx` 可能漏列原生方程式。遇到這種情況，請用 PowerPoint 編輯公式。

**建立新 PPTX** 時，依 [SVG 規格](references/svg.md) 每頁建立一個 SVG。將文字、圖形、表格和方程式保留為原生物件。外部圖片可替換，圖中文字無法直接編輯。不要將整頁轉成圖片。

建立專案的 `presentation/` 目錄。以下指令僅用於新簡報。`<skill>` 指本檔所在目錄。使用 Python 3.10 以上版本，缺少套件時才執行第一行。匯出時指定新檔名。

```sh
python -m pip install -r "<skill>/requirements.txt"
python "<skill>/scripts/export.py" "<work>/pages" "<project>/presentation/<topic>.pptx"
```

重新開啟 PPTX，核對頁序、物件可編輯性和文字裁切。修改既有簡報時，核對其餘內容未變後再存回專案的 `presentation/`。保留專案外的原檔。

更新 `presentation/AGENTS.md`，記錄路徑、來源和修改頁面。交付檔案時說明圖片限制及未驗證項目。
