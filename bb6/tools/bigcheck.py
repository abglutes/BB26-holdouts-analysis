#!/usr/bin/env python3
"""bigcheck.py -- large-step exactness cross-check: run msim/hl to a budget with --rle (tape+state+head at its exact step T), then fastsim to exactly T and compare tape, state, head."""
import subprocess, re, sys, os
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import sweep
def trim(runs):
    r = []
    for s, n in runs:
        if r and r[-1][0] == s: r[-1][1] += n
        else: r.append([s, n])
    while r and r[0][0] == 0: r.pop(0)
    while r and r[-1][0] == 0: r.pop()
    return r
def rle(out):
    m = re.search(r'RLEBEGIN state=(\w) pos=(-?\d+) steps=(\d+)\n(.*?)\nRLEEND over=(\d)', out, re.S)
    if not m or m.group(5) == '1': return None
    return m.group(1), int(m.group(2)), int(m.group(3)), trim([list(map(int, t.split(':'))) for t in m.group(4).split() if ':' in t])
ok = bad = skip = 0
for line, B in [(int(a.split(':')[0]), a.split(':')[1]) for a in sys.argv[2:]]:
    m = sweep.M[line][1]
    cmd = {'msim': [H + '/msim', '--auto', '8', '-n', B, '-t', '60', '--rle', m], 'hl': [H + '/hl', '-n', B, '-t', '60', '--leaf', '4', '--rle', m]}[sys.argv[1]]
    r = rle(subprocess.run(cmd, capture_output=True, text=True).stdout)
    if not r: print(line, 'skip (no rle)'); skip += 1; continue
    st, pos, T, runs = r
    q = subprocess.run([H + '/fastsim', '-n', str(T), '-t', '90', '--dense', m], capture_output=True, text=True).stdout
    sm = re.search(r'steps=(\d+)', q)
    if not sm or int(sm.group(1)) != T: print(line, f'skip (fastsim did not reach T={T:.3g})'); skip += 1; continue
    d = [l for l in q.splitlines() if l.startswith('dense ')][0].split()
    s = d[3]; fr = []
    for ch in s:
        if fr and fr[-1][0] == int(ch): fr[-1][1] += 1
        else: fr.append([int(ch), 1])
    fr = trim(fr); fst = re.search(r'state=(\w)', q).group(1); fpos = int(re.search(r' pos=(-?\d+)', q).group(1))
    good = fr == runs and fst == st and fpos == pos
    print(line, f'T={T:.4g}', 'OK' if good else 'MISMATCH', flush=True); ok += good; bad += (not good)
print(sys.argv[1], 'ok', ok, 'mismatch', bad, 'skipped', skip)
