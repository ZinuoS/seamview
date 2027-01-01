# Results in detail: what the main README points to

Some results on this page were fixed in advance and some were not, and each section says which.

**Contents:**

- [The curl lens on PHerc. 0139: geometry facts](#the-curl-lens-on-pherc-0139-geometry-facts)
- [How the published windings were made: the two facts](#how-the-published-windings-were-made-the-two-facts)
- [The page's exploratory views](#the-pages-exploratory-views)
- [(e) Face height: development only, negative](#e-face-height-development-only-negative)
- [(f) The second scroll: the pair left out, and two averages](#f-the-second-scroll-the-pair-left-out-and-two-averages)
- [Smaller limits](#smaller-limits)
- [Not claimed](#not-claimed)
- [Detail by test](#detail-by-test)
- [(a) Join continuity: registered, pass](#a-join-continuity-registered-pass)
- [(b) The curl lens: geometry facts with their controls (exploratory, not registered)](#b-the-curl-lens-geometry-facts-with-their-controls-exploratory-not-registered)
- [(c) Curl against ink: registered, MISS](#c-curl-against-ink-registered-miss)
- [(d) Row calibration: registered, PASS on turned maps](#d-row-calibration-registered-pass-on-turned-maps)
- [(f) The curl lens on a second scroll, PHerc. 0172: marks fixed in advance, not registered](#f-the-curl-lens-on-a-second-scroll-pherc-0172-marks-fixed-in-advance-not-registered)
- [(g) `flat`: how much of a grid's strain is the grid's, and the surface written again (not registered)](#g-flat-how-much-of-a-grids-strain-is-the-grids-and-the-surface-written-again-not-registered)
- [(h) The off-face control: whose rows does an ink reader print? Registered, PASS](#h-the-off-face-control-whose-rows-does-an-ink-reader-print-registered-pass)
- [Limitations](#limitations)

## The curl lens on PHerc. 0139: geometry facts

| PHerc. 0139, the 37 numbered windings | |
|---|---:|
| Gauss-Bonnet: 12,394 random loops, enclosed defects against the turning of the boundary, largest difference (an identity for any grid of points: it checks the arithmetic, not the papyrus) | 2.3e-11 degrees |
| turn round 3.0 mm loops, mean of loops: median, 95 % point, share above 10 degrees | 1.2, 5.9 degrees, 1.6 % |
| the same for one square loop | 3.3, 16.6 degrees, 13.3 % |
| places above 10 degrees found; listed (10 at most per mesh); of those with folded cells; at a rim | 659; 353; 36; 152 |
| 10 mm ruler on the flat grid within 0.25 mm of its length on the surface | 94 % of places |

- The largest turns are mostly folds, which `check_sheet_grid.py` already counts: of the listed places, 26 of the 34 above 45 degrees hold folded cells, 8 of the 70 between 20 and 45, and 2 of the 249 below 20.
- Nobody has compared a listed place with the CT.

## How the published windings were made: the two facts

`meta.json` says nothing. The organisers' spiral-fitting tutorial names the per-winding outputs of its fit `wNNN`, the naming of both scrolls here, and describes one smooth fit of a whole scroll (stored copy of 29 Dec 2026). It does not say that the published windings of these two scrolls were made that way. Against that, the published folders are dated one by one: those of PHerc. 0139 from January 2025 to March 2026, and those of PHerc. 0172 from September to December 2025, minutes to days apart. The 53 folders of PHerc. 0172 end in `_flatboi`, the name of the organisers' flattening program; those of PHerc. 0139 do not. Neither settles it. If the windings are slices of one smooth fitted model, or were resampled by a flattening step, a curl map that repeats on the next winding is partly or wholly expected by construction.

## The page's exploratory views

The page colours by one square loop and also shows a model of inner turns that are not in the published set and a row period of the ink signal (4.84 mm, 52 of 112 blocks). These are exploratory views. For one square loop of 1.5 mm the neighbouring-sheet figure on the page is r 0.35. The inner turns are a model and not a measurement.

## (e) Face height: development only, negative

Asked on 15 development windings at 9.362 um: is the traced face higher where the ink prediction is high, as a film on that face would make it? Found: 0.71 um (0.14 to 1.25) against a threshold of 1.0 fixed beforehand, with the opposite face moving by 0.75 um, which a film on one face cannot do. Nothing held out was scored. Using curl as a weight changed nothing (0.71 to 0.70 um). The numbers are in `development_only/face_height/`; the code and the CT data are not in this repository, so this cannot be reproduced from here.

## (f) The second scroll: the pair left out, and two averages

- w076 and w075 were left out by the plan's rule, because they lie on one sheet over much of their area; with them r is 0.639.
- Every r and its control are weighted by matched nodes. The plan's own script left the controls unweighted, which gives 0.034 and 0.007.
- The marks were half of the PHerc. 0139 value, and whoever set them also ran the check.

## Smaller limits

- **Not run again for this release:** `run` on the published ink images, which could not be reached from the machines used on 28 Dec 2026. The seam table is the run of 27 Dec. `run` on the 58 um copies was run again, and all 36 join offsets come out of the public meshes exactly as recorded.
- **Software rendering only.** The page was checked in headless Chrome with software WebGL at two window sizes. It has not been seen on a real graphics card, a phone, Safari or Firefox.
- The motion in the page is a drawn interpolation between two real sets of coordinates. It simulates nothing.
- The points file for VC3D was written to match the loader's source code and has not been opened in VC3D.
- By the ruler figure above, the published flattening is tight; nothing here says it is wrong anywhere.
- Earlier, unpublished versions of the page, the still and the film said of the curl map "so it is not node noise alone". That conclusion is withdrawn.

## Not claimed

That anything in the data is interpreted; that rows in a model's output are ink; that any join, or the order of the windings, is confirmed or could be by the seam measure; that the published flattening is wrong anywhere; that the lens improves on stretch metrics, or any of this on an existing tool; that the repetition of the curl map shows a property of the papyrus or rules out noise of the trace; that the inner turns of the page's unseen lens are measured (about 34 turns and 0.79 m of sheet, 0.70 to 0.85, come from a model that assumes a solid core packed like the traced part); that any of this was done before anyone else, since nobody has checked priority; anything about a scroll other than these two.

## Detail by test

### (a) Join continuity: registered, pass

Question: when consecutive windings are laid edge to edge by geometry, does the row pattern of the ink prediction on one side of a seam carry on at the same height on the other side? Strips 15 mm wide on either side, 1 mm left out at the seam, no papyrus used twice; the height comes from the surfaces and never from the ink. The rule was hashed before the run and never signed.

- Others found that w042 repeats the sheet of w041, that w046 repeats w045 and that a turn is untraced beside them (villa issues 1547, 3060 and 3076; layerslip; vc-segqa), and layerslip published corrected windings w040 to w049 on 25 Dec 2026. This entry uses the windings as released, so the seams from w050\|w049 to w040\|w039 lie on surfaces since corrected.
- 10 of 33 seams clear their own control alone (p < 0.05); none of them survives a Holm correction over the 33; 5 fall below the mean of their control (w050|w049, w049|w048, w041|w040, w027|w026, w026|w025). The seam across the untraced turn is not counted (r -0.39).
- A registered secondary on a second ink model sits at its pass mark ([docs/REGISTRATIONS.md](REGISTRATIONS.md)).

- **The measure does not settle which winding follows which.** Against the nearest wrong neighbours the true join is higher in 22 and 21 of 31 pairs, by 0.093 (-0.016 to 0.208) and 0.121 (0.003 to 0.228) in the mean. A high r does not confirm a join.

### (b) The curl lens: geometry facts with their controls (exploratory, not registered)

I came to it by way of holonomy. My script `holonomy.py`, committed on 14 October 2026, carried a direction round loops on a traced surface, with an error: it summed angles over four grid neighbours, which is not the turn of any loop. The present code sums the six triangles round a node. Nothing in this section was fixed in advance, and the mean of loops, the 10 degree threshold and the controls were all open to choice.

- **How the published windings were made is not documented in the files, and it decides what the repetition means.** Two facts point different ways. The names (`wNNN`) are those that the organisers' spiral-fitting tutorial gives the outputs of one smooth fit of a whole scroll. But the folders are dated one by one, and those of PHerc. 0172 end in `_flatboi`, the name of the organisers' flattening program. Neither settles it ([docs/RESULTS_DETAIL.md](RESULTS_DETAIL.md)). **If the windings are slices of one smooth fitted model, or were resampled by a flattening step, then a curl map that repeats on the next winding is partly or wholly expected by construction, and says little about the papyrus or about tracing faults.** This bears on controls 1 and 2 and on all of section (f).
- **Control 3 is not evidence of independence.** HerculeX was written by Adam Betka (github.com/adambetka2/HerculeX, MIT licence). I ran it as published, at commit 55c91f0, with no training and no code changes. I supplied the scroll's centre line, mapped from the organisers' published one, and set the winding direction. I ran it on part of PHerc. 0139, which is one of its development scrolls. HerculeX's benchmark folder holds cropped copies of the published windings. The two traces therefore share a scan, a centre line and a development history. In an earlier check of mine the coverage of this tracer on PHerc. 0139 did not meet the rule I had set. So 0.713 may overstate what two independent tracers would share. Nobody else can check it. All three controls also rest on one scan.
- **Noise is not excluded.** On an exactly bent synthetic sheet, smooth noise shared over two nodes makes a map 0.87 of this size.
- Stretch repeats on the neighbouring sheet better than the turn does (0.745 against 0.665). On the two duplicate pairs of control 2 stretch gives 0.643 and 0.987, below the turn on one and above it on the other. One square loop repeats on the next sheet at 0.370 only, and the mean of loops was chosen for that reason after the numbers were seen; section (f) has it on a scroll that had no part in the choice.
- Blind spot: a trace that slides evenly onto the next sheet is still a bent flat sheet and gives zero. The lens does not find wrong-sheet errors. The distribution of the turn and the folds are in [docs/RESULTS_DETAIL.md](RESULTS_DETAIL.md).

### (c) Curl against ink: registered, MISS

Question: where the traced surface has more curl, is the row pattern of the ink prediction weaker, beyond what position on the roll explains? 20 held-out windings, squares of 10 mm, scored once on 27 Dec 2026. The registration fixed the measure, the control and the pass marks. I signed it before the scoring, and the signature file was saved one second before the scoring began.

- Seen before the registration: the curl maps, the seam table and the ink pictures of every winding. The tested combination was the strongest of 18 tried on 15 development windings (there T -0.070, p 0.024, which as the best of 18 is not evidence).
- The test used 58 um copies of the ink prediction and the mean size of single 3.0 mm loops over the square.

### (d) Row calibration: registered, PASS on turned maps

Question: `rowcal` holds a frozen table of how row-like a patch of this ink prediction looks when the map is turned sideways, made from 15 development windings. Does the table give its nominal rates on the turned maps of 20 windings it had not seen? The rule was registered before the scoring.

- Turning a map also turns the papyrus fibres, so a texture of horizontal fibres that the model prints would pass as rows. Only a surface known to carry no writing can exclude it. The off-face control of section (h) does not: it ties a reader's rows to a traced face, and fibres belong to a face too.
- The 20 windings were not untouched: aggregate rates of other row detectors on their turned maps had been read before this was registered (section 6 of the registration). No value of this statistic had been computed on them.
- A prediction of the registration that failed, and two weaknesses of the statistic, are in [docs/REGISTRATIONS.md](REGISTRATIONS.md).

### (f) The curl lens on a second scroll, PHerc. 0172: marks fixed in advance, not registered

- The marks were not hard: half of the PHerc. 0139 value. Pairs share windings, so no p value is given. Three counted pairs are below 0.33 on their own.
- The windings do not meet edge to edge, so this scroll has no seam measure and no unrolling page. The pair that the plan left out and the two ways of averaging the control are in [docs/RESULTS_DETAIL.md](RESULTS_DETAIL.md).

### (g) `flat`: how much of a grid's strain is the grid's, and the surface written again (not registered)

The whole figure is below, and under it the same strain on the roll.

![The strain of the published grids of PHerc. 0139 on the roll, and the part that flat takes out, in six views](fig_flat_roll.jpg)

*The strain of the published grids, seen on the roll, and the part of it that `flat` takes out: above, the laid windings of PHerc. 0139 coloured by the strain of each cell of the published grid; below, the same views coloured by the strain that `flat` takes out, orange where strain went. The strain taken out is that of the nodes that are moved, not of the written file. Not registered. Surfaces: Vesuvius Challenge, CC BY-NC 4.0.*

![flat on every winding of two scrolls: the distribution of strain before and after, every winding at eight spacings, and the held-out share against its nulls](fig_flat.png)

*(a) PHerc. 0139, winding w059, the strain taken out of each cell, with lines of the published grid redrawn where `flat` moved them, the movement exaggerated. (b, c) The strain of the same cells before and after, on one scale. (d) Does it help: the share of triangles strained by more than a given amount, published in grey and after `flat` in blue, over every winding of both scrolls. (e) When to use it: every winding at eight spacings, coloured by the strain rms of the written grid less that of the published one; dotted cells have more strain after `flat`, and the rule marks the fitted spacing. (f) How sure that is: the held-out share of each winding over the range of its nulls; filled dots lie above both. Surfaces: Vesuvius Challenge, CC BY-NC 4.0.*

| Share of the strain energy at 0.75 mm that goes | PHerc. 0139 | PHerc. 0172 |
|---|---:|---:|
| on the written grid, whose nodes were not the ones fitted, median (range) | 0.40 (0.29 to 0.79) | 0.48 (0.30 to 0.96) |
| null: a flat sheet under a regular grid, uncorrelated roughness at every node, median | 0.30 | 0.22 |
| windings above the largest such sheet at their level of roughness (mark: 90 %) | 37 of 37 | 44 of 44 |
| second null, no mark: the same sheet with roughness smoothed over two nodes, median | 0.54 | 0.46 |
| windings above the largest such sheet | 7 of 37 | 26 of 44 |
| in sample, on the fitted nodes themselves (not the figure to quote) | 0.52 | 0.59 |

- **What the nulls say.** The share separates the choice of grid from node-to-node noise on all 81 windings, and from relief over two nodes on 33 of them. On PHerc. 0139 those are w051 to w057, the 7 windings with the largest strain of the published grid at 0.75 mm; on PHerc. 0172 they lie between w064 and w095, and 22 of the 26 are among the 26 with the largest published strain. On the other 48 windings the share is what a regular grid on a sheet with such relief sheds, so there it does not show that the published grid was badly made. Nowhere does it tell relief of the papyrus from relief of the trace. The null sheets are matched to each winding at node spacing only.
- **The figure to quote is that of the written grid.** The nodes that are moved end at 2.22 % and 1.90 % (from 3.19 % and 3.14 % on that offset), but that figure is fitted to the nodes it is measured on. The same map carried to the other nodes of the input, with nothing regridded, gives 2.50 % and 2.16 %, so the writing is not what loses the difference.
- **The written surface is the input surface.** Each written node is a point of the input grid taken as triangles, in a cell with four traced corners. `flat` reads its own file back with the reader of `lens` and measures every node against the input triangles: 4,201,735 and 14,134,536 nodes, the largest distance 0.00051 and 0.00057 voxels, which is the rounding of 32-bit coordinates, and no node with no triangle under it. `meta.json` keeps the keys and the step of the input and says that only the parametrisation moved.
- **What is not written.** Tears, a rim narrower than the spacing, 169 and 372 nodes on cells lacking a traced corner, 675 and 8,665 nodes that two places of the input would both claim, and the nodes of 44 and 408 pairs of neighbours that would bridge a tear or an overlap. No triangle turned over against the input was left after that, and `flat` refuses to write if one is. The written grids keep a median of 0.970 and 0.974 of the area of the input (lowest 0.950 and 0.837).
- **On the nodes it moves it ends where SLIM ends,** and is quicker on the badly stretched windings (side-by-side table above). That is not a statement about the written file.
- **In batch:** `batch --flat` did the 81 windings in 178 s, two at a time, in a Linux virtual machine on my Mac (4 cores, 4 GB of memory); a surface took 0.8 to 11.7 s, median 4.2 s, the writing, the check and the four spacings included, and the largest held 805 MB. Shards and a merge give the tables and the surfaces of one call byte for byte (`tests/test_flat.py`).

Limits of `flat`, beside the spacing:

- **Nothing has been rendered on a written grid.** The written files have been read by seamview's reader and, for two windings, by the tifxyz reader of the `vesuvius` package; none has been opened in VC3D. I claim no change to what a reader or a model sees.
- **`flatboi` itself was not run.** The folders of the PHerc. 0172 segments end in `_flatboi`; those of PHerc. 0139 do not say how their grids were made.
- **SLIM was timed on five windings,** in libigl on a laptop, with a fixed count of iterations.
- **No rule fixed in advance.** The marks for the null and for the comparison with SLIM were set minutes before each run, after every winding had already been through `flat`. There is no hash and no outside time stamp, and I do not count them as fixed in advance.

### (h) The off-face control: whose rows does an ink reader print? Registered, PASS

One render of each winding (41 planes, one voxel a plane, the traced surface at plane 20) is cut into five inputs of 17 planes, and the reader runs on each.

| Arm | Input to the reader | Question |
|---|---|---|
| W | planes 12 to 28, centred on the traced face | the reference |
| H | the same window moved outward by half the winding's median distance to the next traced sheet (6 to 9 planes) | are the rows half a spacing off accounted for by traced faces? |
| O | the window moved 7 planes outward and read the other way up | the same on the outward face |
| R | W turned by 90 degrees, the output turned back | do the rows turn with the input? |
| X | W in vertical strips 2.5 mm wide, each slid 5 to 15 mm along the column axis | do the rows slide with the input? |

X' is the output of W with the slides of X applied, and Xb is the output of X with the slides undone. A 20 x 20 mm patch is flagged when `rowcal` gives it p at most 0.01. A flagged patch of H or O is unexplained when rows remain at p at most 0.01 after the reader's output on the winding's own traced face, and on the next traced faces outward and inward, has been taken out by non-negative least squares. U is the share of scored patches that are unexplained.

- **The row calibration held for a second model once its table was rebuilt.** The frozen table, made on the organisers' maps, gave 52.0 % and 21.1 % on turned development windings of this reader, so by the rule the table was fitted again from the reader's own turned development maps. On the held-out windings that table gave 5.6 % and 1.4 %. Gate 2 passed by one patch: 7 of 142 would have been under its lower mark.
- **The arms are off the traced face, and none is a surface free of writing.** In arm H the winding's own face is inside the window at 85 % of nodes and the next traced face at 53 %. The control measures attribution and depth tolerance. It gives no false-alarm rate on papyrus without writing, and a pass does not say that any patch carries ink, because structure bound to a face is attributable to that face whatever it is.
- **This is `reader-v3` on the 9.362 um scan.** It is not the model behind the organisers' published maps of sections (a), (c) and (d), and nothing here transfers to that model, to another scroll or to another scan.
- **The marks for rotation, strips and the slid control are judgement**, tested on toy readers and on no network. The U test cannot tell 1 % from 4 %. A reader that printed the same rows of its own on W and on H would pass U, and rotation and strips are the guard against that.
- The stacks were rendered by a Python re-implementation of the renderer, not by `vc_render_tifxyz`. The held-out windings are the 20 of sections (c) and (d); this control did not read the organisers' maps of them.

### Limitations

- **Noise floor.** Smooth noise shared over two nodes reaches 0.87 of the curl signal on PHerc. 0139 and 1.04 on PHerc. 0172.
- No single join is shown to be right (section (a)). Three joins rest on little surface contact (32, 78 and 390 matched nodes). Offsets are translations only.
- **Coarse ink copies.** (c), (d) and the page use the organisers' prediction reduced to 58 um a pixel. (a) used the published images, which are themselves reduced 8 times.
- **Not checkable by others:** the second trace of control 3; the code and CT cut-outs of (e).
