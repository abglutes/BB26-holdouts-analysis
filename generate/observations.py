"""generate.observations - the observation part of a machine record lives in machines/NNNNNN/notes.md.

notes.md holds, between the markers below, the catalogue's prose observations (summary, claims, next steps, horizon log) as plain
markdown; everything outside the markers is free-form analysis narrative and is never touched by the tools.  meta.json holds only
the structured fields (status, evidence, difficulty inputs, ...).

    <!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
    ## Observations
    ### Summary
    one paragraph
    ### Proven claims | Computed claims | Open claims | Next steps
    - bullet per item
    ### Horizon log
    - 2026-10-28 · 1000000000000.0 steps · note
    <!-- /BB:OBSERVATIONS -->
"""
import os, re

BEGIN = '<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->'
END = '<!-- /BB:OBSERVATIONS -->'
KEYS = ('summary', 'claims', 'next_steps', 'horizon_log')       # record fields stored here instead of in meta.json
SECTIONS = [('Summary', 'summary'), ('Proven claims', 'claims.proven'), ('Computed claims', 'claims.computed'), ('Open claims', 'claims.open'),
            ('Next steps', 'next_steps'), ('Horizon log', 'horizon_log')]
_BLOCK = re.compile(re.escape(BEGIN) + r'\n(.*?)\n' + re.escape(END), re.S)
_HOR = re.compile(r'^- (\S+) · (\S+) steps · (.*)$')

def render(m):
    """record fields -> the marked block"""
    L = [BEGIN, '## Observations', '', '### Summary', m['summary'], '']
    for title, key in SECTIONS[1:4]:
        L += ['### ' + title] + ['- ' + c for c in m['claims'][key.split('.')[1]]] + ['']
    L += ['### Next steps'] + ['- ' + c for c in m['next_steps']] + ['']
    L += ['### Horizon log'] + ['- %s · %r steps · %s' % (h['date'], float(h['steps']), h['note']) for h in m.get('horizon_log', [])] + ['']
    return '\n'.join(L).rstrip('\n') + '\n' + END

def parse(text):
    """notes.md text -> {'summary', 'claims': {...}, 'next_steps', 'horizon_log'} or None if there is no block"""
    b = _BLOCK.search(text)
    if not b: return None
    sec = {}; cur = None
    for line in b.group(1).splitlines():
        if line.startswith('### '): cur = line[4:].strip(); sec[cur] = []
        elif cur is not None and line.strip(): sec[cur].append(line)
    out = {'summary': ' '.join(sec['Summary']), 'claims': {}, 'next_steps': [], 'horizon_log': []}
    for title, key in SECTIONS[1:4]: out['claims'][key.split('.')[1]] = [l[2:] for l in sec[title]]
    out['next_steps'] = [l[2:] for l in sec['Next steps']]
    for l in sec['Horizon log']:
        h = _HOR.match(l); out['horizon_log'].append({'date': h.group(1), 'steps': float(h.group(2)), 'note': h.group(3)})
    return out

def notes_path(root, n): return os.path.join(root, 'machines', '%06d' % n, 'notes.md')

def read(root, n):
    p = notes_path(root, n)
    return parse(open(p, encoding='utf-8').read()) if os.path.exists(p) else None

def write(root, m):
    """insert or replace the block in machines/NNNNNN/notes.md (creates the file with a title if needed); the rest of the file is kept"""
    p = notes_path(root, m['index']); blk = render(m)
    if os.path.exists(p):
        t = open(p, encoding='utf-8').read()
        if _BLOCK.search(t): t = _BLOCK.sub(lambda _: blk, t, count=1)
        else:                                                # after the title line
            head, _, rest = t.partition('\n'); t = head + '\n\n' + blk + '\n' + rest
    else:
        t = '# Machine #%d — `%s`\n\n%s\n' % (m['index'], m['machine'], blk)
    open(p, 'w', encoding='utf-8').write(t)
