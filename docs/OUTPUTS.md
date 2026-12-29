# What each command writes

Formats in: tifxyz surfaces (folders holding `x.tif`, `y.tif`, `z.tif` and `meta.json`) and one greyscale ink-prediction image for each winding. Formats out: CSV, JSON, PNG and one offline HTML page. OME-Zarr volumes and triangular meshes are not read.

- **`run CONFIG OUT`** writes `joins.json` (the offset of each winding against the last, from geometry), `seams.csv` and `seams.json` (r at each seam, its shifted control, percentile and p), `lenses.json` and `unroll.html` (one offline file). It needs an ink image for every winding: with blank images it stops and makes no page.
- **`lens SET OUT`** writes `windings.csv` (for each mesh: the turn of an arrow carried round loops of three sizes, with stretch, area and angle distortion and a ruler figure), `scroll.json` (the same pooled), `look_first.csv` (the largest places where the turn passes the threshold, with scan coordinates, folded cells and rim flags) and `look_first_points.json` (the same as VC3D point collections). No ink image, no flattening. A malformed mesh is reported and skipped. Where a segment is published in several versions, give a set file, or each surface is counted several times.
- **`rowcal MAP`** writes `result.csv` (for each patch: the row statistic and its p) and `result.png`. A small p says "rows in this map", not ink.
- **`batch MANIFEST OUT`** writes, for each scroll or volume of the manifest, a folder with what `lens`, `run` and `rowcal` write (`SCROLL/lens/`, `SCROLL/run/`, `SCROLL/rowcal/`); `summary_meshes.csv` (a row for each surface, the columns of `windings.csv` with the scroll and volume before them), `summary_scrolls.csv` (a row for each scroll: surfaces, nodes, area, regions, the pooled turn, and the seam and row figures where `run` and `rowcal` ran), `summary.json` (both) and `failures.csv` (unit, kind, reason); and `units/` with a done file, a log and, for a failure, the reason for each unit of work. Times and memory are in `batch.log` and the done files and nowhere else.
- **`synth OUT`** writes a small synthetic roll with a config, for trying the commands with no download.

## Columns of `seams.csv`

`join`, `primary` (zero for a seam that is not counted), `r`, `control_mean` and a column for the 95 % point of the control (the same join with one side slid), `percentile`, `p`, `common_mm`, `matched_nodes`, `r_overlap_same_sheet`.

## Using the look-first list

Rows with `folded_cells` above zero come before the rest; rows with `at_rim` set come last, because edges are often rough. Go to `x, y, z` in the volume and compare the trace with the papyrus. **These places are not faults.** The papyrus may be crumpled there, or the trace may wander; the list cannot say which, and nobody has checked it against the CT. Do not pass `look_first_points.json` as corrections to `vc_grow_seg_from_seed`: it has the same format and would pull the surface towards these points.

The examples hold real outputs: `examples/PHerc0139/README.md` and `examples/PHerc0172/README.md`.
