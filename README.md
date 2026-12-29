# seamview: lay traced windings edge to edge, check every seam, and map where a traced surface is not a bent sheet

Zinuo Shi

**Preprint:** [Seams, curl and rows: geometric instruments for checking traced Herculaneum scrolls](docs/seamview_preprint.pdf)

**Why this exists.** A carbonised scroll is read from two things made by machine: surfaces traced through a CT scan, and an ink prediction sampled on them. Both are trained and judged on places believed to be good, and a whole scroll has thousands of segments that nobody can inspect by eye. seamview gives three measurements that say where a traced surface and an ink prediction can be trusted, before anyone reads from them or trains a model on them. It runs on a laptop with no GPU and no labels, on the community's tifxyz surfaces and ink images, on one scroll or on many in batch and on a cluster.

## What this is for

I developed seamview on PHerc. 0139 because the organisers' published ink prediction of it shows rows of writing that the eye can see. That makes it a place with a known answer, where an instrument can be checked. The instruments are meant for where the eye cannot decide: windings where the ink prediction is faint, patchy or disputed; whole scrolls, whose thousands of segments nobody will inspect one by one; and decisions that should not rest on an impression, such as which patches go into training an ink model, where a false positive teaches the model the wrong thing.

- `rowcal` turns "this patch is arranged in rows" into a p-value with a measured false-alarm rate, which an eye does not state. It is designed as a blind screen for text-like structure on material nobody has read, as a filter or weight for training and fine-tuning patches, and as a stopping rule when searching segments.
- `run` says whether two windings meet at the height the geometry gives, before anyone reads across the join.
- `lens` marks where a traced surface is not a bent flat sheet: a candidate mask for places where flattening or ink sampling may go wrong.

How far this is shown: the calibration holds on turned maps of a scroll with visible text. The step to faint or blank material is the blank-surface control and the blind run of "Where this goes next", and neither has been run. seamview measures; it does not itself detect ink or unwrap a scroll.

## What works today

- **The seam measure passes the mark set before the run.** On PHerc. 0139 the mean r is 0.276 over 33 true joins and -0.008 for the shifted control, and the registered mark is met at 0.787 against 0.75.
- **The row calibration holds its nominal rates on windings it never saw:** on 20 windings it was not made from, nominal 10 % and 1 % false-alarm rates came out at 6.2 % and 0.7 %, on maps turned sideways.
- **The curl map repeats on the next winding on two scrolls (r 0.665 and 0.641)**, and falls to 0.008 and 0.036 when one map is shifted. How the published windings were made is not documented, so the repetition may be expected by construction.
- **The lens returns the analytic answer on test surfaces:** zero on a bent flat sheet, and the enclosed area over the squared radius on a sphere cap (`tests/test_lens.py`).
- **It runs from public data, and one command computes the registered results again:** `python registrations/reproduce.py all`.
- **It scales.** `batch` ran the 53 published surfaces of PHerc. 0172 in 37 s in a virtual machine with 4 GB of memory, with tables byte for byte those of the single run, and `cluster/` splits the same work over a Slurm array.

**One test missed, and it shaped the next ones.** One registration carries my own signature, and it asked whether high curl marks weaker rows in the ink prediction. It missed, with effect -0.014 against a pass mark of -0.08, p 0.40. The test would have caught a moderate effect about three times in four, so a large effect is unlikely on this scroll and a small one is open. The training-mask test of "Where this goes next" is designed on that.

| Question | Result | What it enables | Kind of test, and its limit |
|---|---|---|---|
| Does the row pattern of the ink prediction carry across the joins? | **yes**, at the registered mark | a check of a join before text is read across it, and a way to set the height at which two windings meet | registered, never signed; uneven from seam to seam |
| Does the row calibration hold on windings it was not made from? | **yes** | a screen for row structure with a stated false-alarm rate | registered; the signature file records that I had not said I had read it; maps turned sideways, not blank papyrus |
| Does the curl map repeat on the next winding? | **yes, on two scrolls** | a map of where a surface is not a bent sheet, with a look-first list in scan coordinates | exploratory on PHerc. 0139, marks fixed in advance on PHerc. 0172; how the published windings were made is not documented, so the repetition may be expected by construction; one kind of smooth noise could make a map 0.87 of this size, and is above the signal there (1.04) on the second scroll; stretch repeats better |
| Does a high r settle which winding follows which? | **no**: the nearest wrong neighbours score 0.17 and 0.16, the true joins 0.27 and 0.28 on the same seams | it tells a user to pair `run` with a check of winding order | exploratory |
| Does high curl mark weaker rows in the ink prediction? | **not shown: a miss** | it fixed the design of the training-mask test | registered, signed by me |
| Is the traced face higher where the prediction is high? | no | | development only |

![The seam measure of PHerc. 0139: r at each of 34 seams beside its shifted control](docs/fig_seams.png)

*PHerc. 0139: the correlation of the row profiles of the organisers' published ink prediction across each seam between consecutive published windings, from the outer end to the inner end, beside the mean and 95 % point of the same seam with one side shifted. Blue: clears its own control alone (10). Rust: below the mean of its control (5). Grey dot: the seam across the untraced turn, not counted. Drawn by `analysis/seam_chart.py` from `examples/PHerc0139/seams.csv`. Ink prediction and surfaces: Vesuvius Challenge, CC BY-NC 4.0. Nothing in the picture is interpreted.*

**The tools that exist.** VC3D and the villa tools trace, flatten and render, and `flatboi` maps the stretch of a flattening. The spiral fitter (Henderson, arXiv 2512.04927) fits a whole scroll, reports a mean angular defect for a surface, and has scripts that render ink, measure line and column coherence, and find inconsistent windings. HerculeX (Adam Betka) is an open-source tracer. The organisers publish an ink prediction for each winding. Community tools audit single surfaces or winding order: layerslip, TIFXYZ Doctor, vc-segqa, windcheck, windaudit, ink-same-winding and others ([docs/PRIOR_WORK.md](docs/PRIOR_WORK.md)). seamview adds three commands to these: `run`, the seam check; `lens`, the curl lens, which maps by place the quantity that Henderson reports as one mean for a surface; and `rowcal`, the row calibration. `run` does not settle winding order.

**Sources and credits.** The data are the Vesuvius Challenge's (CC BY-NC 4.0), and each tool above belongs to its authors: see "Data, licence and how to cite".

**Two scrolls for the lens, one for everything else.** The curl lens covers PHerc. 0139 and PHerc. 0172; the seam check, the test of curl against ink, the row calibration and the face height rest on PHerc. 0139 alone. Neither is a Grand Prize scroll. To look without installing anything, download `examples/PHerc0139/unroll.html` (one file, 10 MB) and open it in a desktop browser.

A user gets a table that says whether rows go on at the height the geometry gives, and a list of places to look at again. Nobody has yet compared those places with the CT, so I do not know how often they are worth the look.

## Quick start

    git clone https://github.com/ZinuoS/seamview seamview && cd seamview
    python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
    python tests/run_all.py

Python 3.10 or later, no GPU. The tests need no scroll data and take one to two minutes (`TESTED.md`).

### A worked example, with no download

    python seamview.py synth demo
    python seamview.py run demo/config.json demo_out
    python seamview.py lens demo/config.json demo_lens

The opening line writes a small synthetic roll: six windings as tifxyz folders, an ink image for each, and a config. The second lays them edge to edge and writes `demo_out/seams.csv` and the offline page `demo_out/unroll.html`. The third writes `demo_lens/windings.csv` and `demo_lens/look_first.csv`.

In `seams.csv` each join has one row. `r` is the correlation of the row profiles on the two sides of the join, `control_mean` is the same with one side slid up or down, and `percentile` and `p` place r among those slides. A join whose r is below its control is a place to look at and may be sound. On the synthetic roll every winding carries the same rows, so wrong neighbours score almost as high as true joins. The demo shows the mechanics and is no evidence.

### The same on real data

Put the public meshes of PHerc. 0139 where `examples/PHerc0139/README.md` says, then:

    python seamview.py run configs/PHerc0139_58um.json out58/

This uses the reduced ink copies shipped here, so only the meshes are downloaded. Run on 28 Dec 2026 on the public meshes, it gave r 0.277, percentile 0.786 and the same verdict as the registered run.

| Result | Command |
|---|---|
| seam table and page from the published ink images | `python seamview.py run configs/PHerc0139.json out/` |
| curl lens tables and the look-first list | `python seamview.py lens configs/PHerc0139.json out/lens`, or `configs/PHerc0172_all.json`, or a folder of tifxyz meshes with `--voxel-um` |
| row calibration of one ink-prediction map | `python seamview.py rowcal MAP.png --mm-per-px 0.0577 --invalid-at-or-below 6 --out result` |
| lens, run and rowcal over many scrolls or volumes | `python seamview.py batch manifest.json out/` |
| the two registered results of 27 Dec, computed again | `python registrations/reproduce.py all` |
| every number in this file and in `docs/` against its source | `python tests/check_numbers.py` |

**Formats.** In: tifxyz surfaces (a folder or a JSON config) and greyscale ink-prediction images. Out: CSV and JSON tables, one offline HTML page, and the look-first list as a points file in VC3D's format. Not read: OME-Zarr volumes and triangular meshes. Files and columns are in [docs/OUTPUTS.md](docs/OUTPUTS.md); where to put the open data is in `examples/PHerc0139/README.md` and `examples/PHerc0172/README.md`.

### Many scrolls at once: `batch`

    python seamview.py batch manifest.json out/ --workers 4

The manifest lists scrolls or scan volumes, as JSON or CSV:

    {"scrolls": [
      {"name": "PHerc. 0172", "meshes": "DATA/PHerc0172/segments", "volume": "20241024131838", "voxel_um": 7.91},
      {"name": "PHerc. 0139", "meshes": "DATA/segments", "voxel_um": 9.362,
       "config": "PHerc0139_58um.json", "ink": "DATA/ink/*.png", "mm_per_px": 0.0577, "invalid_at_or_below": 6}
    ]}

`meshes` is a folder, a glob or a set file; `volume` picks one scan volume where a segment is published on several; `config` gives the order of the windings and their ink images for `run`; `ink` gives maps for `rowcal`. `batch` runs `lens` on every surface, and `run` and `rowcal` where their inputs are named.

- **Resumable.** Each unit of work (a surface, a scroll, a map) leaves a done file with a sha256 over its inputs, its parameters and the code. A second call skips what is finished.
- **In shards.** `--shard I/N` works on every Nth unit, so an array of N jobs shares the work, and `--merge` gathers it. `cluster/` holds the Slurm array script, the merge job and the lines to paste ([cluster/README.md](cluster/README.md)).
- **Failures do not stop it.** A unit that fails is listed in `failures.csv` with the last line of its own log, and the batch goes on.
- **One merged table.** `summary_meshes.csv` has a row for each surface, `summary_scrolls.csv` a row for each scroll, `summary.json` both. Nothing in them depends on the day, the machine or how the work was split.
- **A deny-list.** `batch` refuses the 13 Grand Prize scrolls named in `batch_denylist.sha256` unless `--allow-denied` is given, so that a run cannot produce results on them by accident.

Run on 29 Dec 2026 on the 53 published surfaces of PHerc. 0172, two at a time, in a Linux virtual machine on my Mac (4 cores, 4 GB of memory): 37 s, 558 MB for the largest surface, and the four `lens` tables byte for byte those in `examples/PHerc0172/results/lens/`. Three shards and a merge gave the same summary tables as one call (`examples/PHerc0172/batch/`). Through `batch`, `run` and `rowcal` have been run on synthetic rolls (`tests/test_batch.py`) and not yet on scroll data. The Slurm scripts were checked for syntax and rehearsed with a stand-in for `sbatch`; they have not run on a cluster.

## Before using an output

- In `rowcal` a small p says "rows in this map". It does not say ink. Give `--invalid-at-or-below` whenever black pixels mean "no prediction", or patches at the edge can be flagged wrongly.
- `lens` reports a malformed mesh and carries on (exit code 2). Where a segment is published in several versions, as for PHerc. 0172, give it a set file, or each surface is counted several times.
- **`lens` draws the mean over all loops of a size round a place. The registered curl test of section (c) used a square-level summary, and the page colours by a single square loop; the three differ.**

## Side by side with an existing measure

The one side-by-side that the numbers here allow sets the curl lens beside a stretch map, on the same meshes and the same question: does the map of one winding repeat on the next? The stretch map is seamview's own: the size of the two log principal stretches of each triangle against the flat grid, averaged over the same box of nodes as the loop. The principal stretches are defined as in `flatboi`'s `triangle_stretch` (villa), but this is not `flatboi`'s L2 figure, and `flatboi` itself was not run.

| Repetition on the next winding, mean r (the same with one map shifted) | PHerc. 0139, 33 pairs | PHerc. 0172, 42 pairs |
|---|---:|---:|
| stretch map | 0.745 (0.178) | 0.749 (0.155) |
| curl lens, mean of 3 mm loops | 0.665 (0.008) | 0.641 (0.036) |
| curl, one square 3 mm loop | 0.370 | 0.317 |

**Stretch repeats better than curl on both scrolls.** The lens is therefore no better as a flattening measure, and whoever already inspects every place of high stretch will miss few places of high turn. In no comparison here does seamview do better than an existing tool at that tool's task.

## Results

"Registered" means that the rule was written down and hashed before the scored values were computed. The texts of the three registrations and their signature files are not included in this repository; the SHA-256 of each is in `registrations/HASHES.sha256`, so that a text shown later can be checked against it. The registered code, inputs and result tables are included, and `python registrations/reproduce.py all` checks them against their hashes and computes the two results of 27 Dec again. "What was fixed in advance" says how each registration was signed. No third party stamped the hashes and times, so the order of events rests on my account.

Sections (a) to (e) are PHerc. 0139 alone. Other work on these two scrolls from the same weeks is left out: exploratory analyses, and six tests with a pass mark written down in advance, of which four missed and two passed. They ask other questions, and no result of them is used here, except one that "Where this goes next" names because it bears on the next test.

### (a) Join continuity: registered, pass

Question: when consecutive windings are laid edge to edge by geometry, does the row pattern of the ink prediction on one side of a seam carry on at the same height on the other side? Strips 15 mm wide on either side, 1 mm left out at the seam, no papyrus used twice; the height comes from the surfaces and never from the ink. The rule was hashed before the run and never signed.

| 2.399 um ink model, 15 mm strips | mean r |
|---|---:|
| across a true join (33 joins) | **0.276** (median 0.322) |
| control: the same join, one side slid up or down by 1.5 to 20 mm | -0.008 |
| all wrong neighbours together, most of them many windings away (1,056 pairs) | 0.007 |
| nearest wrong neighbours: one seam further out, one seam further in (31 pairs each; exploratory, added 28 Dec) | 0.172, 0.159 |
| ceiling: a fake seam inside one winding (35) | 0.431 |

Joint p 0.0001, the smallest that 10,000 draws can give. Mean percentile 0.787 against a pass mark of 0.75; resampling the 33 seams gives 0.71 to 0.86. **Verdict by the registered rule: rows continue, narrowly.**

- **The measure does not settle which winding follows which.** Against the nearest wrong neighbours the true join is higher in 22 and 21 of 31 pairs, by 0.093 (-0.016 to 0.208) and 0.121 (0.003 to 0.228) in the mean. A high r does not confirm a join.
- Others found that w042 repeats the sheet of w041, that w046 repeats w045 and that a turn is untraced beside them (villa issues 1547, 3060 and 3076; layerslip; vc-segqa), and layerslip published corrected windings w040 to w049 on 25 Dec 2026. This entry uses the windings as released, so the seams from w050\|w049 to w040\|w039 lie on surfaces since corrected.
- 10 of 33 seams clear their own control alone (p < 0.05); none of them survives a Holm correction over the 33; 5 fall below the mean of their control (w050|w049, w049|w048, w041|w040, w027|w026, w026|w025). The seam across the untraced turn is not counted (r -0.39).
- A registered secondary on a second ink model sits at its pass mark ([docs/REGISTRATIONS.md](docs/REGISTRATIONS.md)).

### (b) The curl lens: geometry facts with their controls (exploratory, not registered)

Carry an arrow round a small loop on a surface without twisting it. On a sheet that was only bent it comes back unchanged; the lens measures by how much it does not. **This is the Gaussian curvature integrated over the loop (Gauss-Bonnet), an existing quantity**, and the mean angle defect of a whole mesh is already used as a quality figure for scroll surfaces (Henderson, arXiv 2512.04927). Unlike stretch, it belongs to the traced surface and to no one flattening of it. `lens` draws it by place and loop size and lists the largest places with scan coordinates.

I came to it by way of holonomy. My script `holonomy.py`, committed on 14 October 2026, carried a direction round loops on a traced surface, with an error: it summed angles over four grid neighbours, which is not the turn of any loop. The present code sums the six triangles round a node. Nothing in this section was fixed in advance, and the mean of loops, the 10 degree threshold and the controls were all open to choice.

| PHerc. 0139, the 37 numbered windings, 4,389,778 nodes | |
|---|---:|
| **control 1, the neighbouring sheet:** map against the map of the next sheet out, 33 pairs | r **0.665** (lowest pair 0.29) |
| the same with one map shifted by 40 or 60 nodes | r 0.008 |
| **control 2, two published traces of one sheet** (w041 and w042, within 0.04 mm), one pair | r 0.767 (shifted 0.022) |
| **control 3, a second trace, not independent:** a trace I produced by running HerculeX on the same scan; the trace is not published; against the published windings, 84 pairings | r 0.713 (shifted 0.034); stretch r 0.200; lowest pairing 0.03 |

- **How the published windings were made is not documented in the files, and it decides what the repetition means.** Two facts point different ways. The names (`wNNN`) are those that the organisers' spiral-fitting tutorial gives the outputs of one smooth fit of a whole scroll. But the folders are dated one by one, and those of PHerc. 0172 end in `_flatboi`, the name of the organisers' flattening program. Neither settles it ([docs/RESULTS_DETAIL.md](docs/RESULTS_DETAIL.md)). **If the windings are slices of one smooth fitted model, or were resampled by a flattening step, then a curl map that repeats on the next winding is partly or wholly expected by construction, and says little about the papyrus or about tracing faults.** This bears on controls 1 and 2 and on all of section (f).
- **Control 3 is not evidence of independence.** HerculeX was written by Adam Betka (github.com/adambetka2/HerculeX, MIT licence). I ran it as published, at commit 55c91f0, with no training and no code changes. I supplied the scroll's centre line, mapped from the organisers' published one, and set the winding direction. I ran it on part of PHerc. 0139, which is one of its development scrolls. The tests I ran on its output are my own. HerculeX's benchmark folder holds cropped copies of the published windings. The two traces therefore share a scan, a centre line and a development history. So 0.713 may overstate what two independent tracers would share. Nobody else can check it. All three controls also rest on one scan.
- **Noise is not excluded.** On an exactly bent synthetic sheet, smooth noise shared over two nodes makes a map 0.87 of this size.
- Stretch repeats on the neighbouring sheet better than the turn does (0.745 against 0.665). One square loop repeats on the next sheet at 0.370 only, and the mean of loops was chosen for that reason after the numbers were seen; section (f) has it on a scroll that had no part in the choice.
- Blind spot: a trace that slides evenly onto the next sheet is still a bent flat sheet and gives zero. The lens does not find wrong-sheet errors. The distribution of the turn and the folds are in [docs/RESULTS_DETAIL.md](docs/RESULTS_DETAIL.md).

### (c) Curl against ink: registered, MISS

Question: where the traced surface has more curl, is the row pattern of the ink prediction weaker, beyond what position on the roll explains? 20 held-out windings, squares of 10 mm, scored once on 27 Dec 2026. The registration fixed the measure, the control and the pass marks. I signed it before the scoring, and the signature file was saved one second before the scoring began.

| | |
|---|---:|
| squares, windings | 486, 20 |
| T: partial rank correlation of row coherence with curl (3.0 mm loops) | 0.031 |
| control: curl maps taken from windings six or more sheets away, 5,000 draws, mean | 0.046 |
| effect (T minus control mean); pass mark -0.08 or below | **-0.014** |
| one-sided p; pass mark 0.01 or below | **0.40** |

**Verdict by the registered rule: MISS.** Neither registered secondary supports an effect or could have changed the verdict, and the optional blind rating (S3) was not done ([docs/REGISTRATIONS.md](docs/REGISTRATIONS.md)).

- **Not shown.** In simulation (60 runs for each size) the test passed 72 % of the time for a partial correlation of -0.15 and 87 % for -0.20, so a real effect of that size would have been missed about one time in four and one in eight. It passed 40 % of the time for -0.10: an effect that small is not excluded.
- Seen before the registration: the curl maps, the seam table and the ink pictures of every winding. The tested combination was the strongest of 18 tried on 15 development windings (there T -0.070, p 0.024, which as the best of 18 is not evidence).
- The test used 58 um copies of the ink prediction and the mean size of single 3.0 mm loops over the square.

### (d) Row calibration: registered, PASS on turned maps

Question: `rowcal` holds a frozen table of how row-like a patch of this ink prediction looks when the map is turned sideways, made from 15 development windings. Does the table give its nominal rates on the turned maps of 20 windings it had not seen? The registration was signed on my behalf, at my instruction, and its signature file records that I had not said I had read it.

| 20 held-out windings, 20 x 20 mm patches | nominal 10 % | nominal 1 % | nominal 0.1 % |
|---|---:|---:|---:|
| turned maps, 145 patches: observed | **6.2 %** (2.2 to 10.2) | **0.7 %** (0 to 2.2) | 0 of 145 |
| pass mark | 5 to 16 % | at most 3 % | none |
| random-phase surrogates, 725 patches | 2.3 % | 0.1 % | 0 |
| the maps as published, 145 patches, share beyond each threshold | 93.8 % | 84.1 % | 76.6 % |

**Verdict by the registered rule: PASS.**

- **This calibrates rows in a model's output against the same output turned sideways. It says nothing about ink, and no blank-surface control has been run.** "False alarm" here means "on a turned map" and nothing else. One scroll, one ink model, 58 um copies.
- The 20 windings were not untouched: aggregate rates of other row detectors on their turned maps had been read before this was registered (section 6 of the registration). No value of this statistic had been computed on them.
- A prediction of the registration that failed, and two weaknesses of the statistic, are in [docs/REGISTRATIONS.md](docs/REGISTRATIONS.md).

### (e) Face height: development only, negative

On the development windings the traced face is not measurably higher where the ink prediction is high: the step is below its threshold, and the opposite face moves as much, which a film on one face cannot do. Nothing held out was scored. Figures: [docs/RESULTS_DETAIL.md](docs/RESULTS_DETAIL.md).

### (f) The curl lens on a second scroll, PHerc. 0172: marks fixed in advance, not registered

Question: does the curl map of a winding repeat on the next one here too? The Vesuvius Challenge publishes 44 consecutively numbered windings (w052 to w095) and nine unnumbered pieces. The meshes, the rule for neighbours and three marks were written down and hashed before the meshes were opened (the plan is not included in this repository; its SHA-256 is in `examples/PHerc0172/PLAN.sha256`). **The marks were set and the check was run by the same hand. This is not a registration, and I did not sign it.** One winding, w087, had been seen before the plan, by the lens and by the row calibration on half of its ink map. Geometry only: no ink was compared.

| 3 mm loops, mean of loops | mark | PHerc. 0172 | PHerc. 0139 |
|---|---|---:|---:|
| next winding, mean r | at least 0.33 | **0.641** (42 pairs; lowest 0.176) | 0.665 (33 pairs) |
| the same with one map shifted by 40 or 60 nodes | -0.10 to 0.10 | 0.036 | 0.008 |
| pairs in which r beats its own shifted mean by 0.10 | at least 90 % | 42 of 42 | |
| noise floor over signal, median winding: the five kinds with a mark | at most 0.5 | 0.25 at most | |
| the sixth kind, noise shared over two nodes | none | **1.04, above the signal** | 0.87 |
| meshes that went through, code unchanged | all | 53 of 53 | 37 of 37 |

**All three marks are met, on one scroll and one scan volume. They show that the map repeats; they do not show why.**

- **The same team made these traces from the same scan, and how is not documented (section (b)). They may be slices of one fitted model, or neighbours may have guided one another; either way the repetition would be expected by construction and would say little about the papyrus or about tracing faults.** Noise of the sixth kind, about 13 voxels, could make a map of this size by itself.
- Stretch repeats better than curl again (side-by-side table above).
- The marks were not hard: half of the PHerc. 0139 value. Pairs share windings, so no p value is given. Three counted pairs are below 0.33 on their own.
- The windings do not meet edge to edge, so this scroll has no seam measure and no unrolling page. The pair that the plan left out and the two ways of averaging the control are in [docs/RESULTS_DETAIL.md](docs/RESULTS_DETAIL.md).

## What was fixed in advance

Four results had rules fixed before scoring: three registrations, and the marks for the second scroll. (a) was hashed and never signed. (c) carries my signature, saved before the run. (d) was signed on my behalf, at my instruction, and its signature file says: "She has not said that she read REGISTRATION_rowcal.md." (f) is a hashed plan, not a registration, and is unsigned. The hashes and the full signature texts are in [docs/REGISTRATIONS.md](docs/REGISTRATIONS.md).

The lens (b), its controls and the nearest-wrong-neighbour check were not fixed in advance. **The held-out windings were not untouched** (sections (c) and (d)). Nobody outside this project has checked any of this.

## Limitations

- **One scan volume of each scroll**; two scrolls for the lens, one for everything else.
- **How the published windings were made is not documented** (section (b)). If they come from one fitted model or a resampling step, the repetition of the curl map on both scrolls is expected by construction.
- **Noise floor.** Smooth noise shared over two nodes reaches 0.87 of the curl signal on PHerc. 0139 and 1.04 on PHerc. 0172.
- **Turned maps only** for the row calibration, and no blank-surface control.
- No single join is shown to be right (section (a)). Three joins rest on little surface contact (32, 78 and 390 matched nodes). Offsets are translations only.
- A wandering trace and a deformed sheet give the same curl map, and nothing here ties it to tracing faults or to ink.
- **Coarse ink copies.** (c), (d) and the page use the organisers' prediction reduced to 58 um a pixel. (a) used the published images, which are themselves reduced 8 times.
- **Not checkable by others:** the second trace of control 3; the code and CT cut-outs of (e).
- No comparison with another tool on the same task, no independent implementation, and no outside user.
- seamview measures and audits. It does not itself unwrap a scroll or detect ink.
- What was not run again for this release, and the limits of the page, are in [docs/RESULTS_DETAIL.md](docs/RESULTS_DETAIL.md).

**Not claimed:** that anything in the data is interpreted, that rows in a model's output are ink, that any join or the order of the windings is confirmed, that the repetition of the curl map shows a property of the papyrus, or anything about a scroll other than these two. The full list is in [docs/RESULTS_DETAIL.md](docs/RESULTS_DETAIL.md).

## Where this goes next

seamview is built to become a gate in front of ink models: a way to say, for any segment of any scroll, whether its surface and its ink prediction are fit to train on or to be read from. Five tests would establish that, and each has a result that would end its line of work.

1. **The blank-surface control for `rowcal`.** The pipeline is written and waits for cluster time; its rule will be fixed and hashed before it runs. A pass would let `rowcal` screen unread material with a false-alarm rate measured on papyrus without writing. If the ink model prints rows off the written face as often as on it, `rowcal` cannot tell the two apart, and that use ends. An earlier pair of row detectors of mine, with thresholds and no pass mark, flagged neither the inked nor the blank side on PHerc. 0172; its files are not in this repository.
2. **A blind run** on a scroll that had no part in development, with marks fixed beforehand. `batch` and `cluster/` exist for this. A pass would make the calibration a property of the method; a miss would confine it to PHerc. 0139.
3. **Curl as a training mask.** Retrain or fine-tune an ink model with and without the patches of high curl, and compare on labelled data held out. The registered test missed with 72 % power at a partial correlation of -0.15, so this is the test that can still show a small effect. No gain would end curl as a mask.
4. **Asking the team how the published windings were made.** The answer decides whether the repetition of the curl map says anything about the papyrus.
5. **The cross-resolution comparison:** the test of curl against ink and the row calibration again on the ink prediction as published, since sections (c) and (d) used copies reduced to 58 um a pixel. It would show whether those results depend on the reduction.

## Data, licence and how to cite

- Data: Vesuvius Challenge, *CT Scans of Herculaneum Papyri* (https://scrollprize.org/data), CC BY-NC 4.0. PHerc. 0139: Biblioteca Nazionale di Napoli "Vittorio Emanuele III", Officina dei Papiri Ercolanesi; scanned at ESRF, Grenoble. PHerc. 0172: Bodleian Library, Oxford; scanned at Diamond Light Source; the 53 published segments on volume 20241024131838. Surface meshes and ink predictions of both scrolls were made and published by the Vesuvius Challenge team. Giorgio Angelotti, Stephen Parsons, Sean Johnson, Elian Rafael Dal Prà, Johannes Rudolph, Paul Tafforeau, Alessandro Mirone, Paul Henderson, Hendrik Schilling, Forrest McDonald, David Josey, Youssef Nader, C. Seth Parker, W. Brent Seales. "Vesuvius Challenge - CT Scans of Herculaneum Papyri". Vesuvius Challenge.
- This repository redistributes none of the meshes. `examples/`, `docs/fig_seams.png`, `development_only/`, `registrations/2026-12-27-curl-test/inputs/` and `registrations/join_continuity/results_25dec/` hold material derived from that data and are CC BY-NC 4.0 (`LICENSE-DATA.md`).
- HerculeX: Adam Betka, MIT licence. I made the second trace of control 3 with it. None of its code and none of its output meshes are in this repository; only the comparison table is.
- Existing tools: [docs/PRIOR_WORK.md](docs/PRIOR_WORK.md) says what each tool named in the opening does. That search found no tool that checks rows across seams or maps the angle defect by place, but it left out Discord and video, and I make no claim of priority on either. None of these tools was run beside seamview.
- Code: MIT (`LICENSE`).
- Bundled in the page: three.js 0.160.0 with OrbitControls (MIT) and the Literata font (SIL Open Font License 1.1); both licences are in `page/vendor/`.
- To cite this repository: https://github.com/ZinuoS/seamview, tag `dec-2026-submission`.

## Who might use it

Someone tracing has to decide where to look again, and `lens` gives a list. Someone joining windings may want to know whether the rows go on at the height the geometry gives, and `run` gives a table. Someone with many scrolls or volumes can run all three with `batch` and split the work over a cluster. For wrong-sheet errors the checks are `find_inconsistent_windings.py` and layerslip.
