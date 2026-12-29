#!/bin/bash
#SBATCH --job-name=seamview_merge
#SBATCH --output=seamview_merge_%j.out
# Gathers the finished units of a seamview batch into the summary tables. Submitted by cluster/submit.sh to start when
# every array task has ended. It refuses while units are unfinished (exit code 4): submit the array again, then this.
set -uo pipefail
: "${SEAMVIEW_HOME:?}" "${MANIFEST:?}" "${OUT:?}"
export TMPDIR="${SCRATCH_DIR:-${TMPDIR:-/tmp}}" PYTHONDONTWRITEBYTECODE=1
# shellcheck disable=SC2086
exec "${PYTHON:-python3}" "$SEAMVIEW_HOME/seamview.py" batch "$MANIFEST" "$OUT" --merge ${BATCH_OPTIONS:-}
