<div align="center" markdown>
<img src="https://raw.githubusercontent.com/supervisely-ecosystem/serve-paddleocr/master/media/poster.png" alt="Serve PaddleOCR" />

# Serve PaddleOCR

<p align="center">
  <a href="#overview">Overview</a> •
  <a href="#requirements">Requirements</a> •
  <a href="#models-and-languages">Models and Languages</a> •
  <a href="#how-to-run">How to Run</a> •
  <a href="#how-to-use">How to Use</a> •
  <a href="#settings">Settings</a> •
  <a href="#examples">Examples</a> •
  <a href="#license-and-acknowledgements">License and Acknowledgements</a>
</p>

[![](https://img.shields.io/badge/supervisely-ecosystem-brightgreen)](https://ecosystem.supervisely.com/apps/supervisely-ecosystem/serve-paddleocr)
[![](https://img.shields.io/badge/slack-chat-green.svg?logo=slack)](https://supervisely.com/slack)
![GitHub release (latest SemVer)](https://img.shields.io/github/v/release/supervisely-ecosystem/serve-paddleocr)
[![views](https://app.supervisely.com/img/badges/views/supervisely-ecosystem/serve-paddleocr.png)](https://supervisely.com)
[![runs](https://app.supervisely.com/img/badges/runs/supervisely-ecosystem/serve-paddleocr.png)](https://supervisely.com)

</div>

## Overview

Serve PaddleOCR deploys [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) (PP-OCRv6 and multilingual PP-OCRv5) as a model on your GPU agent. It finds the text in an image and reads it. Every piece of text becomes a rectangle of class `text`, with the text in the `ocr` tag and the recognition confidence (0 to 1) in the `ocr_score` tag. Use it from the labeling tool, on whole projects, or from your own Python code.

## Requirements

- An agent with an NVIDIA GPU. The app does not run on CPU.
- An NVIDIA driver that supports CUDA 12.9 (Linux driver 575.51.03 or newer) and the NVIDIA Container Toolkit on the agent's machine.
- Nothing else: the app runs offline, and all models are included in the image. It downloads nothing and sends images nowhere but your Supervisely instance.

## Models and Languages

Pick one row when you serve the app. A language row pairs the PP-OCRv6 medium text detector with a PP-OCRv5 recogniser for that script.

| Model | What it is | Reads |
|---|---|---|
| **PP-OCRv6 medium** (default) | PP-OCRv6 medium text detector and recogniser | Chinese, English, Japanese |
| PP-OCRv6 small | PP-OCRv6 small text detector and recogniser | Chinese, English, Japanese |
| PP-OCRv6 tiny | PP-OCRv6 tiny text detector and recogniser | Chinese, English, Japanese |
| PP-OCRv5 server | PP-OCRv5 server text detector and recogniser | Chinese, English, Japanese |
| PP-OCRv6 medium + Latin | PP-OCRv6 medium detector, PP-OCRv5 Latin recogniser | Latin-script languages (French, German, Spanish, Polish and others) |
| PP-OCRv6 medium + Cyrillic | PP-OCRv6 medium detector, PP-OCRv5 Cyrillic recogniser | Cyrillic-script languages |
| PP-OCRv6 medium + East Slavic | PP-OCRv6 medium detector, PP-OCRv5 East Slavic recogniser | Russian, Ukrainian, Belarusian |
| PP-OCRv6 medium + Greek | PP-OCRv6 medium detector, PP-OCRv5 Greek recogniser | Greek |
| PP-OCRv6 medium + Korean | PP-OCRv6 medium detector, PP-OCRv5 Korean recogniser | Korean |
| PP-OCRv6 medium + Arabic | PP-OCRv6 medium detector, PP-OCRv5 Arabic recogniser | Arabic-script languages |
| PP-OCRv6 medium + Devanagari | PP-OCRv6 medium detector, PP-OCRv5 Devanagari recogniser | Hindi, Marathi, Nepali and other Devanagari-script languages |
| PP-OCRv6 medium + Thai | PP-OCRv6 medium detector, PP-OCRv5 Thai recogniser | Thai |

For English text, the default model is the place to start. For other European languages with accents (é, ü, ł, ñ), choose **+ Latin**. A session serves one row; to read scripts from two rows, serve two sessions.

## How to Run

**Step 1.** Open **Ecosystem**, find **Serve PaddleOCR** and click **Run application**. Choose an agent with an NVIDIA GPU and click **Run**.

![Launch the app on a GPU agent](https://raw.githubusercontent.com/supervisely-ecosystem/serve-paddleocr/master/media/guide-launch.png)

**Step 2.** In **Pretrained models**, select a model row, then the GPU (`cuda:0` is the first one), and click **Serve**.

![Choose a model and serve it](https://raw.githubusercontent.com/supervisely-ecosystem/serve-paddleocr/master/media/guide-model.png)

**Step 3.** Wait for **Model has been successfully loaded**. The model is now available to every app and script in the team. Keep the session running while you use it, and stop it from **Tasks & Apps** when you are done.

![The served model](https://raw.githubusercontent.com/supervisely-ecosystem/serve-paddleocr/master/media/guide-served.png)

## How to Use

### In the labeling tool: NN Image Labeling

Open an image in the labeling tool, run **[NN Image Labeling](https://ecosystem.supervisely.com/apps/nn-image-labeling/annotation-tool)** from the **Apps** panel, select your Serve PaddleOCR session and click **Connect**. In **Classes** and **Tags**, click **Select all** so the `text` class and the `ocr` and `ocr_score` tags are kept. Click **Apply model to image** (Ctrl+M) to read the whole image. To read only part of it, select an object (for example a rectangle drawn around the area) and apply the model: it reads only inside that object's bounding box.

![NN Image Labeling in the labeling tool](https://raw.githubusercontent.com/supervisely-ecosystem/serve-paddleocr/master/media/guide-nn-image-labeling.png)

### On a project or dataset: Apply NN to Images Project

Run **[Apply NN to Images Project](https://ecosystem.supervisely.com/apps/nn-image-labeling/project-dataset)** from the project's or dataset's context menu (**Neural Networks**). Select the input, then the Serve PaddleOCR session, and click **Connect**. Keep the class `text` and the tags (**Select all**), adjust the inference settings if needed, and click **Apply model to input data**. The result is written to a new project, or to the source project with **Continue**.

![Apply NN to Images Project](https://raw.githubusercontent.com/supervisely-ecosystem/serve-paddleocr/master/media/guide-apply-nn.png)

### On a project or dataset: Predict App

Run **[Predict App](https://ecosystem.supervisely.com/apps/apply-nn)** from the project's or dataset's context menu (**Neural Networks**). Select the input, pick the Serve PaddleOCR session under **Connect**, tick the class `text` and check the inference settings (**Preview** shows the result on a random image). Under **Result**, choose **Create New Project** and type its name, or **Update source project**, then click **Run**.

![Predict App](https://raw.githubusercontent.com/supervisely-ecosystem/serve-paddleocr/master/media/guide-predict-app.png)

### From Python: the inference API

Connect to the running session by its task id and call `predict`. Inference settings go in as keyword arguments.

```python
import supervisely as sly

api = sly.Api.from_env()
model = api.nn.connect(task_id=12345)  # the Serve PaddleOCR session

predictions = model.predict(image_id=67890, min_score=0.5)
for label in predictions[0].annotation.labels:
    text = label.tags.get("ocr").value
    score = label.tags.get("ocr_score").value
    print(label.geometry.to_bbox().to_json()["points"]["exterior"], text, score)
```

`predict` returns a list with one `Prediction` per image; its `annotation` is a regular Supervisely annotation. For the road-sign photo in the examples below it prints:

![The Python API example and its output](https://raw.githubusercontent.com/supervisely-ecosystem/serve-paddleocr/master/media/guide-python-api.png)

`model.predict` also takes `input=` (a local image path or a NumPy array), `dataset_id=` or `project_id=`.

### The result

Each text region is a rectangle of class **text** with two tags: **ocr** holds the recognised text and **ocr_score** the confidence. Check and correct them in the labeling tool like any other label. A rectangle usually holds one line of text, not always one word.

![Text labels and their tags in the labeling tool](https://raw.githubusercontent.com/supervisely-ecosystem/serve-paddleocr/master/media/guide-labels.png)

## Settings

Change these in the inference settings of the app that uses the model (NN Image Labeling, Apply NN, Predict App) or as keyword arguments of `predict`.

| Setting | Default | What it does |
|---|---|---|
| `min_score` | `0.0` | Drop text read with a lower confidence. |
| `det_limit_side_len` | `null` | Resize the image for text detection so its side is this many pixels (`null`: the model's default). |
| `det_limit_type` | `null` | Which side `det_limit_side_len` applies to: `max` (the longer side) or `min` (the shorter side). |
| `det_thresh` | `null` | Pixel threshold of the text detector (`null`: 0.3). Lower finds fainter text. |
| `det_box_thresh` | `null` | Box threshold of the text detector (`null`: 0.6). Lower keeps more uncertain boxes. |
| `det_unclip_ratio` | `null` | How much a detected box is enlarged (`null`: 1.5). |
| `tight_crop_mode` | `false` | For images that are one tightly cropped line of text. |
| `tight_crop_max_height` | `200` | With `tight_crop_mode` on, only images this tall (pixels) or less are treated as one line; `0` turns it off. |

**Long documents and receipts.** The detector resizes the image first, so the small letters of a tall receipt or a full page can get lost. Set `det_limit_type: max` and `det_limit_side_len` to 2000, or up to 4000 for very long pages. A larger size uses more GPU memory and time.

**Tight crops.** An image that is only a line of text, such as a serial number, a VIN or a licence plate cut out tightly, can leave the detector no margin to find it. Turn on `tight_crop_mode`: the app pads such an image before detection and, if it still finds nothing, reads the whole image as one line. Leave it off for photos and pages. The app returns the text it reads; it does not check whether that text is a valid VIN or serial number.

**Choosing a model.** Start with the default **PP-OCRv6 medium**, or the language row for your script. Use **small** or **tiny** when speed matters more than reading hard text.

## Examples

Predictions of the default model on public photos from [TextOCR](https://textvqa.org/textocr/) (OpenImages, CC BY 2.0), with the default settings.

![Road sign](https://raw.githubusercontent.com/supervisely-ecosystem/serve-paddleocr/master/media/example-sign.jpg)

Photo: [The Local People Photo Archive, "Road sign Atrium"](https://www.flickr.com/photos/thelocalpeople/5104728779), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/).

![Highway distance sign](https://raw.githubusercontent.com/supervisely-ecosystem/serve-paddleocr/master/media/example-billboard.jpg)

Photo: [Matthew Rutledge, "Carretera Cuota 15"](https://www.flickr.com/photos/rutlo/6072771988), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/).

![Railway station sign in Chinese and English](https://raw.githubusercontent.com/supervisely-ecosystem/serve-paddleocr/master/media/example-station.jpg)

Photo: billy1125, "九曲堂車站" (Jiuqutang Station), from [Open Images](https://storage.googleapis.com/openimages/web/index.html), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), cropped. The original Flickr page is no longer online. Boxes and text drawn over the photos are the model's output.

## License and Acknowledgements

The app's code is [Apache-2.0](LICENSE). PaddleOCR, PaddlePaddle and the bundled PP-OCR model weights are Apache-2.0; the [weight list](media/MODEL-LICENSES.md) names every checkpoint and its source. The image also contains NVIDIA's proprietary CUDA runtime libraries (CUDA, cuDNN, cuBLAS, NCCL; NVIDIA Software License Agreement), Intel's MKL-ML runtime bundled with PaddlePaddle, and open-source components under their own licences, including GPL (busybox, bash, readline, gdbm, xz), the GCC runtime (libgcc, libstdc++, libgomp, libgfortran; GPL-3.0-or-later with the GCC Runtime Library Exception), LGPL (glibc, GEOS, libquadmath, python-bidi, crc32c) and MPL-2.0 (certifi, bidict, tqdm, the CA certificate bundle). The OS packages come from Wolfi, whose package sources, the GPL ones included, are public in [wolfi-dev/os](https://github.com/wolfi-dev/os).

Thanks to the [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) and [PaddlePaddle](https://github.com/PaddlePaddle/Paddle) teams.
