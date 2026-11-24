#!/usr/bin/env python3
"""validate6.py -- exactness validation of every simulator on 6-state / 2-symbol machines.
  validate6.py fastsim  [--n 3e6] [--fuzz 300] [--seed 1] [--holdouts]   fastsim (all engines/params) vs fastsim --naive: state,pos,min,max,width,usage,records,dense tape
  validate6.py ckpt     [--n 2e8]  [--lines 1,2,3]                         checkpointed (segmented, forced restarts) run == uninterrupted run, exact fields
  validate6.py accel    [--n 2e6]  [--fuzz 100] [--holdouts]                hl / cas / msim (parameter variants) vs the naive stepper (tape+state+pos or fastsim at the tool's exact T)
Every mismatch is printed; exit status 1 if any."""
import subprocess, sys, os, re, random, json, tempfile, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
FS = HERE + '/fastsim'; HL = HERE + '/hl'; CAS = HERE + '/cas'; MS = HERE + '/msim'
LIST = ROOT + '/BB6_holdouts_608.txt'
def holdouts():
    return [(int(i + 1), l.split()[1], int(l.split()[0])) for i, l in enumerate(open(LIST)) if l.strip()]
def rand_machine(rng, S=6, K=2, pundef=0.04):
    sy = '01'; cells = []
    for s in range(S):
        row = ''
        for c in range(K):
            if (s, c) != (0, 0) and rng.random() < pundef: row += '---'
            else: row += rng.choice(sy[:K]) + rng.choice('LR') + 'ABCDEF'[rng.randrange(S)]
        cells.append(row)
    return '_'.join(cells)
STRIP = re.compile(r' secs=[0-9.]+| blocks=\d+ ops=\d+ chains=\d+ chain_cells=\d+')
def fs(args, timeout=120):
    return STRIP.sub('', subprocess.run([FS] + args, capture_output=True, text=True, timeout=timeout).stdout)
def fs_cmp(m, n, extra):
    base = ['-n', n, '--no-detect', '--usage', '--records', '30', '--dense']
    a = fs(base + ['--naive', m]); b = fs(base + extra + [m])
    a = re.sub(r' width_exponent=\S+( \(bounded\))?', '', a); b = re.sub(r' width_exponent=\S+( \(bounded\))?', '', b)
    return a == b, a, b
CONFIGS = [['--engine', 'auto'], ['--engine', 'block'], ['--engine', 'flat', '--blk', '8'], ['--engine', 'flat', '--blk', '4'], ['--engine', 'flat', '--blk', '2'],
           ['--engine', 'block', '--pd', '2'], ['--engine', 'block', '--pd', '8', '--thr', '1'], ['--engine', 'auto', '--thr', '4', '--pd', '4'], ['--no-accel']]
def job_fs(args):
    m, n, cfg = args
    ok, a, b = fs_cmp(m, n, cfg)
    return None if ok else (m, cfg, a[:300], b[:300])
def cmd_fastsim(argv):
    n = argv[argv.index('--n') + 1] if '--n' in argv else '3e6'; k = int(argv[argv.index('--fuzz') + 1]) if '--fuzz' in argv else 300
    seed = int(argv[argv.index('--seed') + 1]) if '--seed' in argv else 1; rng = random.Random(seed)
    ms = [rand_machine(rng) for _ in range(k)]
    if '--holdouts' in argv: ms += [m for _, m, _ in holdouts()]
    jobs = [(m, n, cfg) for m in ms for cfg in CONFIGS]; bad = []
    with cf.ThreadPoolExecutor(2) as ex:
        for r in ex.map(job_fs, jobs):
            if r: bad.append(r); print('MISMATCH', r, flush=True)
    print(f'fastsim: {len(ms)} machines x {len(CONFIGS)} configs = {len(jobs)} runs at n={n}: mismatches={len(bad)}')
    return len(bad)
def cmd_ckpt(argv):
    n = argv[argv.index('--n') + 1] if '--n' in argv else '2e8'
    hs = holdouts()
    sel = [int(x) for x in argv[argv.index('--lines') + 1].split(',')] if '--lines' in argv else [1, 2, 3, 10, 50, 100, 200, 300, 400, 500, 600]
    bad = 0; tmp = tempfile.mkdtemp()
    for ln in sel:
        m = hs[ln - 1][1]; f = f'{tmp}/c{ln}.ck'
        base = ['-n', n, '--no-detect', '--usage', '--records', '40', '--dense']
        ref = fs(base + [m])
        # segmented: tiny -t so every call is killed by time limit, restarts from the checkpoint; --save-every small
        for _ in range(3000):
            out = fs(base + ['--ckpt', f, '--save-every', '0.01', '-t', '0.03', m])
            if 'status=budget' in out or 'status=halt' in out: break
        seg = out
        sm = re.search(r'steps=(\d+)', ref).group(1)
        a = re.sub(r' width_exponent=\S+( \(bounded\))?', '', ref); b = re.sub(r' width_exponent=\S+( \(bounded\))?', '', seg)
        if a != b:
            bad += 1; print('CKPT MISMATCH line', ln, m, '\n ref', a[:400], '\n seg', b[:400])
        else: print(f'ckpt ok line {ln} steps={sm}')
    print('ckpt: mismatches =', bad); return bad
def naive_state(m, n):
    o = fs(['-n', str(int(n)), '--no-detect', '--naive', '--dense', m]); return o
def cmd_accel(argv):
    n = argv[argv.index('--n') + 1] if '--n' in argv else '2e6'; k = int(argv[argv.index('--fuzz') + 1]) if '--fuzz' in argv else 100
    rng = random.Random(7); ms = [rand_machine(rng) for _ in range(k)]
    if '--holdouts' in argv: ms += [m for _, m, _ in holdouts()][::int(argv[argv.index('--stride') + 1]) if '--stride' in argv else 1]
    env = dict(os.environ, CAS_CHECK='1'); bad = 0; tot = 0
    variants = [('hl3', [HL, '--check', '-t', '15', '-n', n, '--leaf', '3']), ('hl5', [HL, '--check', '-t', '15', '-n', n, '--leaf', '5']), ('hl6', [HL, '--check', '-t', '15', '-n', n, '--leaf', '6']),
                ('cas4', [CAS, '-t', '15', '--k', '4', '-n', n]), ('cas12', [CAS, '-t', '15', '--k', '12', '-n', n]), ('cas28', [CAS, '-t', '15', '--k', '28', '-n', n]),
                ('casL', [CAS, '-t', '15', '--levels', '3,8,16', '--promote', '4', '-n', n]), ('casA', [CAS, '-t', '15', '--kl', '3', '--kr', '14', '-n', n]),
                ('ms1', [MS, '-t', '15', '--k', '1', '--check', '-n', n]), ('ms3', [MS, '-t', '15', '--k', '3', '--off', '1', '--check', '-n', n]), ('ms6', [MS, '-t', '15', '--k', '6', '--off', '5', '--check', '-n', n]),
                ('ms10', [MS, '-t', '15', '--k', '10', '--off', '3', '--check', '-n', n]), ('ms6nc', [MS, '-t', '15', '--k', '6', '--off', '2', '--no-chain', '--check', '-n', n])]
    if '--new' in argv:
        HL2 = HERE + '/hl2'; CAS2 = HERE + '/cas2'
        variants = [('hl2-7', [HL2, '--check', '-t', '15', '-n', n, '--leaf', '7']), ('hl2-8', [HL2, '--check', '-t', '15', '-n', n, '--leaf', '8']), ('hl2-9', [HL2, '--check', '-t', '15', '-n', n, '--leaf', '9']),
                    ('cas2-20', [CAS2, '-t', '15', '--k', '20', '-n', n]), ('cas2-40', [CAS2, '-t', '15', '--k', '40', '-n', n]), ('cas2-60', [CAS2, '-t', '15', '--k', '60', '-n', n]), ('cas2-L', [CAS2, '-t', '15', '--levels', '5,20,45', '--promote', '4', '-n', n])]
    def one(a):
        m, (name, c) = a
        try: p = subprocess.run(c + [m], capture_output=True, text=True, env=env, timeout=90); o = p.stdout
        except subprocess.TimeoutExpired: return (m, name, 'nocheck')
        if 'CHECK OK' in o: return (m, name, 'ok')
        if 'CHECK MISMATCH' in o: return (m, name, 'MISMATCH ' + o[-200:])
        return (m, name, 'nocheck')       # halted early / too long / cycle statuses: no tape comparison produced
    from collections import Counter; cnt = Counter()
    with cf.ThreadPoolExecutor(2) as ex:
        for m, name, r in ex.map(one, [(m, v) for m in ms for v in variants]):
            cnt[(name, r.split()[0])] += 1
            if r.startswith('MISMATCH'): bad += 1; print('MISMATCH', name, m, r, flush=True)
    for name, _ in variants: print(f'  {name:6s} ok={cnt[(name,"ok")]:5d} nocheck={cnt[(name,"nocheck")]:5d} MISMATCH={cnt[(name,"MISMATCH")]}')
    print('accel:', len(ms), 'machines, mismatches =', bad); return bad
if __name__ == '__main__':
    cmd = {'fastsim': cmd_fastsim, 'ckpt': cmd_ckpt, 'accel': cmd_accel}.get(sys.argv[1] if len(sys.argv) > 1 else '')
    if not cmd: print(__doc__); sys.exit(0)
    sys.exit(1 if cmd(sys.argv[2:]) else 0)
