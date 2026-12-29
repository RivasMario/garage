#!/bin/sh
# work/door_raw.glb -> out/door.glb and out/door.glb.txt
cd "$(dirname "$0")"; T=${TOOLS:-/home/user/w/tools}
python3 -I model/round_uv.py work/door_raw.glb work/door_uv.glb && $T/node_modules/.bin/gltf-transform optimize work/door_uv.glb out/door.glb --compress meshopt --texture-compress webp --texture-size 512 --simplify false --join false --flatten false --palette false --instance false >/dev/null && base64 -w0 out/door.glb > out/door.glb.txt && ls -la out/door.glb*
