# Registrations

Four tests, each with a rule written down and hashed before its scored values were computed. This folder holds the registered code, the inputs and the result tables, byte for byte as they were. **The texts of the registrations and their signature files are not included in this repository.** `HASHES.sha256` lists every file, those texts among them, so that a text shown later can be checked against its hash; for the off-face control the hash of the text is in `2026-12-28-off-face/REGISTRATION.sha256`. Folder names are kept because the code refers to them.

| Folder | SHA-256 of the registration text (not included) | Signature | Verdict |
|---|---|---|---|
| `join_continuity/` | `1144ba53bc86bb78194b14ad4d8dbafb6234c58dd7905b80b9513322abcabeb0` | none: hashed on 25 Dec 2026, 23:28 UTC, not signed | rows continue (narrow) |
| `2026-12-27-curl-test/` | `d299ef05a0b4c7415a3094883c376b2a6a9dad00556b4690c7f181afc80af631` | mine, saved before the scoring: "I, Zinuo Shi, have read REGISTRATION_curl_ink.md and sign it." | MISS |
| `2026-12-27-false-alarm/` | `de79c8c077cf1a2ef672c703cbb88d4c187bfdc398db12c472a5fcf1265a0270` | registered and hashed in advance; the signature file says: "She has not said that she read REGISTRATION_rowcal.md." | PASS |
| `2026-12-28-off-face/` | `59de61a0e57266c1c236ebc6703fac8ba68c7661a98cbe54a537ff5eca1c10fb` | registered and hashed in advance, on 30 Dec 2026; not signed | PASS |

    python registrations/reproduce.py all        hashes of the included files, then both results of 27 Dec, about two minutes
    python registrations/reproduce.py offface    the off-face control: its maps against their hash lists, then its result, several minutes

Limits of these records:
- The hashes and times were kept privately. No third party stamped them, so the order of events rests on my account.
- Without the texts, a visitor can check that the code, inputs and results match their hashes and that the two results of 27 Dec come out again. A visitor cannot check what the rules said or when they were written.
- The registered code looks for the registration texts and the signature files when it is asked to score. It is not asked to here: `reproduce.py` calls its arithmetic only.
- Not shipped: the two files of the optional blind rating (S3), which was never done.
- The ink pictures under `inputs/ink/` are the organisers' prediction reduced to 58 um a pixel, CC BY-NC 4.0.
