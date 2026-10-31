"""bb lint - structural checks for the repository (fast, no simulation).  `python3 -m bb lint`, exit 1 on any problem.

1. machine folders: notes.md always; proof.md and check.py come as a pair; every check.py is registered in data/verify.json
   (and vice versa); a catalogued proven-*/proof-draft machine has the pair.
2. dead references: backticked repo paths in docs/code must exist; names of files from the pre-restructure layout must not appear.
Skipped: archive/ (history), docs/CHANGELOG.md (history), data/machines.json and data/lists (data), .git, work/, generated/."""
import json, os, re
from bb.core import ROOT, MACHINES_JSON, verify_spec

SKIP_DIRS = {'.git', 'archive', 'work', 'generated', '__pycache__'}
SKIP_FILES = {'docs/CHANGELOG.md', 'data/machines.json', 'bb/lint.py'}
TEXT_EXT = ('.md', '.py', '.json', '.txt', '.c') + ('Makefile',)
TOP = ('bb', 'tools', 'data', 'docs', 'machines', 'archive')
OPTIONAL_ROOTS = ('work/', 'generated/')          # exist only after a run
STALE = re.compile(r'holdout\d+_(?:PROOF|proof_check|verify_counter)|HOLDOUT_[\d_]+ANALYSIS|0[1-5]_[a-z_]+/|00_README_INDEX|FILES\.md|'
                   r'bb26_catalogue/|tools/(?:zoo_|bbcommon|machine\.py|tmsim)|meta\.toml|\./bb |extract_project_docs')
PATH_TOKEN = re.compile(r'`((?:%s)/[A-Za-z0-9_./*{}<>-]+)`' % '|'.join(TOP))

def files():
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS and not (os.path.relpath(os.path.join(dp, d), ROOT) == 'data/lists')]
        for f in fn:
            rel = os.path.relpath(os.path.join(dp, f), ROOT)
            if rel in SKIP_FILES or not (f.endswith(TEXT_EXT) or f == 'Makefile'): continue
            yield rel

def lint_machines(problems):
    spec = verify_spec(); cat = {m['index']: m for m in json.load(open(MACHINES_JSON))}
    mdir = os.path.join(ROOT, 'machines'); seen = set()
    for d in sorted(os.listdir(mdir)):
        n = int(d); seen.add(n); have = set(os.listdir(os.path.join(mdir, d)))
        if 'notes.md' not in have and 'proof.md' not in have: problems.append('machines/%s: no notes.md' % d)
        if ('proof.md' in have) != ('check.py' in have): problems.append('machines/%s: proof.md and check.py must come as a pair' % d)
        if 'check.py' in have and str(n) not in spec: problems.append('machines/%s/check.py is not registered in data/verify.json' % d)
        m = cat.get(n)
        if m and (m['status'].startswith('proven') or m['evidence'] in ('proof-draft', 'proven')) and not {'proof.md', 'check.py'} <= have:
            problems.append('machines/%s: catalogue says %s/%s but proof.md + check.py are missing' % (d, m['status'], m['evidence']))
    for k in spec:
        if not os.path.exists(os.path.join(mdir, '%06d' % int(k), 'check.py')): problems.append('data/verify.json: no machines/%06d/check.py' % int(k))

def lint_refs(problems):
    for rel in files():
        try: text = open(os.path.join(ROOT, rel), encoding='utf-8').read()
        except UnicodeDecodeError: continue
        for i, line in enumerate(text.splitlines(), 1):
            m = STALE.search(line)
            if m: problems.append('%s:%d: old name `%s`' % (rel, i, m.group(0)))
            if not rel.endswith(('.md',)): continue
            for t in PATH_TOKEN.findall(line):
                p = re.sub(r'<[^>]*>|\{[^}]*\}|NAME', '*', t)
                if '*' in p:
                    import glob
                    if not glob.glob(os.path.join(ROOT, p.replace('NNNNNN', '*'))): problems.append('%s:%d: no file matches `%s`' % (rel, i, t))
                elif p.replace('NNNNNN', '000014') and not os.path.exists(os.path.join(ROOT, p.replace('NNNNNN', '000014'))) \
                        and not p.startswith(OPTIONAL_ROOTS):
                    problems.append('%s:%d: `%s` does not exist' % (rel, i, t))

def main(argv=()):
    problems = []; lint_machines(problems); lint_refs(problems)
    for p in problems: print('LINT', p)
    print('lint: %s' % ('%d problem(s)' % len(problems) if problems else 'OK'))
    return 1 if problems else 0
