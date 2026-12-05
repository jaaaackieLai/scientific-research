# 原生方程式

在每個 SVG text 或原生表格儲存格中，用 \( 和 \) 包住每個完整公式。依[固定規則](../SKILL.md)匯出。公式可與正文同列，也可獨立成行。公式內不要換行。不要用手動上下標或 Unicode 上下標代替數學結構。

獨立公式請指定 data-pptx-width 和 data-pptx-height，單位與畫布相同。PowerPoint 可能將獨立公式置中。請依實際渲染結果調整框的位置與尺寸。

## 技術說明

首次使用符號就定義含義、維度或單位。把條件放在公式附近。跨頁沿用符號。若切換成簡化範例，明列新設定。保留會影響重現的公式。

分數、根號、矩陣、上下標和大型運算子保留數學結構。若語法不支援，先找等價的原生表示。若仍無法交付，說明缺口。

## 範例

```xml
<text x="64" y="180" font-size="36" data-pptx-width="760" data-pptx-height="112">\(\mathrm{Attention}(Q,K,V)=\softmax(\frac{QK^T}{\sqrt{d_k}}+M)V\)</text>
<text x="64" y="300">Each head uses \(W_i^Q\) to project the input.</text>
<text x="64" y="390">\([\matrix{a&amp;b\\c&amp;d}]\)</text>
<text x="64" y="490">\(\sum_{i=1}^{n}{x_i^2}\)</text>
<text x="64" y="590">\(\int_0^1{x^2}\,\mathrm{d}x\)</text>
```

表格的 JSON 字串須將反斜線寫兩次。例如 "\\(n^2d\\)"。SVG 內的 & 和 < 仍須依 XML 規則跳脫。

## 支援範圍

工具只解析下列數學語法。括號和方括號會依內容伸縮。多個字元的指數、索引、分子、分母或運算項要用大括號分組。

- 上下標使用 x_i、x^2、W_i^Q。分數和平方根使用 \frac{a}{b}、\sqrt{x}。
- \matrix{a&b\\c&d} 建立矩陣。各列欄數必須一致。
- \sum 和 \int 接上下限與一個運算項。若有多項，請將整個運算項放進大括號。
- 直立函數名使用 \mathrm{FFN} 或 \operatorname{Concat}。名稱限英數字。常用函數包括 \sin、\cos、\log、\exp、\ln、\min、\max、\softmax。
- 支援一般數學符號、希臘字母和常用命令，如 \times、\cdot、\approx、\infty、\alpha、\beta、\epsilon。空格會略過。需要窄空格時使用 \,。

一般 SVG 預覽只顯示來源文字。分數、大型運算子與矩陣需多留垂直空間。
