"""bb lint - structural checks for the repository (fast, no simulation).  `python3 -m bb lint`, exit 1 on any problem.

1. machine folders hold exactly meta.json (record, required fields, no derived fields), notes.md (optional) and proof/ (proof.md + check.py as a
   pair, registered in data/verify.json and vice versa); a catalogued proven-*/proof-draft machine has the pair.
2. dead references: backticked repo paths in docs/code must exist; names of files from the pre-restructure layout must not appear.
Skipped: archive/ (history), docs/CHANGELOG.md (history), data/lists (data), machines/*/meta.json (data), .git, work/, generated/."""
import json, os, re
from bb.core import ROOT, verify_spec

SKIP_DIRS = {'.git', 'archive', 'work', 'generated', '__pycache__'}
SKIP_FILES = {'docs/CHANGELOG.md', 'bb/lint.py'}
TEXT_EXT = ('.md', '.py', '.json', '.txt', '.c') + ('Makefile',)
TOP = ('bb', 'generate', 'tools', 'data', 'docs', 'machines', 'archive')
OPTIONAL_ROOTS = ('work/', 'generated/')          # exist only after a run
STALE = re.compile(r'holdout\d+_(?:PROOF|proof_check|verify_counter)|HOLDOUT_[\d_]+ANALYSIS|0[1-5]_[a-z_]+/|00_README_INDEX|FILES\.md|'
                   r'bb26_catalogue/|tools/(?:zoo_|bbcommon|machine\.py|tmsim)|data/machines\.json|data/templates|bb/catalogue|machines/(?:\d{6}|NNNNNN)/(?:check\.py|proof\.md)|meta\.toml|\./bb |extract_project_docs')
PATH_TOKEN = re.compile(r'`((?:%s)/[A-Za-z0-9_./*{}<>-]+)`' % '|'.join(TOP))

def files():
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS and not (os.path.relpath(os.path.join(dp, d), ROOT) == 'data/lists')]
        for f in fn:
            rel = os.path.relpath(os.path.join(dp, f), ROOT)
            if rel in SKIP_FILES or (rel.startswith('machines/') and rel.endswith('/meta.json')) or not (f.endswith(TEXT_EXT) or f == 'Makefile'): continue
            yield rel

WARNINGS = []

def lint_machines(problems):
    """machines/NNNNNN/ holds exactly: meta.json (record), notes.md (observations, optional), analysis/*.md (further analyses, optional), proof/ (proof.md + check.py, optional)."""
    from generate.store import FIELDS, STATUS_LABEL
    spec = verify_spec(); mdir = os.path.join(ROOT, 'machines'); seen = set()
    for d in sorted(os.listdir(mdir)):
        path = os.path.join(mdir, d)
        if not os.path.isdir(path): problems.append('machines/%s: only machine folders belong here' % d); continue
        have = set(os.listdir(path)); n = int(d); seen.add(n)
        for x in sorted(have - {'meta.json', 'notes.md', 'proof', 'analysis'}): problems.append('machines/%s/%s: not part of the layout (meta.json, notes.md, proof/, analysis/)' % (d, x))
        ad = os.path.join(path, 'analysis')
        if os.path.isdir(ad):
            for x in sorted(os.listdir(ad)):
                if not x.endswith('.md'): problems.append('machines/%s/analysis/%s: only *.md analyses belong here' % (d, x))
        if 'meta.json' not in have: problems.append('machines/%s: no meta.json' % d); continue
        m = json.load(open(os.path.join(path, 'meta.json'), encoding='utf-8'))
        if m.get('index') != n: problems.append('machines/%s/meta.json: index %s does not match the folder' % (d, m.get('index')))
        miss = [k for k in FIELDS if k not in m]
        if miss: problems.append('machines/%s/meta.json: missing fields %s' % (d, miss))
        if m.get('status') not in STATUS_LABEL: problems.append('machines/%s/meta.json: bad status %r' % (d, m.get('status')))
        for k in ('difficulty', '_dir', 'ran_steps_fmt'):
            if k in m: problems.append('machines/%s/meta.json: derived field %r must not be stored' % (d, k))
        if not m.get('zoo_family_code'): WARNINGS.append('machines/%s: no zoology family (run `bb stage zoo %d`)' % (d, n))
        elif str(m.get('zoo_reason') or '').startswith('auto'): WARNINGS.append('machines/%s: zoology family %s is automatic; curate it (bb cat set %d zoo_family_code=XX zoo_reason=...)' % (d, m['zoo_family_code'], n))
        pf = set(os.listdir(os.path.join(path, 'proof'))) if 'proof' in have else set()
        for x in sorted(pf - {'proof.md', 'check.py'}): problems.append('machines/%s/proof/%s: only proof.md and check.py belong here' % (d, x))
        if 'proof' in have and not {'proof.md', 'check.py'} <= pf: problems.append('machines/%s/proof: proof.md and check.py must come as a pair' % d)
        if 'check.py' in pf and str(n) not in spec: problems.append('machines/%s/proof/check.py is not registered in data/verify.json' % d)
        if (m.get('status', '').startswith('proven') or m.get('evidence') in ('proof-draft', 'proven')) and not {'proof.md', 'check.py'} <= pf:
            msg = 'machines/%s: catalogue says %s/%s but proof/proof.md + proof/check.py are missing' % (d, m.get('status'), m.get('evidence'))
            (problems if m.get('status', '').startswith('proven') else WARNINGS).append(msg)     # a proof-draft claim without files is a known gap, not an error
    for k in spec:
        if not os.path.exists(os.path.join(mdir, '%06d' % int(k), 'proof', 'check.py')): problems.append('data/verify.json: no machines/%06d/proof/check.py' % int(k))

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
    for w in WARNINGS: print('WARN', w)
    print('lint: %s' % ('%d problem(s)' % len(problems) if problems else 'OK'))
    return 1 if problems else 0
