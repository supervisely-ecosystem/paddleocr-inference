<div align="center" markdown>

# PaddleOCR Inference

<p align="center">
  <a href="#overview">Overview</a> •
  <a href="#models">Models</a> •
  <a href="#output">Output</a> •
  <a href="#settings">Settings</a> •
  <a href="#how-to-run">How to run</a>
</p>

</div>

## Overview

Serves [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) text detection and recognition (PP-OCRv6) as a model in Supervisely. Connect it to **Predict App** or **Apply NN to Images Project** to read the text on images: every word or text line becomes a box of class `text` with the recognised string in its `ocr` tag and the recognition score in `ocr_score`, the same labels the **MMOCR Inference** app produces.

- Runs fully inside the app's container. All weights are baked into the Docker image, and the app makes no outbound calls.
- Runs on an NVIDIA GPU, RTX 30xx to RTX 50xx / Blackwell (the CUDA 12.9 runtime ships with the image). A GPU agent is required.
- Code and weights are Apache-2.0.

## Models

| Model | Detection | Recognition | Scripts |
|---|---|---|---|
| **PP-OCRv6 medium** (default) | PP-OCRv6_medium_det | PP-OCRv6_medium_rec | Chinese, English, Japanese |
| PP-OCRv6 small | PP-OCRv6_small_det | PP-OCRv6_small_rec | Chinese, English, Japanese |
| PP-OCRv6 tiny | PP-OCRv6_tiny_det | PP-OCRv6_tiny_rec | Chinese, English, Japanese |
| PP-OCRv6 medium + Latin, Cyrillic, East Slavic, Greek, Korean, Arabic, Devanagari or Thai | PP-OCRv6_medium_det | `<lang>`_PP-OCRv5_mobile_rec | that script |

Choose the language model when the text is not in Latin, Chinese or Japanese script.

## Output

| | |
|---|---|
| Class | `text` (rectangle) |
| Tag `ocr` | recognised text (string) |
| Tag `ocr_score` | recognition score, 0-1 (number); also used as the model confidence |

## Settings

| Setting | Default | What it does |
|---|---|---|
| `min_score` | 0.0 | drop words with a lower recognition score |
| `det_limit_side_len`, `det_limit_type` | model default | resize before detection; for long receipts use `det_limit_type: max` and 2000-4000 |
| `det_thresh`, `det_box_thresh`, `det_unclip_ratio` | model default | text detector thresholds |
| `tight_crop_mode` | true | images up to `tight_crop_max_height` px tall (a VIN, serial number or plate cropped to one line) are padded before detection and, if no box is found, read whole as one line |
| `tight_crop_max_height` | 200 | height limit for `tight_crop_mode` |

An image that cannot be processed returns no labels and does not stop the rest of the batch.

## How to run

1. Run the app from the Ecosystem on a GPU agent.
2. Pick a model and press **Serve**.
3. Open **Predict App** (or **Apply NN to Images Project**), connect to the session, set the settings above if needed and run it on a project or dataset.
