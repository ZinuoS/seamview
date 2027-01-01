# The PHerc. 0172 example: the curl lens on a second scroll

Not a Grand Prize scroll. Geometry only: no ink image or ink value was used. 53 published segments, each in three versions on three scan volumes; the version on volume 20241024131838 is used. 44 are numbered windings (w052 to w095), nine are unnumbered pieces.

**What it is:** a check with marks fixed in advance. It is not a registration, and I did not sign it. The marks were set and the check was run by the same hand. The plan was hashed (`PLAN.sha256`) before any mesh but w087 was opened; its text is not included in this repository, and its SHA-256 is the first line of that file. The outcome and its limits are in section (f) of the main README.

| File | What |
|---|---|
| `PLAN.sha256`, `names172.csv` | the hash of the plan (rules and marks; text not included), segment names, hashes of the scripts |
| `batch/` | the same lens run through `batch` on 29 Dec 2026: manifest, merged tables, time and memory (`batch_demo.json`) |
| `scripts/` | the scripts as run; start with `run_all.sh` |
| `results/checks.json` | the verdicts |
| `results/pairs.csv` | the 43 consecutive pairs at three loop sizes. `counted` means only that no number is missing between the two; the 42 pairs that count, and the one left out, are named in `checks.json` |
| `results/floor.csv` | noise floor of each winding for six kinds of noise |
| `results/segments.csv` | every mesh, with the reason it is in or out |
| `results/meet.csv` | no two consecutive windings meet edge to edge |
| `results/after_not_planned.*` | looked at after the verdicts |
| `results/lens/` | `windings.csv`, `scroll.json`, and the look-first list. The places are not faults, and nobody has compared them with the CT |
| `figs/` | two figures with captions and alt text |
| `flat/` | the same five files as in `examples/PHerc0139/flat/`: strain before and after `flat`, by spacing and by triangle, and `flat` against SLIM |
| `data_manifest.csv` | the 212 input files with size and sha256 |

**What the outcome cannot show.** How these windings were made is not documented in the files. The organisers' spiral-fitting tutorial names the outputs of its fit `wNNN`, as these are named; the folders here are dated one by one between September and December 2025 and end in `_flatboi`. If the windings are slices of one smooth fitted model, or were resampled by a flattening step, the repetition is partly or wholly expected by construction and says little about the papyrus or about tracing faults.

**Two averages.** The r of 0.641 is weighted by matched nodes. The plan's script (`scripts/verdict.py`) took the plain mean of the shifted control over the pairs, 0.034. Weighted like r it is 0.036, which is what the main README prints. The mark, -0.10 to 0.10, is met either way.

## The two pictures

![PHerc. 0172: r of the curl map of each winding with that of the next, beside the same with one map shifted](figs/fig1_pairs.png)

*The curl map of each published winding against that of the next (blue), and the same with one map shifted (orange). If the windings are slices of one fitted model, this repetition is expected by construction. Full caption: `figs/CAPTIONS.md`. Surfaces: Vesuvius Challenge, CC BY-NC 4.0.*

![Curl maps of the numbered windings of PHerc. 0172 on their published flat grids, at one scale](figs/fig2_maps.png)

*Curl maps of the numbered windings, at one scale: orange dome-like, purple saddle-like. They show where a traced surface is not a bent flat sheet and do not show why. Surfaces: Vesuvius Challenge, CC BY-NC 4.0.*

## Run it
Put the segments at `configs/DATA/PHerc0172/segments/` (240 MB for the one version). This line has not been run:

    aws s3 cp --no-sign-request --recursive --exclude "*" --include "*-on-20241024131838-7.91um.tifxyz/*" s3://vesuvius-challenge-open-data/PHerc0172/segments/ configs/DATA/PHerc0172/segments/

Then, from the top of the repository:

    python seamview.py lens configs/PHerc0172_all.json out/lens172
    SEAMVIEW=. python examples/PHerc0172/scripts/pairs.py configs/PHerc0172.json out/pairs172

On 29 Dec 2026 both were run from this repository on the downloaded files, whose hashes match the manifest: the four lens files and `pairs.csv` came out byte for byte the same. `seamview.py` has changed since the plan was hashed (blank ink images, wording of the page); `curlset.py` and `analysis/lens_controls.py`, which do this work, have not.

`configs/PHerc0172.json` cannot be used with `run`: it names no ink images, and the windings do not meet.

Scroll: Bodleian Library, Oxford; scanned at Diamond Light Source. Data: Vesuvius Challenge, *CT Scans of Herculaneum Papyri* (https://scrollprize.org/data), CC BY-NC 4.0. Surface meshes made and published by the Vesuvius Challenge team.
