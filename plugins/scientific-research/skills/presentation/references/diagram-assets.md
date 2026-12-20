# SVG assets for method diagrams

Follow the [method diagram guidelines](method-diagrams.md) to choose the relationships and layout first. Use the corresponding data icons below. Select model architecture templates and operation icons as needed. Edit copies in the project. Follow the user's slide template or, if none is specified, the [paper template](../assets/paper-template.pptx).

Apply the [method diagram palette](diagram-colors.md) to copies of templates and icons. Preserve the original samples and data encodings.

## Model architecture templates

| Template | Structures to illustrate | Source |
|---|---|---|
| [Transformer](../assets/model-architectures/01-transformer.svg) | Side-by-side encoder and decoder, repeated layers, cross-attention | Vaswani et al., Fig. 1 |
| [U-Net](../assets/model-architectures/02-unet.svg) | Multiscale feature maps, symmetric downsampling and upsampling, skip connections at matching scales | User-provided reference figure |
| [GAN](../assets/model-architectures/04-gan.svg) | Generator, real and generated samples, shared discriminator | User-provided reference figure |
| [DiT](../assets/model-architectures/07-dit.svg) | Backbone with a close-up, comparison of conditioning methods | Peebles and Xie, Fig. 3 |
| [CLIP](../assets/model-architectures/08-clip.svg) | Dual encoders, similarity matrix, pretraining and inference | Radford et al., Fig. 1 |
| [I-JEPA](../assets/model-architectures/09-ijepa.svg) | Visible patches, predictor, target encoder, corresponding positions | Assran et al., Fig. 3 |
| [LSTM](../assets/model-architectures/10-lstm.svg) | Unrolling over time, state propagation, operations within a single time step | User-provided reference figure |
| [MAE](../assets/model-architectures/12-mae.svg) | Masking, visible regions, position restoration, reconstruction | Official code |
| [ELECTRA](../assets/model-architectures/13-electra.svg) | Aligned sequences showing which elements change or stay the same after sampling | Official code |
| [SAM 2](../assets/model-architectures/14-sam2.svg) | Video prompts, per-frame masks, memory reads and writes | Official code |
| [DINO](../assets/model-architectures/15-dino.svg) | Pairing multiple views, directions of gradient flow and weight updates | Official code |
| [MLP-Mixer](../assets/model-architectures/16-mlp-mixer.svg) | Close-up, axes of matrix operations, residual branches | Official code |
| [Swin Transformer](../assets/model-architectures/17-swin-transformer.svg) | Multiscale backbone, shifted windows, repeated blocks | Official code |

For templates drawn from code, SVG comments identify the implementation version. Exclude architectures already in this collection when choosing blind test cases.

## Data icons

Select editable components in the [reuse order](svg.md#reuse-svg-components). For crops, masks, augmentations, and predictions of the same sample, reuse the original image and change only the parts affected by the operation.

| Icon | How to use it |
|---|---|
| Image ([sitting dog](../assets/data-icons/image.svg), [standing dog](../assets/data-icons/image-standing.svg), [dog in a play bow](../assets/data-icons/image-playing.svg)) | Use the sitting dog by default. Choose a different dog for each sample when distinguishing multiple samples. Face each dog in the direction of data flow. |
| [Image with two cats](../assets/data-icons/image-cats.svg) | Show two objects in one image or distinguish cats from dogs by class. The background is transparent. The black cat and brown tabby have separate groups so you can extract either one. |
| [Text](../assets/data-icons/text.svg), [video](../assets/data-icons/video.svg) | Show a sentence or consecutive frames directly. Face the video subject in the direction of data flow. |
| [Depth map](../assets/data-icons/depth-map.svg) | Preserve the silhouette. Use lighter tones for nearby regions and darker tones for distant regions. |
| [Segmentation mask](../assets/data-icons/segmentation-mask.svg) | Preserve object positions and contours from the source image. Mark the foreground in one color. |
| [Multiview images](../assets/data-icons/multi-view.svg) | Show two views of the same scene. Compare how occlusion changes for a fixed landmark. Each view has its own group. |
| [Univariate time series](../assets/data-icons/time-series-univariate.svg), [multivariate time series](../assets/data-icons/time-series-multivariate.svg) | Give each channel its own row and align matching time points. Use an ellipsis for omitted channels. |
| [Single-track audio](../assets/data-icons/audio-single-track.svg), [multitrack audio](../assets/data-icons/audio-multitrack.svg) | Use evenly spaced bars for amplitude. Group each track separately for independent editing. |
| [Tabular data](../assets/data-icons/tabular.svg), [graph](../assets/data-icons/graph.svg) | Adapt the columns and rows or nodes and edges to the research. |
| [Point cloud](../assets/data-icons/point-cloud.svg), [clustered point cloud](../assets/data-icons/point-cloud-clustered.svg) | Use a single color for raw points and distinct colors to show clusters. |

## Operation and module icons

Unless otherwise credited, these icons are redrawings of dair.ai's *ML Visuals*. Each file's `desc` gives the original slide number. Adapt cell counts, layer counts, and labels to the actual data dimensions. Convert icons to editable components before export following the [SVG specification](svg.md).

### 3D feature maps

- [3D convolution kernel](../assets/ml-visuals-icons/kernel-cube.svg), [feature slab](../assets/ml-visuals-icons/feature-slab.svg), [channel bar](../assets/ml-visuals-icons/channel-bar.svg), [feature volume](../assets/ml-visuals-icons/feature-volume.svg), [feature cell](../assets/ml-visuals-icons/feature-cell.svg), [feature rod](../assets/ml-visuals-icons/feature-rod.svg)
- [Feature strip](../assets/ml-visuals-icons/feature-strip.svg), [adjacent latent vectors](../assets/ml-visuals-icons/paired-latents.svg), [multichannel activation stack](../assets/ml-visuals-icons/activation-stack.svg), [kernel projection](../assets/ml-visuals-icons/kernel-projection.svg), [two-stage convolution projection](../assets/ml-visuals-icons/separable-convolution.svg), [decoder feature sizes](../assets/ml-visuals-icons/decoder-scales.svg)

### Convolution and pooling

- [3 × 3 kernel](../assets/ml-visuals-icons/kernel-3x3.svg), [kernel weights](../assets/ml-visuals-icons/kernel-weights.svg), [5 × 5 matrix](../assets/ml-visuals-icons/matrix-5x5.svg), [multichannel matrix](../assets/ml-visuals-icons/feature-grids.svg), [bracketed matrix](../assets/ml-visuals-icons/bracket-matrix.svg), [convolution window](../assets/ml-visuals-icons/window-3x3.svg)
- [Sliding window projection](../assets/ml-visuals-icons/sliding-window.svg), [kernel neighborhood](../assets/ml-visuals-icons/kernel-neighborhood.svg), [sparse sampling grid](../assets/ml-visuals-icons/sparse-grid.svg), [expanded sampling region](../assets/ml-visuals-icons/expanded-field.svg), [feature response bands](../assets/ml-visuals-icons/response-bands.svg)
- For the [max pooling window](../assets/ml-visuals-icons/max-pooling-window.svg), extract the `pool-input` and `pool-output` groups for the input and output, respectively.

### Data and vectors

- [Seven-cell rounded vector](../assets/ml-visuals-icons/vector-round.svg), [five-cell vector](../assets/ml-visuals-icons/vector-square.svg), [feature plane](../assets/ml-visuals-icons/feature-plane.svg), [overlaid feature maps](../assets/ml-visuals-icons/overlaid-features.svg), [feature map stack](../assets/ml-visuals-icons/feature-stack.svg), [image batch](../assets/ml-visuals-icons/image-stack.svg)
- [Dataset split](../assets/ml-visuals-icons/dataset-split.svg), [precision and recall regions](../assets/ml-visuals-icons/precision-recall.svg)

### Neural networks

- The [MLP](../assets/ml-visuals-icons/mlp.svg) illustrates multiple fully connected layers based on a user-provided reference figure.
- [Neuron](../assets/ml-visuals-icons/neuron.svg), [hidden layer](../assets/ml-visuals-icons/hidden-layer.svg), [input layer](../assets/ml-visuals-icons/input-layer.svg), [single neuron](../assets/ml-visuals-icons/basic-neuron.svg), [neuron with multiple inputs](../assets/ml-visuals-icons/fan-in.svg), [fully connected layer](../assets/ml-visuals-icons/dense-pair.svg)
- [Hidden layer and output](../assets/ml-visuals-icons/hidden-output.svg), [dropout](../assets/ml-visuals-icons/dropout.svg), [skip connection](../assets/ml-visuals-icons/skip-connection.svg), [dense connections](../assets/ml-visuals-icons/dense-connections.svg)

### Operators

- [Summation](../assets/ml-visuals-icons/op-sum.svg), [dot product](../assets/ml-visuals-icons/op-dot.svg), [multiplication](../assets/ml-visuals-icons/op-multiply.svg), [addition](../assets/ml-visuals-icons/op-add.svg), [positional encoding](../assets/ml-visuals-icons/positional-encoding.svg)

### Layers and modules

- The [generic module](../assets/ml-visuals-icons/module.svg) provides separate groups for rectangular, rounded, and pill shapes. Extract one group and change its label. Keep the same shape and colors for each role.
- The [wedge-shaped decoder](../assets/ml-visuals-icons/decoder-wedge.svg) uses changes in width to show data expansion.
