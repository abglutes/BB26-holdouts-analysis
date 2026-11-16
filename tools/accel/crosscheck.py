#!/usr/bin/env python3
"""crosscheck.py -- independent exactness check: run an accelerator (hl / msim variants / cas) to some budget, take its EXACT step count T,
tape (RLE), state and head position, then run fastsim to exactly T steps and compare tape+state+pos.  (fastsim is itself validated vs naive.)
usage: crosscheck.py [--machines 1,2,..|all] [--budgets 1e7,1e9] [--tools hl3,msim] [--fs-secs 60]"""
import subprocess, sys, os, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); FS = os.path.join(HERE, '..', 'fastsim', 'fastsim')
sys.path.insert(0, HERE); from rulejump import parse_tape, norm, TapeTooBig
def trim(runs):
    r = [x for x in norm(runs)]
    while r and r[0][0] == 0: r.pop(0)
    while r and r[-1][0] == 0: r.pop()
    return r
def parse_rle(out):
    m = re.search(r'RLEBEGIN state=(\w) pos=(-?\d+) steps=(\d+)\n(.*?)\nRLEEND over=(\d)', out, re.S)
    if not m: return None
    runs = [tuple(map(int, t.split(':'))) for t in m.group(4).split() if ':' in t]
    return m.group(1), int(m.group(2)), int(m.group(3)), trim(runs), m.group(5) == '1'
TOOLS = {'hl3': lambda m, b: [HERE+'/hl', '-n', str(b), '-t', '30', '--leaf', '3', '--rle', m],
         'hl5': lambda m, b: [HERE+'/hl', '-n', str(b), '-t', '30', '--leaf', '5', '--rle', m],
         'msim': lambda m, b: [HERE+'/msim', '--auto', '5', '-n', str(b), '-t', '30', '--rle', m],
         'msim1': lambda m, b: [HERE+'/msim', '--k', '1', '-n', str(b), '-t', '30', '--rle', m],
         'msim4': lambda m, b: [HERE+'/msim', '--k', '4', '--off', '3', '-n', str(b), '-t', '30', '--rle', m]}
def check(num, m, tool, b, fs_secs):
    p = subprocess.run(TOOLS[tool](m, b), capture_output=True, text=True, timeout=200)
    r = parse_rle(p.stdout)
    if r is None: return 'skip(no-rle:%s)' % (p.stdout.strip().splitlines()[0][:20] if p.stdout.strip() else 'empty')
    st, pos, T, runs, over = r
    if pos == -999999: return 'skip(leafcap)'
    if over: return 'skip(tape-too-big)'
    q = subprocess.run([FS, '-n', str(T), '-t', str(fs_secs), '--dump', '--dense', m], capture_output=True, text=True, timeout=fs_secs*3+60).stdout
    sm = re.search(r'steps=(\d+)', q); fs_steps = int(sm.group(1)) if sm else -1
    if fs_steps != T: return f'skip(fastsim-too-slow T={T:.3g})'
    pm = re.search(r'pos=(-?\d+)', q); fst = re.search(r'state=(\w)', q)
    dl = [l for l in q.splitlines() if l.startswith('dense ')]
    if not dl or len(dl[0].split()) < 4: return 'skip(no-dense)'
    s = dl[0].split()[3]; fr = []
    for ch in s:
        v = int(ch)
        if fr and fr[-1][0] == v: fr[-1] = (v, fr[-1][1] + 1)
        else: fr.append((v, 1))
    ok = fst.group(1) == st and int(pm.group(1)) == pos and trim(fr) == runs
    return ('OK' if ok else f'MISMATCH tool={st},{pos} fs={fst.group(1)},{pm.group(1)} runs_equal={trim(fr)==runs}') + f' T={T:.3g}'
if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda k, d: a[a.index(k)+1] if k in a else d
    ms = [l.split() for l in open(HERE+'/machines_undecided.txt')]
    sel = opt('--machines', 'all'); 
    if sel != 'all': s = set(map(int, sel.split(','))); ms = [x for x in ms if int(x[0]) in s]
    budgets = [float(x) for x in opt('--budgets', '1e7,1e9').split(',')]; tools = opt('--tools', 'hl3,msim').split(','); fss = float(opt('--fs-secs', '40'))
    nok = nbad = nskip = 0
    for num, m in ms:
        for tool in tools:
            for b in budgets:
                r = check(num, m, tool, int(b), fss)
                if '-v' in a: print(f'#{num} {tool} n={b:.0e}: {r}', flush=True)
                if r.startswith('OK'): nok += 1
                elif r.startswith('skip'): nskip += 1
                else: nbad += 1; print(f'#{num} {tool} n={b:.0e}: {r}', flush=True)
    print(f'crosscheck: OK={nok} MISMATCH={nbad} skipped={nskip}'); sys.exit(1 if nbad else 0)
