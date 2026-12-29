#!/bin/sh
# optimise work/bay_raw.glb into out/bay.glb
cd "$(dirname "$0")" && "${PY:-.venv/bin/python}" model/round_uv.py work/bay_raw.glb work/bay_uv.glb && node_modules/.bin/gltf-transform optimize work/bay_uv.glb out/bay.glb --compress meshopt --texture-compress webp --texture-size 512 --simplify true --simplify-ratio ${1:-0.4} --simplify-error ${2:-0.0003} --join false --flatten false --palette false && ls -la out/bay.glb
