FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
        libgl1 libglib2.0-0 libgomp1 libmagic1 curl \
    && rm -rf /var/lib/apt/lists/*

# cu129 wheels run on RTX 30xx-50xx (Blackwell sm_120 included); the CUDA runtime comes with the wheel
RUN pip install --no-cache-dir --timeout 120 --retries 10 paddlepaddle-gpu==3.2.1 -i https://www.paddlepaddle.org.cn/packages/stable/cu129/
RUN pip install --no-cache-dir paddleocr==3.8.0
RUN pip install --no-cache-dir supervisely==6.74.64

# weights are baked in: the app makes no outbound calls for models
COPY models.json /tmp/models.json
COPY docker/download_weights.py /tmp/download_weights.py
RUN python /tmp/download_weights.py && rm /tmp/download_weights.py /tmp/models.json

# the agent's NVIDIA runtime mounts the driver (libcuda) only when these are set; CUDA base images set them, python-slim does not
ENV NVIDIA_VISIBLE_DEVICES=all \
    NVIDIA_DRIVER_CAPABILITIES=compute,utility \
    PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True \
    PADDLE_PDX_MODEL_SOURCE=BOS \
    HF_HUB_OFFLINE=1 \
    HF_HUB_DISABLE_TELEMETRY=1 \
    DO_NOT_TRACK=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

LABEL python_sdk_version="6.74.64"
