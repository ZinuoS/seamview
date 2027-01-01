# seamview: geometric checks for the surfaces and outputs that ink detection depends on

Zinuo Shi

**Preprint:** [Seams, curl and rows: geometric instruments for checking traced Herculaneum scrolls](docs/seamview_preprint.pdf)

Ink detection reads a carbonised Herculaneum scroll from two things made by machine: a surface traced through the CT scan for each winding (one turn of the rolled sheet), and a model's ink prediction on that surface. Nobody can check either by eye across a whole scroll. seamview has one tool that changes a surface and four that test one: it writes each surface again on a grid with less strain, lists the places in the scan to look at, and puts a measured error rate on the rows of an ink prediction, with no labels and no GPU.

![flat: the strain it takes out of one winding, with the grid lines as it moved them, and the strain of the grid before and after](docs/fig_flat_lead.png)

*`flat` on one winding of PHerc. 0139: (a) the strain it takes out, with the grid lines as it moved them, the movement exaggerated; (b, c) the strain before and after, on one scale. These are strain maps, and nothing has been rendered. Surface: Vesuvius Challenge, CC BY-NC 4.0.*

## Try it on your own segments

    python seamview.py flat SEGMENTS/ out/flat --voxel-um VOXEL_UM
    python seamview.py lens SEGMENTS/ out/lens --voxel-um VOXEL_UM

`SEGMENTS/` is a folder of tifxyz surfaces, `VOXEL_UM` is the voxel size of the scan in micrometres, and `lens` writes a list of places to look at, as a points file for VC3D. `flat` writes each surface again as a tifxyz: on all 81 windings of two scrolls the written grid has less strain than the published one at 0.75 mm and at 1.5 mm, and on the nodes it moves it ends at the energy of SLIM, the solver behind the existing flattening tools, in a median 4.2 s a surface. Use the written grid at 0.75 mm and above and the published one below.

## Start here

| You want | Go to |
|---|---|
| the paper: every method, figure and limit | [preprint, PDF](docs/seamview_preprint.pdf) |
| to install it, and try it with no download | [Quick start](#quick-start) |
| which tool to use, and when not to | [When to use each tool, and when not](#when-to-use-each-tool-and-when-not) |
| `flat` beside SLIM, and the lens beside a stretch map | [Side by side with existing measures](#side-by-side-with-existing-measures); winding by winding in [PHerc. 0139](examples/PHerc0139/flat/beside_slim.csv) and [PHerc. 0172](examples/PHerc0172/flat/beside_slim.csv) |
| what already existed, and what this adds | [docs/PRIOR_WORK.md](docs/PRIOR_WORK.md) |
| the formats read, and every file and column written | [docs/OUTPUTS.md](docs/OUTPUTS.md) |
| many scrolls at once, on a laptop or a Slurm cluster | [docs/METHODS.md](docs/METHODS.md), [cluster/](cluster/README.md) |
| real outputs, with the commands that made them | [examples/](examples/README.md): [PHerc. 0139](examples/PHerc0139/README.md), [PHerc. 0172](examples/PHerc0172/README.md) |
| the roll in three dimensions | [picture](docs/fig_flat_roll.jpg); [interactive page](examples/PHerc0139/unroll.html), one file to download and open in a browser, written by `run` from the template in [page/](page) |
| what was fixed in advance, what passed and what missed | [docs/REGISTRATIONS.md](docs/REGISTRATIONS.md), [What was fixed in advance](#what-was-fixed-in-advance) |
| to compute a result again | [one command for each headline number](docs/METHODS.md#one-command-for-each-headline-number); [registrations/](registrations/README.md) for the registered ones |
| the limits | [Limitations](#limitations) |
| what each file and folder is | [What is in each folder](#what-is-in-each-folder), [docs/](docs/README.md) |
| licence, data credit, citation and contact | [Data, licence and how to cite](#data-licence-and-how-to-cite) |

| Tool | What it does | Result | Code |
|---|---|---|---|
| `flat` | relaxes the grid of a surface and writes the surface again | [(g)](#g-flat-takes-strain-out-of-a-grid-and-writes-the-surface-again-not-registered) | [flat.py](flat.py) |
| `run` | lays windings edge to edge and tests the rows at each join | [(a)](#a-rows-carry-across-the-joins-registered-pass) | [seamview.py](seamview.py) |
| `lens` | maps where a traced mesh cannot be a bent sheet, with scan coordinates | [(b)](#b-the-curl-map-repeats-on-the-next-winding-and-between-traces-exploratory), [(f)](#f-the-curl-map-repeats-on-a-second-scroll-pherc-0172-marks-fixed-in-advance) | [curlset.py](curlset.py) |
| `rowcal` | gives each patch a p-value for "rows in this map" | [(d)](#d-the-row-calibration-holds-its-nominal-rates-on-held-out-windings-registered-pass) | [rowcal.py](rowcal.py) |
| off-face control | asks whose rows an ink reader prints | [(h)](#h-the-rows-of-an-ink-reader-follow-its-input-and-are-accounted-for-by-the-traced-faces-registered-pass) | [folder](registrations/2026-12-28-off-face/README.md) |
| `batch` | runs the commands over many scrolls from one manifest | [Many scrolls at once](#many-scrolls-at-once) | [batch.py](batch.py) |

## What it shows, each result beside its control

- **`flat` takes strain out of a grid.** At 0.75 mm the share of grid triangles strained by more than 4.9 % falls from 11.3 % to 4.3 % on PHerc. 0139 and from 15.8 % to 3.1 % on PHerc. 0172. The price is at node spacing, where the written grid has more strain on 40 of the 81 windings.
- **Rows line up across the joins (`run`).** With the windings of PHerc. 0139 laid edge to edge from geometry alone, the rows of the ink prediction meet at the same height: mean r 0.276 over 33 true joins against -0.008 with one side slid, under a rule hashed before the run. The next winding along also scores (0.17 and 0.16 at the nearest wrong neighbours, 0.27 and 0.28 at the true joins on the same seams), so this tests the height of a join and does not settle the order of the windings.
- **The curl lens maps where a traced mesh cannot be a bent sheet (`lens`).** It matches the analytic value to 0.014 degrees on a synthetic bump, and its map repeats on the next winding on two scrolls: r 0.665 and 0.641, against 0.008 and 0.036 when one map is shifted. The repetition may be expected by construction, because how the published windings were made is not documented.
- **The row calibration keeps its false-alarm rates (`rowcal`).** On 20 windings it was not made from, with the maps turned sideways, nominal rates of 10 % and 1 % came out at 6.2 % and 0.7 %. The table has to be fitted for each ink model.
- **The rows of an ink reader follow its input (the off-face control).** Turned input gave turned rows and slid strips gave slid rows: the share of patches flagged was 0.966 and 0.770 of that for the plain input. Moved half a sheet spacing off the traced face, the public reader Reader V3 printed rows that its output on traced faces accounts for in all but 0.8 per cent of patches. This is one reader on one scan.
- **It scales.** `batch` ran the 53 published surfaces of PHerc. 0172 in 37 s in a virtual machine with 4 GB of memory, and as a Slurm array on a cluster: 53 surfaces, 0 failed.
- **One registered test missed.** Higher curl does not mark weaker rows in the ink prediction: effect -0.014 against a pass mark of -0.08, p 0.40.

**What this makes possible.** On an unfamiliar scroll a team gets, in minutes and with no labels, four things to act on: a surface on a grid with less strain at 0.75 mm and above, a list with scan coordinates of the places where a mesh cannot be a bent sheet, a table of every seam saying whether the ink prediction lines up across it, and a p-value for row structure in every patch of a prediction. Whether those measurements predict where an ink model fails is the next experiment, and the one registered test of it so far missed. seamview measures and conditions what ink detection depends on. It does not itself detect ink or unwrap a scroll.

## Quick start

    git clone https://github.com/ZinuoS/seamview seamview && cd seamview
    python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
    python tests/run_all.py

Python 3.10 or later, no GPU. The tests need no scroll data and take one to three minutes (`TESTED.md`).

### A worked example, with no download

    python seamview.py synth demo
    python seamview.py run demo/config.json demo_out
    python seamview.py lens demo/config.json demo_lens
    python seamview.py flat demo/config.json demo_flat
    python seamview.py rowcal registrations/2026-12-27-curl-test/inputs/ink/w059.jpg --mm-per-px 0.0577 --invalid-at-or-below 6 --out demo_rows
    echo '{"scrolls": [{"name": "demo", "meshes": ".", "voxel_um": 10, "config": "config.json"}]}' > demo/manifest.json
    python seamview.py batch demo/manifest.json demo_batch --flat

The whole block takes about a minute. It writes a small synthetic roll and runs every tool: open `demo_out/unroll.html` in a browser for the result of `run`. `rowcal` reads a real ink-prediction map shipped here, and the others read the synthetic roll. That roll is an unstretched sheet, so the look-first list of `lens` is empty and `flat` has almost no strain to take out. This shows the mechanics and is no evidence. `run` prints two NumPy warnings, "invalid value encountered in divide", which are harmless.

### The same on real data

Put the public meshes of PHerc. 0139 (62 MB) where [examples/PHerc0139/README.md](examples/PHerc0139/README.md) says, then:

    python seamview.py run configs/PHerc0139_58um.json out58/

This uses the reduced ink copies shipped here, so only the meshes are downloaded. Run on 28 Dec 2026 on the public meshes, it gave r 0.277, percentile 0.786 and the same verdict as the registered run.

| Result | Command |
|---|---|
| seam table and page from the published ink images | `python seamview.py run configs/PHerc0139.json out/` |
| curl lens tables and the look-first list | `python seamview.py lens configs/PHerc0139.json out/lens`, or `configs/PHerc0172_all.json`, or a folder of tifxyz meshes with `--voxel-um` |
| row calibration of one ink-prediction map | `python seamview.py rowcal MAP.png --mm-per-px 0.0577 --invalid-at-or-below 6 --out result` |
| the grid of each surface relaxed, and the surface written again as a tifxyz | `python seamview.py flat configs/PHerc0139.json out/flat`, or a folder of tifxyz meshes with `--voxel-um` |
| lens, run and rowcal over many scrolls or volumes | `python seamview.py batch manifest.json out/`; add `--flat` for `flat` on every surface |
| the two registered results of 27 Dec, computed again | `python registrations/reproduce.py all` |
| the off-face control, computed again from the reader's maps | `python registrations/reproduce.py offface` |
| every number in this file and in `docs/` against its source | `python tests/check_numbers.py` |

### Many scrolls at once

    python seamview.py batch manifest.json out/ --workers 4

`batch` runs `lens` on every surface of every scroll in a manifest, `run` and `rowcal` where their inputs are named, and `flat` when `--flat` is given. It resumes where it stopped, splits into shards for a Slurm array ([cluster/](cluster/README.md)), lists failures without stopping, and refuses the Grand Prize scrolls unless told otherwise. On scroll data `lens` and `flat` have gone through it, and `run` and `rowcal` on synthetic rolls only. The manifest and the timings are in [docs/METHODS.md](docs/METHODS.md).

## When to use each tool, and when not

| Tool | Use it when | Do not use it for |
|---|---|---|
| `flat` | you want a surface on a grid with less strain at 0.75 mm and above, as a tifxyz, in seconds (all 81 windings of two scrolls; median 4.2 s) | work below 0.75 mm (more strain at node spacing on 40 of 81); a surface whose whole area you need (a median 0.970 and 0.974 of the area is kept, lowest 0.837); a claim about what an ink model sees (nothing has been rendered on a written grid) |
| `lens` | you want a list, with scan coordinates and as a VC3D points file, of the places where a mesh cannot be a bent sheet | finding a trace that slid onto the next sheet (it gives zero there; layerslip does that); ranking flattenings (a stretch map repeats better, 0.745 and 0.749 against 0.665 and 0.641) |
| `run` | you have consecutive windings and an ink prediction and want to know, seam by seam, whether the rows meet at the height the geometry gives | deciding which winding follows which (the next seam along scores 0.17 and 0.16 against 0.27 and 0.28); a single seam (10 of 33 clear their own control, none after a Holm correction) |
| `rowcal` | you want a p-value for row structure in each 20 mm patch of one model's map, with a false-alarm rate tested on turned maps (6.2 % at a nominal 10 %) | another ink model without fitting its table again (the frozen table gave 52.0 % and 21.1 % on a second reader); saying a patch holds ink |

## Before using an output

- In `rowcal` a small p says "rows in this map" and does not say ink. Give `--invalid-at-or-below` whenever black pixels mean "no prediction", or patches at the edge can be flagged wrongly.
- `lens` reports a malformed mesh and carries on (exit code 2). Where a segment is published in several versions, as for PHerc. 0172, give it a set file, or each surface is counted several times.
- **`lens` draws the mean over all loops of a size round a place. The registered curl test of section (c) used a square-level summary, and the page colours by a single square loop; the three differ.**

## Side by side with existing measures

| `flat` beside SLIM, same grid, same triangles: the nodes `flat` moves, not the written file | |
|---|---|
| symmetric Dirichlet energy above its minimum of 4, `flat` over SLIM after 200 iterations | 0.987 to 1.021 on 14 windings |
| time of `flat` on the five windings timed | 0.4 to 2.1 s |
| SLIM within 1 % of its own value at 200 iterations | after 4 and 5 iterations (0.3 and 0.6 s) on two windings, after 30 and 100 (6.5 and 9.3 s) on two, and not by 200 (14 s) on one |

**`flat` is level with SLIM in energy, level in time on windings that start close to isometric, and roughly 3 to 9 times quicker on those that start far from it (five windings timed).**

The stretch map is seamview's own, built on the definitions of `flatboi`, which itself was not run.

| Repetition on the next winding, mean r (the same with one map shifted) | PHerc. 0139, 33 pairs | PHerc. 0172, 42 pairs |
|---|---:|---:|
| stretch map | 0.745 (0.178) | 0.749 (0.155) |
| curl lens, mean of 3 mm loops | 0.665 (0.008) | 0.641 (0.036) |
| curl, one square 3 mm loop | 0.370 | 0.317 |

**Stretch repeats better than curl on both scrolls**, so the lens is no better as a flattening measure.

**Beside what the community already uses.** *Flattening:* `flatboi` and `slim_uv` flatten a mesh with SLIM. `flat` lowers an energy equal to SLIM's to second order on every fourth or fifth node and writes a tifxyz; on the nodes it moves it ends at SLIM's energy (0.987 to 1.021 on 14 windings) and it is roughly 3 to 9 times quicker on windings that start far from isometric. It is a quick relaxation at 0.75 mm, and it does not replace `flatboi` below that spacing; `flatboi` itself was not run. *Surface quality:* VC3D and `flatboi` map L2 and Linf stretch, TIFXYZ Doctor audits one surface, Henderson reports the mean angle defect of a surface, and layerslip finds sheet switches. `lens` draws that same angle defect by place and loop size with scan coordinates. Stretch repeats on the next winding better than curl, and `lens` does not find sheet switches. *Ink:* `get_ink_metrics.py` measures line and column coherence of a render, and ink readers such as Reader V3 print the maps. `run` and `rowcal` add a shifted control at every seam and a false-alarm rate tested on turned maps. They measure rows in a model's output and do not detect ink. Each tool is described in [docs/PRIOR_WORK.md](docs/PRIOR_WORK.md).

## Results

"Registered" means that the rule was written down and hashed before the scored values were computed. The registration texts are not in this repository. Their SHA-256 values are, with the registered code, inputs and results, and `python registrations/reproduce.py all` and `python registrations/reproduce.py offface` compute the registered results again. No third party stamped the hashes and times, so the order of events rests on my account.

The curl lens and `flat` cover PHerc. 0139 and PHerc. 0172, and the other results, sections (a) to (e) and (h), rest on PHerc. 0139 alone. Neither is a Grand Prize scroll. Other work is left out: exploratory analyses, six tests with a pass mark written down in advance, of which four missed and two passed, and one test on another scroll that is void. Twelve tests had a pass mark fixed beforehand and were run between 25 and 30 December 2026: six passed, five missed and one is void. Detail is in [docs/RESULTS_DETAIL.md](docs/RESULTS_DETAIL.md) and [docs/REGISTRATIONS.md](docs/REGISTRATIONS.md).

### (a) Rows carry across the joins: registered, pass

When consecutive windings are laid edge to edge by geometry, the row pattern of the ink prediction on one side of a seam carries on at the same height on the other. The height comes from the surfaces and never from the ink. The rule was hashed before the run, and I did not sign it.

![The seam measure of PHerc. 0139: r at each of 34 seams beside its shifted control](docs/fig_seams.png)

*The row pattern of the ink prediction carries across most joins of PHerc. 0139: r at each seam between consecutive windings, beside the mean and 95 % point of the same seam with one side shifted. Ink prediction and surfaces: Vesuvius Challenge, CC BY-NC 4.0.*

| 2.399 um ink model, 15 mm strips | mean r |
|---|---:|
| across a true join (33 joins) | **0.276** (median 0.322) |
| control: the same join, one side slid up or down by 1.5 to 20 mm | -0.008 |
| all wrong neighbours together, most of them many windings away (1,056 pairs) | 0.007 |
| nearest wrong neighbours: one seam further out, one seam further in (31 pairs each; exploratory, added 28 Dec) | 0.172, 0.159 |
| ceiling: a fake seam inside one winding (35) | 0.431 |

Joint p 0.0001, the smallest that 10,000 draws can give. Mean percentile 0.787 against a pass mark of 0.75; resampling the 33 seams gives 0.71 to 0.86. **Verdict by the registered rule: rows continue, narrowly.**

### (b) The curl map repeats on the next winding and between traces: exploratory

Carry an arrow round a small loop on a surface without twisting it. On a sheet that was only bent it comes back unchanged, and the lens measures the angle by which it does not. That angle is the turn, the Gaussian curvature integrated over the loop, and unlike stretch it belongs to the traced surface and to no one flattening of it. Nothing in this section was fixed in advance.

| PHerc. 0139, the 37 numbered windings, 4,389,778 nodes | |
|---|---:|
| **control 1, the neighbouring sheet:** map against the map of the next sheet out, 33 pairs | r **0.665** (lowest pair 0.29) |
| the same with one map shifted by 40 or 60 nodes | r 0.008 |
| **control 2, two published traces of one sheet** (w041 and w042, within 0.04 mm), one pair | r 0.767 (shifted 0.022) |
| the same for the other duplicate pair, w045 and w046 | r 0.976 (shifted 0.003) |
| **control 3, a second trace, not independent:** a trace I produced by running HerculeX on the same scan; the trace is not published; against the published windings, 84 pairings | r 0.713 (shifted 0.034); stretch r 0.200; lowest pairing 0.03 |

- **How the published windings were made is not documented, and it decides what the repetition means.** If the windings are slices of one smooth fitted model, or were resampled by a flattening step, a curl map that repeats on the next winding is partly or wholly expected by construction, and says little about the papyrus or about tracing faults.
- The second trace of control 3 shares a scan, a centre line and a development history with the published one, so it is no evidence of independence. A trace that slides evenly onto the next sheet gives zero, so the lens does not find wrong-sheet errors.
- Papyrus, trace and smooth node noise are not told apart: noise shared over two nodes makes a map of the same size (0.87 and 1.04 of the signal).

### (c) Higher curl does not mark weaker rows: registered, MISS

Where the traced surface has more curl, the row pattern of the ink prediction is not measurably weaker beyond what position on the roll explains. This is the one registration that I signed, and I signed it before the scoring.

| | |
|---|---:|
| squares, windings | 486, 20 |
| T: partial rank correlation of row coherence with curl (3.0 mm loops) | 0.031 |
| control: curl maps taken from windings six or more sheets away, 5,000 draws, mean | 0.046 |
| effect (T minus control mean); pass mark -0.08 or below | **-0.014** |
| one-sided p; pass mark 0.01 or below | **0.40** |

**Verdict by the registered rule: MISS.** Neither registered secondary supports an effect or could have changed the verdict, and the optional blind rating (S3) was not done ([docs/REGISTRATIONS.md](docs/REGISTRATIONS.md)).

- **Not shown.** In simulation (60 runs for each size) the test passed 72 % of the time for a partial correlation of -0.15 and 87 % for -0.20, so a real effect of that size would have been missed about one time in four and one in eight. It passed 40 % of the time for -0.10: an effect that small is not excluded.

### (d) The row calibration holds its nominal rates on held-out windings: registered, PASS

`rowcal` holds a frozen table of how row-like a patch of this ink prediction looks when the map is turned sideways, made from 15 development windings. A nominal rate is the false-alarm rate that the table promises. On the turned maps of the held-out windings the table kept those rates. The rule and its pass marks were registered before the scoring.

| 20 held-out windings, 20 x 20 mm patches | nominal 10 % | nominal 1 % | nominal 0.1 % |
|---|---:|---:|---:|
| turned maps, 145 patches: observed | **6.2 %** (2.2 to 10.2) | **0.7 %** (0 to 2.2) | 0 of 145 |
| pass mark | 5 to 16 % | at most 3 % | none |
| random-phase surrogates, 725 patches | 2.3 % | 0.1 % | 0 |
| the maps as published, 145 patches, share beyond each threshold | 93.8 % | 84.1 % | 76.6 % |

**Verdict by the registered rule: PASS.**

- **This calibrates rows in a model's output against the same output turned sideways. It says nothing about ink, and no result on a surface without writing is reported here.** Turning a map also turns the fibres, so a horizontal fibre texture that a model prints would count as rows. "False alarm" here means "on a turned map" and nothing else. One scroll, one ink model, 58 um copies.

### (e) The traced face is not higher where the prediction is high: development only

On the development windings the traced face is not measurably higher where the ink prediction is high: the step is below its threshold, and the opposite face moves as much, which a film on one face cannot do. Nothing held out was scored. Figures: [docs/RESULTS_DETAIL.md](docs/RESULTS_DETAIL.md).

### (f) The curl map repeats on a second scroll, PHerc. 0172: marks fixed in advance

Question: does the curl map of a winding repeat on the next one here too? The Vesuvius Challenge publishes 44 consecutively numbered windings (w052 to w095) and nine unnumbered pieces. The meshes, the rule for neighbours and three marks were written down and hashed before the meshes were opened (the plan is not included in this repository; its SHA-256 is in `examples/PHerc0172/PLAN.sha256`). **The marks were set and the check was run by the same hand. This is not a registration, and I did not sign it.** One winding, w087, had been seen before the plan, by the lens and by the row calibration on half of its ink map. Geometry only: no ink was compared.

| 3 mm loops, mean of loops | mark | PHerc. 0172 | PHerc. 0139 |
|---|---|---:|---:|
| next winding, mean r | at least 0.33 | **0.641** (42 pairs; lowest 0.176) | 0.665 (33 pairs) |
| the same with one map shifted by 40 or 60 nodes | -0.10 to 0.10 | 0.036 | 0.008 |
| pairs in which r beats its own shifted mean by 0.10 | at least 90 % | 42 of 42 | |
| noise floor over signal, median winding: the five kinds with a mark | at most 0.5 | 0.25 at most | |
| the sixth kind, noise shared over two nodes | none | **1.04, above the signal** | 0.87 |
| meshes that went through, code unchanged | all | 53 of 53 | 37 of 37 |

**All three marks are met, on one scroll and one scan volume. They show that the map repeats and do not show why.**

- **The same team made these traces from the same scan, and how is not documented (section (b)). They may be slices of one fitted model, or neighbours may have guided one another; either way the repetition would be expected by construction and would say little about the papyrus or about tracing faults.** Noise of the sixth kind, about 13 voxels, could make a map of this size by itself.

### (g) `flat` takes strain out of a grid and writes the surface again: not registered

A tifxyz grid is a flattening: each node has a place in the flat grid and a place in the scan, and strain is the stretch between the two. `flat` moves every fourth or fifth node (0.75 mm) in the plane until the strain stops falling, and writes the same surface again as a tifxyz on the relaxed grid, the written grid. It takes seconds a surface, and `batch --flat` does a scroll unattended.

![flat: the strain it takes out of one winding, with the grid lines as it moved them, and the strain of the grid before and after](docs/fig_flat_lead.png)

| Strain rms, median over windings: published grid to written grid (windings on which the written grid is lower) | PHerc. 0139 | PHerc. 0172 |
|---|---:|---:|
| every node (0.19 and 0.16 mm) | 2.48 % to 2.68 % (9 of 37) | 2.73 % to 2.52 % (32 of 44) |
| every second node (0.37 and 0.32 mm) | 2.64 % to 2.48 % (37 of 37) | 2.74 % to 2.33 % (36 of 44) |
| every fourth or fifth node (0.75 and 0.79 mm), the spacing that is fitted | 3.21 % to 2.48 % (37 of 37) | 3.16 % to 2.12 % (44 of 44) |
| every eighth or tenth node (1.50 and 1.58 mm) | 4.40 % to 3.54 % (37 of 37) | 4.24 % to 3.12 % (44 of 44) |

**Use the written grid for work at 0.75 mm and above, and not below.** At 0.75 mm and at 1.5 mm it has less strain than the published grid on all 81 windings. At node spacing it has more on 40 of the 81.

**Why 0.75 mm.** The rows of the ink prediction on PHerc. 0139 repeat every 5.01 mm on the development windings, so strain at 0.75 mm and above is strain at the scale of the rows, and strain at node spacing (0.19 and 0.16 mm) is at the scale of the roughness of a trace. `flat` fits at 0.75 mm and so takes out the strain at the scale of the rows at some cost at node spacing: on PHerc. 0139 the strain rms at node spacing rises from 2.48 % to 2.68 %, and at 0.75 mm it falls from 3.21 % to 2.48 %. Against sheets with roughness smoothed over two nodes, 7 of 37 and 26 of 44 windings shed more than such a sheet would, and those are mostly the windings with the largest published strain; on the other 48 the gain is what a regular grid on a sheet with that relief sheds.

- All 18,336,271 written nodes lie within 0.00057 voxels of the input surface, and `flat` refuses to write a grid with a triangle turned over.
- Nothing has been rendered on a written grid, `flatboi` itself was not run, and no rule here was signed. The nulls, the SLIM timings and what is left unwritten are in [docs/RESULTS_DETAIL.md](docs/RESULTS_DETAIL.md).

### (h) The rows of an ink reader follow its input and are accounted for by the traced faces: registered, PASS

Before the rows of an ink reader are used as a screen, this control asks whether they belong to the papyrus the reader was shown or to the reader. It moves the reader off the traced face (arm H, half the spacing to the next traced sheet outward; arm O, the outward face read the other way up), turns its input (arm R) and slides strips of its input (arm X), and it counts the rows that the reader's output on traced faces does not account for. The reader is Reader V3 by Domenico Russo (`reader-v3`, MIT licence), run with the Vesuvius Challenge team's inference code.

![The off-face control: the reader's output for five inputs on one winding, the share of patches flagged on every held-out winding by arm, and each line of the rule against its mark](docs/fig_offface.png)

*The rows that Reader V3 prints follow its input and are accounted for by the traced faces in its window: (a) its output on one winding for each arm, with flagged patches outlined in blue; (b) the share of patches flagged on every held-out winding; (c, d) each line of the rule, its mark as a bar. Registered: sha256 `59de61a0`. A flagged patch says "rows in this output" and does not say ink. Surfaces and scan: Vesuvius Challenge, CC BY-NC 4.0.*

| Line of the registered rule | Mark | Result |
|---|---|---:|
| Gate 1, sight: share of W patches flagged | at least 0.50 | **0.613** (87 of 142) |
| Gate 2, calibration: turned W over the nominal 10 % threshold | 5 to 16 % | **5.6 %** (8 of 142) |
| Gate 2, calibration: turned W over the nominal 1 % threshold | at most 3 % | **1.4 %** (2 of 142) |
| Rotation: share flagged on R over share flagged on W | at least 0.6 | **0.966** |
| Rotation: turned R less turned W | at most 0.03 | -0.007 |
| Strips: share flagged on X less share flagged on X' | at most 0.05 | 0.021 |
| Strips: share flagged on Xb over share flagged on W | at least 0.6 | **0.770** |
| Gate 3, attribution: row amplitude that slid candidates remove, H and O | at most 0.40 | 0.048 and 0.051 |
| U of arm H: unexplained over scored | at most 0.03 | **0.008** (1 of 124; 46 flagged) |
| U of arm O: unexplained over scored | at most 0.03 | 0.008 (1 of 130; 2 flagged) |

**Verdict by the registered rule: PASS.** On 20 held-out windings of PHerc. 0139, rows printed by reader-v3 half a spacing off the traced face and on the outward face were accounted for by the output on traced faces in all but 0.8 per cent of patches; turned input gave turned rows; slid strips gave slid rows. Depth class: depth-tolerant, so that half a spacing off the reader still prints this sheet's face.

- **Arm H carries the result.** Of its 124 scored patches 46 are flagged and one is unexplained, and the true candidates remove 0.727 of the row amplitude where the slid ones remove 0.048. Arm O is nearly empty: read the other way up, the reader prints rows on 2 of 142 patches, so its U line had almost nothing to attribute.

- **Limits.** In arm H the window still holds the winding's own face at 85 % of nodes and the next traced face at 53 %. The arms are off the traced face and none is a surface free of writing, so the control measures attribution and depth tolerance and gives no false-alarm rate on papyrus without writing. Gate 2 passed by one patch, after the frozen table failed for this reader and was fitted again by rule. This is one reader on one scan, not the model behind the organisers' published maps, and a pass does not say that any patch carries ink.
- **How it was fixed.** The rule and its pass marks were registered on 30 Dec 2026 at 04:51 UTC, with sha256 `59de61a0e57266c1c236ebc6703fac8ba68c7661a98cbe54a537ff5eca1c10fb`, before any output of the reader on the held-out windings existed. The registration is hashed and not signed, and the scorer ran once. The scorer checks for a record file carrying that hash before it runs; the record does not say that I had read the text, and it is not in this repository. The text is not here either: its sha256 is published, and the scorer, the reader's maps and the result are in [registrations/2026-12-28-off-face/](registrations/2026-12-28-off-face/README.md), whose README defines the arms and gives the remaining limits.

## What was fixed in advance

Five results had rules fixed before scoring: four registrations, and the marks for the second scroll. I signed one registration before its run, (c). The other three were registered and hashed in advance, and I did not sign them: (a), (d) and (h). Their records do not show that I had read the texts before the runs. The signature file of (d) is quoted in [docs/REGISTRATIONS.md](docs/REGISTRATIONS.md). (f) is a hashed plan and not a registration. The lens (b), its controls and `flat` were not fixed in advance. The held-out windings were not untouched, because other analyses had looked at them before. Nobody outside this project has checked any of this.

## Limitations

- **One scan volume of each scroll**; two scrolls for the lens and `flat`, one for everything else.
- **How the published windings were made is not documented.** If they come from one fitted model or a resampling step, the repetition of the curl map on both scrolls is expected by construction.
- **Turned maps and one reader.** The row calibration is tested on turned maps and the off-face control on one reader, and neither gives a false-alarm rate on papyrus without writing.
- No listed place of high curl and no low seam has been compared with the CT, and no single join is shown to be right. A wandering trace and a deformed sheet give the same curl map, and nothing here ties it to tracing faults or to ink.
- **Coarse ink copies.** (c), (d) and the page use the organisers' prediction reduced to 58 um a pixel.
- No outside user, and apart from SLIM beside `flat` no comparison with another tool on the same task.

**Not claimed:** that anything in the data is interpreted, that rows in a model's output are ink, that any join or the order of the windings is confirmed, that the repetition of the curl map shows a property of the papyrus, or anything about a scroll other than these two. The full list is in [docs/RESULTS_DETAIL.md](docs/RESULTS_DETAIL.md).

## Where this goes next

seamview is meant to stand in front of ink models and give a measured answer, for any segment of any scroll, to whether its surface and its ink prediction are fit to train on or to be read from. Five steps lead there.

1. **A blind run** on a scroll that had no part in development, with the marks and the way the table is fitted fixed beforehand. A pass would make the calibration a property of the method, and a miss would confine it to PHerc. 0139.
2. **A false-alarm rate on a surface known to carry no writing,** which the traced windings of PHerc. 0139 do not offer.
3. **Curl as a training mask.** Retrain an ink model with and without the patches of high curl and compare on labelled data held out. The registered miss makes a large gain unlikely and leaves a small one open.
4. **Asking the team how the published windings were made,** which decides whether the repetition of the curl map says anything about the papyrus.
5. **The cross-resolution comparison:** sections (c) and (d) again on the ink prediction as published.

## What is in each folder

| Path | What it holds |
|---|---|
| `seamview.py`, `flat.py`, `curlset.py`, `rowcal.py`, `batch.py` | the tools; every one is called through `python seamview.py COMMAND` (`curlset.py` is `lens`) |
| [docs/](docs/README.md) | the preprint, the figures and the reference pages |
| [examples/](examples/README.md) | real outputs for two scrolls, with the interactive page of the roll and the tables of `flat` beside SLIM |
| [configs/](configs) | the winding lists that the commands read |
| [cluster/](cluster/README.md) | the Slurm scripts |
| [registrations/](registrations/README.md) | code, inputs and results of the registered tests, and `reproduce.py` |
| [tests/](tests), [TESTED.md](TESTED.md) | the tests, and the machines they ran on |
| [analysis/](analysis) | scripts for the controls and charts quoted in `docs/` |
| [development_only/](development_only/face_height/README.md) | the tables of one negative result, section (e) |
| [page/](page) | the template and libraries of the interactive page that `run` writes |
| [NUMBERS.md](NUMBERS.md) | every number in this file and in `docs/`, with the file it comes from |
| [CHANGES.md](CHANGES.md) | the change log |
| [LICENSE](LICENSE), [LICENSE-DATA.md](LICENSE-DATA.md), [CITATION.cff](CITATION.cff) | the licence of the code, the licence of the derived data, and how to cite |
| `batch_denylist.sha256` | the scrolls that `batch` refuses by default |

## Data, licence and how to cite

- Data: Vesuvius Challenge, *CT Scans of Herculaneum Papyri* (https://scrollprize.org/data), CC BY-NC 4.0. PHerc. 0139: Biblioteca Nazionale di Napoli "Vittorio Emanuele III", Officina dei Papiri Ercolanesi; scanned at ESRF, Grenoble. PHerc. 0172: Bodleian Library, Oxford; scanned at Diamond Light Source; the 53 published segments on volume 20241024131838. Surface meshes and ink predictions of both scrolls were made and published by the Vesuvius Challenge team. Giorgio Angelotti, Stephen Parsons, Sean Johnson, Elian Rafael Dal Prà, Johannes Rudolph, Paul Tafforeau, Alessandro Mirone, Paul Henderson, Hendrik Schilling, Forrest McDonald, David Josey, Youssef Nader, C. Seth Parker, W. Brent Seales. "Vesuvius Challenge - CT Scans of Herculaneum Papyri". Vesuvius Challenge.
- This repository redistributes none of the meshes. `examples/`, the figures in `docs/`, `development_only/`, `registrations/2026-12-27-curl-test/inputs/`, `registrations/join_continuity/results_25dec/` and the maps and geometry in `registrations/2026-12-28-off-face/` hold material derived from that data and are CC BY-NC 4.0 ([LICENSE-DATA.md](LICENSE-DATA.md)).

- Reader V3 (`reader-v3`): Domenico Russo, MIT licence, https://huggingface.co/domenicor046/reader-v3. The checkpoint I ran is identified by its sha256, `ea405417450abd8ace1b8ff79ebce3adb646c5e48ab95da46844d77efe984d8a`. It is not in this repository; the maps it printed are, in `registrations/2026-12-28-off-face/`.
- HerculeX: Adam Betka, MIT licence. I made the second trace of control 3 with it. None of its code and none of its output meshes are in this repository; only the comparison table is.
- Existing tools: [docs/PRIOR_WORK.md](docs/PRIOR_WORK.md) says what each existing tool does: VC3D and the villa tools, `flatboi`, the spiral fitter of Henderson, HerculeX, layerslip and the community's audit tools. That search found no tool that checks rows across seams or maps the angle defect by place, but it left out Discord and video, and I make no claim of priority on either. None of these tools was run beside seamview.
- Code: MIT ([LICENSE](LICENSE)).
- Bundled in the page: three.js 0.160.0 with OrbitControls (MIT) and the Literata font (SIL Open Font License 1.1); both licences are in `page/vendor/`.
- **How to cite.** Zinuo Shi, *Seams, curl and rows: geometric instruments for checking traced Herculaneum scrolls*, [preprint](docs/seamview_preprint.pdf), and this repository, https://github.com/ZinuoS/seamview, tag `dec-2026-submission` ([CITATION.cff](CITATION.cff)).
- **Contact.** Open an issue on GitHub for questions and faults; my address is on the first page of the [preprint](docs/seamview_preprint.pdf).
