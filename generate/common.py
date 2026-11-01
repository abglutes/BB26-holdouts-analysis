"""generate.common - paths and helpers shared by the renderers (render_md, render_html, render_xlsx)."""
import glob, json, os
from generate.store import ROOT, STATUS_LABEL

HERE = os.path.dirname(os.path.abspath(__file__)); TEMPLATES = os.path.join(HERE, 'templates'); OUTDEFAULT = os.path.join(ROOT, 'generated')
EXTRA = os.path.join(ROOT, 'data', 'extra_sheets.json')       # cross-machine worksheet rows (Frontier_Families, Symbol_Writers, CrossCheck_ChatGPT)

def template(name):
    """text of generate/templates/NAME"""
    return open(os.path.join(TEMPLATES, name), encoding='utf-8').read()
def load_extra(): return json.load(open(EXTRA, encoding='utf-8')) if os.path.exists(EXTRA) else {}
def save_extra(obj): json.dump(obj, open(EXTRA, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

def files_for(m):
    """Repository files that belong to machine m (relative to the repo root)."""
    n = m['index']; out = []
    for pat in ('machines/%06d/notes.md' % n, 'machines/%06d/proof/proof.md' % n, 'machines/%06d/proof/check.py' % n):
        out += [os.path.relpath(p, ROOT) for p in sorted(glob.glob(os.path.join(ROOT, pat)))]
    return sorted(set(out))
def counts(ms):
    c = {k: 0 for k in STATUS_LABEL}
    for m in ms: c[m['status']] = c.get(m['status'], 0) + 1
    return c
def next_indices(ms, n=5):
    have = {m['index'] for m in ms}; i = 1
    while i in have: i += 1
    out = []
    while len(out) < n:
        if i not in have: out.append(i)
        i += 1
    return out
def range_text(ms):
    idx = [m['index'] for m in ms if m['index'] < 70000]
    extra = [m['index'] for m in ms if m['index'] >= 70000]
    return '#1-#%d%s' % (max(idx), ' + ' + ', '.join('line %s' % format(i, ',') for i in extra) if extra else '')

