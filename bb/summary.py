"""bb project-summary N [N ...]  - the ONE short per-session summary for the claude.ai project, generated from machines/NNNNNN/meta.json (never written by hand).

The repository is the source of truth (README.md, docs/PIPELINE.md, machines/*).  The project gets: (1) `PROJECT_README.md` once (static pointer, see below) and
(2) one `session_YYYY-MM-DD_NNN[_NNN].md` per session = this output.  Output: generated/project_summary.md (and stdout)."""
import datetime, os
from bb.core import *

def one(n, width=230):
    m = catalogue_record(n)
    if not m: return '## #%d: not catalogued\n' % n
    cut = lambda s, w=width: s if len(s) <= w else s[:w - 3] + '...'
    L = ['## #%d  `%s`  (halt %s)' % (n, m['machine'], ','.join(m['halt_cells'])),
         '- status **%s**, evidence **%s**, difficulty %s, p_halt %s, ran %.2e steps, family %s' % (m['status'], m['evidence'], m['difficulty'], m.get('p_halt'), m['ran_steps'], m.get('zoo_family_code')),
         '- class: ' + cut(m['class']), '- growth: ' + cut(m['growth_law'])]
    for k in ('proven', 'computed', 'open'):
        for c in m['claims'][k][:4]: L.append('- [%s] %s' % (k, cut(c)))
        if len(m['claims'][k]) > 4: L.append('- [%s] ... +%d more in the repo record' % (k, len(m['claims'][k]) - 4))
    for h in (m.get('horizon_log') or [])[-1:]: L.append('- horizon %s %.2e: %s' % (h['date'], h['steps'], cut(h['note'])))
    L.append('- next: ' + ' | '.join(cut(x, 110) for x in m['next_steps'][:3]))
    L.append('- repo: `machines/%06d/` (meta.json, notes.md%s)' % (n, ', proof/' if os.path.isdir(proof_dir(n)) else ''))
    return '\n'.join(L) + '\n'

def run(args):
    ns = [int(x) for a in args for x in a.replace(',', ' ').split()]
    if not ns: print('usage: bb project-summary N [N ...]   (or make project-summary N="36 37")'); return 1
    d = datetime.date.today().isoformat(); name = 'session_%s_%s.md' % (d, '_'.join('%03d' % n for n in ns))
    txt = ['# Session %s: machines %s' % (d, ', '.join('#%d' % n for n in ns)),
           'Generated from the repository (`abglutes/bb26-holdouts-analysis`, source of truth) by `make project-summary`. Do not edit by hand; the full record is `machines/NNNNNN/`.\n'] + [one(n) for n in ns]
    out = os.path.join(ROOT, 'generated'); os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'project_summary.md'), 'w').write('\n'.join(txt)); print('\n'.join(txt)); print('-> generated/project_summary.md ; upload to the project as %s' % name)
    return 0
