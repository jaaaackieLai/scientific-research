# 簡報術語

| 名稱 | 定義 |
|---|---|
| presentation | 製作與修改可編輯 PPTX 的技能 |
| PPTX | PowerPoint 簡報檔案格式 |
| Paper Cover | 論文簡報的 PowerPoint 封面版面，包含題名、關鍵字及 Supervisor、Presenter、Member、Date 四個欄位 |
| Paper Outline | 論文簡報的 PowerPoint 大綱版面，包含 Outline 標題與單層圓點清單 |
| Paper With References | 有引用的內頁版面。頁底用細橫線分隔正文與引用 |
| Paper Without References | 無引用的內頁版面。頁底沒有引用欄和細橫線 |
| Methodology | 方法章節在內頁右上角的章名，對應 Outline 的 Method |
| Method Overview | 模板第 5 頁。上方說明目標與核心設計，下方放完整框架圖 |
| Method Detail | 模板第 6 頁。每頁解釋一項核心設計。上方說明設計理由、機制與作用，下方用圖呈現關鍵關係 |
| 實驗結果表 | 由 table-smith 製作的實驗數據表。簡報使用與 LaTeX 原始檔同版的 PNG |
| 實驗結果圖 | 由 figure-smith 製作的實驗數據圖。簡報使用該技能輸出的 PNG |
| 論文筆記 | paper-dissector 整理的方法、實驗證據、推論與程式碼核對結果 |
| 方法流程圖 | 由 presentation 規劃、繪製與審查的 SVG，說明研究方法如何運作 |
| 框架圖（Framework Overview） | Method Overview 中呈現整體方法的圖，說明核心設計如何達成研究目標 |
| 模組細節圖 | 在 Method Detail 放大核心設計的關鍵關係，與框架圖共用術語和視覺標記 |
| 沙漏式敘事 | 先用框架圖說明全局，再展開解釋論文貢獻所需的設計，最後將設計連回研究目標或實驗結果 |
| 模型架構範本 | 供方法流程圖參考的 SVG，示範如何配置模組、分支和連線 |
| 小圖示 | 在方法流程圖中表示資料、運算或模組的獨立 SVG 元件 |
| 符號表 | 與公式同頁的原生表格。Symbol 欄列出需要解釋的符號，Meaning 欄放說明 |
| SVG | 匯出工具用來建立單頁投影片的來源檔 |
| 原生物件 | 使用者可在 PowerPoint 直接編輯的文字、圖形、表格或方程式 |
| 原生表格 | 使用者可逐格編輯的 PowerPoint 表格 |
| 原生方程式 | PowerPoint 以 Office Math Markup Language（OMML）儲存的方程式 |
| 外部圖片 | 嵌入 PPTX 的 PNG 或 JPEG，使用者可移動、縮放或替換整張圖片 |
| 批次驗證 | 逐檔檢查匯出用 SVG，列出明確錯誤與需要視覺複核的警告 |
| 視覺審查 | 先只看渲染圖，再核對來源、投影片及驗證報告 |
| presentation-reviewer | 只讀取指定圖稿和依據，逐頁回報視覺審查結果的獨立 agent |
