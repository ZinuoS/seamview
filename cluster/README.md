# seamview on a Slurm cluster

`batch` splits its work into units (one surface for `lens`, one scroll for `run`, one ink map for `rowcal`) and can work on every Nth unit. These three files put that on a Slurm array: each array task takes one shard, and a merge job gathers the tables when the array has ended.

| File | What it does |
|---|---|
| `submit.sh` | counts the units, submits the array and the merge job that waits for it; defaults (partition, time, memory, CPUs, shards, scratch folder, interpreter) are variables at its top |
| `array.sbatch` | one array task: `batch MANIFEST OUTDIR --shard $SLURM_ARRAY_TASK_ID/$SLURM_ARRAY_TASK_COUNT` |
| `merge.sbatch` | `batch MANIFEST OUTDIR --merge`: the summary tables |

## Lines to paste

On the login node, from the top of the repository, with an interpreter that has `requirements.txt` installed:

    python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
    export PYTHON=$PWD/.venv/bin/python

    # 1. look: prints the two sbatch lines and submits nothing
    bash cluster/submit.sh manifest.json /path/on/shared/storage/out --dry-run

    # 2. one unit as one job, to break cheaply
    bash cluster/submit.sh manifest.json /path/on/shared/storage/out --smoke

    # 3. the array and its merge job
    PARTITION=your_partition SHARDS=16 CPUS=4 MEM=8G TIME=02:00:00 bash cluster/submit.sh manifest.json /path/on/shared/storage/out

    # 4. when the queue is empty
    cat /path/on/shared/storage/out/failures.csv
    head /path/on/shared/storage/out/summary_scrolls.csv

`OUTDIR` must be on storage that every node sees. The manifest is described in `batch.py` and in `docs/METHODS.md`.

## What to expect

- **Stopped, timed out or requeued tasks.** Only the unit in hand is lost. Paste line 3 again: finished units are skipped, because each has a done file with a sha256 over its inputs, its parameters and the code.
- **Failed units** are listed in `failures.csv` with the last line of their log (`OUTDIR/units/UNIT.log`), and the rest of the batch goes on. An array task with a failed unit ends with exit code 2, so Slurm shows it as failed; the merge job runs all the same (`afterany`).
- **Unfinished units.** The merge job refuses to write tables while units are unfinished (exit code 4). Paste line 3 again.
- **Memory and time.** Measured in a virtual machine with 4 cores and 4 GB of memory, not on a cluster: the 53 surfaces of PHerc. 0172 (28.6 million nodes in all) took 37 s with two units at once, and the largest unit, a surface of 1.8 million nodes, held 558 MB. Memory grows with the size of a surface, so set `MEM` to the largest unit times `CPUS`, with a margin.
- **Disk.** With the curl maps kept, PHerc. 0172 came to 575 MB of output. `BATCH_OPTIONS=--no-maps` keeps the tables and drops the maps.
- **The deny-list.** `submit.sh` asks `batch` for the list of units before it submits, so a manifest that names a scroll in `batch_denylist.sha256` is refused before any job exists.

## What was and was not tested

Tested: `bash -n` and shellcheck 0.11.0 on the three files; `--dry-run`; and a rehearsal on one machine in which a stand-in for `sbatch` ran the array tasks one after another, after which the merged tables equalled those of a single `batch` call byte for byte. On 29 Dec 2026 `lens` ran on one Slurm cluster as an array of 4 tasks: 53 surfaces, none failed (`examples/PHerc0172/batch/cluster_run_29dec.json`; recorded from the terminal, and the tables written on the cluster are not included). Option names are standard `sbatch` ones, but partitions, limits and module set-up differ from site to site.
