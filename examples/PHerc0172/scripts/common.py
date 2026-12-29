# MIT License. Copyright (c) 2026 Zinuo Shi
"""Shared by the second-scroll scripts. Geometry only: no image is opened by any of them.
The tool itself is imported, never edited: TOOL is the folder that holds seamview.py and curlset.py (environment
variable SEAMVIEW, or --tool)."""
import hashlib, json, os, sys
import numpy as np


def tool(path=None):
    t = os.path.abspath(path or os.environ.get('SEAMVIEW') or sys.exit('say where the tool is: export SEAMVIEW=/path/to/seamview'))
    sys.path[:0] = [t, os.path.join(t, 'analysis')]
    import curlset, lens_controls
    return t, curlset, lens_controls


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        while b := f.read(1 << 20): h.update(b)
    return h.hexdigest()


def write(p, o):
    t = p + '.part'; open(t, 'w').write(o if isinstance(o, str) else json.dumps(o, indent=1)); os.replace(t, p)


def normals(P):
    """Unit normals from central differences, NaN at the rim."""
    N = np.full_like(P, np.nan); N[1:-1, 1:-1] = np.cross(P[1:-1, 2:] - P[1:-1, :-2], P[2:, 1:-1] - P[:-2, 1:-1])
    with np.errstate(invalid='ignore', divide='ignore'): N /= np.linalg.norm(N, axis=-1, keepdims=True)
    return N
