# Every number in README.md and docs/ and where it comes from

Written by `python tests/check_numbers.py --write`. "ok": the text was built from the file and found in README.md or in a file under docs/. "setting": a choice, version, date or name, stated in the file named.

| Text in README.md or docs/ | Source | Status |
|---|---|---|
| 1144ba53bc86bb78... | `registrations/HASHES.sha256` | ok |
| d299ef05a0b4c741... | `registrations/HASHES.sha256` | ok |
| de79c8c077cf1a2e... | `registrations/HASHES.sha256` | ok |
| 1144ba53bc86bb78... | `registrations/HASHES.sha256` | ok |
| d299ef05a0b4c741... | `registrations/HASHES.sha256` | ok |
| de79c8c077cf1a2e... | `registrations/HASHES.sha256` | ok |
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
| wrong neighbours score 0.17 and 0.16, the true joins 0.27 and 0.28 on | `examples/PHerc0139/near_neighbour.json` | ok |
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
| above the signal there (1.04) | `examples/PHerc0172/results/floor.csv, median over windings` | ok |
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
| the mean r is 0.276 over 33 true joins and -0.008 for the shifted control | `examples/PHerc0139/seams.json` | ok |
| on two scrolls (r 0.665 and 0.641) | `examples/PHerc0139/lens_controls.json; examples/PHerc0172/results/pairs.csv` | ok |
| on 20 windings it was not made from, nominal 10 % and 1 % false-alarm rates came out at 6.2 % and 0.7 % | `registrations/2026-12-27-false-alarm/results/HELDOUT.json` | ok |
| effect -0.014 against a pass mark of -0.08, p 0.40 | `registrations/2026-12-27-curl-test/results/HELDOUT.json` | ok |
| \| PHerc. 0139, 33 pairs \| PHerc. 0172, 42 pairs \| | `examples/PHerc0139/next_sheet_pairs.csv; examples/PHerc0172/results/pairs.csv (weighted by matched nodes)` | ok |
| \| stretch map \| 0.745 (0.178) \| 0.749 (0.155) \| | `examples/PHerc0139/next_sheet_pairs.csv; examples/PHerc0172/results/pairs.csv (weighted by matched nodes)` | ok |
| \| curl lens, mean of 3 mm loops \| 0.665 (0.008) \| 0.641 (0.036) \| | `examples/PHerc0139/next_sheet_pairs.csv; examples/PHerc0172/results/pairs.csv (weighted by matched nodes)` | ok |
| \| curl, one square 3 mm loop \| 0.370 \| 0.317 \| | `examples/PHerc0139/next_sheet_pairs.csv; examples/PHerc0172/results/pairs.csv (weighted by matched nodes)` | ok |
| reaches 0.87 of the curl signal on PHerc. 0139 and 1.04 on PHerc. 0172 | `examples/PHerc0172/results/floor.csv, median over windings; the PHerc. 0139 figure is the one recorded in examples/PHerc0172/PLAN.md` | ok |
| The 53 folders of PHerc. 0172 end in `_flatboi` | `examples/PHerc0172/data_manifest.csv, folder names` | ok |
| the registered mark is met at 0.787 against 0.75 | `examples/PHerc0139/seams.json (the mark of 0.75 is that of the join registration, whose text is not included)` | ok |
| and falls to 0.008 and 0.036 when one map is shifted | `examples/PHerc0139/next_sheet_pairs.csv; examples/PHerc0172/results/pairs.csv (weighted by matched nodes)` | ok |
| r at each of 34 seams | `examples/PHerc0139/seams.csv` | ok |
| clears its own control alone (10) | `examples/PHerc0139/seams.csv` | ok |
| below the mean of its control (5) | `examples/PHerc0139/seams.csv` | ok |
| `batch` ran the 53 published surfaces of PHerc. 0172 in 37 s in a virtual machine with 4 GB of memory | `examples/PHerc0172/batch/batch_demo.json` | ok |
| on the 53 published surfaces of PHerc. 0172, two at a time, in a Linux virtual machine on my Mac (4 cores, 4 GB of memory): 37 s, 558 MB for the largest surface | `examples/PHerc0172/batch/batch_demo.json` | ok |
| refuses the 13 Grand Prize scrolls | `batch_denylist.sha256` | ok |
| missed with 72 % power at a partial correlation of -0.15 | `registrations/2026-12-27-curl-test/results/POWER.json` | ok |
| Strips 15 mm wide on either side, 1 mm left out | `registrations/join_continuity/registration.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| corrected windings w040 to w049 on 25 Dec 2026 | `dates` | setting |
| "mm_per_px": 0.0577, "invalid_at_or_below": 6 | `rowcal.py and the command table above` | setting |
| 10 mm ruler on the flat grid within 0.25 mm | `curlset.py` | setting |
| nominal 10 % \| nominal 1 % \| nominal 0.1 % | `registrations/2026-12-27-false-alarm/REGISTRATION_rowcal.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| \| 2.399 um ink model, 15 mm strips \| | `registrations/join_continuity/registration.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| pass mark \| 5 to 16 % \| at most 3 % | `registrations/2026-12-27-false-alarm/REGISTRATION_rowcal.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| "meshes": "DATA/PHerc0172/segments" | `folder names` | setting |
| configs/PHerc0139_58um.json out58/ | `configs/` | setting |
| The 20 windings were not untouched | `registrations/2026-12-27-false-alarm/REGISTRATION_rowcal.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| r about 0.4, a ceiling about 0.6 | `registrations/join_continuity/registration.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| villa issues 1547, 3060 and 3076 | `issue numbers` | setting |
| "config": "PHerc0139_58um.json" | `configs/` | setting |
| (section 6 of the registration) | `registrations/2026-12-27-false-alarm/REGISTRATION_rowcal.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| github.com/adambetka2/HerculeX | `my statement of 29 Dec 2026: the address of the HerculeX repository` | setting |
| \| 3 mm loops, mean of loops \| | `examples/PHerc0172/PLAN.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| a Holm correction over the 33 | `examples/PHerc0139/seams.csv` | setting |
| from 15 development windings | `registrations/2026-12-27-false-alarm/REGISTRATION_rowcal.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| its own shifted mean by 0.10 | `examples/PHerc0172/PLAN.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| against a pass mark of 0.75 | `registrations/join_continuity/registration.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| with the 1.129 um ink model | `registrations/join_continuity/registration.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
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
| w050\\|w049 to w040\\|w039 | `winding names` | setting |
| the 10 degree threshold | `curlset.py` | setting |
| a map 0.87 of this size | `examples/PHerc0172/PLAN.md, what was known (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| on the 58 um copies and | `registrations/2026-12-27-curl-test/REGISTRATION_curl_ink.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| --invalid-at-or-below 6 | `rowcal.py` | setting |
| 25 Dec 2026, 23:28 UTC | `dates` | setting |
| threshold of 1.0 fixed | `development_only/face_height/README.md` | setting |
| pass the 1 % threshold | `registrations/2026-12-27-false-alarm/REGISTRATION_rowcal.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| Open Font License 1.1 | `page/vendor/LITERATA_OFL.txt` | setting |
| strongest of 18 tried | `registrations/2026-12-27-curl-test/REGISTRATION_curl_ink.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| volume 20241024131838 | `examples/PHerc0172/PLAN.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| 2026-12-27-curl-test | `folder names` | setting |
| dec-2026-submission | `repository tag` | setting |
| 10 at most per mesh | `curlset.py` | setting |
| single 3.0 mm loops | `registrations/2026-12-27-curl-test/REGISTRATION_curl_ink.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| The observed 84.1 % | `registrations/2026-12-27-false-alarm/results/HELDOUT.json` | setting |
| --mm-per-px 0.0577 | `registrations/2026-12-27-curl-test/REGISTRATION_curl_ink.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| may move by 0.5 mm | `registrations/join_continuity/registration.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| round 3.0 mm loops | `curlset.py` | setting |
| 2007.15551 (2020) | `arXiv number` | setting |
| used 58 um copies | `registrations/2026-12-27-curl-test/REGISTRATION_curl_ink.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| "voxel_um": 9.362 | `configs/PHerc0139.json` | setting |
| One winding, w087 | `examples/PHerc0172/PLAN.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| 25 to 28 Dec 2026 | `dates` | setting |
| 2512.04927 (2025) | `arXiv number` | setting |
| three.js 0.160.0 | `page/vendor/` | setting |
| above 10 degrees | `curlset.py` | setting |
| the 0.1 % column | `registrations/2026-12-27-false-alarm/REGISTRATION_rowcal.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| "voxel_um": 7.91 | `configs/PHerc0172_all.json` | setting |
| arXiv 2512.04927 | `arXiv number` | setting |
| reduced 8 times | `examples/PHerc0139/data_manifest.csv` | setting |
| 14 October 2026 | `date of the commit of my earlier script, outside this repository` | setting |
| one file, 10 MB | `size of the page` | setting |
| within 0.04 mm | `analysis/lens_controls.py` | setting |
| commit 55c91f0 | `my statement of 29 Dec 2026` | setting |
| (w052 to w095) | `names172.csv` | setting |
| w041 and w042 | `analysis/lens_controls.py` | setting |
| best of 18 is | `registrations/2026-12-27-curl-test/REGISTRATION_curl_ink.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| results_25dec | `folder names` | setting |
| w076 and w075 | `examples/PHerc0172/results/checks.json` | setting |
| CC BY-NC 4.0 | `LICENSE-DATA.md` | setting |
| October 2026 | `CHANGES.md` | setting |
| (w041, w042) | `registrations/2026-12-27-curl-test/REGISTRATION_curl_ink.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| 58 um copies | `registrations/2026-12-27-false-alarm/REGISTRATION_rowcal.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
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
| PHerc0139 | `examples/PHerc0139/README.md` | setting |
| p < 0.05 | `registrations/join_continuity/registration.md (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| \| 0.87 \| | `examples/PHerc0172/PLAN.md, what was known (text not included in this repository; its sha256 is in registrations/HASHES.sha256 or examples/PHerc0172/PLAN.sha256)` | setting |
| 25 Dec | `dates` | setting |
| 27 Dec | `dates` | setting |
| 28 Dec | `dates` | setting |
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
