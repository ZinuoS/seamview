# Every number in README.md and docs/ and where it comes from

Written by `python tests/check_numbers.py --write`. "ok": the text was built from the file and found in README.md or in a file under docs/. "setting": a choice, version, date or name, stated in the file named.

| Text in README.md or docs/ | Source | Status |
|---|---|---|
| 59de61a0e57266c1... | `registrations/HASHES.sha256 or registrations/2026-12-28-off-face/REGISTRATION.sha256` | ok |
| ea405417450abd8a... | `registrations/HASHES.sha256 or registrations/2026-12-28-off-face/REGISTRATION.sha256` | ok |
| 1144ba53bc86bb78... | `registrations/HASHES.sha256 or registrations/2026-12-28-off-face/REGISTRATION.sha256` | ok |
| d299ef05a0b4c741... | `registrations/HASHES.sha256 or registrations/2026-12-28-off-face/REGISTRATION.sha256` | ok |
| de79c8c077cf1a2e... | `registrations/HASHES.sha256 or registrations/2026-12-28-off-face/REGISTRATION.sha256` | ok |
| 59de61a0e57266c1... | `registrations/HASHES.sha256 or registrations/2026-12-28-off-face/REGISTRATION.sha256` | ok |
| 1144ba53bc86bb78... | `registrations/HASHES.sha256 or registrations/2026-12-28-off-face/REGISTRATION.sha256` | ok |
| d299ef05a0b4c741... | `registrations/HASHES.sha256 or registrations/2026-12-28-off-face/REGISTRATION.sha256` | ok |
| de79c8c077cf1a2e... | `registrations/HASHES.sha256 or registrations/2026-12-28-off-face/REGISTRATION.sha256` | ok |
| 59de61a0e57266c1... | `registrations/HASHES.sha256 or registrations/2026-12-28-off-face/REGISTRATION.sha256` | ok |
| across a true join (33 joins) \| **0.276** (median 0.322) | `examples/PHerc0139/seams.json, seams.csv` | ok |
| slid up or down by 1.5 to 20 mm \| -0.008 \| | `examples/PHerc0139/seams.json` | ok |
| many windings away (1,056 pairs) \| 0.007 | `examples/PHerc0139/seams.json` | ok |
| inside one winding (35) \| 0.431 | `examples/PHerc0139/seams.json` | ok |
| Joint p 0.0001 | `examples/PHerc0139/seams.json` | ok |
| Mean percentile 0.787 | `examples/PHerc0139/seams.json` | ok |
| 10 of 33 seams clear their own control alone | `examples/PHerc0139/seams.csv` | ok |
| 5 fall below the mean of their control (w050\|w049, w049\|w048, w041\|w040, w027\|w026, w026\|w025) | `examples/PHerc0139/seams.csv` | ok |
| not counted (r -0.39) | `examples/PHerc0139/seams.csv` | ok |
| the mean percentile is 0.750, at the mark | `registrations/join_continuity/results_25dec/join_continuity.json` | ok |
| "weak" (0.723) and the main model's percentile is 0.768 | `registrations/join_continuity/results_25dec/join_continuity.json` | ok |
| in all 204 values | `examples/PHerc0139/seams.csv (34 seams, 6 values each, compared by tests/check_registered.py)` | ok |
| (32, 78 and 390 matched nodes) | `examples/PHerc0139/seams.csv` | ok |
| all 36 join offsets | `examples/PHerc0139/joins.json` | ok |
| the 37 numbered windings, 4,389,778 nodes | `examples/PHerc0139/lens/scroll.json` | ok |
| \| PHerc. 0139, the 37 numbered windings \| \| | `examples/PHerc0139/lens/scroll.json` | ok |
| 12,394 random loops | `examples/PHerc0139/gauss_bonnet.json` | ok |
| \| 2.3e-11 degrees | `examples/PHerc0139/gauss_bonnet.json` | ok |
| \| 1.2, 5.9 degrees, 1.6 % \| | `examples/PHerc0139/lens/scroll.json` | ok |
| \| 3.3, 16.6 degrees, 13.3 % \| | `examples/PHerc0139/lens/scroll.json` | ok |
| \| 659; 353; 36; 152 \| | `examples/PHerc0139/lens/scroll.json, look_first.csv` | ok |
| 33 pairs \| r **0.665** (lowest pair 0.29) | `examples/PHerc0139/lens_controls.json` | ok |
| 40 or 60 nodes \| r 0.008 \| | `examples/PHerc0139/next_sheet_pairs.csv (weighted by matched nodes)` | ok |
| one pair \| r 0.767 (shifted 0.022) | `examples/PHerc0139/lens_controls.json` | ok |
| 84 pairings \| r 0.713 (shifted 0.034); stretch r 0.200 | `examples/PHerc0139/not_reproducible_here/second_trace_repeat_27dec.json` | ok |
| So 0.713 may overstate | `examples/PHerc0139/not_reproducible_here/second_trace_repeat_27dec.json` | ok |
| (0.745 against 0.665) | `examples/PHerc0139/lens_controls.json` | ok |
| on the next sheet at 0.370 only | `examples/PHerc0139/lens_controls.json` | ok |
| \| 94 % of places \| | `examples/PHerc0139/lenses.json` | ok |
| (4.84 mm, 52 of 112 blocks) | `examples/PHerc0139/lenses.json` | ok |
| figure on the page is r 0.35 | `examples/PHerc0139/lenses.json` | ok |
| (31 pairs each; exploratory, added 28 Dec) \| 0.172, 0.159 \| | `examples/PHerc0139/near_neighbour.json` | ok |
| higher in 22 and 21 of 31 pairs, by 0.093 (-0.016 to 0.208) and 0.121 (0.003 to 0.228) in the mean | `examples/PHerc0139/near_neighbour.json` | ok |
| (0.17 and 0.16 at the nearest wrong neighbours, 0.27 and 0.28 at the true joins on the same seams) | `examples/PHerc0139/near_neighbour.json` | ok |
| resampling the 33 seams gives 0.71 to 0.86 | `examples/PHerc0139/seams.csv (percentile column, 10,000 resamples of the seams, 95 %)` | ok |
| gave r 0.277, percentile 0.786 and the same verdict | `examples/PHerc0139/reduced_ink_28dec/seams.json` | ok |
| lowest pairing 0.03 | `examples/PHerc0139/not_reproducible_here/second_trace_repeat_27dec.json` | ok |
| 26 of the 34 above 45 degrees hold folded cells, 8 of the 70 between 20 and 45, and 2 of the 249 below 20 | `examples/PHerc0139/lens/look_first.csv` | ok |
| about 34 turns and 0.79 m of sheet, 0.70 to 0.85, come | `examples/PHerc0139/lenses.json` | ok |
| (60 runs for each size) | `registrations/2026-12-27-curl-test/results/POWER.json` | ok |
| at least 0.33 \| **0.641** (42 pairs; lowest 0.176) \| 0.665 (33 pairs) \| | `examples/PHerc0172/results/pairs.csv (3 mm; the 42 pairs of checks.json; r and its control both weighted by matched nodes)` | ok |
| -0.10 to 0.10 \| 0.036 \| 0.008 \| | `examples/PHerc0172/results/pairs.csv (3 mm; the 42 pairs of checks.json; r and its control both weighted by matched nodes); examples/PHerc0139/next_sheet_pairs.csv` | ok |
| which gives 0.034 and 0.007 | `examples/PHerc0172/results/checks.json, field a.mean.shifted (plain mean over the 42 pairs); examples/PHerc0139/lens_controls.json (plain mean over 33)` | ok |
| at least 90 % \| 42 of 42 \| | `examples/PHerc0172/results/pairs.csv (3 mm; the 42 pairs of checks.json; r and its control both weighted by matched nodes)` | ok |
| at most 0.5 \| 0.25 at most \| | `examples/PHerc0172/results/floor.csv, median over windings` | ok |
| **1.04, above the signal** | `examples/PHerc0172/results/floor.csv, median over windings` | ok |
| about 13 voxels | `examples/PHerc0172/results/floor.csv` | ok |
| 53 of 53 \| 37 of 37 \| | `examples/PHerc0172/results/lens/scroll.json; examples/PHerc0139/lens/scroll.json` | ok |
| with them r is 0.639 | `examples/PHerc0172/results/pairs.csv (all 43 consecutive pairs, weighted)` | ok |
| Three counted pairs are below 0.33 | `examples/PHerc0172/results/pairs.csv (3 mm; the 42 pairs of checks.json; r and its control both weighted by matched nodes)` | ok |
| the 53 published segments | `examples/PHerc0172/results/segments.csv` | ok |
| publishes 44 consecutively numbered windings | `configs/PHerc0172.json` | ok |
| 20 held-out windings, squares of 10 mm, scored once | `registrations/2026-12-27-curl-test/results/HELDOUT.json` | ok |
| squares, windings \| 486, 20 \| | `registrations/2026-12-27-curl-test/results/HELDOUT.json` | ok |
| curl (3.0 mm loops) \| 0.031 \| | `registrations/2026-12-27-curl-test/results/HELDOUT.json` | ok |
| 5,000 draws, mean \| 0.046 \| | `registrations/2026-12-27-curl-test/results/HELDOUT.json` | ok |
| pass mark -0.08 or below \| **-0.014** \| | `registrations/2026-12-27-curl-test/results/HELDOUT.json` | ok |
| pass mark 0.01 or below \| **0.40** \| | `registrations/2026-12-27-curl-test/results/HELDOUT.json` | ok |
| resampling windings \| -0.069 to 0.131 \| | `registrations/2026-12-27-curl-test/results/HELDOUT.json` | ok |
| T, p \| -0.078, 0.002 \| | `registrations/2026-12-27-curl-test/results/HELDOUT.json` | ok |
| 33 seams: rho, p \| 0.116, 0.74 \| | `registrations/2026-12-27-curl-test/results/HELDOUT.json` | ok |
| 49 squares: rho, p \| 0.194, 0.85 \| | `registrations/2026-12-27-curl-test/results/HELDOUT.json` | ok |
| passed 72 % of the time for a partial correlation of -0.15 and 87 % for -0.20 | `registrations/2026-12-27-curl-test/results/POWER.json` | ok |
| passed 40 % of the time for -0.10 | `registrations/2026-12-27-curl-test/results/POWER.json` | ok |
| 15 development windings (there T -0.070, p 0.024 | `registrations/2026-12-27-curl-test/results/DEV.json` | ok |
| maps of 20 windings it had not seen | `registrations/2026-12-27-false-alarm/results/HELDOUT.json` | ok |
| 20 held-out windings, 20 x 20 mm patches | `registrations/2026-12-27-false-alarm/results/HELDOUT.json` | ok |
| turned maps, 145 patches: observed \| **6.2 %** (2.2 to 10.2) \| **0.7 %** (0 to 2.2) \| 0 of 145 \| | `registrations/2026-12-27-false-alarm/results/HELDOUT.json` | ok |
| surrogates, 725 patches \| 2.3 % \| 0.1 % \| 0 \| | `registrations/2026-12-27-false-alarm/results/HELDOUT.json` | ok |
| as published, 145 patches, share beyond each threshold \| 93.8 % \| 84.1 % \| 76.6 % \| | `registrations/2026-12-27-false-alarm/results/HELDOUT.json` | ok |
| Asked on 15 development windings | `development_only/face_height/ink_dev_summary.json` | ok |
| Found: 0.71 um (0.14 to 1.25) | `development_only/face_height/ink_dev_summary.json` | ok |
| opposite face moving by 0.75 um | `development_only/face_height/ink_dev_summary.json` | ok |
| (0.71 to 0.70 um) | `development_only/face_height/ink_dev_summary.json` | ok |
| mean r 0.276 over 33 true joins against -0.008 with one side slid | `examples/PHerc0139/seams.json` | ok |
| on two scrolls: r 0.665 and 0.641, against 0.008 and 0.036 when one map is shifted | `examples/PHerc0139/lens_controls.json; examples/PHerc0172/results/pairs.csv` | ok |
| On 20 windings it was not made from, with the maps turned sideways, nominal rates of 10 % and 1 % came out at 6.2 % and 0.7 % | `registrations/2026-12-27-false-alarm/results/HELDOUT.json` | ok |
| effect -0.014 against a pass mark of -0.08, p 0.40 | `registrations/2026-12-27-curl-test/results/HELDOUT.json` | ok |
| \| PHerc. 0139, 33 pairs \| PHerc. 0172, 42 pairs \| | `examples/PHerc0139/next_sheet_pairs.csv; examples/PHerc0172/results/pairs.csv (weighted by matched nodes)` | ok |
| \| stretch map \| 0.745 (0.178) \| 0.749 (0.155) \| | `examples/PHerc0139/next_sheet_pairs.csv; examples/PHerc0172/results/pairs.csv (weighted by matched nodes)` | ok |
| \| curl lens, mean of 3 mm loops \| 0.665 (0.008) \| 0.641 (0.036) \| | `examples/PHerc0139/next_sheet_pairs.csv; examples/PHerc0172/results/pairs.csv (weighted by matched nodes)` | ok |
| \| curl, one square 3 mm loop \| 0.370 \| 0.317 \| | `examples/PHerc0139/next_sheet_pairs.csv; examples/PHerc0172/results/pairs.csv (weighted by matched nodes)` | ok |
| reaches 0.87 of the curl signal on PHerc. 0139 and 1.04 on PHerc. 0172 | `examples/PHerc0172/results/floor.csv, median over windings; the PHerc. 0139 figure is the one recorded in examples/PHerc0172/PLAN.md` | ok |
| The 53 folders of PHerc. 0172 end in `_flatboi` | `examples/PHerc0172/data_manifest.csv, folder names` | ok |
| the other duplicate pair, w045 and w046 \| r 0.976 (shifted 0.003) \| | `examples/PHerc0139/lens_controls.json` | ok |
| stretch gives 0.643 and 0.987, below the turn on one and above it on the other | `examples/PHerc0139/lens_controls.json` | ok |
| r at each of 34 seams | `examples/PHerc0139/seams.csv` | ok |
| `batch` ran the 53 published surfaces of PHerc. 0172 in 37 s in a virtual machine with 4 GB of memory | `examples/PHerc0172/batch/batch_demo.json` | ok |
| on the 53 published surfaces of PHerc. 0172, two at a time, in a Linux virtual machine on my Mac (4 cores, 4 GB of memory): 37 s, 558 MB for the largest surface | `examples/PHerc0172/batch/batch_demo.json` | ok |
| refuses the 13 Grand Prize scrolls | `batch_denylist.sha256` | ok |
| every node (0.19 and 0.16 mm) | `examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| \| 2.48 % to 2.68 % (9 of 37) \| 2.73 % to 2.52 % (32 of 44) \| | `examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| every second node (0.37 and 0.32 mm) | `examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| \| 2.64 % to 2.48 % (37 of 37) \| 2.74 % to 2.33 % (36 of 44) \| | `examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| every fourth or fifth node (0.75 and 0.79 mm) | `examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| \| 3.21 % to 2.48 % (37 of 37) \| 3.16 % to 2.12 % (44 of 44) \| | `examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| every eighth or tenth node (1.50 and 1.58 mm) | `examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| \| 4.40 % to 3.54 % (37 of 37) \| 4.24 % to 3.12 % (44 of 44) \| | `examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| on all 81 windings. At node spacing it has more on 40 of the 81 | `examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| All 18,336,271 written nodes lie within 0.00057 voxels of the input surface | `examples/PHerc0172/batch/flat_batch.json` | ok |
| median (range) \| 0.40 (0.29 to 0.79) \| 0.48 (0.30 to 0.96) \| | `examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| uncorrelated roughness at every node, median \| 0.30 \| 0.22 \| | `examples/flat_null/score.json` | ok |
| (mark: 90 %) \| 37 of 37 \| 44 of 44 \| | `examples/flat_null/score.json` | ok |
| smoothed over two nodes, median \| 0.54 \| 0.46 \| | `examples/flat_null/score.json` | ok |
| \| windings above the largest such sheet \| 7 of 37 \| 26 of 44 \| | `examples/flat_null/score.json` | ok |
| on all 81 windings, and from relief over two nodes on 33 of them | `examples/flat_null/score.json` | ok |
| those are w051 to w057, the 7 windings with the largest strain | `examples/flat_null/score.json, examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| they lie between w064 and w095, and 22 of the 26 are among the 26 with the largest published strain | `examples/flat_null/score.json, examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| On the other 48 windings | `examples/flat_null/score.json` | ok |
| (not the figure to quote) \| 0.52 \| 0.59 \| | `examples/PHerc0139/flat/scroll.json, examples/PHerc0172/flat/scroll.json` | ok |
| The nodes that are moved end at 2.22 % and 1.90 % (from 3.19 % and 3.14 % on that offset) | `examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| with nothing regridded, gives 2.50 % and 2.16 % | `examples/flat_null/carried_map.csv, made by analysis/flat_carried.py` | ok |
| 4,201,735 and 14,134,536 nodes, the largest distance 0.00051 and 0.00057 voxels | `examples/PHerc0139/flat/scroll.json, examples/PHerc0172/flat/scroll.json` | ok |
| 169 and 372 nodes on cells lacking a traced corner, 675 and 8,665 nodes that two places of the input would both claim, and the nodes of 44 and 408 pairs of neighbours | `examples/PHerc0139/flat/scroll.json, examples/PHerc0172/flat/scroll.json` | ok |
| keep a median of 0.970 and 0.974 of the area of the input (lowest 0.950 and 0.837) | `examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| `batch --flat` did the 81 windings in 178 s, two at a time, in a Linux virtual machine on my Mac (4 cores, 4 GB of memory); a surface took 0.8 to 11.7 s, median 4.2 s, the writing, the check and the four spacings included, and the largest held 805 MB | `examples/PHerc0172/batch/flat_batch.json` | ok |
| \| 0.987 to 1.021 on 14 windings \| | `examples/PHerc0139/flat/beside_slim.csv, examples/PHerc0172/flat/beside_slim.csv, examples/PHerc0172/batch/flat_batch.json` | ok |
| except SLIM through libigl, on 14 windings | `examples/PHerc0139/flat/beside_slim.csv, examples/PHerc0172/flat/beside_slim.csv, examples/PHerc0172/batch/flat_batch.json` | ok |
| on the five windings timed \| 0.4 to 2.1 s \| | `examples/PHerc0172/batch/flat_batch.json` | ok |
| after 4 and 5 iterations (0.3 and 0.6 s) on two windings, after 30 and 100 (6.5 and 9.3 s) on two, and not by 200 (14 s) on one | `examples/PHerc0172/batch/flat_batch.json` | ok |
| roughly 3 to 9 times quicker | `examples/PHerc0172/batch/flat_batch.json` | ok |
| `flat` ends 2 % above SLIM | `examples/PHerc0172/batch/flat_batch.json` | ok |
| On 20 held-out windings of PHerc. 0139, rows printed by reader-v3 half a spacing off the traced face and on the outward face were accounted for by the output on traced faces in all but 0.8 per cent of patches | `registrations/2026-12-28-off-face/results/HELDOUT.json` | ok |
| On 20 held-out windings of PHerc. 0139, rows printed by reader-v3 half a spacing off the traced face and on the outward face were accounted for by the output on traced faces in all but 0.8 per cent of patches | `registrations/2026-12-28-off-face/results/HELDOUT.json` | ok |
| at least 0.50 \| **0.613** (87 of 142) \| | `registrations/2026-12-28-off-face/results/HELDOUT.json` | ok |
| \| 5 to 16 % \| **5.6 %** (8 of 142) \| | `registrations/2026-12-28-off-face/results/HELDOUT.json` | ok |
| \| at most 3 % \| **1.4 %** (2 of 142) \| | `registrations/2026-12-28-off-face/results/HELDOUT.json` | ok |
| on R over share flagged on W \| at least 0.6 \| **0.966** \| | `registrations/2026-12-28-off-face/results/HELDOUT.json` | ok |
| on Xb over share flagged on W \| at least 0.6 \| **0.770** \| | `registrations/2026-12-28-off-face/results/HELDOUT.json` | ok |
| turned R less turned W \| at most 0.03 \| -0.007 \| | `registrations/2026-12-28-off-face/results/HELDOUT.json` | ok |
| on X' \| at most 0.05 \| 0.021 \| | `registrations/2026-12-28-off-face/results/HELDOUT.json` | ok |
| H and O \| at most 0.40 \| 0.048 and 0.051 \| | `registrations/2026-12-28-off-face/results/HELDOUT.json` | ok |
| unexplained over scored \| at most 0.03 \| **0.008** (1 of 124; 46 flagged) \| | `registrations/2026-12-28-off-face/results/HELDOUT.json` | ok |
| unexplained over scored \| at most 0.03 \| 0.008 (1 of 130; 2 flagged) \| | `registrations/2026-12-28-off-face/results/HELDOUT.json` | ok |
| Of its 124 scored patches 46 are flagged and one is unexplained, and the true candidates remove 0.727 of the row amplitude where the slid ones remove 0.048 | `registrations/2026-12-28-off-face/results/HELDOUT.json` | ok |
| the reader prints rows on 2 of 142 patches | `registrations/2026-12-28-off-face/results/HELDOUT.json` | ok |
| gave 52.0 % and 21.1 % on turned development windings | `registrations/2026-12-28-off-face/STAGE_A_VALUES.json` | ok |
| On the held-out windings that table gave 5.6 % and 1.4 %. Gate 2 passed by one patch: 7 of 142 would have been under its lower mark | `registrations/2026-12-28-off-face/results/HELDOUT.json` | ok |
| (0.846 of W patches flagged against 0.423 the other way, on three windings) | `registrations/2026-12-28-off-face/STAGE_A_VALUES.json` | ok |
| own face alone removes the rows in 80 %, the next traced face outward alone in 87 %, and the next inward alone in 15 % | `registrations/2026-12-28-off-face/results/HELDOUT.json` | ok |
| accounts for, 0.107 against a line at 0.10 | `registrations/2026-12-28-off-face/results/HELDOUT.json` | ok |
| At 0.75 mm the share of grid triangles strained by more than 4.9 % falls from 11.3 % to 4.3 % on PHerc. 0139 and from 15.8 % to 3.1 % on PHerc. 0172 | `examples/PHerc0139/flat/strain_hist.csv, examples/PHerc0172/flat/strain_hist.csv (share of triangles from the bin edge nearest 5 %)` | ok |
| accounts for in all but 0.8 per cent of patches | `registrations/2026-12-28-off-face/results/HELDOUT.json` | ok |
| on all 81 windings of two scrolls the written grid has less strain than the published one at 0.75 mm and at 1.5 mm | `examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| in a median 4.2 s a surface | `examples/PHerc0172/batch/flat_batch.json` | ok |
| has more strain on 40 of the 81 windings | `examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| (0.87 and 1.04 of the signal) | `examples/PHerc0172/results/floor.csv, median over windings; the PHerc. 0139 figure is the one recorded in examples/PHerc0172/PLAN.md` | ok |
| the share of patches flagged was 0.966 and 0.770 of that for the plain input | `registrations/2026-12-28-off-face/results/HELDOUT.json` | ok |
| (all 81 windings of two scrolls; median 4.2 s) | `examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv, examples/PHerc0172/batch/flat_batch.json` | ok |
| (more strain at node spacing on 40 of 81) | `examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| (a median 0.970 and 0.974 of the area is kept, lowest 0.837) | `examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| (a stretch map repeats better, 0.745 and 0.749 against 0.665 and 0.641) | `examples/PHerc0139/next_sheet_pairs.csv; examples/PHerc0172/results/pairs.csv (weighted by matched nodes)` | ok |
| (the next seam along scores 0.17 and 0.16 against 0.27 and 0.28) | `examples/PHerc0139/near_neighbour.json` | ok |
| (10 of 33 clear their own control, none after a Holm correction) | `examples/PHerc0139/seams.csv` | ok |
| (6.2 % at a nominal 10 %) | `registrations/2026-12-27-false-alarm/results/HELDOUT.json` | ok |
| (the frozen table gave 52.0 % and 21.1 % on a second reader) | `registrations/2026-12-28-off-face/STAGE_A_VALUES.json` | ok |
| (0.987 to 1.021 on 14 windings) | `examples/PHerc0139/flat/beside_slim.csv, examples/PHerc0172/flat/beside_slim.csv, examples/PHerc0172/batch/flat_batch.json` | ok |
| roughly 3 to 9 times quicker | `examples/PHerc0172/batch/flat_batch.json` | ok |
| repeat every 5.01 mm on the development windings | `rowcal.py, the constant P0` | ok |
| strain at node spacing (0.19 and 0.16 mm) | `examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| at node spacing rises from 2.48 % to 2.68 %, and at 0.75 mm it falls from 3.21 % to 2.48 % | `examples/PHerc0139/flat/flat.csv, examples/PHerc0172/flat/flat.csv` | ok |
| 7 of 37 and 26 of 44 windings shed more than such a sheet would | `examples/flat_null/score.json` | ok |
| on the other 48 the gain | `examples/flat_null/score.json` | ok |
| PHerc. 0172 \| `SEAMVIEW=. python examples/PHerc0172/scripts/pairs.py configs/PHerc0172.json out/pairs172` | `folder names` | setting |
| (41 planes, one voxel a plane, the traced surface at plane 20) is cut into five inputs of 17 planes | `the registration of the off-face control (text not included; registrations/2026-12-28-off-face/REGISTRATION.sha256)` | setting |
| registrations/2026-12-27-curl-test/inputs/ink/w059.jpg --mm-per-px 0.0577 --invalid-at-or-below 6 | `the shipped ink copies, rowcal.py and the command table` | setting |
| `python analysis/flat_scales.py configs/PHerc0139.json out/flat out/flat0139` | `a name for the output` | setting |
| at 85 % of nodes and the next traced face at 53 % | `the registration of the off-face control (text not included; registrations/2026-12-28-off-face/REGISTRATION.sha256), section 8` | setting |
| at 85 % of nodes and the next traced face at 53 % | `the registration of the off-face control (text not included; registrations/2026-12-28-off-face/REGISTRATION.sha256), section 8` | setting |
| Strips 15 mm wide on either side, 1 mm left out | `registrations/join_continuity/registration.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| corrected windings w040 to w049 on 25 Dec 2026 | `dates` | setting |
| "mm_per_px": 0.0577, "invalid_at_or_below": 6 | `rowcal.py and the command table above` | setting |
| https://huggingface.co/domenicor046/reader-v3 | `the page of the reader, read on 30 Dec 2026` | setting |
| 10 mm ruler on the flat grid within 0.25 mm | `curlset.py` | setting |
| nominal 10 % \| nominal 1 % \| nominal 0.1 % | `registrations/2026-12-27-false-alarm/REGISTRATION_rowcal.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| turned W over the nominal 10 % threshold | `the registration of the off-face control (text not included; registrations/2026-12-28-off-face/REGISTRATION.sha256)` | setting |
| strips 2.5 mm wide, each slid 5 to 15 mm | `the registration of the off-face control (text not included; registrations/2026-12-28-off-face/REGISTRATION.sha256)` | setting |
| turned W over the nominal 1 % threshold | `the registration of the off-face control (text not included; registrations/2026-12-28-off-face/REGISTRATION.sha256)` | setting |
| "voxel_um": 10, "config": "config.json" | `seamview.py, synth` | setting |
| \| 2.399 um ink model, 15 mm strips \| | `registrations/join_continuity/registration.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| every fourth or fifth node (0.75 mm) | `flat.py` | setting |
| pass mark \| 5 to 16 % \| at most 3 % | `registrations/2026-12-27-false-alarm/REGISTRATION_rowcal.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| "meshes": "DATA/PHerc0172/segments" | `folder names` | setting |
| winding w059, the strain taken out | `examples/PHerc0139/flat/flat.csv, the winding drawn in docs/fig_flat.png` | setting |
| configs/PHerc0139_58um.json out58/ | `configs/` | setting |
| The 20 windings were not untouched | `registrations/2026-12-27-false-alarm/REGISTRATION_rowcal.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| 0.014 degrees on a synthetic bump | `the preprint, table of the lens on synthetic surfaces (docs/seamview_preprint.pdf)` | setting |
| r about 0.4, a ceiling about 0.6 | `registrations/join_continuity/registration.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| of the published grid at 0.75 mm | `flat.py` | setting |
| villa issues 1547, 3060 and 3076 | `issue numbers` | setting |
| "config": "PHerc0139_58um.json" | `configs/` | setting |
| (section 6 of the registration) | `registrations/2026-12-27-false-alarm/REGISTRATION_rowcal.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| between 25 and 30 December 2026 | `dates of the tests counted` | setting |
| rounding of 32-bit coordinates | `flat.py` | setting |
| github.com/adambetka2/HerculeX | `my statement of 29 Dec 2026: the address of the HerculeX repository` | setting |
| the 20 of sections (c) and (d) | `registrations/2026-12-27-curl-test/code/split.json` | setting |
| for work at 0.75 mm and above | `flat.py` | setting |
| cell with four traced corners | `flat.py` | setting |
| \| 3 mm loops, mean of loops \| | `examples/PHerc0172/PLAN.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| a Holm correction over the 33 | `examples/PHerc0139/seams.csv` | setting |
| from 15 development windings | `registrations/2026-12-27-false-alarm/REGISTRATION_rowcal.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| its own shifted mean by 0.10 | `examples/PHerc0172/PLAN.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| against a pass mark of 0.75 | `registrations/join_continuity/registration.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| with the 1.129 um ink model | `registrations/join_continuity/registration.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| Rabinovich and others, 2017 | `year of the cited paper` | setting |
| energy at 0.75 mm that goes | `flat.py` | setting |
| on 30 Dec 2026 at 04:51 UTC | `registrations/2026-12-28-off-face/REGISTRATION.sha256` | setting |
| that 10,000 draws can give | `registrations/join_continuity/registration.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| "volume": "20241024131838" | `examples/PHerc0172/data_manifest.csv, folder names` | setting |
| stored copy of 29 Dec 2026 | `date on which the tutorial page was read` | setting |
| January 2025 to March 2026 | `examples/PHerc0139/data_manifest.csv, folder names` | setting |
| September to December 2025 | `examples/PHerc0172/data_manifest.csv, folder names` | setting |
| shifted by 40 or 60 nodes | `analysis/lens_controls.py` | setting |
| one square loop of 1.5 mm | `examples/PHerc0139/lenses.json` | setting |
| `run` on the 58 um copies | `registrations/2026-12-27-curl-test/REGISTRATION_curl_ink.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| predicted that 50 to 71 % | `registrations/2026-12-27-false-alarm/REGISTRATION_rowcal.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| Triangulated 2-Manifolds | `title of the cited paper` | setting |
| reduced to 58 um a pixel | `registrations/2026-12-27-curl-test/REGISTRATION_curl_ink.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| At 0.75 mm and at 1.5 mm | `flat.py` | setting |
| winding w059, the strain | `examples/PHerc0139/flat/flat.csv, the winding drawn in docs/fig_flat.png` | setting |
| a Slurm array of 4 tasks | `examples/PHerc0172/batch/cluster_run_29dec.json` | setting |
| w050\\|w049 to w040\\|w039 | `winding names` | setting |
| cannot tell 1 % from 4 % | `the registration of the off-face control (text not included; registrations/2026-12-28-off-face/REGISTRATION.sha256)` | setting |
| the 10 degree threshold | `curlset.py` | setting |
| a map 0.87 of this size | `examples/PHerc0172/PLAN.md, what was known (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| on the 58 um copies and | `registrations/2026-12-27-curl-test/REGISTRATION_curl_ink.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| --invalid-at-or-below 6 | `rowcal.py` | setting |
| 25 Dec 2026, 23:28 UTC | `dates` | setting |
| threshold of 1.0 fixed | `development_only/face_height/README.md` | setting |
| cluster_run_29dec.json | `examples/PHerc0172/batch/cluster_run_29dec.json` | setting |
| pass the 1 % threshold | `registrations/2026-12-27-false-alarm/REGISTRATION_rowcal.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| moved 7 planes outward | `registrations/2026-12-28-off-face/STAGE_A_VALUES.json, field T` | setting |
| Open Font License 1.1 | `page/vendor/LITERATA_OFL.txt` | setting |
| strongest of 18 tried | `registrations/2026-12-27-curl-test/REGISTRATION_curl_ink.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| 53 surfaces, 0 failed | `examples/PHerc0172/batch/cluster_run_29dec.json` | setting |
| 27.855 against 27.854 | `examples/PHerc0172/batch/cluster_run_29dec.json` | setting |
| volume 20241024131838 | `examples/PHerc0172/PLAN.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| 2026-12-27-curl-test | `folder names` | setting |
| after 200 iterations | `examples/PHerc0172/batch/flat_batch.json` | setting |
| turned by 90 degrees | `the registration of the off-face control (text not included; registrations/2026-12-28-off-face/REGISTRATION.sha256)` | setting |
| dec-2026-submission | `repository tag` | setting |
| 10 at most per mesh | `curlset.py` | setting |
| single 3.0 mm loops | `registrations/2026-12-27-curl-test/REGISTRATION_curl_ink.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| The observed 84.1 % | `registrations/2026-12-27-false-alarm/results/HELDOUT.json` | setting |
| about a 23 % chance | `the registration of the off-face control (text not included; registrations/2026-12-28-off-face/REGISTRATION.sha256), section 6` | setting |
| --mm-per-px 0.0577 | `registrations/2026-12-27-curl-test/REGISTRATION_curl_ink.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| may move by 0.5 mm | `registrations/join_continuity/registration.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| round 3.0 mm loops | `curlset.py` | setting |
| A 20 x 20 mm patch | `the registration of the off-face control (text not included; registrations/2026-12-28-off-face/REGISTRATION.sha256)` | setting |
| same patch of w049 | `winding names` | setting |
| 2007.15551 (2020) | `arXiv number` | setting |
| used 58 um copies | `registrations/2026-12-27-curl-test/REGISTRATION_curl_ink.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| at 200 iterations | `examples/PHerc0172/batch/flat_batch.json` | setting |
| the four spacings | `flat.py` | setting |
| "voxel_um": 9.362 | `configs/PHerc0139.json` | setting |
| One winding, w087 | `examples/PHerc0172/PLAN.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| 25 to 28 Dec 2026 | `dates` | setting |
| 2512.04927 (2025) | `arXiv number` | setting |
| the 9.362 um scan | `the registration of the off-face control (text not included; registrations/2026-12-28-off-face/REGISTRATION.sha256)` | setting |
| three.js 0.160.0 | `page/vendor/` | setting |
| above 10 degrees | `curlset.py` | setting |
| the 0.1 % column | `registrations/2026-12-27-false-alarm/REGISTRATION_rowcal.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| at four spacings | `flat.py` | setting |
| for two windings | `a reader tried on w050 and w082` | setting |
| "voxel_um": 7.91 | `configs/PHerc0172_all.json` | setting |
| arXiv 2512.04927 | `arXiv number` | setting |
| each 20 mm patch | `rowcal.py` | setting |
| reduced 8 times | `examples/PHerc0139/data_manifest.csv` | setting |
| all but 3 cells | `examples/PHerc0172/batch/cluster_run_29dec.json` | setting |
| 14 October 2026 | `date of the commit of my earlier script, outside this repository` | setting |
| planes 12 to 28 | `the registration of the off-face control (text not included; registrations/2026-12-28-off-face/REGISTRATION.sha256)` | setting |
| (6 to 9 planes) | `registrations/2026-12-28-off-face/STAGE_A_VALUES.json, field h, held-out windings` | setting |
| within 0.04 mm | `analysis/lens_controls.py` | setting |
| over two nodes | `analysis/flat_null.py` | setting |
| commit 55c91f0 | `my statement of 29 Dec 2026` | setting |
| (w052 to w095) | `names172.csv` | setting |
| p at most 0.01 | `the registration of the off-face control (text not included; registrations/2026-12-28-off-face/REGISTRATION.sha256)` | setting |
| on 30 Dec 2026 | `registrations/2026-12-28-off-face/REGISTRATION.sha256` | setting |
| w041 and w042 | `analysis/lens_controls.py` | setting |
| best of 18 is | `registrations/2026-12-27-curl-test/REGISTRATION_curl_ink.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| results_25dec | `folder names` | setting |
| w076 and w075 | `examples/PHerc0172/results/checks.json` | setting |
| CC BY-NC 4.0 | `LICENSE-DATA.md` | setting |
| October 2026 | `CHANGES.md` | setting |
| (w041, w042) | `registrations/2026-12-27-curl-test/REGISTRATION_curl_ink.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| 58 um copies | `registrations/2026-12-27-false-alarm/REGISTRATION_rowcal.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| minimum of 4 | `the symmetric Dirichlet energy of an isometry` | setting |
| six windings | `synthetic roll` | setting |
| w040 to w049 | `winding names` | setting |
| PHerc. 0139 | `examples/PHerc0139/README.md` | setting |
| Python 3.10 | `requirements and TESTED.md` | setting |
| 27 Dec 2026 | `dates` | setting |
| 28 Dec 2026 | `dates` | setting |
| exit code 2 | `curlset.py` | setting |
| at 9.362 um | `development_only/face_height/README.md` | setting |
| --workers 4 | `batch.py, an example` | setting |
| 29 Dec 2026 | `dates` | setting |
| PHerc. 0172 | `PHerc. 0172: named, no result` | setting |
| within 1 % | `examples/PHerc0172/batch/flat_batch.json` | setting |
| `59de61a0` | `registrations/2026-12-28-off-face/REGISTRATION.sha256` | setting |
| PHerc0139 | `examples/PHerc0139/README.md` | setting |
| reader-v3 | `the name of the public ink reader` | setting |
| on 30 Dec | `dates` | setting |
| Reader V3 | `the name of the public ink reader, as its author gives it` | setting |
| p < 0.05 | `registrations/join_continuity/registration.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| \| 0.87 \| | `examples/PHerc0172/PLAN.md, what was known (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| 3.6e-05 | `examples/PHerc0172/batch/cluster_run_29dec.json` | setting |
| 0.75 mm | `flat.py, the default of --sub-mm` | setting |
| (62 MB) | `examples/PHerc0139/data_manifest.csv, sum of the mesh files` | setting |
| 25 Dec | `dates` | setting |
| 27 Dec | `dates` | setting |
| x86_64 | `examples/PHerc0172/batch/cluster_run_29dec.json` | setting |
| 28 Dec | `dates` | setting |
| Gate 1 | `the registration of the off-face control (text not included; registrations/2026-12-28-off-face/REGISTRATION.sha256)` | setting |
| Gate 2 | `the registration of the off-face control (text not included; registrations/2026-12-28-off-face/REGISTRATION.sha256)` | setting |
| Gate 3 | `the registration of the off-face control (text not included; registrations/2026-12-28-off-face/REGISTRATION.sha256)` | setting |
| gate 2 | `the registration of the off-face control (text not included; registrations/2026-12-28-off-face/REGISTRATION.sha256)` | setting |
| w087 | `winding names` | setting |
| w042 | `winding names` | setting |
| w041 | `winding names` | setting |
| w046 | `winding names` | setting |
| w045 | `winding names` | setting |
| L2 | `names of measures` | setting |
| S1 | `registrations/2026-12-27-curl-test/REGISTRATION_curl_ink.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| S2 | `registrations/2026-12-27-curl-test/REGISTRATION_curl_ink.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| S3 | `registrations/2026-12-27-curl-test/REGISTRATION_curl_ink.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |

0 numbers untraced.
