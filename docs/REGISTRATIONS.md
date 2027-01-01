# The registrations and the second-scroll plan: their histories

"Registered" means that the rule was written down and hashed before the scored values were computed. The texts of the four registrations, their signature files and the plan of the second scroll are not included in this repository. The SHA-256 of each is in `registrations/HASHES.sha256`, `registrations/2026-12-28-off-face/REGISTRATION.sha256` and `examples/PHerc0172/PLAN.sha256`, so that a text shown later can be checked against it. The registered code, the inputs and the result tables are included, with their hashes in the same file. The hashes and times were kept privately. No third party stamped them, so the order of events rests on my account.

| Result | Fixed in advance by | Signature | sha256 of the registration |
|---|---|---|---|
| (a) joins | registration, hashed before the run | not signed | `1144ba53bc86bb78194b14ad4d8dbafb6234c58dd7905b80b9513322abcabeb0` |
| (c) curl against ink | registration | mine, saved before the run: "I, Zinuo Shi, have read REGISTRATION_curl_ink.md and sign it." | `d299ef05a0b4c7415a3094883c376b2a6a9dad00556b4690c7f181afc80af631` |
| (d) row calibration | registration | registered and hashed in advance; its signature file is quoted below | `de79c8c077cf1a2ef672c703cbb88d4c187bfdc398db12c472a5fcf1265a0270` |
| (f) second scroll | marks in a hashed plan; not a registration | not signed | |
| (h) off-face control | registration | registered and hashed in advance; not signed | `59de61a0e57266c1c236ebc6703fac8ba68c7661a98cbe54a537ff5eca1c10fb` |

## (a) Join continuity

- Registration sha256 `1144ba53bc86bb78194b14ad4d8dbafb6234c58dd7905b80b9513322abcabeb0`, 25 Dec 2026, 23:28 UTC; it was hashed and never signed. I did not sign it, and the files do not show that I had read it before the run.
- The run of 27 Dec equals its results table in all 204 values. That was the same code path, refactored; it is not an independent implementation. On 28 Dec the current code was run on the 58 um copies and the public meshes, with the outcome given in the main README.
- Registered secondary, no pass mark: with the 1.129 um ink model the mean percentile is 0.750, at the mark; when both sides may move by 0.5 mm, that model's verdict becomes "weak" (0.723) and the main model's percentile is 0.768.
- The registration expected r about 0.4, a ceiling about 0.6 and a wrong-neighbour value well above zero. The first two were too high; the third holds only for the nearest ones.
- The check against the nearest wrong neighbours was added on 28 Dec after a review. It is exploratory and was not registered.

## (c) Curl against ink

- Registration sha256 `d299ef05a0b4c7415a3094883c376b2a6a9dad00556b4690c7f181afc80af631`, dated 27 Dec 2026. I signed it myself. The files cannot show who typed a line, so that rests on my account. The signature file, in my name and saved one second before the scoring began, says: "I, Zinuo Shi, have read REGISTRATION_curl_ink.md and sign it."
- Registered extras, none of which could have changed the verdict:

| | |
|---|---:|
| interval of T, resampling windings | -0.069 to 0.131 |
| the transposed measure, which holds no rows: T, p | -0.078, 0.002 |
| secondary S1, seam r against curl beside the seam, 33 seams: rho, p | 0.116, 0.74 |
| secondary S2, two traces of one sheet (w041, w042), 49 squares: rho, p | 0.194, 0.85 |

- The transposed measure is reported because the registration says so. It is not a result about rows and was not followed up. The optional blind rating (S3) was not done.

## (d) Row calibration

- Registration sha256 `de79c8c077cf1a2ef672c703cbb88d4c187bfdc398db12c472a5fcf1265a0270`, dated 27 Dec 2026. **It was registered before the scoring.** The signature file says: "She has not said that she read REGISTRATION_rowcal.md." The signature was saved four seconds before the result.
- The registration predicted that 50 to 71 % of patches of the maps as published would pass the 1 % threshold. The observed 84.1 % is outside that range.
- A single straight band can pass for rows, and the 0.1 % column is a fitted tail that this sample cannot test.
- `rowcal.py` as registered stops under a later SciPy; the file at the top of the repository has one integer cast added and gives the same surrogates (`CHANGES.md`). The registered file is kept unchanged.

## (f) The second scroll

- The plan of the second scroll is a plan with marks fixed in advance. It is not a registration, and I did not sign it. The marks were set by the same hand that ran the check. It was hashed before any mesh of PHerc. 0172 but w087 was opened. Its text is not included here; its SHA-256 is the first line of `examples/PHerc0172/PLAN.sha256`, which also holds the hashes of the scripts as they were run.
- One Python package, `imagecodecs`, had to be added, because these files are compressed.

## (h) The off-face control

- Registration sha256 `59de61a0e57266c1c236ebc6703fac8ba68c7661a98cbe54a537ff5eca1c10fb`. It was registered on 30 Dec 2026 at 04:51 UTC, before any output of the reader on the held-out windings existed. It is hashed and not signed. The scorer checks for a record file carrying the hash of the registration before it runs. That record gives the hash and the time and does not say that I had read the text, so I do not count it as a signature, and it is not in this repository. The text is not included here either; its sha256 is published above, and the scoring code and the result are in this repository.
- Stage A ran on development windings and was seen before the registration. It fixed by rule the direction in which the reader runs (0.846 of W patches flagged against 0.423 the other way, on three windings), the outward sign, the offset of arm O and the threshold table.
- The scorer ran once, on 30 Dec 2026. A start before it ended with no output and wrote nothing, and the same command was then started again (`registrations/2026-12-28-off-face/results/RUN_LOG.txt`).
- Reported with no mark: of the flagged patches of arm H, the winding's own face alone removes the rows in 80 %, the next traced face outward alone in 87 %, and the next inward alone in 15 %. The depth class rests on the share of the variance of the H output that only the winding's own face accounts for, 0.107 against a line at 0.10.
- The registration gave gate 2 about a 23 % chance of failing with a correct table at this number of patches. It passed by one patch.
- The one unexplained patch of arm H and the one of arm O are the same patch of w049, which lies among the windings that layerslip has since corrected.

## Run them again

    python registrations/reproduce.py all
    python registrations/reproduce.py offface

This checks every included file against `registrations/HASHES.sha256`, lists the texts that are not included with the hash each must have, and computes the two results of 27 Dec again from the shipped inputs, in about two minutes. It is a reproduction with the same code, not a second scoring. The second command checks the reader's maps of the off-face control against the hash lists written where they were made and computes its result again, in several minutes.
