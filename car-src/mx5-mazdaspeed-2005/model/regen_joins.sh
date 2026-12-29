#!/bin/sh
# writes data/joins.js of the car again: model/regen_joins.sh CAR_FOLDER
A=$(cd "$1" && pwd) && cd "$(dirname "$0")/.." && node model/dump.mjs "$A" work/app.json && python3 model/joins_app.py work/app.json "$A/data"
