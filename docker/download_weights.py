"""Download every model in models.json into /models at build time, so the app never fetches weights at runtime.

Plain file downloads from the PaddlePaddle organisation on Hugging Face: importing paddle needs a GPU driver,
which a CI build does not have.
"""
import json
import os
import shutil

from huggingface_hub import snapshot_download

DST = "/models"

names = set()
for row in json.load(open("/tmp/models.json")):
    names.add(row["meta"]["det_model_name"])
    names.add(row["meta"]["rec_model_name"])

for name in sorted(names):
    path = os.path.join(DST, name)
    snapshot_download(repo_id=f"PaddlePaddle/{name}", local_dir=path,
                      allow_patterns=["inference.json", "inference.pdiparams", "inference.yml", "config.json", "LICENSE*", "README.md"])
    shutil.rmtree(os.path.join(path, ".cache"), ignore_errors=True)
    for f in ("inference.json", "inference.pdiparams", "inference.yml"):
        assert os.path.isfile(os.path.join(path, f)), f"{name}: {f} missing"
    print("baked", name)
