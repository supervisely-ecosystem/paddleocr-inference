# syntax=docker/dockerfile:1
# Hardened, minimal image: Wolfi (glibc, patched daily) instead of Debian; no package manager (apk), compilers or
# build caches in the final stage, and pip is uninstalled from the venv. It still holds Python's bundled pip wheel
# (ensurepip, /usr/share/python-wheels), requests and the hf and modelscope CLIs that PaddleX's dependencies install:
# model downloads are blocked by the environment below (HF_HUB_OFFLINE, PADDLE_PDX_*) and by load_model refusing a
# model that is not in /models, not by those tools being absent. Paddle has no wheels for the Python 3.14 that
# supervisely/base-py-sdk-hardened uses, so the same pattern is applied on Python 3.12 here.
# The final stage starts FROM scratch: its OS layer is a root filesystem assembled with `apk --root` in the rootfs
# stage, so apk and anything replaced in the builder never exist in any layer of the image.
# Bump the base digest and the apk pins together, then scan the image again before releasing it.
ARG BASE_IMAGE=cgr.dev/chainguard/wolfi-base@sha256:cc7d4006ee760d035bbfb8475cabbed324d2ee400bfce8972742a318608d31fd

FROM ${BASE_IMAGE} AS builder

RUN apk add --no-cache \
        python-3.12=3.12.16_git20261116-r0 python-3.12-dev=3.12.16_git20261116-r0 py3.12-pip=26.3-r0 build-base \
        brotli-dev=1.2.1-r4 zlib-dev=1.4-r0 libjpeg-turbo-dev=3.2.1-r1 libpng-dev=1.6.59-r3 libwebp-dev=1.6.0-r8 \
        tiff-dev=4.7.2-r6 freetype-dev=2.15.0-r0 lcms2-dev=2.20-r2 openjpeg-dev=2.5.4-r4 cmake ninja-build

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONDONTWRITEBYTECODE=1

COPY docker/requirements.lock /tmp/build/requirements.lock
RUN python3.12 -m venv /opt/venv \
    # Paddle's CUDA 12.9 build (RTX 30xx-50xx, Blackwell sm_120 included) is not on PyPI: exact file, hash-checked
    && /opt/venv/bin/pip install --no-deps \
        "paddlepaddle-gpu @ https://paddle-whl.cdn.bcebos.com/stable/cu129/paddlepaddle-gpu/paddlepaddle_gpu-3.2.1-cp312-cp312-linux_x86_64.whl#sha256=01924dc83214a041bcc78de01c6be67ffe42e88909c7f4b6d13c31b363851b0a" \
    # Pillow from source, linked to the patched system Brotli/libjpeg/libtiff/libwebp: the PyPI wheel bundles
    # Brotli 1.2.0 (CVE-2026-111497). No screen grabbing (xcb) in a server image.
    && /opt/venv/bin/pip install --no-deps --no-binary pillow -C xcb=disable "$(grep '^pillow==' /tmp/build/requirements.lock)" \
    # OpenCV from source, linked to the same system image codecs and without FFmpeg, IPP, OpenCL or DNN:
    # every PyPI wheel bundles FFmpeg (and 4.x also OpenSSL 1.1.1k), which the app never uses
    && CMAKE_BUILD_PARALLEL_LEVEL=$(nproc) ENABLE_HEADLESS=1 \
       CMAKE_ARGS="-DWITH_FFMPEG=OFF -DWITH_GSTREAMER=OFF -DWITH_V4L=OFF -DWITH_1394=OFF -DVIDEOIO_ENABLE_PLUGINS=OFF -DWITH_IPP=OFF -DWITH_OPENEXR=OFF -DWITH_AVIF=OFF -DWITH_JASPER=OFF -DWITH_OPENJPEG=OFF -DWITH_LAPACK=OFF -DWITH_EIGEN=OFF -DWITH_OPENCL=OFF -DWITH_ITT=OFF -DWITH_PROTOBUF=OFF -DBUILD_opencv_dnn=OFF -DBUILD_opencv_gapi=OFF -DBUILD_ZLIB=OFF -DBUILD_PNG=OFF -DBUILD_JPEG=OFF -DBUILD_TIFF=OFF -DBUILD_WEBP=OFF -DBUILD_TESTS=OFF -DBUILD_PERF_TESTS=OFF -DBUILD_EXAMPLES=OFF -DBUILD_DOCS=OFF -DBUILD_JAVA=OFF" \
       /opt/venv/bin/pip install --no-deps --no-binary opencv-python-headless "$(grep '^opencv-python-headless==' /tmp/build/requirements.lock)" \
    && /opt/venv/bin/pip install --no-deps -r /tmp/build/requirements.lock

COPY docker/patch_paddlex.py /tmp/build/patch_paddlex.py
RUN /opt/venv/bin/python /tmp/build/patch_paddlex.py /opt/venv/lib/python3.12/site-packages

# weights are baked in at pinned revisions and verified file by file: the app makes no outbound calls for models
COPY models.json media/MODEL-MANIFEST.json media/MODEL-LICENSES.md docker/download_weights.py /tmp/build/
RUN /opt/venv/bin/python /tmp/build/download_weights.py /tmp/build

# Paddle's wheel bundles the prebuilt reference LAPACK 3.10.0 (CVE-2021-4048): liblapack.so.3, the libblas.so.3
# it needs, and their GCC 4 runtime (libgfortran.so.3, libquadmath.so.0). Paddle dlopens only liblapack.so.3,
# so both point at the runtime image's patched OpenBLAS (full BLAS + LAPACK) and the old runtime goes. Done
# here, before the venv is copied, so none of those files reaches any layer of the image.
RUN cd /opt/venv/lib/python3.12/site-packages/paddle/libs \
    && rm -f liblapack.so.3 libblas.so.3 libgfortran.so.3 libquadmath.so.0 \
    && ln -s /usr/lib/libopenblas.so.3 liblapack.so.3 \
    && ln -s /usr/lib/libopenblas.so.3 libblas.so.3

# nothing to install packages with, and no caches, in what is copied to the runtime stage
# (setuptools stays, pinned in the lock: paddle imports it at runtime)
RUN /opt/venv/bin/python -m pip uninstall -y pip \
    && rm -rf /opt/venv/bin/pip* \
    && find /opt/venv -type d -name __pycache__ -prune -exec rm -rf {} + \
    && find /opt/venv /models -type f \( -name '*.pyc' -o -name '*.pyo' \) -delete

# The runtime root filesystem, installed into /rootfs from the base's signed repository: only these packages and
# their dependencies, without wolfi-base, apk-tools or the signing keys. The apk database stays, so scanners
# still see every OS package and its version.
FROM ${BASE_IMAGE} AS rootfs

# merged /usr like the base (bin, sbin, lib, lib64 are symlinks into /usr), before apk creates its database
RUN mkdir -p /rootfs/etc/apk /rootfs/usr/bin /rootfs/usr/lib \
    && ln -s usr/bin /rootfs/bin && ln -s usr/bin /rootfs/sbin && ln -s usr/lib /rootfs/lib && ln -s usr/lib /rootfs/lib64 \
    && cp /etc/apk/repositories /rootfs/etc/apk/repositories \
    && apk add --no-cache --root /rootfs --initdb --keys-dir /etc/apk/keys --repositories-file /etc/apk/repositories \
        wolfi-baselayout=20230201-r31 ca-certificates-bundle=20261118-r0 glibc-2.44-locale-posix=2.44-r32 \
        busybox=1.38.0-r4 python-3.12=3.12.16_git20261116-r0 bash=5.3-r15 libgomp=16.2.0-r5 libstdc++=16.2.0-r5 \
        libmagic=5.48-r5 brotli=1.2.1-r4 zlib=1.4-r0 libjpeg-turbo=3.2.1-r1 libpng=1.6.59-r3 libwebp=1.6.0-r8 \
        tiff=4.7.2-r6 freetype=2.15.0-r0 lcms2=2.20-r2 openjpeg=2.5.4-r4 libopenblas-0=0.3.34-r3 \
    && rm -rf /rootfs/etc/apk/keys /rootfs/etc/apk/repositories /rootfs/var/cache/apk /rootfs/lib/apk/exec \
    && if [ -e /rootfs/usr/bin/apk ] || grep -qx 'P:apk-tools' /rootfs/usr/lib/apk/db/installed; then \
           echo "apk-tools reached the runtime root filesystem" >&2; exit 1; fi \
    && test -e /rootfs/usr/lib/libopenblas.so.3

FROM scratch AS runtime

COPY --from=rootfs /rootfs/ /
COPY --from=builder /opt/venv /opt/venv
COPY --from=builder /models /models

# FROM scratch starts with no environment: PATH and SSL_CERT_FILE as in the Wolfi base.
# the agent's NVIDIA runtime mounts the driver (libcuda, nvidia-smi) only when these are set.
# Models load from /models only: Hugging Face is offline, PaddleX's model-source check is off and its source is
# Hugging Face (never Baidu's BOS), so a missing model fails instead of being downloaded.
ENV PATH=/opt/venv/bin:/usr/local/sbin:/usr/local/bin:/usr/bin:/usr/sbin:/sbin:/bin \
    SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt \
    LANG=C.UTF-8 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    NVIDIA_VISIBLE_DEVICES=all \
    NVIDIA_DRIVER_CAPABILITIES=compute,utility \
    CUDA_DEVICE_ORDER=PCI_BUS_ID \
    PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True \
    PADDLE_PDX_MODEL_SOURCE=huggingface \
    HF_HUB_OFFLINE=1 \
    HF_HUB_DISABLE_TELEMETRY=1 \
    DO_NOT_TRACK=1

RUN python3 -c "import cv2, PIL.features as f, supervisely, paddleocr; assert all(f.check(x) for x in ('jpg', 'webp', 'libtiff', 'freetype2', 'jpg_2000', 'littlecms2', 'zlib')); import PIL; print('cv2', cv2.__version__, 'Pillow', PIL.__version__)"

LABEL python_sdk_version="6.74.64"
