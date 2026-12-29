"""Compares a fresh run on PHerc. 0139 with the table registered on 25 and 26 Dec 2026.
    python tests/check_registered.py OUT/seams.csv REGISTERED_join_continuity.csv
The registered table is registrations/join_continuity/results_25dec/join_continuity.csv; examples/PHerc0139/seams.csv
is the run of 27 Dec 2026, which matched it in all 204 values."""
import csv, sys
a = {r['join'].replace('w0', ''): r for r in csv.DictReader(open(sys.argv[1]))}; b = {r['join']: r for r in csv.DictReader(open(sys.argv[2]))}
worst = max(abs(float(a[k][c]) - float(b[k][c])) for k in a for c in ('r', 'control_mean', 'control_p95', 'percentile', 'p', 'common_mm'))
print(len(a), 'joins, largest difference', worst); sys.exit(0 if worst < 1e-9 else 1)
