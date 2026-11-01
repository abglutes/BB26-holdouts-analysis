"""generate.store - the per-machine records.

A machine's catalogue record is split over its folder: structured fields in machines/NNNNNN/meta.json (status, evidence, difficulty inputs, ...),
prose observations (summary, claims, next steps, horizon log) in the marked block of machines/NNNNNN/notes.md (see generate/observations.py).
Derived values are never stored: `difficulty` (from the five d_* inputs), `ran_steps_fmt`, `_dir` are added on load.
Judgement values (dlo, dhi, p_resolve, effort, p_halt) are stored.  Everything in generated/ is built from these files.
"""
import glob, json, math, os
from generate import observations as OBS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MACHINES = os.path.join(ROOT, 'machines')
W = dict(d_abstraction=0.5, d_hierarchy=1.0, d_law=1.0, d_arithmetic=1.0, d_chaos=1.5)
STATUS_LABEL = {'undecided': 'UNDECIDED', 'proven-nonhalting': 'PROVEN NON-HALTING', 'proven-halting': 'PROVEN HALTING', 'decided-elsewhere': 'DECIDED ELSEWHERE'}
FIELDS = ['index', 'machine', 'halt_cells', 'status', 'evidence', 'zoology', 'zoology_sub', 'zoology_confidence', 'd_abstraction', 'd_hierarchy', 'd_law', 'd_arithmetic', 'd_chaos',
          'difficulty_route', 'difficulty_analogue', 'class', 'summary', 'growth_law', 'ran_steps', 'tags', 'next_steps', 'claims']
OPTIONAL = ['p_halt', 'horizon_log', 'zoo_family', 'zoo_family_code', 'zoo_measured', 'zoo_regularity', 'zoo_flags', 'zoo_proof_direction', 'zoo_reason']
DERIVED = ('_dir', 'ran_steps_fmt', 'difficulty')      # computed on load, never written to meta.json

def meta_path(n): return os.path.join(MACHINES, '%06d' % n, 'meta.json')

# ------------------------------------------------------------------ derived fields
def score(m): return round(1 + 9 * sum(W[k] * m[k] for k in W) / 20, 1)
def fmt_steps(x): return '%.2e' % float(x)
def interp(ms, d, key):
    pts = sorted({(x['difficulty'], x[key]) for x in ms if key in x and 'difficulty' in x and x.get('p_resolve') is not None})
    if key == 'effort':
        return min(pts, key=lambda p: abs(p[0] - d))[1]
    lo = [p for p in pts if p[0] <= d]; hi = [p for p in pts if p[0] >= d]
    if not lo: return hi[0][1]
    if not hi: return lo[-1][1]
    (x0, y0), (x1, y1) = lo[-1], hi[0]
    return y0 if x1 == x0 else round(y0 + (y1 - y0) * (d - x0) / (x1 - x0), 2)
def derive(m, others, force=False):
    """Fill defaults for a NEW or edited record (judgement values interpolated from similar machines)."""
    m = dict(m)
    for k in ('tags', 'next_steps'): m.setdefault(k, [])
    m.setdefault('claims', {}); [m['claims'].setdefault(k, []) for k in ('proven', 'computed', 'open')]
    m['difficulty'] = score(m)
    if force or 'dlo' not in m:
        r = 0.4 if m['d_law'] == 0 else 1.5 if m['d_chaos'] >= 3 else 0.8
        m['dlo'] = round(m['difficulty'] - r, 1); m['dhi'] = round(m['difficulty'] + r, 1)
    pe = [x for x in others if x['index'] != m['index']]
    if 'p_resolve' not in m or m['p_resolve'] is None: m['p_resolve'] = interp(pe, m['difficulty'], 'p_resolve')
    if 'effort' not in m or not m['effort']:
        pts = [(x['difficulty'], x['effort']) for x in pe]; m['effort'] = min(pts, key=lambda p: abs(p[0] - m['difficulty']))[1]
    m['ran_steps'] = float(m['ran_steps']); m['ran_steps_fmt'] = fmt_steps(m['ran_steps'])
    m['_dir'] = '%06d' % m['index']
    return m
def ordered(m):
    out = {k: m[k] for k in FIELDS + OPTIONAL if k in m}
    for k in ('_dir', 'ran_steps_fmt', 'difficulty', 'dlo', 'dhi', 'p_resolve', 'effort'):
        if k in m: out[k] = m[k]
    return out
def complete(m):
    """stored record -> record with the derived fields added"""
    m = dict(m); m['_dir'] = '%06d' % m['index']; m['ran_steps_fmt'] = fmt_steps(m['ran_steps']); m['difficulty'] = score(m)
    return ordered(m)

# ------------------------------------------------------------------ files
def load(n):
    """record of machine n with derived fields, or None if it has no meta.json"""
    p = meta_path(n)
    return _read(p) if os.path.exists(p) else None
def _read(p):
    m = json.load(open(p, encoding='utf-8')); o = OBS.read(ROOT, m['index'])
    if o is None: raise SystemExit('machines/%06d/notes.md has no observations block (see generate/observations.py)' % m['index'])
    m.update({k: v for k, v in o.items() if k != 'horizon_log' or v})        # horizon_log stays absent when empty
    return complete(m)
def load_all():
    return sorted((_read(p) for p in glob.glob(os.path.join(MACHINES, '*', 'meta.json'))), key=lambda m: m['index'])
def save(m):
    """write machine m: structured fields to meta.json, observations to the block in notes.md (derived fields are dropped)"""
    full = ordered(m); rec = {k: v for k, v in full.items() if k not in DERIVED and k not in OBS.KEYS}
    p = meta_path(m['index']); os.makedirs(os.path.dirname(p), exist_ok=True); OBS.write(ROOT, full)
    with open(p, 'w', encoding='utf-8') as f: json.dump(rec, f, indent=1, ensure_ascii=False); f.write('\n')
