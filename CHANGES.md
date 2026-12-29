# What changed when the three working copies were merged (28 Dec 2026)

Sources: the lens copy of 27 Dec (`seamview.py` with the page lenses), the hardened copy of 27 Dec (`curlset.py` and a patch to `seamview.py`), and `rowcal.py` with its registration.

| Item | Before | Now |
|---|---|---|
| `lens` | added the page lenses to a folder made by `run` | **the hardened curl lens on any set of meshes**: mean of loops, strips, resume, look-first list. The earlier name `lens-set` still works |
| `page-lens` | was called `lens` | the same function under a name that says what it does. `run` calls it by itself unless `--no-lenses` is given |
| `rowcal` | separate file | also a subcommand, passed through unchanged. `python rowcal.py` still works |
| `curlset.py` | | not changed by one byte |
| `rowcal.py` | registered file, sha256 `80897ec6...` | **one integer cast added** in `phase_surrogate`: SciPy 1.18.1 returns ordinal ranks as floats and the registered file stops there. On SciPy 1.15.3 the surrogates of the two files are identical. After the merge a warning was added for maps with black pixels and no `--invalid-at-or-below`, and two references to files that are not shipped were removed; no number changes. The registered file is kept byte for byte in `registrations/2026-12-27-false-alarm/` |
| malformed meshes | `run` stopped with a Python error | `run` stops with a sentence that says what is wrong with the mesh; `lens` reports it and goes on |
| tests | four files in two places | the same four, unchanged, plus `test_end_to_end.py`, `test_inputs.py`, `run_all.py` and `check_numbers.py` |
| data manifest | 148 files | 185: the 37 `meta.json` files were added |
| controls of the lens | a script with fixed paths | `analysis/lens_controls.py` and `analysis/gauss_bonnet.py`, with a config as argument; `analysis/check_joins.py` is an addition |

No measure, threshold, constant or verdict rule was changed.

## After a review on 28 Dec 2026
| Fault | Now |
|---|---|
| `run` gave r 1.0 and "rows continue" for blank ink images: rounding errors were correlated | a blank strip is not measured; if no seam can be measured, `run` says so and makes no page. On PHerc. 0139 `seams.csv` and `seams.json` are the same bytes with and without this change (58 um copies) |
| LZW-compressed meshes, as published for PHerc. 0172, could not be read | `imagecodecs` added to `requirements.txt` |
| the wrong-neighbour figure hid the nearest ones | `analysis/near_neighbour.py`; label and note in the page; still and film rendered again |
| the page called the inner turns ones that "nobody has traced", which had not been checked | "not in the published set" |
| 37 ink images had to be fetched and renamed to try `run` | `configs/PHerc0139_58um.json` uses the reduced copies in this repository; the meshes are still needed |

The angle defect here sums the six triangles round a node. An earlier script of mine (October 2026) summed four grid neighbours, which is not the turn of any loop. No result in this repository uses that script.

## 29 Dec 2026: a second scroll
`configs/PHerc0172.json`, `configs/PHerc0172_all.json`, `examples/PHerc0172/` and `tests/test_second_scroll.py` were added. The shifted controls of the lens are now averaged like r, weighted by matched nodes: 0.008 in place of 0.007 on PHerc. 0139, and 0.178 in place of 0.165 for stretch. The README was shortened. No code of the lens changed.

## 29 Dec 2026: after a second review
The provenance of the published windings is not documented, and the README, the page, still 05 and the film now say what follows from that: repetition of the curl map on the next winding may be expected by construction. The sentence "so it is not node noise alone" was removed from the page, the still and the film. Holder and scanning place of PHerc. 0172 added. The file-by-file description of the outputs moved to `examples/PHerc0139/README.md`.

## 29 Dec 2026: the README rewritten and shortened
`README.md` was rewritten in the first person, with an opening that sets out the method, the existing tools and what seamview adds, and a table that sets the curl lens beside a stretch map. The prior-work table, the histories and hashes of the registrations, the face-height figures, the lesser tables of the lens, the list of what is not claimed and the description of the outputs moved to `docs/`, and `tests/check_numbers.py` traces the numbers of `README.md` and `docs/` together. Two statements were corrected: only the folders of PHerc. 0172 end in `_flatboi`, and the other tests left out of this entry did not all miss (four missed, two passed). No number, measure, threshold or verdict changed, and nothing under `registrations/` was touched.

## 29 Dec 2026: batch, a cluster pipeline, and what is not included
- `batch.py` and the subcommand `batch` run `lens`, `run` and `rowcal` over many scrolls or volumes from a manifest: resumable, in shards, with a failure list and merged tables. `batch_denylist.sha256` holds the scrolls it refuses by default. `tests/test_batch.py` was added. `cluster/` holds a Slurm array script, a merge job and a driver; they have not run on a cluster. `curlset.py` and `rowcal.py` are unchanged.
- The README opens with what the checks are for and ends with the tests that come next.
- The texts of the three registrations, their signature files and the plan of the second scroll are no longer included; their SHA-256 values are in `registrations/HASHES.sha256` and `examples/PHerc0172/PLAN.sha256`, and `registrations/reproduce.py hashes` lists them. The registered code, inputs and results are unchanged.
- The three stills and the film are no longer included. `docs/fig_seams.png`, drawn by `analysis/seam_chart.py`, takes the place of the figure in the README. One line of metadata was taken out of `page/template.html` and the page was written again from the data it holds; nothing a visitor sees has changed.
