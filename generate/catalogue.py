#!/usr/bin/env python3
"""BB(2,6) holdout catalogue generator.

Source of truth:  machines/NNNNNN/{meta.json, notes.md observations block}  (one record per machine; see generate/store.py)  +  data/extra_sheets.json (cross-machine sheets)
Generated from it:  generated/{CATALOGUE.md, BB26_holdouts_catalogue.xlsx, bb26_catalogue.html, machines.json}   (renderers: render_md/render_html/render_xlsx; static text + styles: generate/templates/)

Commands (run from anywhere; --out DIR overrides the output folder):
  python3 catalogue.py build [--out DIR]       regenerate the outputs from machines/*/meta.json
  python3 catalogue.py add META.json           add or replace one machine (derived fields filled in), then build
  python3 catalogue.py set N key=value ...     quick edit of top-level fields of machine N (status, evidence, ran_steps, ...), then build
  python3 catalogue.py claim N proven|computed|open "text"    append a claim to machine N, then build
  python3 catalogue.py horizon N STEPS "note"  record a longer no-halt run: raises ran_steps and appends a dated horizon_log entry, then build
  python3 catalogue.py phalt N P              set the p(halt) estimate of machine N, then build
  python3 catalogue.py check                   consistency checks (difficulty score, ranges, duplicates, json round trip)
  python3 catalogue.py next                    print the next consecutive machine numbers to analyse

A META.json record has the fields listed in generate/templates/new_machine.json. Fields that are derived and need not be given:
difficulty (from the five d_* components: 1 + 9*sum(w*d)/20 with weights 0.5,1,1,1,1.5), dlo/dhi (default +-0.8; +-0.4 if d_law == 0;
+-1.5 if d_chaos >= 3), p_resolve and effort (interpolated from the existing machines of similar difficulty), ran_steps_fmt, _dir.
Extra worksheet rows (Frontier_Families, Symbol_Writers, CrossCheck_ChatGPT) live in data/extra_sheets.json and are carried over unchanged;
append rows for new machines there if you have them (see 'extra_rows' key in META.json, optional).
"""
import json, os, sys
from generate.store import *
from generate.common import OUTDEFAULT, load_extra, save_extra, next_indices
from generate import render_md, render_html, render_xlsx

machines = load_all
# one entry per generated file: (file name, renderer).  A new output format = one renderer module + one line here.
OUTPUTS = [('CATALOGUE.md', lambda ms, p: open(p, 'w', encoding='utf-8').write(render_md.build(ms))),
           ('bb26_catalogue.html', lambda ms, p: open(p, 'w', encoding='utf-8').write(render_html.build(ms))),
           ('BB26_holdouts_catalogue.xlsx', render_xlsx.build),
           ('machines.json', lambda ms, p: json.dump(ms, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False))]   # whole catalogue in one file, for reading and bb/zoo

# ------------------------------------------------------------------ commands
def build(out):
    ms = machines(); os.makedirs(out, exist_ok=True)
    for name, render in OUTPUTS: render(ms, os.path.join(out, name))
    print('built %d machines -> %s/{%s}' % (len(ms), out, ','.join(n for n, _ in OUTPUTS)))
def cmd_add(path, out):
    new = json.load(open(path, encoding='utf-8')); extra_rows = new.pop('extra_rows', None)
    ms = machines(); old = [m for m in ms if m['index'] == new['index']]
    miss = [k for k in FIELDS if k not in new and not (old and k in old[0])]
    if miss: sys.exit('missing fields: %s (see generate/templates/new_machine.json)' % miss)
    base = dict(old[0]) if old else {}
    if old: [base.pop(k, None) for k in ('dlo', 'dhi', 'p_resolve', 'effort')] if 'd_abstraction' in new else None
    base.update(new)
    m = derive(base, ms, force=('dlo' not in new and 'dhi' not in new))
    save(m)
    if extra_rows:
        ex = load_extra()
        for sh, rows in extra_rows.items(): ex.setdefault(sh, []).extend(rows)
        save_extra(ex)
    print('%s machine #%d (difficulty %.1f, P(resolve) %s)' % ('replaced' if old else 'added', m['index'], m['difficulty'], m['p_resolve'])); build(out)
def cmd_set(args, out):
    n = int(args[0]); ms = machines(); m = next(x for x in ms if x['index'] == n)
    for kv in args[1:]:
        k, v = kv.split('=', 1)
        if k in ('ran_steps', 'p_resolve', 'dlo', 'dhi') or k.startswith('d_'): v = float(v) if k in ('ran_steps', 'p_resolve', 'dlo', 'dhi') else int(v)
        elif k in ('halt_cells', 'tags'): v = [s.strip() for s in v.split(',')]
        m[k] = v
    save(derive(m, ms)); build(out)
def cmd_horizon(args, out):
    import datetime
    n, steps, note = int(args[0]), float(args[1]), args[2]; ms = machines(); m = next(x for x in ms if x['index'] == n)
    m.setdefault('horizon_log', []).append({'date': datetime.date.today().isoformat(), 'steps': steps, 'note': note})
    m['ran_steps'] = max(float(m['ran_steps']), steps)
    save(derive(m, ms)); build(out)
def cmd_phalt(args, out):
    n = int(args[0]); ms = machines(); m = next(x for x in ms if x['index'] == n); m['p_halt'] = float(args[1])
    save(derive(m, ms)); build(out)
def cmd_claim(args, out):
    n, kind, text = int(args[0]), args[1], args[2]; ms = machines(); m = next(x for x in ms if x['index'] == n)
    m['claims'][kind].append(text); save(m); build(out)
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
