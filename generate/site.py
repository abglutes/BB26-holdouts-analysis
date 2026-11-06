#!/usr/bin/env python3
"""BB(2,6) holdout project site generator.

  python3 -m generate.site [--out DIR] [--strict]       (also run by `bb cat build`, `make publish`, `make site`, and by CI to publish GitHub Pages)

Everything is generated from the repository; nothing is edited by hand and nothing needs registering:
  machines/NNNNNN/meta.json            the record (status, evidence, claims, zoology fields, horizon log)      -> machine page, tables, charts
  machines/NNNNNN/notes.md             observations                                                              -> 'Notes' section of the machine page
  machines/NNNNNN/proof/proof.md       proof or conditional reduction                                            -> 'Proof' section (+ link to check.py)
  machines/NNNNNN/analysis/*.md        further analyses of the same machine (optional, any number; first '# ' line is the title)  -> 'More analysis'
  data/zoology/index.json + CODE.md    the zoology taxonomy (families, definitions)                              -> zoology pages
  data/site.json                       title, repo, tag groups
  docs/*.md, archive/*.md              methods, pipeline, reports                                                -> 'Reference'
A new machine, a new note or a longer horizon therefore shows up on the next build with no other step.  Space-time pictures are simulated here (generate/spacetime.py).
Output: <out>/index.html, zoology/, machine/, reference/, assets/, search-index.json, data/records.json  (default out = generated/site)."""
import glob, html, json, os, re, shutil, subprocess, sys, datetime
from generate import store, spacetime
from generate.mdlite import Renderer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site_assets')
E = html.escape
LADDER = ['none', 'empirical', 'verified-law', 'validated-simulation', 'proof-draft', 'proven']
EVID_HELP = {'none': 'scaffolded only', 'empirical': 'patterns seen in simulation only', 'verified-law': 'an exact law matched direct simulation over a stated range',
             'validated-simulation': 'accelerated simulator reproduced a full direct run exactly, then was extended', 'proof-draft': 'a formal proof exists, not machine-checked', 'proven': 'machine-checked or fully rigorous proof'}
SIDE = {'frozen/log': 'log', 'cuberoot': '∛t', 'sqrt': '√t', 'linear': 'linear'}
SIDE_ORDER = ['frozen/log', 'cuberoot', 'sqrt', 'other']
REPORT_BLURB = {
 'ZOOLOGY_FINDINGS': 'Measurements at 3e9 steps for the first 33 machines and the findings F1-F9 that shaped the fine families.',
 'PROOF_DIRECTIONS': 'Ranked list of proof targets by family, with what to try and how to know it worked.',
 'PHALT_RANKING_2026-10-28': 'How the p(halt) estimates were built and compared across machines.',
 'PIPELINE_LESSONS_ARCHIVE': 'Per-machine lessons behind the decision tree in the pipeline.',
 'CROSSCHECK_CHATGPT_2026-10-11': 'An external cross-check of early claims.', 'AUDIT_2026-10-13': 'Audit of the early catalogue.', 'CHANGELOG_ARCHIVE': 'Older change log entries.'}
DOC_BLURB = {'PIPELINE': 'The decision tree every machine goes through, and the deliverables per machine.', 'METHODS': 'Evidence ladder, terms, and how zoology labels are measured.',
             'DIFFICULTY': 'How the 1-10 difficulty score and the p(halt) estimates are defined.', 'DECIDERS': 'How to add a decider or a pipeline stage.', 'CHANGELOG': 'What changed, newest first.'}

def cfg(): return json.load(open(os.path.join(ROOT, 'data', 'site.json'), encoding='utf-8'))
def read(p): return open(os.path.join(ROOT, p), encoding='utf-8').read() if os.path.exists(os.path.join(ROOT, p)) else None
def h1(md, default): m = re.search(r'^#\s+(.+)$', md or '', re.M); return m.group(1).strip() if m else default
def fmt_steps(x):
    x = float(x); e = len(str(int(x))) - 1 if x >= 1 else 0; return ('%.2g×10<sup>%d</sup>' % (x / 10 ** e, e)) if x >= 1e4 else '{:,}'.format(int(x))
def fam_of(m): return m.get('zoo_family_code') or 'UNK'
def is_auto(m): return str(m.get('zoo_reason') or '').startswith('auto')

def git_date(rel):
    try: return subprocess.run(['git', 'log', '-1', '--format=%cs|%s', '--', rel], cwd=ROOT, capture_output=True, text=True, timeout=20).stdout.strip().split('|', 1)
    except Exception: return ['']

class Site:
    def __init__(self, out):
        self.out = out; self.cfg = cfg(); self.repo = 'https://github.com/%s' % self.cfg['repo']; self.branch = self.cfg['branch']
        self.ms = store.load_all(); self.by = {m['index']: m for m in self.ms}
        z = json.load(open(os.path.join(ROOT, 'data', 'zoology', 'index.json'), encoding='utf-8'))['families']; self.fams = {f['code']: f for f in z}
        self.pages = {}; self.search = []; self.errors = []
        for m in self.ms:
            d = os.path.join(ROOT, 'machines', '%06d' % m['index']); m['_notes'] = read('machines/%06d/notes.md' % m['index']); m['_proof'] = read('machines/%06d/proof/proof.md' % m['index'])
            m['_check'] = os.path.exists(os.path.join(d, 'proof', 'check.py'))
            m['_extra'] = [(os.path.basename(p), open(p, encoding='utf-8').read()) for p in sorted(glob.glob(os.path.join(d, 'analysis', '*.md')))]
            m['_upd'] = git_date('machines/%06d' % m['index'])
            if fam_of(m) not in self.fams: m['zoo_family_code'] = 'UNK'
    # ------------------------------------------------------------ urls and rendering
    def murl(self, n, root=''): return '%smachine/%d.html' % (root, n)
    def gh(self, rel, tree=False): return '%s/%s/%s/%s' % (self.repo, 'tree' if tree or os.path.isdir(os.path.join(ROOT, rel)) else 'blob', self.branch, rel)
    def renderer(self, root):
        def path_url(p):
            mm = re.fullmatch(r'machines/(\d{6})/(notes\.md|proof/proof\.md)', p)
            if mm and int(mm.group(1)) in self.by: return '%smachine/%d.html#%s' % (root, int(mm.group(1)), 'notes' if mm.group(2) == 'notes.md' else 'proof')
            if '*' in p or not os.path.exists(os.path.join(ROOT, p)): return None
            return self.gh(p)
        return Renderer(machine_url=lambda n: self.murl(n, root), path_url=path_url, known=self.by.keys())
    def md(self, text, root, base=2, skip_h1=True):
        r = self.renderer(root); return r.render(text, base_level=base, skip_h1=skip_h1), r.toc
    def fchip(self, m, root=''):
        c = fam_of(m); f = self.fams[c]
        return '<a class="chip fam%s" style="--fc:var(--f%d)" href="%szoology/%s.html" title="%s%s">%s</a>' % (' auto' if is_auto(m) else '', f['color'], root, c, E(f['name']), ' (automatic label, not yet curated)' if is_auto(m) else '', c)
    def status_chip(self, m): return '<span class="chip st-%s">%s</span>' % (m['status'], E(store.STATUS_LABEL[m['status']].title()))
    def ev_chip(self, m): return '<span class="chip ev ev-%s" title="%s">%s</span>' % (m['evidence'], E(EVID_HELP.get(m['evidence'], '')), E(m['evidence']))
    def sides(self, m):
        a, b = m.get('zoo_sideL'), m.get('zoo_sideR')
        if not a: return '–'
        s = lambda x: SIDE.get(x, x.split('(')[0] if x else '?'); return '%s / %s' % (s(a), s(b))
    def dbar(self, d): return '<span class="dbar"><i style="width:%d%%"></i></span>%.1f' % (round(d * 10), d)
    def page(self, path, title, body, depth, active='', desc='', head=''):
        root = '../' * depth; nav = [('Overview', 'index.html', 'home'), ('Zoology', 'zoology/index.html', 'zoo'), ('Machines', 'index.html#machines', 'mach'), ('Reference', 'reference/index.html', 'ref')]
        navh = ''.join('<a class="%s" href="%s%s">%s</a>' % ('on' if k == active else '', root, u, t) for t, u, k in nav)
        out = '''<!doctype html><html lang="en" data-root="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title><meta name="description" content="%s"><link rel="stylesheet" href="%sassets/style.css">%s</head><body>
<header class="top"><div class="wrap"><a class="brand" href="%sindex.html">BB(2,6) <span>holdouts</span></a><nav class="main">%s<a href="%s" target="_blank" rel="noopener">GitHub ↗</a></nav>
<div id="sbox"><input id="sq" type="search" placeholder="Search  ( / )" autocomplete="off" aria-label="Search the site"><div id="sres"></div></div></div></header>
<main><div class="wrap">%s</div></main>
<footer><div class="wrap">Generated %s from <a href="%s">%s</a> by <code>generate/site.py</code> · %d machines · %s</div></footer><script src="%sassets/app.js"></script></body></html>''' % (
            root, E(title), E(desc or self.cfg['tagline']), root, head, root, navh, self.repo, body, datetime.date.today().isoformat(), self.repo, self.cfg['repo'], len(self.ms), E(self.cfg['caveat']), root)
        self.pages[path] = out
    def idx(self, url, title, kind, text, desc=''):
        self.search.append(dict(u=url, t=title, k=kind, d=desc[:160], x=re.sub(r'\s+', ' ', text.lower())[:6000]))

    # ------------------------------------------------------------ charts
    def ladder_chart(self):
        cnt = {k: [m for m in self.ms if m['evidence'] == k] for k in LADDER}; tot = max(1, len(self.ms)); h = ''
        for k in LADDER:
            n = len(cnt[k]); h += '<div style="display:grid;grid-template-columns:150px 1fr 34px;gap:8px;align-items:center;font-size:.86rem;margin:3px 0" title="%s"><span>%s</span><span style="background:var(--code);border-radius:4px;height:14px"><i style="display:block;height:100%%;width:%.1f%%;background:%s;border-radius:4px"></i></span><span class="num">%d</span></div>' % (
                E(EVID_HELP[k]), k, 100 * n / tot, 'var(--ok)' if k in ('proof-draft', 'proven') else 'var(--acc)', n)
        return h
    def scatter(self):
        W, H, L, B = 640, 300, 46, 34; pts = [m for m in self.ms if m.get('p_halt') is not None and m['p_halt'] > 0]
        if not pts: return ''
        import math
        lo, hi = math.log10(min(m['p_halt'] for m in pts)) - .15, math.log10(max(m['p_halt'] for m in pts)) + .15
        X = lambda d: L + (d - 1) / 9 * (W - L - 10); Y = lambda p: 10 + (hi - math.log10(p)) / (hi - lo) * (H - B - 10)
        s = '<svg viewBox="0 0 %d %d" width="100%%" role="img" aria-label="difficulty against p(halt), one point per machine">' % (W, H)
        for d in range(1, 11): s += '<line x1="%.1f" x2="%.1f" y1="10" y2="%d" stroke="var(--line)"/><text x="%.1f" y="%d" text-anchor="middle">%d</text>' % (X(d), X(d), H - B, X(d), H - B + 14, d)
        for e in range(math.ceil(lo), math.floor(hi) + 1): s += '<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="var(--line)"/><text x="%d" y="%.1f" text-anchor="end">1e%d</text>' % (L, W - 10, Y(10 ** e), Y(10 ** e), L - 6, Y(10 ** e) + 4, e)
        s += '<text x="%d" y="%d" text-anchor="middle">estimated difficulty (1–10)</text><text transform="rotate(-90 12 %d)" x="12" y="%d" text-anchor="middle">p(halt), log scale</text>' % ((W + L) // 2, H - 4, H // 2, H // 2)
        for m in pts:
            s += '<a href="%s"><circle cx="%.1f" cy="%.1f" r="%d" fill="var(--f%d)" fill-opacity=".75" stroke="var(--bg)"><title>#%d  difficulty %.1f  p(halt) %s  %s</title></circle></a>' % (
                self.murl(m['index']), X(m['difficulty']), Y(m['p_halt']), 6 if m['status'] != 'undecided' else 5, self.fams[fam_of(m)]['color'], m['index'], m['difficulty'], m['p_halt'], fam_of(m))
        return s + '</svg>' + self.legend()
    def legend(self):
        used = sorted({fam_of(m) for m in self.ms}, key=lambda c: self.fams[c]['color'])
        return '<div class="legend">%s</div>' % ''.join('<span><i style="background:var(--f%d)"></i>%s %s</span>' % (self.fams[c]['color'], c, E(self.fams[c]['name'])) for c in used)
    def side_matrix(self):
        def key(x): x = x or 'other'; return x if x in SIDE_ORDER[:3] else 'other'
        cell = {}
        for m in self.ms:
            if m.get('zoo_sideL'): cell.setdefault((key(m['zoo_sideL']), key(m['zoo_sideR'])), []).append(m)
        h = '<div class="mx" style="grid-template-columns:90px repeat(4,1fr)"><div class="hd">left ↓ / right →</div>' + ''.join('<div class="hd">%s</div>' % SIDE.get(c, 'other') for c in SIDE_ORDER)
        for a in SIDE_ORDER:
            h += '<div class="hd">%s</div>' % SIDE.get(a, 'other')
            for b in SIDE_ORDER:
                h += '<div>' + ''.join('<a class="mc" style="--fc:var(--f%d)" href="%s" title="%s">%d</a>' % (self.fams[fam_of(m)]['color'], self.murl(m['index'], '../'), E(m['class'][:90]), m['index']) for m in cell.get((a, b), [])) + '</div>'
        return h + '</div>'

    # ------------------------------------------------------------ home
    def changelog_entries(self, n=4):
        t = read('docs/CHANGELOG.md') or ''; ents = []
        for blk in re.split(r'^## ', t, flags=re.M)[1:n + 1]:
            head, _, rest = blk.partition('\n'); txt = re.sub(r'\s+', ' ', ' '.join(l.lstrip('-* ').strip() for l in rest.strip().split('\n')[:2])).replace('`', ''); ents.append((head.strip().replace('`', ''), txt if len(txt) <= 240 else txt[:240].rsplit(' ', 1)[0] + ' …'))
        return ents
    def build_home(self):
        ms = self.ms; c = store.STATUS_LABEL; cnt = lambda s: sum(1 for m in ms if m['status'] == s)
        far = max(ms, key=lambda m: m['ran_steps'])
        stats = '<div class="stats">%s</div>' % ''.join('<div class="stat"><b>%s</b><span>%s</span></div>' % x for x in [
            (len(ms), 'machines analysed'), (cnt('proven-nonhalting'), 'proven non-halting'), (cnt('proven-halting'), 'proven halting'), (cnt('undecided'), 'undecided'),
            (sum(1 for m in ms if m['status'] == 'undecided' and m['evidence'] == 'proof-draft'), 'undecided with a proof-draft'), (fmt_steps(far['ran_steps']), 'longest verified run (steps, #%d)' % far['index'])])
        fam_cards = ''
        for code, f in sorted(self.fams.items(), key=lambda kv: kv[1]['color']):
            mem = [m for m in ms if fam_of(m) == code]
            if not mem: continue
            fam_cards += '<a class="card fcard" style="--fc:var(--f%d)" href="zoology/%s.html"><span class="n">%d</span><h3>%s · %s</h3><div class="mut small">%s</div></a>' % (f['color'], code, len(mem), code, E(f['name']), E(f['short'].replace('`', '')))
        recent = sorted([m for m in ms if m['_upd'] and m['_upd'][0]], key=lambda m: (m['_upd'][0], m['index']), reverse=True)[:6]
        rec = ''.join('<li><a href="%s">#%d</a> %s <span class="mut small">%s</span></li>' % (self.murl(m['index']), m['index'], E(m['class'][:80]), m['_upd'][0]) for m in recent)
        ri = self.renderer('').inline; ch = ''.join('<li><b>%s</b><br><span class="mut small">%s</span></li>' % (ri(a, links=False), ri(b, links=False)) for a, b in self.changelog_entries())
        tags = sorted({t for m in ms for t in m.get('tags', [])}); tagc = ''.join('<span class="chip tagc" data-t="%s">%s</span>' % (E(t), E(t)) for t in tags)
        opt = lambda vals, lab=lambda x: x: ''.join('<option value="%s">%s</option>' % (E(str(v)), E(str(lab(v)))) for v in vals)
        rows = ''
        for m in ms:
            fl = [c for c, ok in (('N', m['_notes']), ('P', m['_proof']), ('C', m['_check'])) if ok]; st = m.get('_st')
            pic = '<a href="%s"><img class="thumb" loading="lazy" src="assets/st/%s" alt="space-time picture of machine %d"></a>' % (self.murl(m['index']), st['long'], m['index']) if st else ''
            text = ' '.join([m['machine'], m['class'], m['summary'], m['growth_law'], ' '.join(m.get('tags', [])), fam_of(m), m['zoology'], m['zoology_sub']]).lower()
            rows += '<tr data-fam="%s" data-st="%s" data-ev="%s" data-d="%s" data-tags="%s" data-text="%s"><td class="num" data-v="%d"><a href="%s"><b>#%d</b></a></td><td>%s</td><td class="code">%s<button class="copy" data-c="%s">copy</button></td><td>%s</td><td>%s<div class="mut small">%s</div></td><td>%s</td><td>%s</td><td class="num" data-v="%s">%s</td><td class="num" data-v="%s">%s</td><td class="num" data-v="%s">%s</td><td class="small">%s</td></tr>' % (
                fam_of(m), m['status'], m['evidence'], m['difficulty'], E(' '.join(m.get('tags', []))), E(text[:3000]), m['index'], self.murl(m['index']), m['index'], pic, E(m['machine']), E(m['machine']),
                self.fchip(m), E(m['class'][:110]), E(m['zoology_sub'][:90]) if False else '', self.sides(m), self.status_chip(m) + self.ev_chip(m), m['difficulty'], self.dbar(m['difficulty']),
                m.get('p_halt') if m.get('p_halt') is not None else '', ('%.4g' % m['p_halt']) if m.get('p_halt') is not None else '–', m['ran_steps'], fmt_steps(m['ran_steps']), ' '.join('<span title="%s">%s</span>' % ({'N': 'notes', 'P': 'proof', 'C': 'checker'}[x], x) for x in fl))
        table = '''<div class="bar"><input id="q" type="search" placeholder="Filter: machine code, class, tag, text…"><select id="ffam"><option value="">All families</option>%s</select><select id="fst"><option value="">All statuses</option>%s</select><select id="fev"><option value="">All evidence</option>%s</select><select id="fd"><option value="">Any difficulty</option>%s</select></div>
<details><summary class="small mut" style="cursor:pointer">Filter by tag (%d)</summary><div class="bar">%s</div></details><div class="mut small" id="mcount"></div>
<div class="tw"><table id="mtable" class="sortable"><thead><tr><th>#</th><th>shape</th><th>machine</th><th>family</th><th>class</th><th>sides L / R</th><th>status</th><th>difficulty</th><th>p(halt)</th><th>steps verified</th><th title="N notes, P proof, C checker">files</th></tr></thead><tbody>%s</tbody></table></div>''' % (
            opt(sorted({fam_of(m) for m in ms}, key=lambda c: self.fams[c]['color']), lambda c: '%s · %s' % (c, self.fams[c]['name'])), opt(sorted({m['status'] for m in ms}), lambda s: c[s].title()), opt([k for k in LADDER if any(m['evidence'] == k for m in ms)]),
            opt(sorted({round(m['difficulty']) for m in ms}), lambda d: 'difficulty ≈ %s' % d), len(tags), tagc, rows)
        table = table.replace('<td></td><td class="small">', '<td></td><td class="small">')
        body = '''<h1>%s</h1><p class="lede">%s</p><div class="note">%s</div>%s
<div class="cols" style="grid-template-columns:minmax(0,1fr) minmax(0,1fr)"><div><h2 style="margin-top:.4em">Evidence ladder</h2><p class="mut small">How far each machine's analysis has got. Hover for the definitions.</p>%s</div>
<div><h2 style="margin-top:.4em">Difficulty and p(halt)</h2><p class="mut small">Each point is a machine, coloured by zoology family. Difficulty measures what a proof still needs; p(halt) is a judgement.</p>%s</div></div>
<h2>Zoology at a glance</h2><div class="grid">%s</div><p><a href="zoology/index.html">Full zoology: side profiles, measurements, record regularity, tag index, picture gallery →</a></p>
<div class="cols" style="grid-template-columns:minmax(0,1fr) minmax(0,1fr)"><div><h2>Recently touched machines</h2><ul class="small">%s</ul></div><div><h2>Changelog</h2><ul class="small">%s</ul><p class="small"><a href="reference/CHANGELOG.html">Full changelog →</a></p></div></div>
<h2 id="machines">Machines</h2>%s''' % (E(self.cfg['title']), E(self.cfg['tagline']), E(self.cfg['caveat']), stats, self.ladder_chart(), self.scatter(), fam_cards, rec or '<li class="mut">no git history available</li>', ch, table)
        self.page('index.html', self.cfg['title'], body, 0, 'home')
        self.idx('index.html', 'Overview', 'page', 'overview machines holdouts table', self.cfg['tagline'])

    # ------------------------------------------------------------ machine pages
    def tt(self, machine):
        rows = machine.split('_'); K = len(rows[0]) // 3
        h = '<div class="tt" style="grid-template-columns:repeat(%d,auto)"><div class="h"></div>%s' % (K + 1, ''.join('<div class="h">%d</div>' % k for k in range(K)))
        for s, r in enumerate(rows):
            h += '<div class="h">%s</div>' % chr(65 + s)
            for k in range(K): e = r[3 * k:3 * k + 3]; h += '<div%s>%s</div>' % (' class="halt"' if e == '---' else '', E(e))
        return h + '</div>'
    def claims(self, m):
        cl = m['claims']; box = lambda cls, t, items: '<div class="card cl-%s"><h4>%s</h4>%s</div>' % (cls, t, ('<ul>%s</ul>' % ''.join('<li>%s</li>' % self.renderer('../').inline(x) for x in items)) if items else '<p class="mut small">none recorded</p>')
        return '<div class="tcols">%s%s%s</div>' % (box('proven', 'Proven', cl['proven']), box('computed', 'Established by computation', cl['computed']), box('open', 'Open / not established', cl['open']))
    def zoo_card(self, m):
        f = self.fams[fam_of(m)]; rows = [('Family', '%s · %s%s' % (fam_of(m), E(f['name']), ' <span class="chip">automatic, not yet curated</span>' if is_auto(m) else '')), ('Coarse label', E('%s: %s (%s)' % (m['zoology'], m['zoology_sub'], m['zoology_confidence'])))]
        if m.get('zoo_sideL'): rows.append(('Sides (left / right)', '%s, fitted width exponent %s' % (self.sides(m), m.get('zoo_width_exp'))))
        if m.get('zoo_qp_left'): rows.append(('Exact quasi-polynomial record times', 'left: %s · right: %s' % (E(m['zoo_qp_left']), E(m['zoo_qp_right']))))
        if m.get('zoo_records'): rows.append(('Records at horizon', '%s left / %s right, at %s steps' % (m['zoo_records'][0], m['zoo_records'][1], fmt_steps(m['zoo_horizon']) if m.get('zoo_horizon') else '?')))
        for k, lab in (('zoo_regularity', 'Record regularity'), ('zoo_measured', 'Measured'), ('zoo_proof_direction', 'Proof direction'), ('zoo_reason', 'Why this family')):
            if m.get(k): rows.append((lab, E(m[k])))
        for x in m.get('zoo_flags') or []: rows.append(('Flag', E(x)))
        rows.append(('Growth law', E(m['growth_law'])))
        return '<dl class="dl">%s</dl>' % ''.join('<dt>%s</dt><dd>%s</dd>' % r for r in rows)
    def difficulty_card(self, m):
        comp = ''.join('<span>%s</span><span class="tr"><i style="width:%d%%"></i></span><b>%d</b>' % (lab, 25 * m[k], m[k]) for k, lab in (('d_abstraction', 'Abstraction'), ('d_hierarchy', 'Hierarchy'), ('d_law', 'Law gap'), ('d_arithmetic', 'Arithmetic'), ('d_chaos', 'Chaos')))
        return '<p><b>Difficulty %.1f / 10</b> (range %.1f–%.1f) · P(resolve with this toolkit) ≈ %s · effort: %s</p><div class="comp">%s</div><dl class="dl"><dt>Route</dt><dd>%s</dd><dt>Nearest analogue</dt><dd>%s</dd></dl>' % (
            m['difficulty'], m['dlo'], m['dhi'], m['p_resolve'], E(m['effort']), comp, E(m['difficulty_route']), E(m['difficulty_analogue']))
    def build_machine(self, m):
        n = m['index']; root = '../'; rr = self.renderer(root); st = m.get('_st'); sec = []; toc = []
        def add(i, t, h): sec.append('<section id="%s"><h2>%s<a class="anc" href="#%s">#</a></h2>%s</section>' % (i, t, i, h)); toc.append((i, t))
        add('overview', 'Overview', '<div class="doc prose" style="padding-top:14px"><p><b>%s</b></p><p>%s</p></div><h3>Transition table</h3>%s<p class="mut small">Rows are states, columns the symbol read; each cell is write, move, next state. Halt cell%s highlighted: %s.</p>' % (
            E(m['class']), rr.inline(m['summary']), self.tt(m['machine']), 's' if len(m['halt_cells']) > 1 else '', ', '.join(m['halt_cells'])))
        if st: add('pictures', 'Space-time pictures', '<div class="pics"><figure><img src="%sassets/st/%s" alt="first 700 steps"><figcaption>Every step of the first %d steps, one row per step; the tape runs left to right.</figcaption></figure><figure><img src="%sassets/st/%s" alt="snapshots at geometric times"><figcaption>%d snapshots at geometrically spaced times from step 1 to %s%s. Blank = dark, symbols 1–5 = blue, orange, green, pink, yellow. Simulated by the plain stepper; width %d at the end.</figcaption></figure></div>' % (
            root, st['early'], min(spacetime.EARLY, st['steps']), root, st['long'], spacetime.LONG_ROWS, '{:,}'.format(st['steps']), ' (the machine halts there)' if st['halted'] else '', st['width']))
        add('claims', 'Claims', self.claims(m) + ('<h3>Next steps</h3><ul>%s</ul>' % ''.join('<li>%s</li>' % rr.inline(x) for x in m['next_steps']) if m['next_steps'] else ''))
        add('zoology', 'Zoology', self.zoo_card(m)); add('difficulty', 'Difficulty and p(halt)', self.difficulty_card(m) + ('<p><b>p(halt) ≈ %s</b> (judgement, see <a href="%sreference/DIFFICULTY.html">conventions</a>)</p>' % (m['p_halt'], root) if m.get('p_halt') is not None else ''))
        if m.get('horizon_log'): add('horizon', 'Horizon log', '<ul>%s</ul>' % ''.join('<li><b>%s</b> · %s steps<br><span class="small">%s</span></li>' % (E(h['date']), fmt_steps(h['steps']), rr.inline(h['note'])) for h in m['horizon_log']))
        for key, i, t, empty in (('_notes', 'notes', 'Notes', 'No <code>notes.md</code> yet: the record above (summary, claims, zoology) is the whole written analysis so far.'), ('_proof', 'proof', 'Proof', None)):
            if m[key]:
                body, _ = self.md(m[key], root, base=3); extra = ''
                if i == 'proof' and m['_check']: extra = '<p class="small">Checker: <a href="%s"><code>machines/%06d/proof/check.py</code></a> · run <code>python3 -m bb verify %d</code></p>' % (self.gh('machines/%06d/proof/check.py' % n), n, n)
                add(i, t, '<div class="doc prose">%s</div>%s' % (body, extra))
            elif empty and i == 'notes': add(i, t, '<p class="mut">%s</p>' % empty)
        for fn, text in m['_extra']:
            body, _ = self.md(text, root, base=3, skip_h1=True); add('analysis-' + re.sub(r'\W+', '-', fn[:-3]), 'More analysis: ' + h1(text, fn), '<div class="doc prose">%s</div><p class="small">Source: <a href="%s"><code>machines/%06d/analysis/%s</code></a></p>' % (body, self.gh('machines/%06d/analysis/%s' % (n, fn)), n, fn))
        files = [p for p in ('machines/%06d/meta.json' % n, 'machines/%06d/notes.md' % n, 'machines/%06d/proof/proof.md' % n, 'machines/%06d/proof/check.py' % n) if os.path.exists(os.path.join(ROOT, p))]
        add('files', 'Source files', '<ul>%s</ul><p class="small">Last change in git: %s</p>' % (''.join('<li><a href="%s"><code>%s</code></a></li>' % (self.gh(p), p) for p in files), E(' · '.join(m['_upd']) if m['_upd'] and m['_upd'][0] else 'n/a')))
        prev = self.by.get(max([i for i in self.by if i < n], default=None)); nxt = self.by.get(min([i for i in self.by if i > n], default=None))
        same = [x for x in self.ms if fam_of(x) == fam_of(m) and x['index'] != n]
        head = '<div class="crumbs"><a href="%sindex.html">Overview</a> › <a href="%szoology/%s.html">%s</a> › #%d</div><h1>Machine #%d</h1><div>%s%s%s<span class="chip">difficulty %.1f</span>%s</div><p class="mono" style="word-break:break-all">%s <button class="copy" data-c="%s">copy</button></p>' % (
            root, root, fam_of(m), E(self.fams[fam_of(m)]['name']), n, n, self.status_chip(m), self.fchip(m, root), self.ev_chip(m), m['difficulty'], '<span class="chip">p(halt) %s</span>' % m['p_halt'] if m.get('p_halt') is not None else '', E(m['machine']), E(m['machine']))
        pn = '<div class="pn"><span>%s</span><span>%s</span></div>' % ('<a href="%s">← #%d</a>' % (self.murl(prev['index'], '') .replace('machine/', ''), prev['index']) if prev else '', '<a href="%d.html">#%d →</a>' % (nxt['index'], nxt['index']) if nxt else '')
        fam = ('<h3>Same family (%s)</h3><p>%s</p>' % (fam_of(m), ' '.join('<a class="chip" href="%d.html">#%d</a>' % (x['index'], x['index']) for x in same))) if same else ''
        tochtml = '<nav class="toc">%s</nav>' % ''.join('<a href="#%s">%s</a>' % (i, E(t)) for i, t in toc)
        self.page('machine/%d.html' % n, '#%d %s' % (n, m['class'][:60]), head + '<div class="cols"><div>%s%s%s</div>%s</div>' % (''.join(sec), fam, pn, tochtml), 1, 'mach', desc=m['summary'][:200])
        self.idx('machine/%d.html' % n, '#%d %s' % (n, m['class'][:80]), 'machine · ' + fam_of(m), ' '.join([m['machine'], m['class'], m['summary'], m['growth_law'], ' '.join(m['claims']['proven'] + m['claims']['computed'] + m['claims']['open']), m['_notes'] or '', m['_proof'] or '', ' '.join(t for _, t in m['_extra'])]), m['summary'])

    # ------------------------------------------------------------ zoology
    def member_table(self, mem, root):
        r = ''.join('<tr><td data-v="%d"><a href="%s"><b>#%d</b></a></td><td>%s</td><td>%s</td><td>%s</td><td class="num" data-v="%s">%s</td><td>%s</td></tr>' % (
            m['index'], self.murl(m['index'], root), m['index'], '<img class="thumb" loading="lazy" src="%sassets/st/%s" alt="">' % (root, m['_st']['long']) if m.get('_st') else '', E(m['class'][:130]), self.sides(m), m['difficulty'], m['difficulty'], self.status_chip(m) + self.ev_chip(m)) for m in mem)
        return '<div class="tw"><table class="sortable"><thead><tr><th>#</th><th>shape</th><th>class</th><th>sides</th><th>difficulty</th><th>status</th></tr></thead><tbody>%s</tbody></table></div>' % r
    def build_zoology(self):
        ms = self.ms; root = '../'
        for code, f in self.fams.items():
            mem = [m for m in ms if fam_of(m) == code]
            if not mem and code != 'UNK': pass
            if not mem: continue
            desc, _ = self.md(read_zoo(code), root, base=2, skip_h1=False)
            flags = [(m['index'], x) for m in mem for x in (m.get('zoo_flags') or [])]
            body = '<div class="crumbs"><a href="index.html">Zoology</a> › %s</div><h1><span class="chip fam" style="--fc:var(--f%d)">%s</span> %s</h1><p class="lede">%s</p><p class="small mut">Coarse group: %s · Busy-beaver wiki family: %s · %d machine%s</p><div class="doc prose">%s</div><h2>Members</h2>%s' % (
                code, f['color'], code, E(f['name']), E(f['short'].replace('`', '')), E(f['group']), E(f['wiki']), len(mem), '' if len(mem) == 1 else 's', desc, self.member_table(mem, root))
            body += '<h2>Gallery</h2><div class="gal">%s</div>' % ''.join('<a href="%s">%s<b>#%d</b></a>' % (self.murl(m['index'], root), '<img loading="lazy" src="../assets/st/%s" alt="">' % m['_st']['long'] if m.get('_st') else '', m['index']) for m in mem)
            if flags: body += '<h2>Caveats recorded on members</h2><ul class="small">%s</ul>' % ''.join('<li><a href="%s">#%d</a> %s</li>' % (self.murl(i, root), i, E(x)) for i, x in flags)
            dirs = sorted({(m.get('zoo_proof_direction') or '') for m in mem} - {''})
            if dirs: body += '<h2>Proof direction used for this family</h2><p class="prose">%s</p>' % E(dirs[0])
            self.page('zoology/%s.html' % code, '%s · %s' % (code, f['name']), body, 1, 'zoo', desc=f['short'])
            self.idx('zoology/%s.html' % code, '%s · %s' % (code, f['name']), 'zoology family', read_zoo(code) + ' ' + f['short'], f['short'])
        # index
        def regclass(m):
            a, b = m.get('zoo_qp_left'), m.get('zoo_qp_right')
            if not a: return 'not measured'
            ex = [x.startswith('exact') for x in (a, b)]; return 'exact both sides' if all(ex) else 'exact one side' if any(ex) else 'no law found' if 'none' in (a, b) else 'too few records'
        classes = ['exact both sides', 'exact one side', 'no law found', 'too few records', 'not measured']
        reg = '<div class="tw"><table><thead><tr><th>family</th>%s</tr></thead><tbody>%s</tbody></table></div>' % (''.join('<th>%s</th>' % c for c in classes), ''.join('<tr><td><a href="%s.html"><b>%s</b></a> %s</td>%s</tr>' % (
            c, c, E(self.fams[c]['name']), ''.join('<td class="num">%s</td>' % (sum(1 for m in ms if fam_of(m) == c and regclass(m) == k) or '·') for k in classes)) for c in sorted({fam_of(m) for m in ms}, key=lambda c: self.fams[c]['color']))) 
        meas = ''.join('<tr><td data-v="%d"><a href="%s"><b>#%d</b></a></td><td>%s</td><td>%s</td><td>%s</td><td class="num">%s</td><td class="small">%s</td><td class="small">%s</td><td class="num" data-v="%s">%s</td></tr>' % (
            m['index'], self.murl(m['index'], root), m['index'], self.fchip(m, '').replace('href="zoology/','href="'), E(m['zoology']), self.sides(m), m.get('zoo_width_exp', '–'), E(m.get('zoo_qp_left', '–')), E(m.get('zoo_qp_right', '–')),
            (m.get('zoo_horizon') or 0), fmt_steps(m['zoo_horizon']) if m.get('zoo_horizon') else '–') for m in ms)
        groups = {}; used = {t for m in ms for t in m.get('tags', [])}; gmap = {t: g for g, ts in self.cfg['tag_groups'].items() for t in ts}
        for t in sorted(used): groups.setdefault(gmap.get(t, 'Other'), []).append(t)
        tagh = ''.join('<h3>%s</h3><p>%s</p>' % (E(g), ' '.join('<a class="chip" href="../index.html#tag=%s" title="%s">%s <span class="mut">%d</span></a>' % (E(t), E(', '.join('#%d' % m['index'] for m in ms if t in m.get('tags', []))), E(t), sum(1 for m in ms if t in m.get('tags', []))) for t in ts)) for g, ts in sorted(groups.items(), key=lambda kv: (kv[0] == 'Other', kv[0])))
        fam_cards = ''.join('<a class="card fcard" style="--fc:var(--f%d)" href="%s.html"><span class="n">%d</span><h3>%s · %s</h3><div class="mut small">%s</div><div class="small" style="margin-top:6px">%s</div></a>' % (
            f['color'], c, sum(1 for m in ms if fam_of(m) == c), c, E(f['name']), E(f['short'].replace('`', '')), ' '.join('#%d' % m['index'] for m in ms if fam_of(m) == c)) for c, f in sorted(self.fams.items(), key=lambda kv: kv[1]['color']) if any(fam_of(m) == c for m in ms))
        gallery = ''.join('<h3 style="color:var(--f%d)">%s · %s</h3><div class="gal">%s</div>' % (f['color'], c, E(f['name']), ''.join('<a href="%s">%s<b>#%d</b> <span class="mut">%s</span></a>' % (self.murl(m['index'], root), '<img loading="lazy" src="../assets/st/%s" alt="">' % m['_st']['long'] if m.get('_st') else '', m['index'], self.sides(m)) for m in ms if fam_of(m) == c))
                          for c, f in sorted(self.fams.items(), key=lambda kv: kv[1]['color']) if any(fam_of(m) == c for m in ms))
        reports = ''.join('<li><a href="../reference/%s.html">%s</a>: %s</li>' % (k, E(k.replace('_', ' ').title()), E(REPORT_BLURB[k])) for k in ('ZOOLOGY_FINDINGS', 'PROOF_DIRECTIONS') if k in self.refs)
        body = '''<h1>Zoology</h1><p class="lede">How the analysed machines are classified, what was measured to justify each label, and what each class implies for a proof.</p>
<div class="doc prose" style="padding-top:12px"><p>Every machine is described on four layers, so there are many categories and none is a guess made from a name:</p><ol>
<li><b>Coarse label</b> (Counter, Bouncer, Collatz-like, Sporadic) kept from the original catalogue.</li>
<li><b>Fine family</b> (%d codes below), curated per machine with a stored reason. A machine whose family was only assigned mechanically carries a dashed chip and the word <i>automatic</i> until someone curates it.</li>
<li><b>Side profile</b>: how the left and right edges grow, fitted from fastsim at up to 3×10<sup>9</sup> steps: log (frozen/counter), ∛t, √t, or other.</li>
<li><b>Record regularity</b>: an exact integer test whether the record times are a quasi-polynomial (degree ≤ 4, period ≤ 24). This separates machines that share an exponent (the proven cubic bouncers from the irregular cubic ones).</li></ol>
<p>All four are observations at a finite horizon, never proofs: <a href="../machine/28.html">#28</a> is a proven tower whose width exponent still reads 0.5 at 10<sup>13</sup> steps. They are written by <code>python3 -m bb stage zoo N</code> and the families are defined in <code>data/zoology/</code>, so the page is regenerated with every new machine.</p></div>
<h2>Families</h2><div class="grid">%s</div>
<h2>Side-profile map</h2><p class="mut small">Each number is a machine, coloured by family; position is its (left, right) growth class.</p>%s%s
<h2>Record regularity by family</h2><p class="mut small">'Too few records' means the test could not run (log-width counters have only tens of records, so the quasi-polynomial test is the wrong tool for them).</p>%s
<h2>Measurements</h2><div class="tw"><table class="sortable"><thead><tr><th>#</th><th>family</th><th>coarse</th><th>sides L / R</th><th>width exp.</th><th>qp left</th><th>qp right</th><th>horizon</th></tr></thead><tbody>%s</tbody></table></div>
<h2>Tag index</h2><p class="mut small">Click a tag to filter the machine table.</p>%s
<h2>Gallery: what the families look like</h2><p class="mut small">Snapshots at geometrically spaced times, 1 to 120,000 steps; time runs downwards, so the outline is the growth law and the fill is the structure.</p>%s
<h2>Reports</h2><ul>%s</ul>''' % (sum(1 for c in self.fams if c != 'UNK'), fam_cards, self.side_matrix(), self.legend(), reg, meas, tagh, gallery, reports)
        self.page('zoology/index.html', 'Zoology', body, 1, 'zoo', desc='Families, side profiles and record regularity of the analysed machines')
        self.idx('zoology/index.html', 'Zoology', 'page', 'zoology families side profile record regularity tags gallery', 'Families and measurements')

    # ------------------------------------------------------------ reference
    def build_reference(self):
        self.refs = {}
        for p in sorted(glob.glob(os.path.join(ROOT, 'docs', '*.md'))) + sorted(glob.glob(os.path.join(ROOT, 'archive', '*.md'))):
            rel = os.path.relpath(p, ROOT); key = os.path.splitext(os.path.basename(p))[0]; text = open(p, encoding='utf-8').read()
            self.refs[key] = dict(rel=rel, text=text, title=h1(text, key), arch=rel.startswith('archive'))
        for key, d in self.refs.items():
            r = self.renderer('../'); body = r.render(d['text'], base_level=2, skip_h1=True)
            toc = '<nav class="toc">%s</nav>' % ''.join('<a class="l%d" href="#%s">%s</a>' % (h, i, E(t)) for h, i, t in r.toc if h <= 3)
            banner = '<div class="note">Archived report: kept for history and not updated by the pipeline. Statements may be superseded by the current records.</div>' if d['arch'] else ''
            self.page('reference/%s.html' % key, d['title'], '<div class="crumbs"><a href="index.html">Reference</a> › %s</div><h1>%s</h1>%s<div class="cols"><div class="doc prose">%s</div>%s</div><p class="small">Source: <a href="%s"><code>%s</code></a></p>' % (E(key), E(d['title']), banner, body, toc, self.gh(d['rel']), d['rel']), 1, 'ref')
            self.idx('reference/%s.html' % key, d['title'], 'reference', d['text'], DOC_BLURB.get(key) or REPORT_BLURB.get(key, ''))
        li = lambda ks: ''.join('<li><a href="%s.html"><b>%s</b></a><br><span class="mut small">%s</span></li>' % (k, E(self.refs[k]['title']), E(DOC_BLURB.get(k) or REPORT_BLURB.get(k, ''))) for k in ks)
        live = [k for k, d in self.refs.items() if not d['arch']]; arch = [k for k, d in self.refs.items() if d['arch']]
        add = '''<h2>Adding to this site</h2><div class="doc prose"><p>The site is generated; nothing is edited here. After a session, the usual deliverables rebuild it:</p><ul>
<li>a new machine: <code>python3 -m bb add N</code> (builds the site); the machine page, tables, charts and search entries appear.</li>
<li>notes and proofs: edit <code>machines/NNNNNN/notes.md</code> and <code>proof/proof.md</code>.</li>
<li>a further analysis of an existing machine that deserves its own page section: add <code>machines/NNNNNN/analysis/NAME.md</code> (its first <code># </code> line is the title).</li>
<li>zoology: <code>python3 -m bb stage zoo N</code> records the measurements; curate with <code>python3 -m bb cat set N zoo_family_code=XX</code>. Family definitions: <code>data/zoology/</code>.</li>
<li>preview locally: <code>make site</code> then open <code>generated/site/index.html</code>. On every push to the default branch, GitHub Actions rebuilds and publishes it.</li></ul></div>'''
        self.page('reference/index.html', 'Reference', '<h1>Reference</h1><p class="lede">Method, pipeline and the written reports behind the labels.</p><h2>Living documents</h2><ul class="grid" style="list-style:none;padding:0">%s</ul><h2>Archived reports</h2><ul class="grid" style="list-style:none;padding:0">%s</ul>%s' % (li(live), li(arch), add), 1, 'ref')

    # ------------------------------------------------------------ build and check
    def pictures(self):
        d = os.path.join(self.out, 'assets', 'st')
        for m in self.ms:
            try: m['_st'] = spacetime.render(m['index'], m['machine'], d)
            except Exception as e: m['_st'] = None; self.errors.append('space-time picture of #%d failed: %r' % (m['index'], e))
    def check_links(self):
        for path, h in self.pages.items():
            base = os.path.dirname(path)
            for u in re.findall(r'(?:href|src)="([^"#?]+)(?:#([^"]*))?[^"]*"', h) and [(a, b) for a, b in re.findall(r'(?:href|src)="([^"#]*)(?:#([^"]*))?"', h)]:
                href, frag = u
                if not href or re.match(r'(https?:|mailto:|data:)', href): continue
                tgt = os.path.normpath(os.path.join(base, href)); full = os.path.join(self.out, tgt)
                if tgt not in self.pages and not os.path.exists(full): self.errors.append('%s: broken link %s' % (path, href))
                elif frag and tgt in self.pages and ('id="%s"' % frag) not in self.pages[tgt] and not frag.startswith(('tag=', 'fam=', 'st=', 'ev=')): self.errors.append('%s: missing anchor %s#%s' % (path, tgt, frag))
    def build(self):
        shutil.rmtree(self.out, ignore_errors=True) if False else None
        os.makedirs(os.path.join(self.out, 'assets'), exist_ok=True)
        self.pictures(); self.build_reference(); [self.build_machine(m) for m in self.ms]; self.build_zoology(); self.build_home()
        self.pages['404.html'] = self.pages['index.html']
        for f in ('style.css', 'app.js'): shutil.copy(os.path.join(ASSETS, f), os.path.join(self.out, 'assets', f))
        self.check_links()
        for path, h in self.pages.items():
            p = os.path.join(self.out, path); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(h)
        json.dump(self.search, open(os.path.join(self.out, 'search-index.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        os.makedirs(os.path.join(self.out, 'data'), exist_ok=True)
        json.dump([{k: v for k, v in m.items() if not k.startswith('_')} for m in self.ms], open(os.path.join(self.out, 'data', 'records.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        open(os.path.join(self.out, '.nojekyll'), 'w').close()
        return self.errors

def read_zoo(code): return open(os.path.join(ROOT, 'data', 'zoology', code + '.md'), encoding='utf-8').read()

def build(out, strict=False):
    s = Site(out); errs = s.build()
    print('site: %d machines, %d pages -> %s/index.html%s' % (len(s.ms), len(s.pages), out, ('  (%d problem(s))' % len(errs)) if errs else ''))
    for e in errs[:30]: print('  SITE', e)
    if errs and strict: sys.exit(1)
    return errs

if __name__ == '__main__':
    a = sys.argv[1:]; out = os.path.join(ROOT, 'generated', 'site')
    if '--out' in a: out = a[a.index('--out') + 1]
    build(out, '--strict' in a)
