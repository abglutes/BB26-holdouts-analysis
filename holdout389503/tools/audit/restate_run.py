#!/usr/bin/env python3
"""Fixed-cap re-run of the block-macro stages for the pipeline restatement. usage: restate_run.py WORKDIR REPO/holdout389503
Stages per machine, stopping at the first decision: k=3 (2e7 iterations), k=4 (3e7), k=6 (2.2e8; skipped where G3 already ran it).
Proven non-halters run only the stages at which restate/static_flags says an N proof is possible.
Set P (previously decided) then set Q (holdouts), blocks of 10,000. Resumable; checkpoints are pushed per block."""
import sys, os, gzip, subprocess, time, shutil
W, R = sys.argv[1:3]
os.makedirs(W, exist_ok=True); C = os.path.join(R, 'restate')
BBX = '/home/claude/bbx/bbx'
def say(*a): print(time.strftime('%F %T'), *a, flush=True)
def gz(p, t):
    with open(p, 'wb') as f, gzip.GzipFile(fileobj=f, mode='wb', mtime=0) as g: g.write(t.encode())
rd = lambda p: [int(x) for x in gzip.open(p, 'rt').read().split()]
LIST = os.path.join(W, 'list.txt')
if not os.path.exists(LIST): shutil.copyfileobj(gzip.open(os.path.join(R, 'lists/holdout_389503.txt.gz'), 'rb'), open(LIST, 'wb'))
FM = os.path.join(W, 'fm')
if not os.path.exists(FM):
    subprocess.run(['g++', '-O3', '-march=native', '-DLANES=2', '-I' + os.path.join(R, 'tools/bbx'), os.path.join(R, 'tools/audit/fastmacro_k.cpp'), '-o', FM], check=True)
dec = {}
for l in list(open(os.path.join(R, 'lists/decided_cumulative.tsv')))[1:]:
    p = l.rstrip('\n').split('\t'); dec[int(p[0])] = p
flags = {int(x[0]): dict(zip((3, 4, 6), map(int, x[1:]))) for x in (l.split() for l in list(gzip.open(os.path.join(C, 'static_flags.tsv.gz'), 'rt'))[1:])}
g3 = set(rd(os.path.join(R, 'sweeps/history/G3_k6_2p2e8/ids_covered.txt.gz')))
STAGES = ((3, '2e7'), (4, '3e7'), (6, '2.2e8'))
def needs(i, k):
    d = dec.get(i)
    if d is None: return not (k == 6 and i in g3)
    if d[1] == 'N': return flags[i][k] != 0
    return True
def parse(f):
    if not os.path.exists(f): return
    for l in open(f):
        x = l.rstrip('\n').split('\t')
        if x[-1] == '$': yield x
kv = lambda x: dict(t.split('=', 1) for t in x[4].split() if '=' in t)
def two(cmd_for_part):
    ps = [subprocess.Popen(cmd_for_part(p), stderr=subprocess.DEVNULL) for p in (0, 1)]
    for p in ps: assert p.wait() == 0, p.args
def block(name, ids):
    out = os.path.join(C, name + '.tsv.gz')
    if os.path.exists(out): return
    B = os.path.join(W, name); os.makedirs(B, exist_ok=True)
    left = list(ids); rows = []; found = []
    for k, cap in STAGES:
        run = [i for i in left if needs(i, k)]
        f = os.path.join(B, f'k{k}.ids')
        if not os.path.exists(f): open(f, 'w').write(''.join(f'{i}\n' for i in run))
        for attempt in range(4):
            two(lambda p: [FM, f'--k={k}', f'--cap={cap}', '--list=' + LIST, '--ids=' + f, f'--out={B}/k{k}_p{p}.tsv', f'--part={p}', '--nparts=2'])
            res = {int(x[0]): x for p in (0, 1) for x in parse(f'{B}/k{k}_p{p}.tsv')}
            if all(i in res for i in run): break
        assert all(i in res for i in run), (name, k, 'incomplete')
        for i in run:
            x = res[i]; rows.append('\t'.join([str(k)] + x[:5]))
            if x[1] in 'HN':
                d = dec.get(i)
                if d is None: found.append((k, cap, x))
                elif d[1] != x[1] or (x[1] == 'H' and (d[3] != x[2] or d[4] != kv(x)['u'])): raise SystemExit(f'CONTRADICTION {x} vs {d}')
        done = {i for i in run if res[i][1] in 'HN'}
        left = [i for i in left if i not in done]
    # confirm every newly found halt / proof in a second configuration
    ver = {}
    for j, cfg in enumerate(('macro --k=6 --off=2 --ms=3e9 --tms=40000', 'macro --k=6 --off=4 --ms=4e9 --tms=60000', 'macro --k=4 --off=1 --ms=6e9 --tms=90000',
                             'macro --k=6 --off=3 --ms=4e9 --tms=200000', 'macro --k=3 --off=1 --ms=6e9 --tms=90000', 'hash --base=2 --nodes=8e6 --tms=60000')):
        need = [x for _, _, x in found if int(x[0]) not in ver]
        if not need: break
        open(f'{B}/need.ids', 'w').write(''.join(x[0] + '\n' for x in need))
        subprocess.run([BBX] + cfg.split() + ['--list=' + LIST, f'--ids={B}/need.ids', f'--out={B}/v{j}.tsv'], stderr=subprocess.DEVNULL, check=True)
        for v in parse(f'{B}/v{j}.tsv'):
            for x in need:
                if v[0] == x[0] and v[1] == x[1] and (x[1] == 'N' or (v[2] == x[2] and kv(v)['u'] == kv(x)['u'])): ver[int(x[0])] = cfg
    for k, cap, x in found:
        say('NEW', name, k, x[0], x[1], x[2], 'verified' if int(x[0]) in ver else 'UNVERIFIED')
    if found: gz(os.path.join(C, name + '.verify.tsv.gz'), ''.join(f'{x[0]}\t{x[1]}\t{x[2]}\t{ver.get(int(x[0]), "UNVERIFIED")}\n' for _, _, x in found))
    gz(out, '\n'.join(rows) + '\n')
    push(f'restate checkpoint {name}: {len(ids)} machines re-run, {len(found)} new decisions (totals unchanged until complete)')
    say('DONE', name, len(ids), 'new', len(found))
def push(msg):
    top = os.path.join(R, '..')
    t = os.environ.get('TRAILER', '')
    try:
        subprocess.run(['git', 'add', 'holdout389503/restate', 'holdout389503/tools/audit'], cwd=top, check=True)
        subprocess.run(['git', 'commit', '-qm', msg + '\n\n' + t], cwd=top, check=True)
        subprocess.run(['git', '-c', 'push.negotiate=true', 'push', '-q', 'origin', 'main'], cwd=top, check=True, timeout=300, capture_output=True)
    except Exception as e: say('WARNING push', e)
for setname in ('P', 'Q'):
    order = rd(os.path.join(C, f'order_{setname}.ids.gz'))
    for n in range(0, len(order), 10000): block(f'{setname}{n//10000:02d}', order[n:n + 10000])
say('ALL DONE')
