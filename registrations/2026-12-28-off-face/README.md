# The off-face control of a public ink reader

Zinuo Shi

**What it shows.** The row structure that the public reader Reader V3 (`reader-v3`, by Domenico Russo, MIT licence, https://huggingface.co/domenicor046/reader-v3) prints on PHerc. 0139 follows the traced sheet and its input, and not the reader's own axes, under a rule fixed and hashed before any held-out output existed. On 20 held-out windings of PHerc. 0139, rows printed by reader-v3 half a spacing off the traced face and on the outward face were accounted for by the output on traced faces in all but 0.8 per cent of patches; turned input gave turned rows; slid strips gave slid rows. Depth class: depth-tolerant, so that half a spacing off the reader still prints this sheet's face. Verdict by the registered rule: **PASS**.

    python registrations/reproduce.py offface      checks every map against its hash list, runs the registered arithmetic, compares with results/HELDOUT.json (several minutes)

## The five inputs

One render of each winding (41 planes, one voxel a plane, the traced surface at plane 20) is cut into inputs of 17 planes.

| Arm | Input to the reader | Question |
|---|---|---|
| W | planes 12 to 28, centred on the traced face | the reference |
| H | the same window moved outward by half the winding's median distance to the next traced sheet (6 to 9 planes) | are the rows half a spacing off accounted for by traced faces? |
| O | the window moved 7 planes outward, read the other way up | the same on the outward face |
| R | W turned by 90 degrees, the output turned back | do the rows turn with the input? |
| X | W in vertical strips 2.5 mm wide, each slid 5 to 15 mm along the column axis | do the rows slide with the input? |

X' is the output of W with the slides of X applied, and Xb is the output of X with the slides undone. A patch of 20 x 20 mm is flagged when `rowcal` gives it p at most 0.01 in the band 4.51 to 5.51 mm. A flagged patch of H or O is unexplained when rows remain at p at most 0.01 after the reader's output on the winding's own traced face, and on the next traced faces outward and inward, has been taken out by non-negative least squares. U is the share of scored patches that are unexplained.

## Each line of the rule

| Line | Mark | Result |
|---|---|---|
| Gate 1, sight: share of W patches flagged | at least 0.50 | 0.613 (87 of 142) |
| Gate 2, calibration: turned W over the nominal 10 % threshold | 5 to 16 % | 5.6 % (8 of 142) |
| Gate 2, calibration: turned W over the nominal 1 % threshold | at most 3 % | 1.4 % (2 of 142) |
| Rotation: share flagged on R over share flagged on W | at least 0.6 | 0.966 |
| Rotation: turned R less turned W | at most 0.03 | -0.007 |
| Strips: share flagged on X less share flagged on X' | at most 0.05 | 0.021 |
| Strips: share flagged on Xb over share flagged on W | at least 0.6 | 0.770 |
| Gate 3, attribution: row amplitude that slid candidates remove, H and O | at most 0.40 | 0.048 and 0.051 (the true candidates remove 0.727 in H) |
| U of arm H | at most 0.03 | 0.008 (1 of 124 scored; 46 flagged) |
| U of arm O | at most 0.03 | 0.008 (1 of 130 scored; 2 flagged) |

## What is here

| File | What it is |
|---|---|
| `REGISTRATION.sha256` | the SHA-256 of the registration text and of every file its manifest names, with the time it was recorded |
| `bf_score.py`, `bf_core.py` | the scorer and its arithmetic, as registered; they import `../2026-12-27-false-alarm/rowcal.py` unchanged |
| `STAGE_A_VALUES.json`, `table_reader_v3.json`, `split_copy.json` | the values fixed by rule on development windings, the threshold table fitted for this reader, and the split |
| `results/HELDOUT.json`, `results/RUN_LOG.txt` | the one scored result and the log of the run |
| `stageB/` | the reader's output on the 20 held-out windings for every arm, reduced to 58 um a pixel, each with its coverage picture and the hash list written where it was made (86 MB). The maps are DEFLATE-compressed TIFF files and gain nothing from further lossless packing |
| `stageA/` | the W maps of the eight development windings that serve as neighbours (5 MB) |
| `pre/` | the geometry fixed before any map existed: the distance to the next traced sheet at every second node (9 MB) |

The folder holds 99 MB. One map, `stageB/w041__R_58um.tif`, is shipped packed as `.bz2`; `reproduce.py` unpacks it in memory and checks it against its hash like the rest. The file names keep the working prefix of the control (`bf`).

## How it was fixed, and its limits

- I registered the rule and its pass marks on 30 Dec 2026 at 04:51 UTC, before any output of the reader on the held-out windings existed. The registration is hashed and not signed. The scorer ran once; a start before it ended with no output and wrote nothing (`results/RUN_LOG.txt`).
- The texts of the registration and of the specification are not included; their hashes are in `REGISTRATION.sha256`. No third party stamped the hash or the time, so the order of events rests on my account.
- **The arms are off the traced face, and none is a surface free of writing.** In arm H the winding's own face is inside the window at 85 % of nodes and the next traced face at 53 %. The control measures attribution and depth tolerance. It gives no false-alarm rate on papyrus without writing, and a pass does not say that any patch carries ink.
- **This is `reader-v3` on the 9.362 um scan.** It is not the model behind the organisers' published maps used elsewhere in this repository, and nothing here transfers to that model, to another scroll or to another scan.
- Arm H carries the result. In arm O the reader prints rows on 2 of 142 patches, so its U line had almost nothing to attribute.
- The frozen table of `rowcal` did not hold for this reader on development windings (52.0 % and 21.1 % at nominal 10 % and 1 %), so the table was fitted again by rule from the reader's own turned development maps. Gate 2 then passed by one patch.
- The marks for rotation, strips and the slid control are judgement, tested on toy readers. The U test cannot tell 1 % from 4 %. A reader that printed the same rows of its own on W and on H would pass U; rotation and strips are the guard against that.
- The stacks were rendered by a Python re-implementation of the renderer, not by `vc_render_tifxyz`.
- The maps derive from the Vesuvius Challenge scan of PHerc. 0139 and are CC BY-NC 4.0.
