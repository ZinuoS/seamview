#!/bin/sh
# Everything, in order. Safe to stop and start again. Usage: sh run_all.sh SEGMENTS_FOLDER OUT      (SEAMVIEW must point at the tool)
# LENS_DIR: where the two lens outputs with their maps go (OUT by default).
# Extra options for prepare.py go in PREPARE_ARGS. JOBS is the number of processes (2 by default, about 1 GB). SECONDS_MAX stops the long steps early (exit 3).
set -e
here=$(cd "$(dirname "$0")" && pwd); src=$1; out=$2; J=${JOBS:-2}; B=${SECONDS_MAX:-1000000}; L=${LENS_DIR:-$out}; export PYTHONDONTWRITEBYTECODE=1; mkdir -p "$out" "$L"
[ -f "$out/prepare.json" ] || python3 "$here/prepare.py" "$src" "$out" ${PREPARE_ARGS:---names "$here/../names172.csv"}
if [ ! -f "$out/lens_exit" ]; then rc=0; python3 "$SEAMVIEW/seamview.py" lens "$out/set_all.json" "$L/lens" --jobs $J || rc=$?; python3 "$SEAMVIEW/seamview.py" lens "$out/set_all.json" "$L/lens_again" --jobs 1 --chunk 200 >/dev/null || true; echo $rc > "$out/lens_exit"; fi
[ -f "$out/pairs.csv" ] || python3 "$here/pairs.py" "$out/config.json" "$out" --jobs $J --budget $B
[ -f "$out/second.json" ] || python3 "$here/second.py" "$out/config.json" "$out/set_other.json" "$out"
[ -f "$out/floor.csv" ] || python3 "$here/floor.py" "$out/config.json" "$out" --jobs $J --budget $B
python3 "$here/verdict.py" "$out" "$L/lens" "$L/lens_again" "$(cat "$out/lens_exit")"
