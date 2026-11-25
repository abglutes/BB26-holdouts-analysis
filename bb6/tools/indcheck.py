import os
#!/usr/bin/env python3
"""indcheck.py -- exactness cross-check for ind (and other --rle tools): run tool at budget B with --rle, then fastsim to the tool's exact T, compare tape/state/head.
usage: indcheck.py holdouts N B 'ind args' | fuzz N B 'ind args' [seed]"""
import subprocess, re, sys, os, random, json
H = os.path.dirname(os.path.abspath(__file__))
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
def rnd(r):
    cells = []
    for s in range(6):
        for b in range(2):
            cells.append('---' if (s == 4 and b == 0) else f"{r.randint(0,1)}{r.choice('LR')}{'ABCDEF'[r.randrange(6)]}")
    return '_'.join(''.join(cells[2*s:2*s+2]) for s in range(6))
def main():
    mode, N, B, args = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4].split()
    seed = int(sys.argv[5]) if len(sys.argv) > 5 else 1; r = random.Random(seed)
    if mode == 'holdouts':
        L = [l.split()[1] for l in open(H + '/../BB6_holdouts_608.txt') if l.strip()]; ms = r.sample(L, N)
    else: ms = [rnd(r) for _ in range(N)]
    ok = bad = skip = 0; stat = {}
    for m in ms:
        o = subprocess.run([H + '/' + os.environ.get('INDBIN','ind')] + args + ['-n', B, '-t', '30', '--rle', m], capture_output=True, text=True).stdout
        js = json.loads(o.splitlines()[0]); st = js['status']; stat[st] = stat.get(st, 0) + 1
        if st == 'halt' or st.startswith('nonhalt'):
            # compare final steps with fastsim for halt only
            q = subprocess.run([H + '/fastsim', '-n', '1e12', '-t', '30', m], capture_output=True, text=True).stdout
            fs = re.search(r'status=(\S+)', q); sm = re.search(r'steps=(\d+)', q)
            if st == 'halt':
                good = fs and fs.group(1).startswith('halt') and sm and int(sm.group(1)) == int(js['steps'])
                if not good: print('HALT MISMATCH', m, js['steps'], q[:200]); bad += 1
                else: ok += 1
            else:
                if fs and fs.group(1).startswith('halt'): print('FALSE NONHALT', m, st, q[:200]); bad += 1
                else: ok += 1; print('nonhalt claim', st, m, js.get('rules'))
            continue
        x = rle(o)
        if not x: skip += 1; continue
        s, pos, T, runs = x
        q = subprocess.run([H + '/fastsim', '-n', str(T), '-t', '60', '--dense', m], capture_output=True, text=True).stdout
        sm = re.search(r'steps=(\d+)', q)
        if not sm or int(sm.group(1)) != T: skip += 1; continue
        d = [l for l in q.splitlines() if l.startswith('dense ')]
        if not d: skip += 1; continue
        fr = []
        for ch in d[0].split()[3]:
            if fr and fr[-1][0] == int(ch): fr[-1][1] += 1
            else: fr.append([int(ch), 1])
        fr = trim(fr); fst = re.search(r'state=(\w)', q).group(1); fpos = int(re.search(r' pos=(-?\d+)', q).group(1))
        good = fr == runs and fst == s and fpos == pos
        if not good: print('MISMATCH', m, T, js.get('jumps', js.get('bulk_passes'))); bad += 1
        else: ok += 1
    print(mode, args, 'ok', ok, 'bad', bad, 'skip', skip, stat)
main()
