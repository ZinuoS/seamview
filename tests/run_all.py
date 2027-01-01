#!/usr/bin/env python3
"""Runs every test in this folder, each in its own process, and prints the versions used. No scroll data is needed.
    python tests/run_all.py
Exit code 0 only if every test passes."""
import os, platform, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = ['test_synth.py', 'test_lens.py', 'test_curlset.py', 'test_rowcal.py', 'test_inputs.py', 'test_second_scroll.py', 'test_end_to_end.py', 'test_batch.py', 'test_flat.py']


def main():
    import numpy, scipy, PIL, tifffile, imagecodecs
    print('python %s on %s %s; numpy %s, scipy %s, pillow %s, tifffile %s, imagecodecs %s' % (platform.python_version(), platform.system(), platform.machine(), numpy.__version__, scipy.__version__, PIL.__version__, tifffile.__version__, imagecodecs.__version__))
    bad = 0; t00 = time.time()
    for t in TESTS:
        t0 = time.time(); r = subprocess.run([sys.executable, '-W', 'ignore', os.path.join(HERE, t)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); ok = r.returncode == 0; bad += not ok
        print('%-22s %s  %5.1f s' % (t, 'pass' if ok else 'FAIL', time.time() - t0), flush=True)
        if not ok: print(r.stdout[-3000:])
    print('%d of %d passed, %.0f s' % (len(TESTS) - bad, len(TESTS), time.time() - t00)); sys.exit(1 if bad else 0)


if __name__ == '__main__': main()
