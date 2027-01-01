#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""batch: run seamview over many scrolls or scan volumes, unattended, resumable, and split over an array of jobs.

    python seamview.py batch MANIFEST OUTDIR [--workers N] [--shard I/N] [--merge] [--partial] [--no-maps] [--flat] [--allow-denied]
    (or: python batch.py MANIFEST OUTDIR ...)

MANIFEST is JSON ({"scrolls": [...]}, or a list) or CSV with these fields for each scroll or volume; paths are taken
from the folder of the manifest:
    name                  the scroll, as it should appear in the tables
    meshes                a folder searched for tifxyz surfaces, a glob of tifxyz folders, or a set file as `lens` takes
    volume                optional scan volume id; with a folder or glob, only surfaces whose path contains it are used
    voxel_um              size of a voxel of that volume, in micrometres
    ink                   optional glob of ink-prediction maps, for `rowcal`; needs mm_per_px
    mm_per_px             size of a pixel of those maps; invalid_at_or_below as for `rowcal`
    config                optional config as `run` takes: the order of the windings and an ink image for each

What is run. `lens` on every surface (one unit of work for each), `run` once for a scroll with a config, `rowcal` on
every ink map. A unit that is finished is skipped: OUTDIR/units/UNIT.done.json holds a sha256 over its input files,
its parameters and the code, and the unit is made again only if that changes. Each unit runs in its own process and
writes OUTDIR/units/UNIT.log. A unit that fails is put on the failure list and the batch goes on (exit code 2).

--workers N     units worked on at once (a surface of 1.8 million nodes held 558 MB; see README)
--shard I/N     work only on units I, I+N, I+2N, ... of the list (I from 0 to N-1) and do not merge; for array jobs
--flat          also run `flat` on every surface (one more unit for each): OUTDIR/SCROLL/flat/ and summary_flat.csv;
                give it to every call of one batch, the merge included
--merge         only gather what is finished into the tables; refuses while units are unfinished, unless --partial
Without --shard the batch works on every unit and then merges.

Merged tables, with nothing in them that depends on the day, the machine or how the work was split:
    OUTDIR/summary_meshes.csv     one row per surface, all scrolls
    OUTDIR/summary_scrolls.csv    one row per scroll or volume
    OUTDIR/summary.json           both, with the failure list
    OUTDIR/failures.csv           unit, kind, reason
    OUTDIR/SCROLL/lens/           what `lens` writes for that scroll; SCROLL/run/, SCROLL/rowcal/ and SCROLL/flat/ likewise
    OUTDIR/summary_flat.csv       with --flat: one row per surface, the columns of flat.csv
Times and memory are in OUTDIR/batch.log and in the done files only.

Scrolls named in batch_denylist.sha256 are refused unless --allow-denied is given (exit code 3, nothing is read)."""
import argparse, csv, glob, hashlib, json, os, re, resource, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FIELDS = ('name', 'meshes', 'volume', 'voxel_um', 'ink', 'mm_per_px', 'invalid_at_or_below', 'config')
LENS = dict(loops=(1.5, 3.0, 6.0), thr=10.0, look_loop=3.0, look_deg=10.0, top=10, chunk=512)
sha_file = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
sha_text = lambda s: hashlib.sha256(s.encode()).hexdigest()
slug = lambda s: re.sub(r'[^A-Za-z0-9]+', '_', s).strip('_') or 'scroll'


def _write(path, text):
    with open(path + '.part', 'w', encoding='utf-8', newline='') as fh: fh.write(text)
    os.replace(path + '.part', path)


# ---------------------------------------------------------------- the manifest and the deny-list
def read_manifest(path):
    base = os.path.dirname(os.path.abspath(path))
    if path.lower().endswith('.csv'): rows = [{k: v for k, v in r.items() if v not in (None, '')} for r in csv.DictReader(open(path, encoding='utf-8'))]
    else: j = json.load(open(path, encoding='utf-8')); rows = j['scrolls'] if isinstance(j, dict) else j
    out = []
    for r in rows:
        unknown = [k for k in r if k not in FIELDS]
        if unknown or not r.get('name'): sys.exit(f'{path}: every entry needs a name; unknown fields: {unknown}')
        s = dict(r); s['slug'] = slug(s['name'] + ('_' + str(s['volume']) if s.get('volume') else ''))
        for k in ('meshes', 'ink', 'config'):
            if s.get(k) and not os.path.isabs(s[k]): s[k] = os.path.join(base, s[k])
        for k in ('voxel_um', 'mm_per_px', 'invalid_at_or_below'):
            if s.get(k) is not None: s[k] = float(s[k])
        out.append(s)
    if len({s['slug'] for s in out}) < len(out): sys.exit(f'{path}: two entries share a name and volume')
    return out


def names_in(text):
    """Every catalogue name written in a string, in one form: 'PHerc. 0139', 'pherc_139' and 'PHerc139' all give 'pherc139'."""
    return {'pherc' + m.group(1).lstrip('0') + (m.group(2) or '').lower() for m in re.finditer(r'(?i)p\.?\s*herc\.?[\s._-]*(\d+)([a-z])?(?![a-z0-9])', text)}


def denied(scrolls, units, deny_file):
    """Scrolls whose name, or any path used for them, holds a catalogue name on the deny-list."""
    deny = {l.split()[0] for l in open(deny_file, encoding='utf-8') if re.match(r'^[0-9a-f]{64}\b', l)}; bad = []
    for s in scrolls:
        texts = [str(s.get(k, '')) for k in ('name', 'meshes', 'ink', 'config')] + [p for u in units if u['slug'] == s['slug'] for p in u['paths']]
        if any(sha_text(n) in deny for t in texts for n in names_in(t)): bad.append(s['name'])
    return bad


# ---------------------------------------------------------------- the list of units
def meshes_of(s):
    import curlset
    src = s['meshes']
    if os.path.isfile(src): return curlset.mesh_list(src, s.get('voxel_um'))[1:]
    if not s.get('voxel_um'): sys.exit(f"{s['name']}: voxel_um is needed")
    dirs = [src] if os.path.isdir(src) else sorted(d for d in glob.glob(src, recursive=True) if os.path.isdir(d)); found = []
    for d in dirs:
        for r, ds, fs in os.walk(d):
            ds.sort()
            if all(c + '.tif' in fs for c in 'xyz') and (not s.get('volume') or str(s['volume']) in r): found.append(os.path.abspath(r))
    found = sorted(set(found))
    if not found: sys.exit(f"{s['name']}: no tifxyz surface under {src}" + (f" for volume {s['volume']}" if s.get('volume') else ''))
    root = os.path.commonpath(found) if len(found) > 1 else os.path.dirname(found[0]); ids = [slug(os.path.relpath(f, root)) for f in found]
    if len(set(ids)) < len(ids): sys.exit(f"{s['name']}: two surfaces would get the same id")
    return s['voxel_um'], list(zip(ids, found))


def units_of(scrolls, out, maps, flat=False):
    U = []
    for s in scrolls:
        d = os.path.join(out, s['slug'])
        if s.get('meshes'):
            um, ms = meshes_of(s); s['_um'], s['_meshes'] = um, ms
            for i, p in ms: U.append(dict(id=f"{s['slug']}__lens__{i}", kind='lens', slug=s['slug'], mesh_id=i, paths=[p], out=os.path.join(d, 'lens'), um=um, maps=maps))
            for i, p in ms if flat else []: U.append(dict(id=f"{s['slug']}__flat__{i}", kind='flat', slug=s['slug'], mesh_id=i, paths=[p], out=os.path.join(d, 'flat'), um=um, maps=maps))
        if s.get('config'): U.append(dict(id=f"{s['slug']}__run", kind='run', slug=s['slug'], paths=[s['config']], out=os.path.join(d, 'run')))
        if s.get('ink'):
            if not s.get('mm_per_px'): sys.exit(f"{s['name']}: ink maps need mm_per_px")
            for p in sorted(glob.glob(s['ink'], recursive=True)):
                U.append(dict(id=f"{s['slug']}__rowcal__{slug(os.path.splitext(os.path.basename(p))[0])}", kind='rowcal', slug=s['slug'], paths=[os.path.abspath(p)], out=os.path.join(d, 'rowcal'), mm_per_px=s['mm_per_px'], invalid=s.get('invalid_at_or_below')))
    if len({u['id'] for u in U}) < len(U): sys.exit('two units share an id; rename the files or the scrolls')
    return U


def lens_par(u):
    import curlset
    return dict(version=curlset.VERSION, code=sha_file(os.path.join(HERE, 'curlset.py'))[:16], voxel_um=u['um'], loops_mm=list(LENS['loops']), threshold_deg=LENS['thr'], look_loop_mm=LENS['look_loop'], look_deg=LENS['look_deg'], top=LENS['top'], maps=u['maps'])


def key_of(u):
    """sha256 over the input files, the parameters and the code of one unit."""
    import curlset
    if u['kind'] == 'lens': return sha_text(curlset.digest(u['paths'][0]) + json.dumps(lens_par(u), sort_keys=True))        # the key `lens` itself keeps for a surface
    if u['kind'] == 'flat':
        import flat
        return sha_text(curlset.digest(u['paths'][0]) + json.dumps(flat.params(u['um'], maps=u['maps']), sort_keys=True))      # the key `flat` itself keeps for a surface
    if u['kind'] == 'rowcal': return sha_text(sha_file(u['paths'][0]) + json.dumps([u['mm_per_px'], u['invalid']]) + sha_file(os.path.join(HERE, 'rowcal.py')))
    cfg = json.load(open(u['paths'][0])); base = os.path.dirname(os.path.abspath(u['paths'][0])); rp = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
    parts = [sha_file(u['paths'][0]), sha_file(os.path.join(HERE, 'seamview.py')), sha_file(os.path.join(HERE, 'curlset.py'))]
    for w in cfg['windings']: parts += [curlset.digest(rp(w['mesh'])), sha_file(rp(w['ink'])) if w.get('ink') else '']
    return sha_text(''.join(parts))


# ---------------------------------------------------------------- one unit, in its own process
def child(unit_file):
    u = json.load(open(unit_file)); t0 = time.time(); os.makedirs(u['out'], exist_ok=True)
    if os.environ.get('SEAMVIEW_BATCH_TEST_STOP') == u['id']: open(os.path.join(u['out'], 'interrupted.part'), 'w').write('x'); os._exit(137)      # used by tests/test_batch.py only: a unit that dies half-way
    if u['kind'] == 'lens':
        import curlset
        os.makedirs(os.path.join(u['out'], 'meshes'), exist_ok=True); par = lens_par(u)
        _, rec, how, _, _ = curlset._task((u['mesh_id'], u['paths'][0], u['out'], u['um'], par, LENS['loops'], LENS['thr'], LENS['look_loop'], LENS['look_deg'], LENS['top'], LENS['chunk'], u['maps']))
        print(f"lens {u['mesh_id']}: {rec['row']['status']}, {how}")
        if rec['row']['status'] != 'ok': sys.exit(rec['row']['status'])
    elif u['kind'] == 'flat':
        import flat
        os.makedirs(os.path.join(u['out'], 'meshes'), exist_ok=True)
        _, rec, how, _, _ = flat._task((u['mesh_id'], u['paths'][0], u['out'], u['um'], flat.params(u['um'], maps=u['maps'])))
        print(f"flat {u['mesh_id']}: {rec['row']['status']}, {how}")
        if rec['row']['status'] != 'ok': sys.exit(rec['row']['status'])
    elif u['kind'] == 'run':
        import seamview
        seamview.run(u['paths'][0], u['out'])
    else:
        import rowcal
        name = os.path.splitext(os.path.basename(u['paths'][0]))[0]
        rowcal.main([u['paths'][0], '--mm-per-px', str(u['mm_per_px']), '--out', os.path.join(u['out'], name)] + (['--invalid-at-or-below', str(u['invalid'])] if u['invalid'] is not None else []))
    mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 if sys.platform != 'darwin' else 1048576)
    _write(os.path.join(os.path.dirname(unit_file), u['id'] + '.done.json'), json.dumps(dict(unit=u['id'], kind=u['kind'], key=u['key'], status='ok', seconds=round(time.time() - t0, 2), peak_mb=round(mb), finished=time.strftime('%Y-%m-%dT%H:%M:%S')), indent=1))


def work(u, udir):
    """Returns (unit id, 'kept' | 'done' | 'failed', seconds, peak MB, reason)."""
    f = os.path.join(udir, u['id']); t0 = time.time()
    try: u = dict(u, key=key_of(u))
    except (OSError, ValueError, KeyError) as e: reason = f'input cannot be read: {e}'; _write(f + '.failed.json', json.dumps(dict(unit=u['id'], kind=u['kind'], reason=reason))); return u['id'], 'failed', 0.0, 0, reason
    try:
        d = json.load(open(f + '.done.json'))
        if d['key'] == u['key'] and d['status'] == 'ok': return u['id'], 'kept', 0.0, d.get('peak_mb', 0), ''
    except (OSError, ValueError, KeyError): pass
    _write(f + '.unit.json', json.dumps(u))
    with open(f + '.log', 'w') as log: r = subprocess.run([sys.executable, '-W', 'ignore', os.path.abspath(__file__), '--child', f + '.unit.json'], stdout=log, stderr=subprocess.STDOUT)
    if r.returncode == 0 and os.path.exists(f + '.done.json'):
        if os.path.exists(f + '.failed.json'): os.replace(f + '.failed.json', f + '.failed_before.json')
        d = json.load(open(f + '.done.json')); return u['id'], 'done', time.time() - t0, d['peak_mb'], ''
    tail = [l.strip() for l in open(f + '.log', errors='replace').read().splitlines() if l.strip()][-1:] or ['']
    reason = (f'stopped with code {r.returncode}' + (': ' + tail[0][:200] if tail[0] else '')).replace('\n', ' ')
    if os.path.exists(f + '.done.json'): os.replace(f + '.done.json', f + '.done_before.json')
    _write(f + '.failed.json', json.dumps(dict(unit=u['id'], kind=u['kind'], reason=reason))); return u['id'], 'failed', time.time() - t0, 0, reason


# ---------------------------------------------------------------- gathering
def state(U, udir):
    """For each unit: 'done', 'failed' or 'open', from the files of earlier runs. Keys are not computed again here."""
    S = {}
    for u in U:
        f = os.path.join(udir, u['id']); S[u['id']] = 'done' if os.path.exists(f + '.done.json') else 'failed' if os.path.exists(f + '.failed.json') else 'open'
    return S


def merge(scrolls, U, out, partial, say):
    import curlset
    udir = os.path.join(out, 'units'); S = state(U, udir); open_ = [i for i, s in S.items() if s == 'open']
    if open_ and not partial: say(f'{len(open_)} of {len(U)} units are not finished (for instance {open_[0]}). Run the remaining shards, or give --partial.'); return 4
    fails = [json.load(open(os.path.join(udir, i + '.failed.json'))) for i, s in S.items() if s == 'failed']; mesh_rows, scroll_rows, flat_rows = [], [], []
    for s in scrolls:
        d = os.path.join(out, s['slug']); row = dict(scroll=s['name'], volume=s.get('volume', ''), voxel_um=s.get('_um', s.get('voxel_um', '')))
        keep = [(i, p) for i, p in s.get('_meshes', []) if S[f"{s['slug']}__lens__{i}"] == 'done']      # a surface that failed is on the failure list, not in the tables
        if keep:
            setf = os.path.join(d, 'lens_set.json'); os.makedirs(d, exist_ok=True)
            _write(setf, json.dumps(dict(name=s['name'], voxel_um=s['_um'], meshes=[dict(id=i, mesh=p) for i, p in keep]), indent=1))
            maps = next(u['maps'] for u in U if u['slug'] == s['slug'] and u['kind'] == 'lens')
            tot, rows = curlset.run(setf, os.path.join(d, 'lens'), maps=maps, quiet=True, **LENS)                         # every finished surface is kept as it is; only the tables are written
            mesh_rows += [dict(scroll=s['name'], volume=s.get('volume', ''), **r) for r in rows]
            row.update(meshes=tot['meshes'], failed=tot['failed'], nodes=tot['nodes'], area_mm2=tot['area_mm2'], regions=tot['regions'])
            for k in ('mean_turn_3mm', 'turn_3mm'):
                for q in ('p50', 'p95', 'above_threshold'): row[f'{k}_{q}'] = tot.get(k, {}).get(q, '')
        keep = [(i, p) for i, p in s.get('_meshes', []) if S.get(f"{s['slug']}__flat__{i}") == 'done']
        if keep:
            import flat
            setf = os.path.join(d, 'flat_set.json'); _write(setf, json.dumps(dict(name=s['name'], voxel_um=s['_um'], meshes=[dict(id=i, mesh=p) for i, p in keep]), indent=1))
            tot, rows = flat.run(setf, os.path.join(d, 'flat'), maps=next(u['maps'] for u in U if u['slug'] == s['slug'] and u['kind'] == 'flat'), quiet=True)      # every finished surface is kept as it is
            flat_rows += [dict(scroll=s['name'], volume=s.get('volume', ''), **r) for r in rows]
            row.update({'flat_' + k: tot[k] for k in ('surfaces', 'strain_rms_before_median', 'strain_rms_after_median', 'removable_share_median', 'strain_rms_relaxed_grid_median', 'on_surface_max_vox', 'off_surface_nodes')})
        if s.get('config') and S[f"{s['slug']}__run"] == 'done':
            a = json.load(open(os.path.join(d, 'run', 'seams.json')))['summary']; a = a.get('A_15mm', next(iter(a.values())))
            row.update({'seam_' + k: a.get(k, '') for k in ('joins', 'mean_r', 'control_mean', 'mean_percentile', 'joint_p', 'verdict')})
        rc = [u for u in U if u['slug'] == s['slug'] and u['kind'] == 'rowcal' and S[u['id']] == 'done']
        if rc:
            ps = [float(r['p']) for u in rc for r in csv.DictReader(open(os.path.join(u['out'], os.path.splitext(os.path.basename(u['paths'][0]))[0] + '.csv')))]
            row.update(rowcal_maps=len(rc), rowcal_patches=len(ps), rowcal_p_at_most_0p1=sum(p <= .1 for p in ps), rowcal_p_at_most_0p01=sum(p <= .01 for p in ps))
        row['units_failed'] = sum(1 for u in U if u['slug'] == s['slug'] and S[u['id']] == 'failed'); row['units_open'] = sum(1 for u in U if u['slug'] == s['slug'] and S[u['id']] == 'open'); scroll_rows.append(row)
    def table(path, rows):
        cols = list(dict.fromkeys(c for r in rows for c in r)); curlset._csv(path, [cols] + [[r.get(c, '') if r.get(c) is not None else '' for c in cols] for r in rows])
    table(os.path.join(out, 'summary_meshes.csv'), mesh_rows); table(os.path.join(out, 'summary_scrolls.csv'), scroll_rows)
    if any(u['kind'] == 'flat' for u in U): table(os.path.join(out, 'summary_flat.csv'), flat_rows)
    curlset._csv(os.path.join(out, 'failures.csv'), [['unit', 'kind', 'reason']] + [[f['unit'], f['kind'], f['reason']] for f in fails])
    _write(os.path.join(out, 'summary.json'), json.dumps(dict(units=len(U), finished=sum(s == 'done' for s in S.values()), failed=len(fails), open=len(open_), scrolls=scroll_rows, meshes=mesh_rows, failures=fails), indent=1))
    say(f'merged: {len(scroll_rows)} scrolls, {len(mesh_rows)} surfaces, {len(fails)} failed units, {len(open_)} open; tables in {out}'); return 2 if fails else 0


def main(argv=None):
    if argv is None: argv = sys.argv[1:]
    if argv[:1] == ['--child']: return child(argv[1])
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('manifest'); ap.add_argument('out')
    ap.add_argument('--workers', type=int, default=1); ap.add_argument('--shard', default=None, help='I/N, I from 0 to N-1'); ap.add_argument('--merge', action='store_true'); ap.add_argument('--partial', action='store_true')
    ap.add_argument('--no-maps', action='store_true', help='do not keep the curl maps of each surface'); ap.add_argument('--allow-denied', action='store_true', help='work on scrolls named in the deny-list'); ap.add_argument('--deny-list', default=os.path.join(HERE, 'batch_denylist.sha256'))
    ap.add_argument('--list', action='store_true', help='print the units and stop'); ap.add_argument('--flat', action='store_true', help='also run `flat` on every surface')
    a = ap.parse_args(argv); scrolls = read_manifest(a.manifest); U = units_of(scrolls, a.out, not a.no_maps, a.flat)
    bad = denied(scrolls, U, a.deny_list)
    if bad and not a.allow_denied: print(f'REFUSED: {len(bad)} entries are on the deny-list ({a.deny_list}): {", ".join(bad)}. Nothing was read. Take them out of the manifest; --allow-denied overrides this.'); return 3
    if a.list: print('\n'.join(u['id'] for u in U)); return 0
    udir = os.path.join(a.out, 'units'); os.makedirs(udir, exist_ok=True); log = open(os.path.join(a.out, 'batch.log'), 'a')
    def say(s): log.write(time.strftime('%Y-%m-%dT%H:%M:%S ') + s + '\n'); log.flush(); print(s, flush=True)
    code = 0
    if not a.merge:
        mine = U
        if a.shard:
            m = re.fullmatch(r'(\d+)/(\d+)', a.shard); i, n = (int(m.group(1)), int(m.group(2))) if m else (1, 0)
            if not 0 <= i < n: ap.error('--shard takes I/N with I from 0 to N-1')
            mine = U[i::n]
        from concurrent.futures import ThreadPoolExecutor
        t0 = time.time(); say(f'start: {len(scrolls)} scrolls, {len(U)} units, {len(mine)} for this call' + (f' (shard {a.shard})' if a.shard else '') + f', {a.workers} at once'); n = dict(kept=0, done=0, failed=0); peak = 0
        with ThreadPoolExecutor(max(a.workers, 1)) as ex:
            for k, (i, how, sec, mb, why) in enumerate(ex.map(lambda u: work(u, udir), mine), 1):
                n[how] += 1; peak = max(peak, mb); say(f'[{k}/{len(mine)}] {i}: {how}, {sec:.1f} s, peak {mb:.0f} MB' + (f' ({why})' if why else ''))
        say(f"units: {n['done']} done, {n['kept']} kept from an earlier call, {n['failed']} failed; {time.time() - t0:.1f} s; largest unit {peak:.0f} MB"); code = 2 if n['failed'] else 0
    if a.merge or not a.shard: code = max(code, merge(scrolls, U, a.out, a.partial, say))
    log.close(); return code


if __name__ == '__main__': sys.exit(main())
