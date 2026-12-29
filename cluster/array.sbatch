#!/bin/bash
#SBATCH --job-name=seamview
#SBATCH --output=seamview_%A_%a.out
# One task of a Slurm array works on one shard of a seamview batch. Submitted by cluster/submit.sh, which sets
# SEAMVIEW_HOME, MANIFEST and OUT. A task that is stopped or requeued loses the unit in hand only: finished units are kept.
set -uo pipefail
: "${SEAMVIEW_HOME:?}" "${MANIFEST:?}" "${OUT:?}"
export TMPDIR="${SCRATCH_DIR:-${TMPDIR:-/tmp}}" PYTHONDONTWRITEBYTECODE=1
SHARD="${SHARD:-${SLURM_ARRAY_TASK_ID:?submit as an array}/${SLURM_ARRAY_TASK_COUNT:?}}"
# shellcheck disable=SC2086  # BATCH_OPTIONS holds several options
exec "${PYTHON:-python3}" "$SEAMVIEW_HOME/seamview.py" batch "$MANIFEST" "$OUT" --workers "${WORKERS:-${SLURM_CPUS_PER_TASK:-1}}" --shard "$SHARD" ${BATCH_OPTIONS:-}
