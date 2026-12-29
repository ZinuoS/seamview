"""Runs the whole chain on a synthetic roll, twice. No scroll data is needed.
    python tests/test_synth.py
With planted rows that continue across the seams the verdict must be "rows continue"; with unrelated rows on every
winding it must be "at chance". Both pages must be written."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import seamview

def main():
    with tempfile.TemporaryDirectory() as t:
        res = {}
        for name, broken in (('planted', False), ('unrelated', True)):
            cfg = seamview.synth(os.path.join(t, name), broken=broken); out = os.path.join(t, name, 'out')
            seamview.run(cfg, out, quiet=True)
            s = json.load(open(os.path.join(out, 'seams.json')))['summary']['A_15mm']; res[name] = s
            assert os.path.getsize(os.path.join(out, 'unroll.html')) > 500000
            print(f"{name}: {s['joins']} joins, mean r {s['mean_r']:.3f}, control {s['control_mean']:.3f}, verdict: {s['verdict']}")
        assert res['planted']['verdict'] == 'rows continue' and res['planted']['mean_r'] > 0.9
        assert res['unrelated']['verdict'] == 'at chance' and abs(res['unrelated']['mean_r']) < 0.15
    print('OK')

if __name__ == '__main__': main()
