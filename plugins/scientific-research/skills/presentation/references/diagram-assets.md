# 方法流程圖 SVG 資源索引

先依[方法流程圖規則](method-diagrams.md)決定要呈現的關係與構圖。資料使用下列對應的小圖示。模型架構範本與運算小圖示按需選用，在專案副本上改圖。投影片排版依使用者指定的模板，未指定時依[論文簡報模板](../assets/paper-template.pptx)。

取用範本或小圖示時，依[方法流程圖配色](diagram-colors.md)調整副本。保留原始樣本與資料編碼。

## 模型架構範本

| 範本 | 適用的結構 | 圖稿依據 |
|---|---|---|
| [Transformer](../assets/model-architectures/01-transformer.svg) | 編碼器與解碼器並列、重複層、跨注意力 | Vaswani 等人，圖 1 |
| [U-Net](../assets/model-architectures/02-unet.svg) | 多尺度特徵圖、對稱升降採樣、同層跳接 | 使用者提供的參考圖 |
| [GAN](../assets/model-architectures/04-gan.svg) | 生成器、真實與生成樣本、共用判別器 | 使用者提供的參考圖 |
| [DiT](../assets/model-architectures/07-dit.svg) | 主幹與局部放大圖、條件化方式比較 | Peebles 與 Xie，圖 3 |
| [CLIP](../assets/model-architectures/08-clip.svg) | 雙編碼器、相似度矩陣、預訓練與推論 | Radford 等人，圖 1 |
| [I-JEPA](../assets/model-architectures/09-ijepa.svg) | 可見區塊、預測器、目標編碼器與對應位置 | Assran 等人，圖 3 |
| [LSTM](../assets/model-architectures/10-lstm.svg) | 時間展開、狀態傳遞、單一時間步的內部運算 | 使用者提供的參考圖 |
| [MAE](../assets/model-architectures/12-mae.svg) | 遮罩、可見區域、位置還原與重建 | 官方程式碼 |
| [ELECTRA](../assets/model-architectures/13-electra.svg) | 對齊序列，區分取樣後改變與保留的元素 | 官方程式碼 |
| [SAM 2](../assets/model-architectures/14-sam2.svg) | 影片提示、逐影格遮罩與記憶讀寫 | 官方程式碼 |
| [DINO](../assets/model-architectures/15-dino.svg) | 多視圖配對、梯度與權重更新方向 | 官方程式碼 |
| [MLP-Mixer](../assets/model-architectures/16-mlp-mixer.svg) | 局部放大、矩陣運算方向與殘差支路 | 官方程式碼 |
| [Swin Transformer](../assets/model-architectures/17-swin-transformer.svg) | 多尺度主幹、視窗位移與重複區塊 | 官方程式碼 |

以程式碼繪製的範本在 SVG 註解標出實作版本。盲測選題時排除已收錄的架構。

## 資料小圖示

先檢查使用者指定的 SVG 與內部群組，再查專案素材，最後查下表。用[群組抽取工具](svg.md#沿用-svg-元件)保留形狀、配色和可編輯性。同一筆樣本的裁切、遮蔽、增強與預測沿用原圖，僅改動操作影響的部分。

| 小圖示 | 畫法 |
|---|---|
| 圖片（[坐姿小狗](../assets/data-icons/image.svg)、[站姿小狗](../assets/data-icons/image-standing.svg)、[邀玩姿勢小狗](../assets/data-icons/image-playing.svg)） | 預設用坐姿小狗。需要區分多筆樣本時，每筆選用不同的小狗。小狗朝向資料流方向。 |
| [圖片（雙貓）](../assets/data-icons/image-cats.svg) | 可用於同一張圖片中的兩個物件，或與小狗區分類別。背景透明。黑貓與棕色虎斑貓各自成組，可單獨取用。 |
| [文字](../assets/data-icons/text.svg)、[影片](../assets/data-icons/video.svg) | 直接呈現句子或連續影格。影片中的主體朝向資料流方向。 |
| [深度圖](../assets/data-icons/depth-map.svg) | 以同一輪廓示意深度，近處亮、遠處暗。 |
| [分割遮罩](../assets/data-icons/segmentation-mask.svg) | 保留原圖的物件位置與輪廓，以單色標出前景。 |
| [多視角影像](../assets/data-icons/multi-view.svg) | 同一場景的兩個視角。對照固定地標的遮擋變化，兩張圖各自成組。 |
| [單變量時間序列](../assets/data-icons/time-series-univariate.svg)、[多變量時間序列](../assets/data-icons/time-series-multivariate.svg) | 各 channel 分列顯示，對齊相同時間點。省略號表示未畫出的 channel。 |
| [單軌音訊](../assets/data-icons/audio-single-track.svg)、[多軌音訊](../assets/data-icons/audio-multitrack.svg) | 以等距直條表示振幅。每軌各自成組，方便單獨操作。 |
| [表格](../assets/data-icons/tabular.svg)、[圖結構](../assets/data-icons/graph.svg) | 依研究內容調整欄位與資料列，或節點與邊。 |
| [點雲](../assets/data-icons/point-cloud.svg)、[分群點雲](../assets/data-icons/point-cloud-clustered.svg) | 用單色點呈現原始點雲。呈現分群時，用顏色區分各群。 |

## 運算與模組小圖示

除另註來源外，小圖示依 dair.ai《ML Visuals》重繪，原始投影片頁碼見各檔的 `desc`。依實際資料維度調整格數、層數與標籤。匯出前依 [SVG 規格](svg.md)轉成可編輯元件。

### 立體特徵圖

- [立體卷積核](../assets/ml-visuals-icons/kernel-cube.svg)、[立體特徵圖](../assets/ml-visuals-icons/feature-slab.svg)、[通道長條](../assets/ml-visuals-icons/channel-bar.svg)、[特徵立方體](../assets/ml-visuals-icons/feature-volume.svg)、[特徵單元](../assets/ml-visuals-icons/feature-cell.svg)、[特徵長柱](../assets/ml-visuals-icons/feature-rod.svg)
- [薄片特徵圖](../assets/ml-visuals-icons/feature-strip.svg)、[相鄰潛在向量](../assets/ml-visuals-icons/paired-latents.svg)、[多通道特徵堆疊](../assets/ml-visuals-icons/activation-stack.svg)、[卷積核投影](../assets/ml-visuals-icons/kernel-projection.svg)、[兩階段卷積投影](../assets/ml-visuals-icons/separable-convolution.svg)、[解碼器特徵尺寸](../assets/ml-visuals-icons/decoder-scales.svg)

### 卷積與池化

- [3 × 3 卷積核](../assets/ml-visuals-icons/kernel-3x3.svg)、[卷積核權重](../assets/ml-visuals-icons/kernel-weights.svg)、[5 × 5 矩陣](../assets/ml-visuals-icons/matrix-5x5.svg)、[多通道矩陣](../assets/ml-visuals-icons/feature-grids.svg)、[括號矩陣](../assets/ml-visuals-icons/bracket-matrix.svg)、[卷積視窗](../assets/ml-visuals-icons/window-3x3.svg)
- [卷積視窗投影](../assets/ml-visuals-icons/sliding-window.svg)、[卷積取樣範圍](../assets/ml-visuals-icons/kernel-neighborhood.svg)、[稀疏取樣矩陣](../assets/ml-visuals-icons/sparse-grid.svg)、[擴展取樣範圍](../assets/ml-visuals-icons/expanded-field.svg)、[特徵響應帶](../assets/ml-visuals-icons/response-bands.svg)
- [最大池化視窗](../assets/ml-visuals-icons/max-pooling-window.svg) 的輸入和輸出分別取用 `pool-input` 和 `pool-output` 群組。

### 資料與向量

- [七格圓角向量](../assets/ml-visuals-icons/vector-round.svg)、[五格向量](../assets/ml-visuals-icons/vector-square.svg)、[平面特徵圖](../assets/ml-visuals-icons/feature-plane.svg)、[重疊特徵圖](../assets/ml-visuals-icons/overlaid-features.svg)、[特徵圖堆疊](../assets/ml-visuals-icons/feature-stack.svg)、[影像批次](../assets/ml-visuals-icons/image-stack.svg)
- [資料集切分](../assets/ml-visuals-icons/dataset-split.svg)、[精確率與召回率區域](../assets/ml-visuals-icons/precision-recall.svg)

### 神經網路

- [MLP](../assets/ml-visuals-icons/mlp.svg) 示範多層全連接，依使用者提供的參考圖繪製。
- [神經元](../assets/ml-visuals-icons/neuron.svg)、[隱藏層](../assets/ml-visuals-icons/hidden-layer.svg)、[輸入層](../assets/ml-visuals-icons/input-layer.svg)、[單一神經元](../assets/ml-visuals-icons/basic-neuron.svg)、[多輸入神經元](../assets/ml-visuals-icons/fan-in.svg)、[全連接層](../assets/ml-visuals-icons/dense-pair.svg)
- [隱藏層與輸出](../assets/ml-visuals-icons/hidden-output.svg)、[神經元丟棄](../assets/ml-visuals-icons/dropout.svg)、[跨層連線](../assets/ml-visuals-icons/skip-connection.svg)、[密集連線](../assets/ml-visuals-icons/dense-connections.svg)

### 運算符號

- [加總](../assets/ml-visuals-icons/op-sum.svg)、[點積](../assets/ml-visuals-icons/op-dot.svg)、[乘法](../assets/ml-visuals-icons/op-multiply.svg)、[加法](../assets/ml-visuals-icons/op-add.svg)、[位置編碼](../assets/ml-visuals-icons/positional-encoding.svg)

### 圖層與模組

- [通用模組](../assets/ml-visuals-icons/module.svg) 提供直角、圓角、膠囊三個獨立群組。取用一組並改寫標籤，同一角色沿用相同形狀與配色。
- [梯形解碼器](../assets/ml-visuals-icons/decoder-wedge.svg) 用寬度變化表示資料展開。
