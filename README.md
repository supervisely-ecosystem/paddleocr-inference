<div align="center" markdown>
<img src="https://raw.githubusercontent.com/supervisely-ecosystem/paddleocr-inference/v1.0.1/media/poster.png" alt="PaddleOCR Inference" />

# PaddleOCR Inference

<p align="center">
  <a href="#overview">Overview</a> •
  <a href="#models">Models</a> •
  <a href="#how-to-run">How to Run</a> •
  <a href="#settings">Settings</a> •
  <a href="#troubleshooting">Troubleshooting</a> •
  <a href="#results">Results</a> •
  <a href="#license-and-acknowledgements">License and Acknowledgements</a>
</p>

[![](https://img.shields.io/badge/supervisely-ecosystem-brightgreen)](https://ecosystem.supervisely.com/apps/supervisely-ecosystem/paddleocr-inference)
[![](https://img.shields.io/badge/slack-chat-green.svg?logo=slack)](https://supervisely.com/slack)
![GitHub release (latest SemVer)](https://img.shields.io/github/v/release/supervisely-ecosystem/paddleocr-inference)
[![views](https://app.supervisely.com/img/badges/views/supervisely-ecosystem/paddleocr-inference.png)](https://supervisely.com)
[![runs](https://app.supervisely.com/img/badges/runs/supervisely-ecosystem/paddleocr-inference.png)](https://supervisely.com)

</div>

## Overview

Detect and read text in photos, signs, packaging and documents with [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR). Serve a model once, then connect **Predict App** or **Apply NN to Images Project** to turn its predictions into editable Supervisely labels.

- **Local inference:** runs fully offline; all models are included in the image. Image processing and model weights stay inside the app container on your agent. Every model is bundled in the Docker image; runtime model downloads and source checks are disabled. The app communicates with your Supervisely instance, with no external OCR service.
- **GPU serving:** NVIDIA GPU agent required. The image includes PaddlePaddle 3.2.1 with CUDA 12.9, supporting RTX 30, 40 and 50 series, including RTX 5090 / Blackwell. Use a driver compatible with CUDA 12.9 and NVIDIA Container Toolkit. Tested on an RTX 5090 32 GB; the offline model matrix ran on an RTX 3060 12 GB.
- **Output:** rectangles of class `text`, with string tag `ocr` and numeric tag `ocr_score` (0–1). Rectangles enclose the detected text quadrilaterals; rotated polygons are not exported. A rectangle can contain a whole line, not necessarily one word. Predict App may append `_nn` to names when merging with existing metadata.
- **Minimum instance:** Supervisely 6.18.3. GPU memory grows with image resolution; allow several GB free and reduce the detection side limit if you run out of memory.

The [bundled model inventory](media/OFFLINE-MODELS.md) lists every loadable model directory, required file size and checksum, including embedded dictionaries and disabled optional models.

## Models

Choose a row in **Pretrained models**. Each language row combines the PP-OCRv6 medium detector with a language-specific PP-OCRv5 recogniser; language is a model choice, not a separate inference setting.

| Model | Detector | Recogniser / script |
|---|---|---|
| **PP-OCRv6 medium** (default) | v6 medium | v6 medium: Chinese, English, Japanese |
| PP-OCRv6 small | v6 small | v6 small: Chinese, English, Japanese |
| PP-OCRv6 tiny | v6 tiny | v6 tiny: Chinese, English, Japanese |
| PP-OCRv5 server | v5 server | v5 server: Chinese, English, Japanese |
| PP-OCRv6 medium + Latin | v6 medium | `latin_PP-OCRv5_mobile_rec` |
| PP-OCRv6 medium + Cyrillic | v6 medium | `cyrillic_PP-OCRv5_mobile_rec` |
| PP-OCRv6 medium + East Slavic | v6 medium | `eslav_PP-OCRv5_mobile_rec` |
| PP-OCRv6 medium + Greek | v6 medium | `el_PP-OCRv5_mobile_rec` |
| PP-OCRv6 medium + Korean | v6 medium | `korean_PP-OCRv5_mobile_rec` |
| PP-OCRv6 medium + Arabic | v6 medium | `arabic_PP-OCRv5_mobile_rec` |
| PP-OCRv6 medium + Devanagari | v6 medium | `devanagari_PP-OCRv5_mobile_rec` |
| PP-OCRv6 medium + Thai | v6 medium | `th_PP-OCRv5_mobile_rec` |

Use a script-specific recogniser for text outside the default model's scripts. The Latin model also covers Latin alphabets beyond English. This app does not extract document layout, table structure or searchable PDFs. Check uncertain text before using it as ground truth.

## How to Run

The screenshots below show the real dev UI with three public TextOCR photos. The same steps apply on your instance. Use an image project that contains photos you want to read; predictions are written to a separate project in this example.

### 1. Launch the serving app

Open **Ecosystem**, find **PaddleOCR Inference**, and click **Run application** (or **Serve** from a project's Neural Networks menu). In the launch form choose your connected NVIDIA GPU agent, keep the current release, and click **Run**. Wait for the app page to open. Starting the container alone does not load a model.

![Ecosystem launch form and GPU agent selection](https://raw.githubusercontent.com/supervisely-ecosystem/paddleocr-inference/v1.0.2/media/guide-launch.png)

### 2. Choose a model and language

In **Pretrained models**, click the radio button beside a row. Start with **PP-OCRv6 medium** for Chinese, English or Japanese photos. **Small** and **tiny** trade model capacity for lighter inference; **v5 server** provides the previous server pipeline for comparison. For another script, choose the row bearing its name. For example, **PP-OCRv6 medium + Latin** uses a Latin recogniser and **+ Greek** uses a Greek recogniser. Language is part of the selected model row; there is no separate language dropdown.

![Pretrained model table with PP-OCRv5 server selected](https://raw.githubusercontent.com/supervisely-ecosystem/paddleocr-inference/v1.0.2/media/guide-model.png)

![Latin recogniser selected in the serving form](https://raw.githubusercontent.com/supervisely-ecosystem/paddleocr-inference/v1.0.2/media/guide-language.png)

### 3. Serve on the GPU

Under **Serve Model**, select the NVIDIA device (`cuda:0` for the first GPU) and click **Serve**. Wait for **Model has been successfully loaded**. The app is then available to other apps in the same team. Keep this session running while predicting; the confirmation and **Stop and choose another model** button distinguish a served model from an app that has merely started.

![Model successfully served on an RTX 5090](https://raw.githubusercontent.com/supervisely-ecosystem/paddleocr-inference/v1.0.2/media/guide-served.png)

### 4. Connect Predict App

Open **Predict App** for images. Select the team, workspace and source project/dataset, then confirm **Input data**. In **Model**, use **Connect**, select your running PaddleOCR session, and connect. Confirm that the reported model is the row you served. If your input has existing labels, choose whether to process all images or only images without labels.

![Predict App input project and deployed PaddleOCR session](https://raw.githubusercontent.com/supervisely-ecosystem/paddleocr-inference/v1.0.2/media/guide-predict-input.png)

### 5. Choose labels, settings and the destination

In Predict App, select class **text**. Keep the OCR tags so that recognised strings and confidence scores reach the output. Open the inference settings editor: leave the defaults for an initial photo test, or use the settings below for long pages and tight crops. Choose **Create New Project**, enter a descriptive output name, then run prediction. Wait for the completion message and follow the output-project link.

![Predict App inference settings and output project options](https://raw.githubusercontent.com/supervisely-ecosystem/paddleocr-inference/v1.0.2/media/guide-predict-settings.png)

![Predict App completed and linked its output project](https://raw.githubusercontent.com/supervisely-ecosystem/paddleocr-inference/v1.0.2/media/guide-predict-result.png)

### 6. Apply the same model to a project or dataset

Alternatively, launch **Apply NN to Images Project** from your image project/dataset's **Neural Networks** menu. Confirm the input, select the running PaddleOCR model, and click **Connect**. The connection panel reports the app and available classes. Select **text**, retain `ocr` and `ocr_score`, and open **Inference settings** to adjust the same options as Predict App. Confirm the settings, choose the output location, and click **Apply model to images**. Wait for the finished state before opening the output link.

![Apply NN connected to PaddleOCR for the public photo project](https://raw.githubusercontent.com/supervisely-ecosystem/paddleocr-inference/v1.0.2/media/guide-apply-connect.png)

![Apply NN settings, output options and finished result](https://raw.githubusercontent.com/supervisely-ecosystem/paddleocr-inference/v1.0.2/media/guide-apply-result.png)

### 7. Inspect text and confidence in the labeling tool

Open the output project, choose an image and enter the labeling tool. Each prediction is a rectangle of class **text**. Select a rectangle in the canvas or object list, then inspect its **ocr** string and **ocr_score** number in the object tags. Correct misread text or the box as needed. A high score is not a guarantee of correct spelling. Existing metadata can cause Predict App to append `_nn` to names; inspect the corresponding merged tags.

![Text rectangles and OCR tags in the labeling tool](https://raw.githubusercontent.com/supervisely-ecosystem/paddleocr-inference/v1.0.2/media/guide-labels.png)

![Selected text object with recognised string and confidence](https://raw.githubusercontent.com/supervisely-ecosystem/paddleocr-inference/v1.0.2/media/guide-tags.png)

### 8. Stop the serving session

When all consuming apps have finished, click the square **Stop** control beside the status in the PaddleOCR session header, or stop the session from **Tasks & Apps → Apps**. To switch models within a running serving app, use **Stop and choose another model**, select the new row/device, and serve again before reconnecting a prediction app.

![Serving session header with the square Stop control](https://raw.githubusercontent.com/supervisely-ecosystem/paddleocr-inference/v1.0.2/media/guide-stop.png)

## Settings

Set these in the consuming app's inference settings editor.

| Setting | Default | Meaning |
|---|---|---|
| `min_score` | `0.0` | Drop text with a lower recognition score. |
| `det_limit_side_len` | `null` | Detection resize limit in pixels. `null` uses the model default. For long pages, try 2000–4000 with `det_limit_type: max`; larger sizes use more memory. |
| `det_limit_type` | `null` | `min` or `max`: which image side the resize limit applies to. |
| `det_thresh` | `null` | Detector pixel threshold; `null` uses the model default. |
| `det_box_thresh` | `null` | Detector box threshold. |
| `det_unclip_ratio` | `null` | Expansion of detected text boxes. |
| `tight_crop_mode` | `true` | Pad short line crops before detection; if no text box is found, recognise the entire crop as one line. |
| `tight_crop_max_height` | `200` | Maximum image height, in pixels, for tight-crop handling. |

For a long document, a larger detection side limit preserves smaller letters but needs more GPU memory; try 2000 before 4000, and compare the result. The app reads text regions and does not reconstruct the page layout. For a short crop containing one line, keep `tight_crop_mode` enabled; whole-line fallback is intended for that case, not a full page. Tight crops still need readable pixels: padding cannot restore blurred or missing characters.

An image that raises a processing error produces no labels and a warning; it does not abort the rest of the batch. Document orientation classification, unwarping and text-line orientation classification are disabled.

## Troubleshooting

- **No labels after quickly switching images in the labeling tool:** during testing, the viewer once displayed an empty canvas even though annotations were stored. Reload the labeling page and reopen the image before rerunning inference.

## Results

The examples below use public TextOCR photos only. Boxes and strings are the app's predictions, not hand-corrected ground truth. These three examples illustrate the output; they are not an accuracy benchmark.

**Road sign — 7 text rectangles**

![Road-sign OCR result](https://raw.githubusercontent.com/supervisely-ecosystem/paddleocr-inference/v1.0.1/media/result-sign.png)

Photo: [The Local People Photo Archive, “Road sign Atrium”](https://www.flickr.com/photos/thelocalpeople/5104728779), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). TextOCR image `0363a663db0f0bc2`.

**Arcade screen — 13 text rectangles**

![Arcade-screen OCR result](https://raw.githubusercontent.com/supervisely-ecosystem/paddleocr-inference/v1.0.1/media/result-arcade.png)

Photo: [Frédéric BISSON, “Ninja Assault sur Sony PlayStation 2”](https://www.flickr.com/photos/zigazou76/16943736896), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). TextOCR image `dd3360f54a347a30`.

**Bus terminal — 11 text rectangles**

![Bus-terminal OCR result](https://raw.githubusercontent.com/supervisely-ecosystem/paddleocr-inference/v1.0.1/media/result-bus.png)

Photo: [Toshihiro Gamo, “新宿駅新南口JRハイウェイバスターミナル”](https://www.flickr.com/photos/dakiny/5050150451), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). TextOCR image `dfa67f40988e73b5`.

These runs used **PP-OCRv6 medium + Latin** on an RTX 5090 with the default inference settings. Latin recognition does not read the Japanese text in the bus-terminal photo; use the default v6 recogniser for Japanese. Both Predict App and Apply NN produced the same 31 rectangles, OCR strings and scores. The photos are resized by the labeling viewer and include predicted boxes and text overlays.

## License and Acknowledgements

App code: [Apache-2.0](LICENSE). PaddleOCR code and the bundled PaddlePaddle model weights are [Apache-2.0](https://github.com/PaddlePaddle/PaddleOCR/blob/main/LICENSE). See the [weight licence and source list](media/MODEL-LICENSES.md) for all 16 detector/recogniser checkpoints. This does not change the licences of input photos or third-party dependencies.

Thanks to the [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) and [PaddlePaddle](https://github.com/PaddlePaddle/Paddle) teams, and the [TextOCR](https://textvqa.org/textocr/) authors. Example photographs come from Flickr through OpenImages/TextOCR and are **CC BY 2.0**; individual credits and source links are in Results. OCR overlays were added by this app. TextOCR annotations are CC BY 4.0; the displayed boxes are model predictions.
