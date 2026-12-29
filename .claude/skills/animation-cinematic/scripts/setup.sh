#!/bin/bash
# setup.sh VENV : installs Blender (as the bpy module) and the Python tools. bpy wheels need one exact Python version.
set -e; V=${1:?give a folder for the virtual environment}
[ -x "$V/bin/python" ] || "${PYTHON:-python3}" -m venv "$V"
"$V/bin/pip" -q install bpy numba scipy opencv-python-headless OpenEXR || { echo "If bpy was not found: it needs the Python version named on https://pypi.org/project/bpy (set PYTHON=python3.x)"; exit 1; }
command -v ffmpeg >/dev/null || echo "ffmpeg is missing: needed by finish.py"
"$V/bin/python" -c "import bpy,numba,cv2,OpenEXR;print('ready: Blender',bpy.app.version_string)"
