#!/usr/bin/env python3
"""bb.core - shared helpers for BB(2,6) holdout work: machine parsing, list lookup, fastsim access, Result, plug-in discovery, Checker.

Import:  from bb.core import *   (run scripts from the repo root, or add the repo root to sys.path)
Machine format: rows separated by '_', each row = 3 chars per symbol WRITE,DIR,NEXT ('---' = halt), e.g. 1RB3RB0LB4RA3LA4LA_2LA---4RB3RB5LB5RA
"""
import os, re, subprocess, json

import importlib, pkgutil, dataclasses

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LIST = os.path.join(ROOT, 'data', 'lists', 'holdouts_1-5000_and_77045.txt')
FASTSIM_DIR = os.path.join(ROOT, 'tools', 'fastsim')
FASTSIM = os.path.join(FASTSIM_DIR, 'fastsim')
MACHINES_JSON = os.path.join(ROOT, 'data', 'machines.json')
MACHINE_DIR = os.path.join(ROOT, 'machines')

def machine_dir(n, create=False):
    d = os.path.join(MACHINE_DIR, '%06d' % n)
    if create: os.makedirs(d, exist_ok=True)
    return d

def parse(machine):
    """-> (table, nstates, nsyms); table[(state, sym)] = (write, +1/-1, next) or None for halt."""
    rows = machine.split('_'); tab = {}
    for s, r in enumerate(rows):
        for c in range(len(r) // 3):
            e = r[3*c:3*c+3]
            tab[(s, c)] = None if e == '---' else (int(e[0]), 1 if e[1] == 'R' else -1, ord(e[2]) - 65)
    return tab, len(rows), len(rows[0]) // 3

def cell_name(s, c): return chr(65 + s) + str(c)

def halt_cells(machine):
    tab, S, K = parse(machine)
    return [cell_name(s, c) for (s, c), v in sorted(tab.items()) if v is None]

def load_list():
    """-> {line_number: machine}.  Lines 1..5000 are positional; the last entry is line 77045 (see list header)."""
    out = {}; n = 0; special = None
    for l in open(LIST):
        l = l.strip()
        if l.startswith('# --- line '):
            special = int(re.search(r'line (\d+)', l).group(1)); continue
        if not l or l.startswith('#'): continue
        if special: out[special] = l; special = None
        else: n += 1; out[n] = l
    return out

def machine_for(n):
    L = load_list()
    if n not in L: raise SystemExit('line %d is not in the stored excerpt (lines 1-5000 and 77045). Attach the full list for other lines.' % n)
    return L[n]

def ensure_fastsim():
    src = os.path.join(FASTSIM_DIR, 'fastsim.c')
    if not os.path.exists(FASTSIM) or os.path.getmtime(FASTSIM) < os.path.getmtime(src):
        subprocess.check_call(['gcc', '-O3', '-march=native', '-o', FASTSIM, src, '-lm'])
    return FASTSIM

def fastsim(args, machine=None, timeout=None):
    """Run fastsim and return stdout text.  Example: fastsim(['-n','1e9','--usage'], M)"""
    ensure_fastsim()
    cmd = [FASTSIM] + list(args) + ([machine] if machine else [])
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout).stdout

def summary(out):
    """Pull the headline fields from a fastsim run."""
    d = {}
    m = re.search(r'status=(\S+) steps=(\d+)(?: halt_read=(\w+))?', out)
    if m: d.update(status=m.group(1), steps=int(m.group(2)), halt_read=m.group(3))
    m = re.search(r'pos=(-?\d+) min=(-?\d+) max=(-?\d+) width=(\d+)', out)
    if m: d.update(pos=int(m.group(1)), min=int(m.group(2)), max=int(m.group(3)), width=int(m.group(4)))
    m = re.search(r'left_records=(\d+) right_records=(\d+)', out)
    if m: d.update(left_records=int(m.group(1)), right_records=int(m.group(2)))
    m = re.search(r'width_exponent=([\d.]+)', out)
    if m: d['width_exponent'] = float(m.group(1))
    m = re.search(r'usage: (.*)', out)
    if m: d['usage'] = {k: int(v) for k, v in re.findall(r'([A-H]\d)=(\d+)', m.group(1))}
    return d

def catalogue_record(n):
    for m in json.load(open(MACHINES_JSON)):
        if m['index'] == n: return m
    return None

class Checker:
    """Tiny PASS/FAIL collector for proof_check scripts:  c = Checker(); c.ok(cond, 'message'); sys.exit(c.summary())"""
    def __init__(self): self.fails = []
    def ok(self, cond, msg):
        print(('PASS  ' if cond else 'FAIL  ') + msg)
        if not cond: self.fails.append(msg)
        return cond
    def summary(self):
        print('\nALL CHECKS PASSED' if not self.fails else '\n%d CHECK(S) FAILED' % len(self.fails)); return 1 if self.fails else 0


# ------------------------------------------------------------------ plug-ins
@dataclasses.dataclass
class Result:
    """What a decider returns.  verdict: 'halts' | 'nonhalting' | 'unknown'.
    level: 'proven' (rigorous, complete) | 'proof-draft' | 'evidence' (never changes a status) .
    A decider may only claim 'proven' if its output is a complete certificate (an exact halt, a checked closed abstraction, ...)."""
    verdict: str = 'unknown'
    level: str = 'evidence'
    detail: str = ''
    data: dict = dataclasses.field(default_factory=dict)

def discover(kind):
    """kind = 'deciders' or 'stages': import every non-underscore module in bb/<kind>/ and return {NAME: module}, sorted by COST then NAME."""
    pkg = importlib.import_module('bb.' + kind); out = {}
    for m in pkgutil.iter_modules(pkg.__path__):
        if m.name.startswith('_'): continue
        mod = importlib.import_module('bb.%s.%s' % (kind, m.name)); out[mod.NAME] = mod
    return dict(sorted(out.items(), key=lambda kv: (getattr(kv[1], 'COST', 0), kv[0])))

def verify_spec():
    """data/verify.json: {"N": {"args": [...], "note": "..."}} - how to run each machine's machines/NNNNNN/check.py quickly."""
    p = os.path.join(ROOT, 'data', 'verify.json')
    return json.load(open(p)) if os.path.exists(p) else {}
