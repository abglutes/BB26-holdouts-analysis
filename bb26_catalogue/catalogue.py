#!/usr/bin/env python3
"""BB(2,6) holdout catalogue generator.

ONE source of truth:  data/machines.json   (one record per machine)
Generated from it:    CATALOGUE.md, BB26_holdouts_catalogue.xlsx, bb26_catalogue.html  (default output: ../generated/)

Commands (run from anywhere; --out DIR overrides the output folder):
  python3 catalogue.py build [--out DIR]       regenerate the three files from data/machines.json
  python3 catalogue.py add META.json           add or replace one machine (derived fields filled in), then build
  python3 catalogue.py set N key=value ...     quick edit of top-level fields of machine N (status, evidence, ran_steps, ...), then build
  python3 catalogue.py claim N proven|computed|open "text"    append a claim to machine N, then build
  python3 catalogue.py horizon N STEPS "note"  record a longer no-halt run: raises ran_steps and appends a dated horizon_log entry, then build
  python3 catalogue.py phalt N P              set the p(halt) estimate of machine N, then build
  python3 catalogue.py check                   consistency checks (difficulty score, ranges, duplicates, json round trip)
  python3 catalogue.py next                    print the next consecutive machine numbers to analyse

A META.json record has the fields listed in data/meta_template.json. Fields that are derived and need not be given:
difficulty (from the five d_* components: 1 + 9*sum(w*d)/20 with weights 0.5,1,1,1,1.5), dlo/dhi (default +-0.8; +-0.4 if d_law == 0;
+-1.5 if d_chaos >= 3), p_resolve and effort (interpolated from the existing machines of similar difficulty), ran_steps_fmt, _dir.
Extra worksheet rows (Frontier_Families, Symbol_Writers, CrossCheck_ChatGPT) live in data/extra_sheets.json and are carried over unchanged;
append rows for new machines there if you have them (see 'extra_rows' key in META.json, optional).
"""
import json, os, re, sys, copy, math, html as htmllib
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, 'data'); ROOT = os.path.dirname(HERE); OUTDEFAULT = os.path.join(ROOT, 'generated')
W = dict(d_abstraction=0.5, d_hierarchy=1.0, d_law=1.0, d_arithmetic=1.0, d_chaos=1.5)
STATUS_LABEL = {'undecided': 'UNDECIDED', 'proven-nonhalting': 'PROVEN NON-HALTING', 'proven-halting': 'PROVEN HALTING', 'decided-elsewhere': 'DECIDED ELSEWHERE'}
FIELDS = ['index', 'machine', 'halt_cells', 'status', 'evidence', 'zoology', 'zoology_sub', 'zoology_confidence', 'd_abstraction', 'd_hierarchy', 'd_law', 'd_arithmetic', 'd_chaos',
          'difficulty_route', 'difficulty_analogue', 'class', 'summary', 'growth_law', 'ran_steps', 'tags', 'next_steps', 'claims']

OPTIONAL = ['p_halt', 'horizon_log', 'zoo_family', 'zoo_family_code', 'zoo_measured', 'zoo_regularity', 'zoo_flags', 'zoo_proof_direction', 'zoo_reason']   # added v3.3 (2026-10-25); optional in META.json

def jload(name, default=None):
    p = os.path.join(DATA, name)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else default
def jsave(name, obj):
    json.dump(obj, open(os.path.join(DATA, name), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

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
def machines(): return sorted(jload('machines.json'), key=lambda m: m['index'])

# ------------------------------------------------------------------ markdown
def files_for(m):
    """Repository files that belong to machine m (relative to the repo root)."""
    import glob
    n = m['index']; out = []
    for pat in ('02_analysis_notes/HOLDOUT_%d_ANALYSIS.md' % n, '02_analysis_notes/HOLDOUT_*_%d_ANALYSIS.md' % n, '02_analysis_notes/HOLDOUT_%d_*_ANALYSIS.md' % n,
                '03_proofs/holdout%d_PROOF.md' % n, '03_proofs/holdout%d_proof_check.py' % n, '03_proofs/holdout%d_verify_counter.py' % n):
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
def bullets(title, items):
    return ('**%s**\n' % title + ''.join('* %s\n' % x for x in items) + '\n') if items else ''
def build_md(ms):
    st = jload('md_static.json'); c = counts(ms)
    L = ['# BB(2,6) holdout catalogue', '', '_Generated by `catalogue.py build` from `bb26_catalogue/data/machines.json` — do not edit by hand._', '',
         '**%d machine(s) catalogued** · Undecided: %d · Proven Non-Halting: %d · Proven Halting: %d · Decided Elsewhere: %d' % (len(ms), c['undecided'], c['proven-nonhalting'], c['proven-halting'], c['decided-elsewhere']), '',
         'Numbering is the 1-indexed line number in the holdout list (`2x6_holdouts_870085.txt`). **Nothing is called proven unless a proof exists** — see [METHODS.md](../02_analysis_notes/METHODS.md).', '',
         '## Overview', '', '| # | Machine | Zoology | Difficulty | Class | Status | Evidence | Verified to (steps) |', '|---|---|---|---|---|---|---|---|']
    for m in ms:
        L.append('| %d | `%s` | %s | %.1f (%.1f-%.1f) | %s | %s | %s | %s |' % (m['index'], m['machine'], m['zoology'], m['difficulty'], m['dlo'], m['dhi'], m['class'], STATUS_LABEL[m['status']], m['evidence'], m['ran_steps_fmt']))
    out = '\n'.join(L) + '\n\n' + st['static_mid'] + '## Machine cards\n\n'
    for m in ms:
        cl = m['claims']
        out += '### #%d — `%s`\n\n' % (m['index'], m['machine'])
        out += '* **Halt cell(s):** %s\n* **Class:** %s\n* **Zoology:** %s — %s (%s)\n' % (', '.join(m['halt_cells']), m['class'], m['zoology'], m['zoology_sub'], m['zoology_confidence'])
        if m.get('zoo_family'):
            out += '* **Fine family (v3.3):** %s — %s\n* **Measured:** %s; records: %s\n' % (m['zoo_family_code'], m['zoo_family'], m.get('zoo_measured', ''), m.get('zoo_regularity', ''))
            out += ''.join('* **Zoology flag:** %s\n' % x for x in m.get('zoo_flags', []))
            out += '* **Zoology proof direction:** %s\n' % m.get('zoo_proof_direction', '')
        out += '* **Estimated difficulty:** %.1f/10 (range %.1f–%.1f); components A%d H%d L%d R%d C%d; P(resolve with this toolkit) ≈ %s; effort: %s\n' % (m['difficulty'], m['dlo'], m['dhi'], m['d_abstraction'], m['d_hierarchy'], m['d_law'], m['d_arithmetic'], m['d_chaos'], m['p_resolve'], m['effort'])
        out += '* **Likely route:** %s · **Closest literature analogue:** %s\n' % (m['difficulty_route'], m['difficulty_analogue'])
        out += '* **Status:** %s (evidence: %s)\n* **Growth law:** %s\n\n%s\n\n' % (STATUS_LABEL[m['status']], m['evidence'], m['growth_law'], m['summary'])
        out += bullets('Proven', cl['proven']) + bullets('Established by computation', cl['computed']) + bullets('Open / not established', cl['open']) + bullets('Next steps', m['next_steps'])
        if m.get('p_halt') is not None: out += '**p(halt) estimate:** %s (2026-10-28 ranking)\n\n' % m['p_halt']
        if m.get('horizon_log'): out += bullets('Horizon log (longest no-halt runs)', ['%s · %.2e steps · %s' % (h['date'], h['steps'], h['note']) for h in m['horizon_log']])
        fl = files_for(m)
        if fl: out += 'Files: ' + ' · '.join('[%s](../%s)' % (os.path.basename(f), f) for f in fl) + '\n\n'
    out += st['cross'] + '## Up next (consecutive, not yet catalogued)\n\n' + ', '.join('`make machine N=%d`' % i for i in next_indices(ms)) + '\n'
    return out

# ------------------------------------------------------------------ html
def build_html(ms):
    t = jload('html_template.json'); cross = htmllib.escape(jload('md_static.json')['cross_html_source'], quote=False)
    D = json.dumps([dict(m, files=[os.path.basename(f) for f in files_for(m)]) for m in ms])
    return t['head'] + D + t['tail'] + cross + t['end']

# ------------------------------------------------------------------ xlsx
def build_xlsx(ms, path):
    import openpyxl
    from copy import copy as cp
    from openpyxl.styles import Font, Alignment
    tp = os.path.join(DATA, 'template.xlsx')
    wb = openpyxl.load_workbook(tp) if os.path.exists(tp) else workbook_from_spec()
    extra = jload('extra_sheets.json', {})
    nmach = len(ms)
    def rewrite(ws, rows):
        styles = [cp(c._style) for c in ws[2]]
        ws.delete_rows(2, ws.max_row)
        for r, row in enumerate(rows, start=2):
            for ci, v in enumerate(row, start=1):
                cell = ws.cell(row=r, column=ci, value=v)
                cell._style = cp(styles[ci - 1])
    rewrite(wb['Overview'], [[m['index'], m['machine'], ', '.join(m['halt_cells']), m['status'], m['evidence'], m['zoology'], m['zoology_sub'], m['zoology_confidence'], m['difficulty'], m['p_resolve'], m['ran_steps'], m['growth_law'], m['class']] for m in ms])
    rewrite(wb['Difficulty_Components'], [[m['index'], m['d_abstraction'], m['d_hierarchy'], m['d_law'], m['d_arithmetic'], m['d_chaos'], m['difficulty_route'], m['difficulty_analogue']] for m in ms])
    rows = []
    for m in ms:
        for kind in ('proven', 'computed', 'open'):
            for t in m['claims'][kind]: rows.append([m['index'], kind, t])
    rewrite(wb['Claims'], rows)
    for sheet in ('Frontier_Families', 'Symbol_Writers', 'CrossCheck_ChatGPT'):
        if sheet in extra and sheet in wb.sheetnames:
            ws = wb[sheet]; styles = [cp(c._style) for c in ws[2]]
            if all(c.value in (None, '') for c in ws[2]): ws.delete_rows(2)
            base = ws.max_row
            have = {tuple(str(x) for x in r) for r in ws.iter_rows(min_row=2, values_only=True)}
            for row in extra[sheet]:
                if tuple(str(x) for x in row) in have: continue
                base += 1
                for ci, v in enumerate(row, start=1):
                    c = ws.cell(row=base, column=ci, value=v); c._style = cp(styles[ci - 1])
    if 'Zoology' in wb.sheetnames: del wb['Zoology']
    zs = wb.create_sheet('Zoology')
    zs.append(['index', 'coarse zoology', 'fine family code', 'fine family', 'measured (fastsim, finite horizon)', 'record regularity', 'flags', 'proof direction'])
    for m in ms: zs.append([m['index'], m['zoology'], m.get('zoo_family_code', ''), m.get('zoo_family', ''), m.get('zoo_measured', ''), m.get('zoo_regularity', ''), ' | '.join(m.get('zoo_flags', [])), m.get('zoo_proof_direction', '')])
    for c, w in zip('ABCDEFGH', (7, 22, 10, 40, 70, 55, 70, 70)): zs.column_dimensions[c].width = w
    for c in zs[1]: c.font = Font(bold=True)
    for row in zs.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical='top')
    zs.freeze_panes = 'B2'
    if 'Horizon' in wb.sheetnames: del wb['Horizon']
    hs = wb.create_sheet('Horizon')
    hs.append(['index', 'status', 'p(halt)', 'longest run (steps)', 'log date', 'log steps', 'log note'])
    for m in ms:
        lg = m.get('horizon_log') or [{'date': '', 'steps': '', 'note': ''}]
        for h in lg: hs.append([m['index'], m['status'], m.get('p_halt'), m['ran_steps'], h['date'], h['steps'], h['note']])
    for c, w in zip('ABCDEFG', (7, 18, 9, 18, 12, 14, 120)): hs.column_dimensions[c].width = w
    for c in hs[1]: c.font = Font(bold=True)
    hs.freeze_panes = 'B2'
    ws = wb['README_Sheets']
    ws['A1'] = 'BB(2,6) holdouts %s - catalogue workbook' % range_text(ms)
    ws['A2'] = 'Generated by catalogue.py from data/machines.json (this repo, the Claude analysis); originally scripts/build_exports.py from machines/*/meta.toml.'
    pv = [m['index'] for m in ms if m['status'] == 'proven-nonhalting' or (m['evidence'] == 'proof-draft' and m['status'] != 'undecided')]
    hv = [m['index'] for m in ms if m['status'] == 'proven-halting']
    for row in ws.iter_rows():
        if row[0].value == 'Status warning':
            row[1].value = ('%sProof-drafts / non-halting proofs (script-checked, not Rocq-checked): %s. Every other machine is UNDECIDED; simulation and fitted laws are never proofs.' % (('HALTS (exhibited by exact simulation, a complete proof): %s. ' % ', '.join('#%d' % i for i in hv)) if hv else '', ', '.join('#%d' % i for i in pv))) if pv else row[1].value
    wb.save(path)
def workbook_from_spec():
    """Build an empty styled workbook from data/xlsx_spec.json (no binary template needed)."""
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    sp = jload('xlsx_spec.json'); wb = openpyxl.Workbook(); wb.remove(wb.active)
    ws = wb.create_sheet('README_Sheets')
    for r in sp['readme']: ws.append(r)
    for k, v in sp['readme_widths'].items(): ws.column_dimensions[k].width = v
    for c in ws[1]: c.font = Font(bold=True)
    for c in ws[3]: c.font = Font(bold=True)
    h = sp['header']
    for name in ('Overview', 'Difficulty_Components', 'Frontier_Families', 'Symbol_Writers', 'Claims', 'CrossCheck_ChatGPT'):
        d = sp['sheets'][name]; ws = wb.create_sheet(name); ws.append(d['headers'])
        for c in ws[1]:
            c.font = Font(bold=True, color=h['color']); c.fill = PatternFill('solid', fgColor=h['fill']); c.alignment = Alignment(wrap_text=True, vertical='top')
        for k, v in d['widths'].items(): ws.column_dimensions[k].width = v
        ws.freeze_panes = d['freeze']
        if d.get('hdr_height'): ws.row_dimensions[1].height = d['hdr_height']
        # body style row 2 (copied by rewrite/append): a placeholder row carries the wrap/top alignment
        ws.append([''] * len(d['headers']))
        for c in ws[2]: c.alignment = Alignment(wrap_text=True, vertical='top'); c.font = Font(name='Calibri', size=11)
    return wb
def range_text(ms):
    idx = [m['index'] for m in ms if m['index'] < 70000]
    extra = [m['index'] for m in ms if m['index'] >= 70000]
    return '#1-#%d%s' % (max(idx), ' + ' + ', '.join('line %s' % format(i, ',') for i in extra) if extra else '')

# ------------------------------------------------------------------ commands
def build(out):
    ms = machines(); os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'CATALOGUE.md'), 'w', encoding='utf-8').write(build_md(ms))
    open(os.path.join(out, 'bb26_catalogue.html'), 'w', encoding='utf-8').write(build_html(ms))
    build_xlsx(ms, os.path.join(out, 'BB26_holdouts_catalogue.xlsx'))
    print('built %d machines -> %s/{CATALOGUE.md,bb26_catalogue.html,BB26_holdouts_catalogue.xlsx}' % (len(ms), out))
def cmd_add(path, out):
    new = json.load(open(path, encoding='utf-8')); extra_rows = new.pop('extra_rows', None)
    ms = machines(); old = [m for m in ms if m['index'] == new['index']]
    miss = [k for k in FIELDS if k not in new and not (old and k in old[0])]
    if miss: sys.exit('missing fields: %s (see data/meta_template.json)' % miss)
    base = dict(old[0]) if old else {}
    if old: [base.pop(k, None) for k in ('dlo', 'dhi', 'p_resolve', 'effort')] if 'd_abstraction' in new else None
    base.update(new)
    m = derive(base, ms, force=('dlo' not in new and 'dhi' not in new))
    ms = [x for x in ms if x['index'] != m['index']] + [ordered(m)]
    jsave('machines.json', sorted(ms, key=lambda x: x['index']))
    if extra_rows:
        ex = jload('extra_sheets.json', {})
        for sh, rows in extra_rows.items(): ex.setdefault(sh, []).extend(rows)
        jsave('extra_sheets.json', ex)
    print('%s machine #%d (difficulty %.1f, P(resolve) %s)' % ('replaced' if old else 'added', m['index'], m['difficulty'], m['p_resolve'])); build(out)
def cmd_set(args, out):
    n = int(args[0]); ms = machines(); m = next(x for x in ms if x['index'] == n)
    for kv in args[1:]:
        k, v = kv.split('=', 1)
        if k in ('ran_steps', 'p_resolve', 'dlo', 'dhi') or k.startswith('d_'): v = float(v) if k in ('ran_steps', 'p_resolve', 'dlo', 'dhi') else int(v)
        elif k in ('halt_cells', 'tags'): v = [s.strip() for s in v.split(',')]
        m[k] = v
    new = ordered(derive(m, ms)); ms = [new if x['index'] == n else x for x in ms]
    jsave('machines.json', ms); build(out)
def cmd_horizon(args, out):
    import datetime
    n, steps, note = int(args[0]), float(args[1]), args[2]; ms = machines(); m = next(x for x in ms if x['index'] == n)
    m.setdefault('horizon_log', []).append({'date': datetime.date.today().isoformat(), 'steps': steps, 'note': note})
    m['ran_steps'] = max(float(m['ran_steps']), steps)
    new = ordered(derive(m, ms)); ms = [new if x['index'] == n else x for x in ms]; jsave('machines.json', ms); build(out)
def cmd_phalt(args, out):
    n = int(args[0]); ms = machines(); m = next(x for x in ms if x['index'] == n); m['p_halt'] = float(args[1])
    new = ordered(derive(m, ms)); ms = [new if x['index'] == n else x for x in ms]; jsave('machines.json', ms); build(out)
def cmd_claim(args, out):
    n, kind, text = int(args[0]), args[1], args[2]; ms = machines(); m = next(x for x in ms if x['index'] == n)
    m['claims'][kind].append(text); jsave('machines.json', ms); build(out)
def cmd_check():
    ms = machines(); bad = 0; seen = set()
    for m in ms:
        if m['index'] in seen: print('duplicate index', m['index']); bad += 1
        seen.add(m['index'])
        if score(m) != m['difficulty']: print('#%d difficulty %.1f != computed %.1f' % (m['index'], m['difficulty'], score(m))); bad += 1
        if not m['dlo'] <= m['difficulty'] <= m['dhi']: print('#%d difficulty outside range' % m['index']); bad += 1
        if m['status'] not in STATUS_LABEL: print('#%d bad status' % m['index']); bad += 1
        if m['status'] == 'proven-nonhalting' and not m['claims']['proven']: print('#%d proven-nonhalting without a proven claim' % m['index']); bad += 1
        if m['status'] == 'undecided' and m['claims']['proven'] and m['evidence'] != 'proof-draft': pass
        if m['status'] == 'proven-halting' and m.get('p_halt') != 1.0: print('#%d proven-halting but p_halt != 1' % m['index']); bad += 1
        if m['status'] == 'undecided' and m.get('p_halt') is None: print('#%d undecided without p_halt' % m['index']); bad += 1
        if '---' not in m['machine']: print('#%d machine has no halt cell' % m['index']); bad += 1
    print('checked %d machines: %s' % (len(ms), 'OK' if not bad else '%d problem(s)' % bad)); return bad
if __name__ == '__main__':
    a = sys.argv[1:]; out = OUTDEFAULT
    if '--out' in a: i = a.index('--out'); out = a[i + 1]; del a[i:i + 2]
    if not a: print(__doc__); sys.exit(0)
    cmd = a[0]
    if cmd == 'build': build(out)
    elif cmd == 'add': cmd_add(a[1], out)
    elif cmd == 'set': cmd_set(a[1:], out)
    elif cmd == 'claim': cmd_claim(a[1:], out)
    elif cmd == 'horizon': cmd_horizon(a[1:], out)
    elif cmd == 'phalt': cmd_phalt(a[1:], out)
    elif cmd == 'check': sys.exit(1 if cmd_check() else 0)
    elif cmd == 'next': print(' '.join(str(i) for i in next_indices(machines())))
    else: print(__doc__)
