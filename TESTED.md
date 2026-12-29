# Where the tests were run

Evening of 28 Dec 2026, `python tests/run_all.py`, each time in a virtual environment holding only `requirements.txt`. No scroll data.

| | Linux virtual machine on my Mac | Linux cloud container |
|---|---|---|
| Processor | ARM (aarch64) | x86_64 |
| Python | 3.10.12 | 3.13.18 |
| numpy, scipy | 2.2.6, 1.15.3 | 2.6.0, 1.18.1 |
| pillow, tifffile, imagecodecs | 12.3.0, 2025.5.10, 2025.3.30 | 13.0.0, 2026.12.12, 2026.11.11 |
| `test_synth.py` | pass, 10.7 s | pass, 14.2 s |
| `test_lens.py` | pass, 21.6 s | pass, 28.9 s |
| `test_curlset.py` | pass, 1.0 s | pass, 1.9 s |
| `test_rowcal.py` | pass, 10.3 s | pass, 16.6 s |
| `test_inputs.py` | pass, 4.8 s | pass, 6.6 s |
| `test_second_scroll.py` | pass, under 1 s | pass, under 1 s |
| `test_end_to_end.py` | pass, 20.2 s | pass, 26.9 s |
| `test_batch.py` (added 29 Dec 2026) | pass, 22.2 s | not run |
| all | 7 of 7, 69 s | 7 of 7, 95 s |
| `registrations/reproduce.py`: hashes, curl, rowcal | all match | all match |

On 29 Dec 2026, after `batch` was added, all 8 tests passed in the virtual machine in a fresh environment (106 s), and `registrations/reproduce.py all` matched again. The cloud container was not used that day.

`requirements.txt` names no versions; those above are what pip chose. The test on the Mac ran in a Linux virtual machine, not in macOS itself. Windows was not tried.

`rowcal.py` as registered stops under SciPy 1.18.1; the file at the top of the repository does not (`CHANGES.md`).
