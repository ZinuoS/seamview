# The PHerc. 0139 example

Not a Grand Prize scroll. 37 published windings, w023 to w059; w042 and w046 are set aside as duplicates of w041 and w045; one turn before w045 is reported untraced.

## Files
| File | What | Made by |
|---|---|---|
| `unroll.html` | the page, one offline file of 10.4 MB. Keys: space to play, 1 to 5 for the stages, C for the curl lens, U for the unseen lens | `run`, then the page lenses |
| `seams.csv`, `seams.json`, `joins.json` | the seam table and the geometric joins | `run`, 27 Dec 2026 |
| `lens/` | `windings.csv`, `scroll.json`, `look_first.csv`, `look_first_points.json` | `lens`, 28 Dec 2026 |
| `flat/` | `flat.csv` and `scroll.json` (strain before and after), `scales.csv` and `strain_hist.csv` (the same at eight spacings, and by triangle), `beside_slim.csv` (`flat` against SLIM on the same grid) | `flat`; `analysis/flat_scales.py`; SLIM through libigl, whose script is not included |
| `lens_controls.json`, `gauss_bonnet.json` | controls of the lens | `analysis/`, 28 Dec 2026 |
| `lenses.json` | numbers of the page lenses | `run` or `page-lens` |
| `near_neighbour.json` | the seam measure against the nearest wrong neighbours, exploratory | `analysis/near_neighbour.py`, 28 Dec 2026 |
| `reduced_ink_28dec/` | the seam table from the 58 um ink copies and the public meshes | `run` with `configs/PHerc0139_58um.json`, 28 Dec 2026 |
| `next_sheet_pairs.csv` | each winding against the next at 3 mm, from which the main README takes the controls weighted by matched nodes | `examples/PHerc0172/scripts/pairs.py`, 29 Dec 2026 |
| `data_manifest.csv` | the 185 input files with size and sha256 | |
| `not_reproducible_here/` | the comparison with a second trace that is not published, 27 Dec 2026 | |

## Get the data
The meshes are the `*.tifxyz` folders under `PHerc0139/segments/` in the organisers' open data (https://scrollprize.org/data). Put `segments/` at `configs/DATA/segments/` and the 37 ink images named in the manifest at `configs/DATA/ink/`. For `configs/PHerc0139_58um.json` the meshes are enough. The names under `ink/` are local ones (winding, two underscores, the published file name); the sha256 says which file is meant. The meshes are 111 files, 62 MB. This line has not been run, because the machines used could not reach the public bucket:

    aws s3 cp --no-sign-request --recursive --exclude "*" --include "*-on-20250728140407-9.362um.tifxyz/*" s3://vesuvius-challenge-open-data/PHerc0139/segments/ configs/DATA/segments/

## What was run again on 28 Dec 2026
From the 111 public mesh files, all of which match the manifest:

| Command | Compared with 27 Dec |
|---|---|
| `python seamview.py lens configs/PHerc0139.json out/lens` | four output files, byte for byte the same, on another processor and other library versions |
| `python analysis/lens_controls.py configs/PHerc0139.json controls.json` | 99 values on the next sheet and on w041 and w042: all equal to the three decimals recorded |
| `python analysis/gauss_bonnet.py configs/PHerc0139.json` | the same check with other random loops: largest difference 2.3e-11 degrees |
| `python analysis/check_joins.py configs/PHerc0139.json examples/PHerc0139/joins.json` | 36 joins, 180 values: no difference |
| `python seamview.py page-lens configs/PHerc0139.json OUT` on the data held in `unroll.html` | `lenses.json` equal to 1e-13 |

`run` itself was run on the 58 um ink copies shipped here: `python seamview.py run configs/PHerc0139_58um.json out58/`. Mean r 0.277 in place of 0.276, percentile 0.786 in place of 0.787, the same verdict, the same `joins.json`. Only the meshes are needed for this.

**Not run again:** `run` on the 37 published ink images, which were not available to the machines used. The seam table is the run of 27 Dec 2026. It equals the table of 25 Dec 2026 in all 204 values:

    python tests/check_registered.py examples/PHerc0139/seams.csv registrations/join_continuity/results_25dec/join_continuity.csv

**Cannot be run by anyone else:** `not_reproducible_here/`. The second trace there is one that I produced by running HerculeX, an open-source tracer by Adam Betka (MIT licence), on the same scan. I ran it as published (commit 55c91f0, no training, no code changes) with a centre line mapped from the organisers' published one; PHerc. 0139 is one of the scrolls it was developed on. The comparison is not evidence of independence.

## Using the look-first list
Open `lens/look_first.csv`. Rows with `folded_cells` above 0 come before the rest; rows with `at_rim` 1 come last, because edges are often rough. Go to `x, y, z` in the volume and compare the trace with the papyrus. **These places are not faults.** The papyrus may be crumpled there, or the trace may wander; the list cannot say which, and nobody has checked it against the CT. Do not pass `look_first_points.json` as corrections to `vc_grow_seg_from_seed`: it has the same format and would pull the surface towards these points.

## What each command writes
The same, with the columns of `seams.csv`, is in `docs/OUTPUTS.md`.

- **`run`** writes `joins.json`, `seams.csv` and `seams.json` (r at each seam, its shifted control, percentile and p), `lenses.json` and `unroll.html` (one offline file). It needs an ink image for every winding: with blank images it stops and makes no page.
- **`lens`** writes `windings.csv` (per mesh: the turn of an arrow carried round 1.5, 3.0 and 6.0 mm loops, with L2 stretch, area and angle distortion and a 10 mm ruler), `scroll.json` (the same pooled), `look_first.csv` (the largest places where the turn passes 10 degrees, with scan coordinates, folded cells and rim flags) and `look_first_points.json` (the same as VC3D point collections). No ink image, no flattening. A malformed mesh is reported and skipped (exit code 2). Where a segment is published in several versions, as for PHerc. 0172, give a set file, or each surface is counted several times.
- **`rowcal`** writes `result.csv` (per 20 mm patch: the row statistic and its p) and `result.png`. A small p says "rows in this map", not ink. Give `--invalid-at-or-below` whenever black pixels mean "no prediction", or edge patches can be flagged wrongly.
