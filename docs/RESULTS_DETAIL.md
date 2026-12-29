# Results in detail: what the main README points to

Nothing on this page was fixed in advance, except the threshold of the face-height check.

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
