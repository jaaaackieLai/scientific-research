# presentation

[技能入口與固定規則](SKILL.md) · [術語表](CONTEXT.md) · [六頁完整範例](sample.pptx) · [互動選擇風格與版面](style-review/compare.html)

## 整合到其他技能

將整個 presentation 目錄放入目標技能，例如 modules/presentation/。在目標技能的 SKILL.md 加入以下指引。

> 需要生成 PowerPoint 時，讀取 [PPT 製作規則](modules/presentation/SKILL.md)。以該檔所在目錄解析資源路徑。

保留目標技能原有的 SKILL.md。呼叫匯出工具時，第一個參數是 SVG 頁面目錄，第二個參數是新的 PPTX 路徑。下方範例假設工作目錄為 presentation/。首次執行可用 `python -m pip install -r requirements.txt` 安裝依賴。

## 在專案中使用

先讀取專案的 `presentation/AGENTS.md` 並查找對應簡報。已有簡報時直接修改指定內容。新簡報與修改版均存入專案的 `presentation/`，同時更新該目錄的 `AGENTS.md`。詳細步驟見[技能入口](SKILL.md)。

## 測試新簡報匯出

使用 Python 3.10 以上版本，依 [requirements.txt](requirements.txt) 安裝套件。Windows 可先檢查 `~/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe`。

```sh
python scripts/export.py assets/example new-sample.pptx
python scripts/export.py assets/example blueprint.pptx --style S05
python -m unittest discover -s tests
```

輸出路徑須為新檔。配色、圖片格式、頁碼和歷史預覽選項見 [SVG 規格](references/svg.md)。匯出工具只負責可程式化的檢查。正式交付仍須依[驗收清單](references/checklist.md)檢查。

## 維護

- 規則只在根目錄入口和對應的專題文件維護。顯示資訊放在 [agents/openai.yaml](agents/openai.yaml)。
- 正式素材放在 assets/styles、assets/layouts 和 assets/example。顏色定義見 [palettes.json](assets/palettes.json)。assets/gallery、ppt-master 和 work 僅供歷史參考或工作紀錄。
- [比較檔](style-review/comparison.pptx)包含 6 種風格和 20 種通用版面。比較頁使用相鄰的 previews 目錄。移動時請保留目錄結構。
- 在安裝 PowerPoint 的 Windows 執行 `./scripts/preview.ps1 -Output work/new-preview`。可用 `-Python` 指定直譯器。檢查新目錄的 PDF 後，將 sample.pptx 更新至根目錄，將 comparison.pptx、styles.png、layouts.png 和 previews 更新至 style-review。若增刪編號，同步調整比較頁和[設計指引](references/design.md)。

本專案改寫自 Hugo He 的 PPT Master 6.9.0。授權見 [LICENSE](LICENSE)。內容與排版參考 Markus Püschel 的 *Small Guide To Giving Presentations*。
