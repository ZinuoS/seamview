#!/bin/bash
# Splits a seamview batch over a Slurm array and gathers it with a merge job.
#   bash cluster/submit.sh MANIFEST OUTDIR [--dry-run] [--smoke]
# --dry-run prints the sbatch lines and submits nothing. --smoke submits one task that works on one unit, and no merge.
# Defaults; change them here or set them in the environment:
PARTITION="${PARTITION:-}"          # empty: the cluster's default partition
TIME="${TIME:-02:00:00}"            # for each array task
MEM="${MEM:-8G}"                    # for each array task: a surface of 1.8 million nodes held 558 MB, and CPUS of them are held at once
CPUS="${CPUS:-4}"                   # for each array task; the batch works on this many units at once
SHARDS="${SHARDS:-8}"               # array tasks
SCRATCH_DIR="${SCRATCH_DIR:-}"      # empty: the job's own TMPDIR
PYTHON="${PYTHON:-python3}"         # an interpreter with requirements.txt installed
BATCH_OPTIONS="${BATCH_OPTIONS:-}"  # passed to `batch`, for instance --no-maps
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; SEAMVIEW_HOME="$(dirname "$HERE")"
DRY=0; SMOKE=0; ARGS=()
for a in "$@"; do case "$a" in --dry-run) DRY=1;; --smoke) SMOKE=1;; *) ARGS+=("$a");; esac; done
[ "${#ARGS[@]}" = 2 ] || { sed -n 2,4p "${BASH_SOURCE[0]}"; exit 1; }
MANIFEST="$(realpath "${ARGS[0]}")"; OUT="$(realpath -m "${ARGS[1]}")"
# shellcheck disable=SC2086
UNITS="$("$PYTHON" "$SEAMVIEW_HOME/seamview.py" batch "$MANIFEST" "$OUT" --list $BATCH_OPTIONS)" || { echo "$UNITS"; echo "not submitted"; exit 1; }   # a scroll on the deny-list stops here
N="$(printf '%s\n' "$UNITS" | grep -c .)"; [ "$N" -gt 0 ] || { echo "the manifest gives no unit of work"; exit 1; }
[ "$SHARDS" -le "$N" ] || SHARDS="$N"
export SEAMVIEW_HOME MANIFEST OUT PYTHON SCRATCH_DIR BATCH_OPTIONS WORKERS="$CPUS"
COMMON=(--parsable --export=ALL --cpus-per-task="$CPUS" --mem="$MEM" --time="$TIME"); [ -z "$PARTITION" ] || COMMON+=(--partition="$PARTITION")
echo "$N units in $SHARDS array tasks; tables will be in $OUT"
if [ "$SMOKE" = 1 ]; then ARRAY=(sbatch "${COMMON[@]}" --array=0 "--export=ALL,SHARD=0/$N" "$HERE/array.sbatch")
else ARRAY=(sbatch "${COMMON[@]}" --array="0-$((SHARDS - 1))" "$HERE/array.sbatch"); fi
if [ "$DRY" = 1 ]; then
  echo "would run: ${ARRAY[*]}"; [ "$SMOKE" = 1 ] || echo "would run: sbatch ${COMMON[*]} --cpus-per-task=1 --dependency=afterany:<array job id> $HERE/merge.sbatch"; exit 0
fi
A="$("${ARRAY[@]}")"; echo "array job $A"
[ "$SMOKE" = 1 ] || echo "merge job $(sbatch "${COMMON[@]}" --cpus-per-task=1 --dependency="afterany:${A%%;*}" "$HERE/merge.sbatch")"
