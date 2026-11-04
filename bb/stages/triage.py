#!/usr/bin/env python3
"""machine.py N  - stage 0/1 of the pipeline for holdout list line N (one command, one report).

  python3 -m bb machine N [--budget 1e11] [--secs 60] [--skip-validate]

Does: locate the machine in the holdout list -> print table, halt cells, who writes the halt symbol -> show the catalogue record if any ->
build fastsim -> validate fast vs naive at 2e7 steps -> triage run with usage/records/checkpoints -> write work/NNNNNN/{triage.txt,meta.json}
-> print the next decision-tree step (see PIPELINE.md).  Never proves non-halting; a status=halt IS a complete proof (confirm with a 2nd engine).
"""
import argparse, json, os, sys
from bb.core import *

NAME = 'triage'
HELP = 'locate machine, halt-symbol facts, validate fastsim, triage run, scaffold work/NNNNNN/meta.json'

def halting_facts(M):
    tab, S, K = parse(M); out = []
    for h in halt_cells(M):
        hs, hc = ord(h[0]) - 65, int(h[1])
        writers = [cell_name(s, c) + '=' + M.split('_')[s][3*c:3*c+3] for (s, c), v in sorted(tab.items()) if v and v[0] == hc]
        entries = [cell_name(s, c) + ('R' if v[1] > 0 else 'L') for (s, c), v in sorted(tab.items()) if v and v[2] == hs]
        out.append('halt cell %s (state %s reads %d): symbol %d is written by %s; state %s is entered by %s' %
                   (h, h[0], hc, hc, ', '.join(writers) or 'nobody (blank only)', h[0], ', '.join(entries)))
    return out

def run(argv):
    ap = argparse.ArgumentParser(prog='triage'); ap.add_argument('n', type=int); ap.add_argument('--budget', default='1e11'); ap.add_argument('--secs', default='60')
    ap.add_argument('--skip-validate', action='store_true'); a = ap.parse_args(argv)
    M = machine_for(a.n); tab, S, K = parse(M)
    print('#%d  %s   (%d states, %d symbols; list line %d = file line %d)' % (a.n, M, S, K, a.n, a.n + 3 if a.n < 70000 else -1))
    for r, row in enumerate(M.split('_')):
        print('  ' + chr(65 + r) + ': ' + ' '.join('%d=%s' % (c, row[3*c:3*c+3]) for c in range(K)))
    for f in halting_facts(M): print('  ' + f)
    rec = catalogue_record(a.n)
    if rec:
        print('CATALOGUE: status=%s evidence=%s p_halt=%s ran_steps=%.2e difficulty=%s family=%s' % (rec['status'], rec['evidence'], rec.get('p_halt'), rec['ran_steps'], rec['difficulty'], rec.get('zoo_family_code')))
        print('  -> already catalogued: read its notes (machines/%06d/meta.json, notes.md, proof/) before re-running; extend the horizon only if it is short.' % a.n)
    else: print('CATALOGUE: not yet catalogued (new machine)')
    ensure_fastsim()
    if not a.skip_validate:
        base = ['--no-detect', '-n', '20000000', '--dense', '--usage', '--records', '3000', '--at', '777,5000,123456,20000000']
        import re
        strip = lambda s: re.sub(r' secs=[0-9.]+| blocks=\d+ ops=\d+ chains=\d+ chain_cells=\d+', '', s)
        x = strip(fastsim(base, M)); y = strip(fastsim(['--naive'] + base, M))
        print('VALIDATE fast vs naive at 2e7 steps: %s' % ('IDENTICAL' if x == y else 'MISMATCH - do not trust fastsim on this machine'))
        if x != y: sys.exit(2)
    wd = os.path.join(ROOT, 'work', '%06d' % a.n); os.makedirs(wd, exist_ok=True)
    out = fastsim(['-n', a.budget, '-t', a.secs, '--usage', '--records', '40', '--checkpoints'], M)
    open(os.path.join(wd, 'triage.txt'), 'w').write(out)
    s = summary(out)
    print('TRIAGE  status=%s steps=%.3e width=%s exponent=%s records L/R=%s/%s' % (s.get('status'), s.get('steps', 0), s.get('width'), s.get('width_exponent'), s.get('left_records'), s.get('right_records')))
    unread = [h for h in halt_cells(M) if h not in s.get('usage', {})]
    if s.get('status') != 'halt': print('        halt cell(s) %s unread: %s' % (halt_cells(M), 'yes' if unread == halt_cells(M) else 'NO - read %s' % [h for h in halt_cells(M) if h not in unread]))
    meta = json.load(open(os.path.join(ROOT, 'generate', 'templates', 'meta_template.json')))
    meta.update(index=a.n, machine=M, halt_cells=halt_cells(M), ran_steps=s.get('steps', 0), status='undecided', evidence='validated-simulation')
    # the template holds an example machine's text; blank it so a stale label (sqrt bouncer, periodic zones...) is never mistaken for an observation
    meta.update(zoology='TODO', zoology_sub='TODO (run `bb stage decode N` first: record tapes as numbers)', zoology_confidence='tentative', difficulty_route='TODO', difficulty_analogue='TODO',
                summary='TODO', tags=['fastsim'], growth_law='width exponent %s at %.2e steps (triage fit; replace with the measured law)' % (s.get('width_exponent'), s.get('steps', 0)),
                next_steps=['TODO'])
    meta['class'] = 'TODO'
    meta['claims'] = {'proven': [], 'computed': ['fastsim vs naive engine identical at 2e7 steps; %s at %.2e steps; halt cell unread.' % (s.get('status'), s.get('steps', 0))], 'open': ['Nothing proven.']}
    json.dump(meta, open(os.path.join(wd, 'meta.json'), 'w'), indent=1)
    print('wrote %s/{triage.txt,meta.json}  (edit meta.json, then: python3 -m bb add %d)' % (os.path.relpath(wd, ROOT), a.n))
    if s.get('status') == 'halt':
        print('NEXT: HALT FOUND at step %d (read %s). Confirm: python3 machines/000014/proof/check.py style (second engine); status proven-halting.' % (s['steps'], s.get('halt_read')))
    elif s.get('status') == 'nonhalt_translated_cycler':
        print('NEXT: translated cycler = non-halting proof of that pattern. Record it and stop.')
    else:
        print('NEXT: python3 -m bb decide %d (cheap deciders), then `python3 -m bb stage decode %d` (tape at records as numbers), then docs/PIPELINE.md decision tree (horizon, records/zoology, macro rules).' % (a.n, a.n))

