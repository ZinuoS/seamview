# Prior work, and what each existing tool does

Recorded on 25 to 28 Dec 2026 from public pages and source code, some of them stored copies. Discord and video were not searched, so absence from this list means nothing. Three tools in the list were not opened and are marked so. None of these tools was run beside seamview, except SLIM through libigl, on 14 windings; the other side-by-side in the main README is with a stretch map built on `flatboi`'s definitions.

| Tool or paper | What it does |
|---|---|
| Henderson, arXiv 2512.04927 (2025) | reports the mean angular defect over mesh vertices, zero for a developable surface: one figure per surface, the same quantity `lens` maps by place |
| the spiral-fitting code in villa: `render_ink.py`, `get_ink_metrics.py`, `find_inconsistent_windings.py` | joins fitted windings and renders ink along them; measures ink area and line and column coherence in sliding windows over ink renders, the nearest relative of the row measures here; checks that winding numbers agree round a loop of patches, the check for wrong-sheet errors, which `lens` is not |
| VC3D (villa, volume-cartographer) | the working tool for volumes, segments, flattening and rendering. `flatboi` maps L2 and Linf stretch; `check_sheet_grid.py` counts folds. `lens` prints the same stretch definitions and uses the same fold test |
| HerculeX (Adam Betka, MIT licence) | an open-source tracer. I made the second trace of control 3 by running it; it is not compared here as a tool |
| SLIM (Rabinovich and others, 2017), in libigl; `slim_uv` and `flatboi` (villa) | flatten a mesh by lowering its symmetric Dirichlet energy. `flat` lowers an energy that equals it to second order in the strain, on every fourth or fifth node of a tifxyz grid, and writes the surface again as a tifxyz. `flatboi` and `slim_uv` were not run |
| layerslip | finds sheet switches in traced windings and undoes them, the question that `lens` and the seam measure do not answer |
| TIFXYZ Doctor | audits one tifxyz surface: distortion, folds, topology, normal jumps. No angle defect and no comparison of neighbouring windings, by its README |
| vc-segqa; `neighbour_wrap_check` (villa); windcheck; windaudit | coincident and doubly spaced windings and distances between wraps; self-intersections; consistency of winding constraints |
| ink-same-winding | uses gaps of the ink prediction to write same-winding constraints, with shifted controls; its README reports that ink did not improve the geometry |
| Parker, Seales and Shor, arXiv 2007.15551 (2020); EduceLab `LStretch` | flattening distortion: L2, Linf, angle and area error. No curvature |
| Meyer, Desbrun, Schröder and Barr, "Discrete Differential-Geometry Operators for Triangulated 2-Manifolds" | the angle defect as a curvature estimator, which `lens` uses |
| spiral-winding-audit; spiralcheck; vesuvius-surface-geometry-diagnostic | named in the community list; not opened |
| Neuroglancer views and the data browser (organisers); Ink Viewer; the segment browser | volumes, segments and ink maps in a browser |

## What seamview adds to these, and what it does not

- Beside `render_ink.py` and `get_ink_metrics.py`: a row measure across each join of published windings, with a shifted control for every join. It does not settle which winding follows which.
- Beside Henderson's mean angular defect: the same quantity drawn by place and loop size, with scan coordinates and a list of the largest places. It does not find wrong-sheet errors, and a stretch map repeats on the next winding better.
- Beside the coherence measures of `get_ink_metrics.py`: a row statistic with a nominal false-alarm rate that held on windings it was not made from, on maps turned sideways and on nothing else.

Nobody has checked whether any of this was done before. I make no claim of priority.
