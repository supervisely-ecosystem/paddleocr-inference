import os
import subprocess
import threading
from typing import Any, Dict, List, Optional

import cv2
import numpy as np
from paddleocr import PaddleOCR, TextRecognition

import supervisely as sly
from supervisely.annotation.label import Label
from supervisely.annotation.tag import Tag
from supervisely.annotation.tag_meta import TagMeta, TagValueType
from supervisely.geometry.rectangle import Rectangle
from supervisely.nn.prediction_dto import PredictionBBox

# same output contract as MMOCR Inference: class "text", the text in tag "ocr", its score in "ocr_score"
CLASS_NAME = "text"
TEXT_TAG = "ocr"
SCORE_TAG = "ocr_score"

PIPELINE_SETTINGS = {
    "det_limit_side_len": "text_det_limit_side_len",
    "det_limit_type": "text_det_limit_type",
    "det_thresh": "text_det_thresh",
    "det_box_thresh": "text_det_box_thresh",
    "det_unclip_ratio": "text_det_unclip_ratio",
    "min_score": "text_rec_score_thresh",
}


def _to_bgr(img: np.ndarray) -> np.ndarray:
    if img.ndim == 2:
        return cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    if img.shape[2] == 4:
        return cv2.cvtColor(img, cv2.COLOR_RGBA2BGR)
    return cv2.cvtColor(img, cv2.COLOR_RGB2BGR)


class PredictionText(PredictionBBox):
    def __init__(self, bbox_tlbr: List[int], text: str, score: float):
        super().__init__(CLASS_NAME, bbox_tlbr, score)
        self.text = text


class PaddleOCRModel(sly.nn.inference.ObjectDetection):
    FRAMEWORK_NAME = "PaddleOCR"
    MODELS = "models.json"
    APP_OPTIONS = "serve/app_options.yaml"
    INFERENCE_SETTINGS = "serve/inference_settings.yaml"

    def __init__(self, **kwargs):
        # one Paddle predictor serves every request: Predict App, Apply NN and API calls run one image at a time
        self._predict_lock = threading.Lock()
        super().__init__(**kwargs)
        if self.gui is not None:
            # The SDK selector discovers GPUs through PyTorch, which this Paddle image
            # does not need. Keep its UI and refresh callback, but use NVIDIA's utility.
            selector = self.gui._device_select
            selector._get_gpu_infos = self._get_gpu_infos
            selector._include_cpu_option = False  # GPU-only app
            selector.refresh()
            # the SDK's first refresh (PyTorch, not in this image) found nothing and disabled the list;
            # refresh() only ever disables it, so enable it again once GPUs are listed
            if self._get_gpu_infos(False):
                selector._select.enable()

    @staticmethod
    def _get_gpu_infos(sort_by_free_ram: bool) -> Optional[Dict[str, Dict[str, Any]]]:
        # nvidia-smi lists GPUs in PCI bus order, and CUDA_DEVICE_ORDER=PCI_BUS_ID (set in the image) makes CUDA
        # number them the same way, so the line number is the device ordinal. Memory can read "[N/A]" (MIG,
        # some vGPUs); such a GPU is still offered.
        try:
            output = subprocess.check_output(
                ["nvidia-smi", "--query-gpu=memory.used,memory.total,mig.mode.current,name", "--format=csv,noheader,nounits"],
                text=True,
                timeout=10,
                stderr=subprocess.DEVNULL,
            )
        except (OSError, subprocess.SubprocessError) as e:
            sly.logger.warning(f"No NVIDIA GPU found (nvidia-smi: {e!r}). This app needs an agent with an NVIDIA GPU.")
            return None

        def mib(value: str) -> Optional[int]:
            try:
                return int(float(value))
            except ValueError:
                return None

        devices = {}
        lines = [line for line in output.splitlines() if line.strip()]
        for ordinal, line in enumerate(lines):
            parts = [part.strip() for part in line.split(",", 3)]
            if len(parts) < 4:
                continue
            used, total, mig, name = mib(parts[0]), mib(parts[1]), parts[2].lower() == "enabled", parts[3]
            device = f"cuda:{ordinal}"
            if used is not None and total:
                right_text = f"{used / 1024:.1f} GB / {total / 1024:.1f} GB"
            else:
                right_text = "memory n/a"
            devices[f"{name}{' (MIG)' if mig else ''} ({device})"] = {
                "device_idx": device,
                "right_text": right_text,
                "free": (total - used) if used is not None and total else -1,
            }
        if not devices:
            sly.logger.warning(f"nvidia-smi listed no usable GPU: {output.strip()[:200]!r}")
            return None
        if sort_by_free_ram:
            devices = dict(sorted(devices.items(), key=lambda item: item[1]["free"], reverse=True))
        return devices

    def load_model(self, model_files: dict, model_info: dict, model_source: str, device: str, runtime: str):
        paddle_device = "cpu" if device == "cpu" else device.replace("cuda", "gpu")
        # every model is baked into the image: fail here rather than let PaddleX look for it anywhere else
        for path in (model_files["det"], model_files["checkpoint"]):
            missing = [f for f in ("inference.json", "inference.pdiparams", "inference.yml") if not os.path.isfile(os.path.join(path, f))]
            if missing:
                raise FileNotFoundError(f"Model files {missing} are missing in {path}. This app never downloads models.")
        with self._predict_lock:
            self._load_pipeline(model_files, model_info, paddle_device)
        self.runtime = "PaddlePaddle"
        self.classes = [CLASS_NAME]
        self._model_meta = sly.ProjectMeta(
            obj_classes=[sly.ObjClass(CLASS_NAME, Rectangle)],
            tag_metas=[TagMeta(TEXT_TAG, TagValueType.ANY_STRING), TagMeta(SCORE_TAG, TagValueType.ANY_NUMBER)],
        )

    def _load_pipeline(self, model_files: dict, model_info: dict, paddle_device: str):
        self.ocr = PaddleOCR(
            text_detection_model_dir=model_files["det"],
            text_recognition_model_dir=model_files["checkpoint"],
            text_detection_model_name=model_info["meta"]["det_model_name"],
            text_recognition_model_name=model_info["meta"]["rec_model_name"],
            use_doc_orientation_classify=False,
            use_doc_unwarping=False,
            use_textline_orientation=False,
            device=paddle_device,
        )
        self.recognizer = TextRecognition(
            model_dir=model_files["checkpoint"],
            model_name=model_info["meta"]["rec_model_name"],
            device=paddle_device,
        )

    def _get_confidence_tag_meta(self):
        # the score tag is the model's confidence, so confidence filters in Predict / Apply NN act on it
        self._confidence = SCORE_TAG
        return super()._get_confidence_tag_meta()

    def get_info(self):
        info = super().get_info()
        info["videos_support"] = False
        info["tracking_on_videos_support"] = False
        info["async_video_inference_support"] = False
        return info

    def _create_label(self, dto: PredictionText) -> Label:
        tags = [Tag(self.model_meta.get_tag_meta(TEXT_TAG), dto.text)]
        if dto.score is not None:
            tags.append(Tag(self.model_meta.get_tag_meta(SCORE_TAG), round(float(dto.score), 4)))
        return Label(Rectangle(*dto.bbox_tlbr), self.model_meta.get_obj_class(CLASS_NAME), tags)

    def predict_batch(self, images_np: List[np.ndarray], settings: Dict[str, Any]) -> List[List[PredictionText]]:
        results = []
        for img in images_np:
            try:
                with self._predict_lock:
                    results.append(self._predict_image(_to_bgr(img), settings))
            except Exception as e:
                # one unreadable image must not fail the whole request
                sly.logger.warning(f"OCR failed on an image of shape {getattr(img, 'shape', None)}: {repr(e)}")
                results.append([])
        return results

    def _predict_image(self, img: np.ndarray, settings: Dict[str, Any]) -> List[PredictionText]:
        h, w = img.shape[:2]
        if h < 2 or w < 2:
            return []
        kwargs = {dst: settings[src] for src, dst in PIPELINE_SETTINGS.items() if settings.get(src) is not None}
        # off by default; a height limit of 0 turns it off too
        max_height = settings.get("tight_crop_max_height")
        max_height = 200 if max_height is None else int(max_height)
        tight = bool(settings.get("tight_crop_mode", False)) and 0 < h <= max_height
        pad = max(32, h // 2) if tight else 0
        src = cv2.copyMakeBorder(img, pad, pad, pad, pad, cv2.BORDER_REPLICATE) if pad else img
        res = list(self.ocr.predict(src, **kwargs))[0].json["res"]
        preds = []
        for poly, text, score in zip(res["rec_polys"], res["rec_texts"], res["rec_scores"]):
            if not text:
                continue
            p = np.asarray(poly, dtype=np.float32) - pad
            x0, y0 = np.clip(p.min(0), 0, [w - 1, h - 1])
            x1, y1 = np.clip(p.max(0), 0, [w - 1, h - 1])
            if x1 <= x0 or y1 <= y0:
                continue
            preds.append(PredictionText([int(y0), int(x0), int(y1), int(x1)], text, float(score)))
        if not preds and tight:
            # a tight crop is one text line: read it whole when detection finds nothing
            r = list(self.recognizer.predict(img))[0].json["res"]
            if r["rec_text"] and r["rec_score"] >= (settings.get("min_score") or 0):
                preds.append(PredictionText([0, 0, h - 1, w - 1], r["rec_text"], float(r["rec_score"])))
        return preds

    def predict(self, image_path: str, settings: Dict[str, Any]) -> List[PredictionText]:
        return self.predict_batch([sly.image.read(image_path)], settings)[0]
