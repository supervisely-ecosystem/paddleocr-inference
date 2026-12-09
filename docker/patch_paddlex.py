"""Let PaddleX accept the headless OpenCV the image ships.

PaddleX checks for the "opencv-contrib-python" distribution by name before it imports cv2. The image ships
"opencv-python-headless", built from source without Qt, X11 or FFmpeg; the OCR pipeline uses no contrib module.
Fails the build if the PaddleX code it patches has changed.
"""
import pathlib
import sys

deps = pathlib.Path(sys.argv[1]) / "paddlex" / "utils" / "deps.py"
src = deps.read_text()
old = "    version = get_dep_version(dep)\n    if version is None:\n        return False\n"
new = (
    "    version = get_dep_version(dep)\n"
    '    if version is None and dep == "opencv-contrib-python":\n'
    '        version = get_dep_version("opencv-python-headless")\n'
    "    if version is None:\n"
    "        return False\n"
)
assert src.count(old) == 1, f"{deps}: is_dep_available changed, review the patch"
deps.write_text(src.replace(old, new))
print(f"patched {deps}")
