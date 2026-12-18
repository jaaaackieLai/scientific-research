# 方法流程圖 SVG 資源索引

先依[方法流程圖規則](method-diagrams.md)決定要呈現的關係與構圖。以下 SVG 是可選的繪圖素材。只取適合本次研究的畫法或圖示，在專案副本上改圖。投影片排版依使用者指定的模板，未指定時依[論文簡報模板](../assets/paper-template.pptx)。

## 模型架構範本

| 範本 | 適用的結構 | 圖稿依據 |
|---|---|---|
| [Transformer](../assets/model-architectures/01-transformer.svg) | 編碼器與解碼器並列、重複層、跨注意力 | Vaswani 等人，圖 1 |
| [U-Net](../assets/model-architectures/02-unet.svg) | 多尺度特徵圖、對稱升降採樣、同層跳接 | 使用者提供的參考圖 |
| [ResNet-18](../assets/model-architectures/03-resnet.svg) | 影像輸入、分階段堆疊殘差區塊、通道數變化 | 使用者提供的參考圖 |
| [GAN](../assets/model-architectures/04-gan.svg) | 生成器、真實與生成樣本、共用判別器 | 使用者提供的參考圖 |
| [Latent Diffusion](../assets/model-architectures/06-latent-diffusion.svg) | 像素空間、潛在空間、條件輸入 | Rombach 等人，圖 3 |
| [DiT](../assets/model-architectures/07-dit.svg) | 主幹與局部放大圖、條件化方式比較 | Peebles 與 Xie，圖 3 |
| [CLIP](../assets/model-architectures/08-clip.svg) | 雙編碼器、相似度矩陣、預訓練與推論 | Radford 等人，圖 1 |
| [I-JEPA](../assets/model-architectures/09-ijepa.svg) | 可見區塊、預測器、目標編碼器與對應位置 | Assran 等人，圖 3 |
| [LSTM](../assets/model-architectures/10-lstm.svg) | 時間展開、狀態傳遞、單一時間步的內部運算 | 使用者提供的參考圖 |
| [MLP](../assets/model-architectures/11-mlp.svg) | 神經元分層與全連接 | 使用者提供的參考圖 |

## 資料小圖示

依研究資料選用下列 SVG。比較操作前後時，沿用同一筆樣本與相同配色，只在操作發生時標出作用範圍。

| 小圖示 | 畫法 |
|---|---|
| [文字](../assets/data-icons/text.svg)、[圖片](../assets/data-icons/image.svg)、[影片](../assets/data-icons/video.svg) | 直接呈現句子、單張圖片或連續影格。圖片與影片中的主體朝向資料流方向。 |
| [單變量時間序列](../assets/data-icons/time-series-univariate.svg)、[多變量時間序列](../assets/data-icons/time-series-multivariate.svg) | 各 channel 分列顯示，對齊相同時間點。省略號表示未畫出的 channel。 |
| [單軌音訊](../assets/data-icons/audio-single-track.svg)、[多軌音訊](../assets/data-icons/audio-multitrack.svg) | 以等距直條表示振幅。每軌各自成組，方便單獨操作。 |
| [表格](../assets/data-icons/tabular.svg)、[圖結構](../assets/data-icons/graph.svg) | 依研究內容調整欄位與資料列，或節點與邊。 |
| [點雲](../assets/data-icons/point-cloud.svg)、[分群點雲](../assets/data-icons/point-cloud-clustered.svg) | 用單色點呈現原始點雲。呈現分群時，用顏色區分各群。 |

## 《ML Visuals》小圖示

小圖示依 dair.ai《ML Visuals》重繪，採用低飽和配色。各檔的 `desc` 記錄原始投影片頁碼。依實際資料維度調整格數、層數與標籤。匯出前依 [SVG 規格](svg.md)轉成可編輯元件。

### 立體特徵圖

- [立體卷積核](../assets/ml-visuals-icons/kernel-cube.svg)、[立體特徵圖](../assets/ml-visuals-icons/feature-slab.svg)、[通道長條](../assets/ml-visuals-icons/channel-bar.svg)、[特徵立方體](../assets/ml-visuals-icons/feature-volume.svg)、[特徵單元](../assets/ml-visuals-icons/feature-cell.svg)、[特徵長柱](../assets/ml-visuals-icons/feature-rod.svg)
- [薄片特徵圖](../assets/ml-visuals-icons/feature-strip.svg)、[相鄰潛在向量](../assets/ml-visuals-icons/paired-latents.svg)、[多通道特徵堆疊](../assets/ml-visuals-icons/activation-stack.svg)、[卷積核投影](../assets/ml-visuals-icons/kernel-projection.svg)、[兩階段卷積投影](../assets/ml-visuals-icons/separable-convolution.svg)、[解碼器特徵尺寸](../assets/ml-visuals-icons/decoder-scales.svg)

### 卷積與池化

- [3 × 3 卷積核](../assets/ml-visuals-icons/kernel-3x3.svg)、[卷積核權重](../assets/ml-visuals-icons/kernel-weights.svg)、[5 × 5 矩陣](../assets/ml-visuals-icons/matrix-5x5.svg)、[多通道矩陣](../assets/ml-visuals-icons/feature-grids.svg)、[括號矩陣](../assets/ml-visuals-icons/bracket-matrix.svg)、[卷積視窗](../assets/ml-visuals-icons/window-3x3.svg)
- [卷積視窗投影](../assets/ml-visuals-icons/sliding-window.svg)、[卷積取樣範圍](../assets/ml-visuals-icons/kernel-neighborhood.svg)、[稀疏取樣矩陣](../assets/ml-visuals-icons/sparse-grid.svg)、[擴展取樣範圍](../assets/ml-visuals-icons/expanded-field.svg)、[特徵響應帶](../assets/ml-visuals-icons/response-bands.svg)、[池化輸入](../assets/ml-visuals-icons/pooling-input.svg)
- [最大池化輸出](../assets/ml-visuals-icons/pooling-output.svg)、[最大池化視窗](../assets/ml-visuals-icons/max-pooling-window.svg)

### 資料與向量

- [七格圓角向量](../assets/ml-visuals-icons/vector-round.svg)、[五格向量](../assets/ml-visuals-icons/vector-square.svg)、[平面特徵圖](../assets/ml-visuals-icons/feature-plane.svg)、[重疊特徵圖](../assets/ml-visuals-icons/overlaid-features.svg)、[特徵圖堆疊](../assets/ml-visuals-icons/feature-stack.svg)、[影像批次](../assets/ml-visuals-icons/image-stack.svg)
- [資料集切分](../assets/ml-visuals-icons/dataset-split.svg)、[精確率與召回率區域](../assets/ml-visuals-icons/precision-recall.svg)

### 神經網路

- [神經元](../assets/ml-visuals-icons/neuron.svg)、[隱藏層](../assets/ml-visuals-icons/hidden-layer.svg)、[輸入層](../assets/ml-visuals-icons/input-layer.svg)、[單一神經元](../assets/ml-visuals-icons/basic-neuron.svg)、[多輸入神經元](../assets/ml-visuals-icons/fan-in.svg)、[全連接層](../assets/ml-visuals-icons/dense-pair.svg)
- [隱藏層與輸出](../assets/ml-visuals-icons/hidden-output.svg)、[神經元丟棄](../assets/ml-visuals-icons/dropout.svg)、[跨層連線](../assets/ml-visuals-icons/skip-connection.svg)、[密集連線](../assets/ml-visuals-icons/dense-connections.svg)

### 運算符號

- [加總](../assets/ml-visuals-icons/op-sum.svg)、[點積](../assets/ml-visuals-icons/op-dot.svg)、[乘法](../assets/ml-visuals-icons/op-multiply.svg)、[加法](../assets/ml-visuals-icons/op-add.svg)、[位置編碼](../assets/ml-visuals-icons/positional-encoding.svg)、[運算方向](../assets/ml-visuals-icons/chevron.svg)
- [轉換箭頭](../assets/ml-visuals-icons/striped-arrow.svg)

### 圖層與模組

- [圓角模組](../assets/ml-visuals-icons/capsule.svg)、[Softmax](../assets/ml-visuals-icons/softmax.svg)、[卷積運算](../assets/ml-visuals-icons/convolve.svg)、[銳化](../assets/ml-visuals-icons/sharpen.svg)、[分詞](../assets/ml-visuals-icons/tokenize.svg)、[線性層](../assets/ml-visuals-icons/linear.svg)
- [相加與正規化](../assets/ml-visuals-icons/add-norm.svg)、[前饋網路](../assets/ml-visuals-icons/feed-forward.svg)、[多頭注意力](../assets/ml-visuals-icons/attention.svg)、[遮罩多頭注意力](../assets/ml-visuals-icons/masked-attention.svg)、[輸入嵌入](../assets/ml-visuals-icons/input-embedding.svg)、[輸出嵌入](../assets/ml-visuals-icons/output-embedding.svg)
- [編碼器](../assets/ml-visuals-icons/encoder.svg)、[解碼器](../assets/ml-visuals-icons/decoder.svg)、[梯形解碼器](../assets/ml-visuals-icons/decoder-wedge.svg)、[卷積層](../assets/ml-visuals-icons/conv-layer.svg)、[最大池化層](../assets/ml-visuals-icons/max-pool.svg)、[平均池化層](../assets/ml-visuals-icons/avg-pool.svg)
- [全連接層標籤](../assets/ml-visuals-icons/fc.svg)、[Inception 模組](../assets/ml-visuals-icons/inception.svg)、[轉置卷積層](../assets/ml-visuals-icons/transpose-conv.svg)
