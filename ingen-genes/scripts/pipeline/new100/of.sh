#!/bin/bash
# workshop of the new dinosaurs: of.sh <script of ../s67 or of this folder> <module> ...   (work files in $INGEN_WORK)
D=$(cd "$(dirname "$0")" && pwd); export INGEN_WORK=${INGEN_WORK:-$HOME/oficina-ingen}
mkdir -p "$INGEN_WORK"/{out,assets/{geo,animations,textures}/entity}
export PYTHONPATH="$D:$D/../s67"; s=$1; shift
[ -f "$D/$s.py" ] && exec python3 "$D/$s.py" "$@" || exec python3 "$D/../s67/$s.py" "$@"
