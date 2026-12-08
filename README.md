<div align="center" markdown>
<img src="https://raw.githubusercontent.com/supervisely-ecosystem/paddleocr-inference/v1.0.1/media/poster.png" alt="PaddleOCR Inference" />

# PaddleOCR Inference

<p align="center">
  <a href="#overview">Overview</a> •
  <a href="#models">Models</a> •
  <a href="#how-to-run">How to Run</a> •
  <a href="#settings">Settings</a> •
  <a href="#results">Results</a> •
  <a href="#license-and-acknowledgements">Acknowledgements</a>
</p>

[![Supervisely Ecosystem](https://img.shields.io/badge/supervisely-ecosystem-brightgreen)](https://ecosystem.supervisely.com/apps/supervisely-ecosystem/paddleocr-inference)
![GitHub release](https://img.shields.io/github/v/release/supervisely-ecosystem/paddleocr-inference)

</div>

## Overview

Detect and read text in photos, signs, packaging and documents with [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR). Serve a model once, then connect **Predict App** or **Apply NN to Images Project** to turn its predictions into editable Supervisely labels.

- **Local inference:** image processing and model weights stay inside the app container on your agent. Every model is bundled in the Docker image; runtime model downloads and source checks are disabled. The app communicates with your Supervisely instance, with no external OCR service.
- **GPU serving:** NVIDIA GPU agent required. The image includes PaddlePaddle 3.2.1 with CUDA 12.9, supporting RTX 30, 40 and 50 series, including RTX 5090 / Blackwell. Use a driver compatible with CUDA 12.9 and NVIDIA Container Toolkit. Tested on an RTX 5090 32 GB; the earlier PP-OCRv6 evaluation also ran on an RTX 3060 12 GB.
- **Output:** rectangles of class `text`, with string tag `ocr` and numeric tag `ocr_score` (0–1). Rectangles enclose the detected text quadrilaterals; rotated polygons are not exported. A rectangle can contain a whole line, not necessarily one word. Predict App may append `_nn` to names when merging with existing metadata.
- **Minimum instance:** Supervisely 6.18.3. GPU memory grows with image resolution; allow several GB free and reduce the detection side limit if you run out of memory.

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

1. Open **PaddleOCR Inference** in the Ecosystem and click **Run application**. Select your GPU agent and click **Run**.
2. Select a pretrained model row and its language, check that **Device** shows your NVIDIA GPU, and press **Serve**. Wait for the loaded-model confirmation.
3. For **Predict App**, choose your image project or dataset. In model selection, connect to the running PaddleOCR session. Select class `text`, adjust inference settings, choose an output project name, and run.
4. For **Apply NN to Images Project**, launch it from an image project/dataset's **Neural Networks** menu. Connect to the deployed PaddleOCR model, select `text`, set inference options and run.
5. Open the output project in the labeling tool. Select a rectangle to inspect or correct `ocr` and `ocr_score`. Stop the serving session when finished.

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

An image that raises a processing error produces no labels and a warning; it does not abort the rest of the batch. Document orientation classification, unwarping and text-line orientation classification are disabled.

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

Thanks to the [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) and [PaddlePaddle](https://github.com/PaddlePaddle/Paddle) teams, and the [TextOCR](https://textvqa.org/textocr/) authors. Example photographs come from Flickr through OpenImages/TextOCR and are **CC BY 2.0**; individual credits and source links are below. OCR overlays were added by this app. TextOCR annotations are CC BY 4.0; the displayed boxes are model predictions.
