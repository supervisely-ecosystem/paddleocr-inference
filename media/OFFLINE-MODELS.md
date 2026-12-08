# Bundled model inventory

Every offered model row loads detector and recogniser directories under `/models`. There are 16 directories and 74 bundled files. Character dictionaries are embedded in the recognisers’ `inference.yml` / `config.json`; no external dictionary is loaded.

| Offered row | Detector directory | Recogniser directory |
|---|---|---|
| PP-OCRv6 medium | `/models/PP-OCRv6_medium_det` | `/models/PP-OCRv6_medium_rec` |
| PP-OCRv6 small | `/models/PP-OCRv6_small_det` | `/models/PP-OCRv6_small_rec` |
| PP-OCRv6 tiny | `/models/PP-OCRv6_tiny_det` | `/models/PP-OCRv6_tiny_rec` |
| PP-OCRv5 server | `/models/PP-OCRv5_server_det` | `/models/PP-OCRv5_server_rec` |
| PP-OCRv6 medium + Latin | `/models/PP-OCRv6_medium_det` | `/models/latin_PP-OCRv5_mobile_rec` |
| PP-OCRv6 medium + Cyrillic | `/models/PP-OCRv6_medium_det` | `/models/cyrillic_PP-OCRv5_mobile_rec` |
| PP-OCRv6 medium + East Slavic | `/models/PP-OCRv6_medium_det` | `/models/eslav_PP-OCRv5_mobile_rec` |
| PP-OCRv6 medium + Greek | `/models/PP-OCRv6_medium_det` | `/models/el_PP-OCRv5_mobile_rec` |
| PP-OCRv6 medium + Korean | `/models/PP-OCRv6_medium_det` | `/models/korean_PP-OCRv5_mobile_rec` |
| PP-OCRv6 medium + Arabic | `/models/PP-OCRv6_medium_det` | `/models/arabic_PP-OCRv5_mobile_rec` |
| PP-OCRv6 medium + Devanagari | `/models/PP-OCRv6_medium_det` | `/models/devanagari_PP-OCRv5_mobile_rec` |
| PP-OCRv6 medium + Thai | `/models/PP-OCRv6_medium_det` | `/models/th_PP-OCRv5_mobile_rec` |

## Files and sizes

The [complete JSON inventory](MODEL-MANIFEST.json) includes paths, byte sizes and SHA-256 hashes for every bundled file. The required inference files are listed below.

| Directory | inference.pdiparams (bytes) | inference.json (bytes) | inference.yml (bytes) |
|---|---:|---:|---:|
| `/models/PP-OCRv5_server_det` | 87932887 | 402480 | 903 |
| `/models/PP-OCRv5_server_rec` | 84390117 | 325204 | 148345 |
| `/models/PP-OCRv6_medium_det` | 61960476 | 312150 | 886 |
| `/models/PP-OCRv6_medium_rec` | 76465087 | 221814 | 150580 |
| `/models/PP-OCRv6_small_det` | 9817888 | 229307 | 885 |
| `/models/PP-OCRv6_small_rec` | 21074618 | 208004 | 150579 |
| `/models/PP-OCRv6_tiny_det` | 1718055 | 229184 | 883 |
| `/models/PP-OCRv6_tiny_rec` | 4420410 | 108959 | 55571 |
| `/models/arabic_PP-OCRv5_mobile_rec` | 7922839 | 217712 | 6165 |
| `/models/cyrillic_PP-OCRv5_mobile_rec` | 7972691 | 217712 | 6991 |
| `/models/devanagari_PP-OCRv5_mobile_rec` | 7836203 | 217712 | 5027 |
| `/models/el_PP-OCRv5_mobile_rec` | 7732627 | 217712 | 3317 |
| `/models/eslav_PP-OCRv5_mobile_rec` | 7811519 | 217712 | 4538 |
| `/models/korean_PP-OCRv5_mobile_rec` | 13342671 | 217724 | 96039 |
| `/models/latin_PP-OCRv5_mobile_rec` | 7965915 | 217712 | 6817 |
| `/models/th_PP-OCRv5_mobile_rec` | 7814907 | 217712 | 4667 |

Document orientation classification, document unwarping and text-line orientation classification are disabled in code and are not offered in the UI. Their checkpoints are neither loaded nor required. The app reads OCR JSON and creates Supervisely rectangles/tags; it does not call PaddleX result plotting, so no font download is invoked. Label text is rendered by the Supervisely browser viewer.

The exported geometry is Rectangle. There is no polygon selection or polygon-only model path.

Offline verification covers all 12 model/language rows with Docker networking disabled, public photos, a 4000-pixel tall-page limit, both resize-limit modes, detector thresholds, tight-crop on/off and a one-pixel input. The image disables model-source checks, Hugging Face online access and telemetry, Do Not Track, and pip version checks. Runtime does not invoke pip.
