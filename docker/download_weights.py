"""Bake every model the app offers into /models at build time, so the app never fetches weights at runtime.

Each checkpoint is downloaded from the PaddlePaddle organisation on Hugging Face at the exact revision in
media/MODEL-MANIFEST.json, and every file is checked against the size and SHA-256 recorded there. The revisions
must match media/MODEL-LICENSES.md, and every model in models.json must be in the manifest. Any mismatch fails
the build, so a rebuild without cache bakes identical weights or nothing.

Plain file downloads: importing paddle needs a GPU driver, which a CI build does not have.
"""
import hashlib
import json
import os
import re
import shutil
import sys

from huggingface_hub import hf_hub_download

SRC = sys.argv[1] if len(sys.argv) > 1 else "/tmp/build"
DST = "/models"

manifest = json.load(open(os.path.join(SRC, "MODEL-MANIFEST.json")))
licenses = open(os.path.join(SRC, "MODEL-LICENSES.md"), encoding="utf-8").read()
documented = dict(re.findall(r"\[([\w.-]+)\]\(https://huggingface\.co/PaddlePaddle/[\w.-]+\)\s*\|\s*Apache-2\.0\s*\|\s*`([0-9a-f]{40})`", licenses))

offered = set()
for row in json.load(open(os.path.join(SRC, "models.json"))):
    offered.add(row["meta"]["det_model_name"])
    offered.add(row["meta"]["rec_model_name"])

models = {m["name"]: m for m in manifest["models"]}
assert offered <= set(models), f"models.json offers models missing from the manifest: {sorted(offered - set(models))}"
assert set(models) == set(documented), f"MODEL-LICENSES.md and MODEL-MANIFEST.json list different models"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


for name in sorted(models):
    model = models[name]
    revision = model["revision"]
    assert re.fullmatch(r"[0-9a-f]{40}", revision), f"{name}: revision must be a full commit hash"
    assert documented[name] == revision, f"{name}: MODEL-LICENSES.md has {documented[name]}, manifest has {revision}"
    model_dir = os.path.join(DST, name)
    expected = set()
    for entry in model["files"]:
        rel = os.path.relpath(entry["path"], model_dir)
        assert not rel.startswith(".."), entry["path"]
        path = hf_hub_download(repo_id=model["repo_id"], filename=rel, revision=revision, local_dir=model_dir)
        size, digest = os.path.getsize(path), sha256(path)
        assert size == entry["bytes"], f"{entry['path']}: {size} bytes, expected {entry['bytes']}"
        assert digest == entry["sha256"], f"{entry['path']}: sha256 {digest}, expected {entry['sha256']}"
        expected.add(rel)
    for leftover in (".cache", ".huggingface"):
        path = os.path.join(model_dir, leftover)
        if os.path.isdir(path):
            shutil.rmtree(path)
    present = {os.path.relpath(os.path.join(r, f), model_dir) for r, _, fs in os.walk(model_dir) for f in fs}
    assert present == expected, f"{name}: unexpected files {sorted(present - expected)}"
    for required in ("inference.json", "inference.pdiparams", "inference.yml"):
        assert required in expected, f"{name}: {required} missing"
    print(f"baked {name}@{revision[:12]}: {len(expected)} files verified")
