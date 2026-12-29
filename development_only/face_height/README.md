# Face height: development only, negative

Question: is the traced face of the sheet higher where the organisers' ink prediction is high, as a film on that face would make it? CT at 9.362 um, 15 development windings of PHerc. 0139. Nothing held out was scored.

Four conditions were fixed before any ink value was opened. Three failed, so no registration was drafted.

| Condition | Required | Found |
|---|---|---|
| step of the traced face, top tenth of prediction against bottom half, minus a shifted control | at least 1.0 um | 0.71 um: fails |
| its interval over windings excludes zero | yes | 0.14 to 1.25 um: holds |
| rank correlation, minus control | at least 0.05 | -0.014: fails |
| the opposite face moves by less than a third of the step | under 0.24 um | 0.75 um: fails |

Weighting by curl gives 0.70 um in place of 0.71. What goes with the prediction is the sheet as a whole, on both faces, which fits a model that answers to denser sheet better than it fits a film.

`ink_dev_summary.json` holds the numbers above (`rows`, keys starting `1.0mm/h`). `curl_weight.json` holds the comparison of curl with the measurement's own scatter, from geometry and CT only. The code and the CT cut-outs are not in this repository.
