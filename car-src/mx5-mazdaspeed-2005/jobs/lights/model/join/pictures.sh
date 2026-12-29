#!/bin/sh
# pictures.sh APP TOOLS OUT [ids] : one picture of each circuit, 1280 x 720
APP=$1; export APP; T=$2; O=$3; shift 3; cd "$T" && node circ.mjs "$O" 0 1280 720 "$@"
