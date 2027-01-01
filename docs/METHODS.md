# Methods and usage in detail

Usage in detail. How each measure is defined is in the [preprint](seamview_preprint.pdf), Section III.

## A worked example, with no download

The `synth` line writes a small synthetic roll: six windings as tifxyz folders, an ink image for each, and a config. The second lays them edge to edge and writes `demo_out/seams.csv` and the offline page `demo_out/unroll.html`. The third writes `demo_lens/windings.csv` and `demo_lens/look_first.csv`; the synthetic roll is bent and not stretched, so its curl is zero and the look-first list holds only its header.

In `seams.csv` each join has one row. `r` is the correlation of the row profiles on the two sides of the join, `control_mean` is the same with one side slid up or down, and `percentile` and `p` place r among those slides. A join whose r is below its control is a place to look at and may be sound. On the synthetic roll every winding carries the same rows, so wrong neighbours score almost as high as true joins. The demo shows the mechanics and is no evidence.

## The same on real data

**Formats.** In: tifxyz surfaces (a folder or a JSON config) and greyscale ink-prediction images. Out: CSV and JSON tables, one offline HTML page, the look-first list as a points file in VC3D's format, and from `flat` a tifxyz surface for each input. Not read: OME-Zarr volumes and triangular meshes. Files and columns are in [docs/OUTPUTS.md](OUTPUTS.md); where to put the open data is in `examples/PHerc0139/README.md` and `examples/PHerc0172/README.md`.

## Many scrolls at once: `batch`

    python seamview.py batch manifest.json out/ --workers 4

The manifest lists scrolls or scan volumes, as JSON or CSV:

    {"scrolls": [
      {"name": "PHerc. 0172", "meshes": "DATA/PHerc0172/segments", "volume": "20241024131838", "voxel_um": 7.91},
      {"name": "PHerc. 0139", "meshes": "DATA/segments", "voxel_um": 9.362,
       "config": "PHerc0139_58um.json", "ink": "DATA/ink/*.png", "mm_per_px": 0.0577, "invalid_at_or_below": 6}
    ]}

`meshes` is a folder, a glob or a set file; `volume` picks one scan volume where a segment is published on several; `config` gives the order of the windings and their ink images for `run`; `ink` gives maps for `rowcal`. `batch` runs `lens` on every surface, and `run` and `rowcal` where their inputs are named. With `--flat` it also runs `flat` on every surface.

- **Resumable.** Each unit of work (a surface, a scroll, a map) leaves a done file with a sha256 over its inputs, its parameters and the code. A second call skips what is finished.
- **In shards.** `--shard I/N` works on every Nth unit, so an array of N jobs shares the work, and `--merge` gathers it. `cluster/` holds the Slurm array script, the merge job and the lines to paste ([cluster/README.md](../cluster/README.md)).
- **Failures do not stop it.** A unit that fails is listed in `failures.csv` with the last line of its own log, and the batch goes on.
- **One merged table.** `summary_meshes.csv` has a row for each surface, `summary_scrolls.csv` a row for each scroll, `summary.json` both. Nothing in them depends on the day, the machine or how the work was split.
- **A deny-list.** `batch` refuses the 13 Grand Prize scrolls named in `batch_denylist.sha256` unless `--allow-denied` is given, so that a run cannot produce results on them by accident.

Run on 29 Dec 2026 on the 53 published surfaces of PHerc. 0172, two at a time, in a Linux virtual machine on my Mac (4 cores, 4 GB of memory): 37 s, 558 MB for the largest surface, and the four `lens` tables byte for byte those in `examples/PHerc0172/results/lens/`. Three shards and a merge gave the same summary tables as one call (`examples/PHerc0172/batch/`). Through `batch`, `run` and `rowcal` have been run on synthetic rolls (`tests/test_batch.py`) and not yet on scroll data. The same day I ran it on a cluster as a Slurm array of 4 tasks (x86_64, newer numpy and scipy): 53 surfaces, 0 failed. Its `windings.csv` agrees with the laptop's in all but 3 cells of the table, the largest difference being 27.855 against 27.854 (a relative 3.6e-05), which is rounding between processors; the record is `examples/PHerc0172/batch/cluster_run_29dec.json`.

## Side by side with an existing measure

The one side-by-side that the numbers here allow sets the curl lens beside a stretch map, on the same meshes and the same question: does the map of one winding repeat on the next? The stretch map is seamview's own: the size of the two log principal stretches of each triangle against the flat grid, averaged over the same box of nodes as the loop. The principal stretches are defined as in `flatboi`'s `triangle_stretch` (villa), but this is not `flatboi`'s L2 figure, and `flatboi` itself was not run.

**Stretch repeats better than curl on both scrolls.** The lens is therefore no better as a flattening measure, and whoever already inspects every place of high stretch will miss few places of high turn. In this comparison seamview does no better than an existing tool at that tool's task. The one place it does better anywhere is time on badly stretched windings against SLIM in libigl; in energy it is level, and `flatboi` itself was not run.

## `flat` beside SLIM

SLIM (Rabinovich and others, 2017) is the solver behind the organisers' flattening tools `slim_uv` and `flatboi`. I ran it through libigl from the same published grid, on the same triangles, with no constraints, and scored both with SLIM's own energy, the symmetric Dirichlet energy. `flatboi` itself was not run.

The two energies agree to second order in the strain, so the equal energy is expected and is a check of the code. On the hardest winding `flat` ends 2 % above SLIM, which had itself not settled after 200 iterations.

## One command for each headline number

| Headline number | Command | Read it in |
|---|---|---|
| r at the true joins and at the slid control | `python seamview.py run configs/PHerc0139.json out/` | `out/seams.json` |
| the curl and stretch maps on the next winding, PHerc. 0139 | `python analysis/lens_controls.py configs/PHerc0139.json controls.json` | `controls.json` |
| the same on PHerc. 0172 | `SEAMVIEW=. python examples/PHerc0172/scripts/pairs.py configs/PHerc0172.json out/pairs172` | the table of pairs it writes |
| the strain by spacing, before and after `flat` | `python seamview.py flat configs/PHerc0139.json out/flat` | `out/flat/flat.csv`, `out/flat/scroll.json` |
| the share of strained triangles | `python analysis/flat_scales.py configs/PHerc0139.json out/flat out/flat0139`, after the line above | `out/flat0139_hist.csv` |
| the row calibration, and curl against ink | `python registrations/reproduce.py all` | printed |
| the off-face control, every line of its rule | `python registrations/reproduce.py offface` | printed |
| every number in the README and in `docs/` against its source | `python tests/check_numbers.py` | printed; [NUMBERS.md](../NUMBERS.md) |

The first five need the public meshes, and `run` on `configs/PHerc0139.json` also needs the published ink images; the last three need no download.
