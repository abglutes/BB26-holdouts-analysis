"""Stage decode: read the tape at every k-th record as numbers and fit them (the cheapest high-yield step: #36 was 5^(2j) W(3^j-4)).

  python3 -m bb stage decode N [--side left|right] [--every 2] [--first 4] [--count 14] [--steps 3e9] [--secs 120]

For each chosen record: tape at the record time (fastsim --at --dense) -> strip blanks -> split into (constant run c^k) + tail.  The tail is read as a number in every
plausible way (single symbols or 2-symbol pairs, each assignment of the two values to bits, MSB-first and LSB-first).  Each reading's sequence over the records is fitted with
exact rationals (bb/fit.py): arithmetic, affine v'=a*v+c (=> A*a^j+C), 2nd-order recurrences, perfect power plus an offset (3^j-4).  Output: work/NNNNNN/decode.json.
Also prints the run length and the tail length per record (their growth tells you the tower structure) - a leftover that does not decode is the lead for hand analysis."""
import argparse, json, os
from bb.core import *
from bb.proof import parse_records
from bb.fit import fit_sequence, growth_ratios

NAME = 'decode'; COST = 2
HELP = 'bb stage decode N [--side left|right] [--every 2]  - tape at records as numbers: constant run + decoded tail, fitted against 3^j, 2^j, Fibonacci, v\'=a*v+c'

def snapshots(M, times, secs):
    out = fastsim(['--at', ','.join(str(t) for t in times), '--dense', '-n', str(max(times)), '-t', str(secs)], M, timeout=float(secs) * 3 + 60)
    snaps = []; cur = None
    for l in out.splitlines():
        if l.startswith('at '):
            m = re.match(r'at (\d+) state=(\w) pos=(-?\d+)', l); cur = dict(t=int(m.group(1)), state=m.group(2), pos=int(m.group(3)))
        elif l.startswith('dense ') and cur is not None:
            _, lo, hi, w = l.split(); cur.update(lo=int(lo), hi=int(hi), word=w); snaps.append(cur); cur = None
    return snaps

def split_word(word):
    """blank-stripped word -> (run symbol, run length, tail).  The run is the longest constant prefix after the leading blank(s)."""
    w = word.strip('0')
    if not w: return ('', 0, '')
    k = len(w) - len(w.lstrip(w[0]))
    return (w[0], k, w[k:])

def readings(tail):
    """all plausible integer readings of a tail word -> {name: int}"""
    out = {}; t = tail.strip('0')
    if not t: return out
    syms = sorted(set(t))
    if len(syms) <= 2:
        for hi in syms:                                   # symbol `hi` is bit 1, the other (or blank) bit 0
            bits = ''.join('1' if c == hi else '0' for c in t)
            out['single:%s=1 LSB-first' % hi] = int(bits[::-1], 2); out['single:%s=1 MSB-first' % hi] = int(bits, 2)
    t2 = t + '0' * (len(t) % 2); ps = [t2[i:i+2] for i in range(0, len(t2), 2)]; pv = sorted(set(ps))
    if 1 <= len(pv) <= 2 and len(t) >= 4:
        for hi in pv:
            if hi == '00' and len(pv) == 2: continue
            bits = ''.join('1' if p == hi else '0' for p in ps)
            out['pairs:%s=1 LSB-first' % hi] = int(bits[::-1], 2); out['pairs:%s=1 MSB-first' % hi] = int(bits, 2)
    return out

def analyse(rows):
    """rows: list of dicts with 'run','runlen','tail' -> {'run_len':fit, 'readings':{name:{'values','fits'}}}"""
    res = {'runlen_fit': fit_sequence([r['runlen'] for r in rows]), 'taillen': [len(r['tail']) for r in rows], 'readings': {}}
    names = None
    for r in rows:
        rd = readings(r['tail']); names = set(rd) if names is None else names & set(rd)
    for nm in sorted(names or []):
        vals = [readings(r['tail'])[nm] for r in rows]; res['readings'][nm] = {'values': vals, 'fits': fit_sequence(vals)}
    return res

def run(argv):
    ap = argparse.ArgumentParser(prog='decode'); ap.add_argument('n', type=int); ap.add_argument('--side', default='left'); ap.add_argument('--every', type=int, default=2)
    ap.add_argument('--first', type=int, default=4); ap.add_argument('--count', type=int, default=14); ap.add_argument('--steps', default='3e9'); ap.add_argument('--secs', default='120'); a = ap.parse_args(argv)
    M = machine_for(a.n); ensure_fastsim()
    L, R = parse_records(fastsim(['-n', a.steps, '-t', a.secs, '--records', '400'], M)); recs = L if a.side == 'left' else R
    sel = [recs[i] for i in range(a.first - 1, len(recs), a.every)][:a.count]
    if len(sel) < 5: print('only %d records in the budget; raise --steps' % len(sel)); return 1
    snaps = snapshots(M, [t for _, t in sel], a.secs); rows = []
    for (p, t), s in zip(sel, snaps):
        w = s['word'] if a.side == 'left' else s['word'][::-1]       # left records: read away from the head
        c, k, tail = split_word(w)
        rows.append(dict(record=p, t=t, state=s['state'], run=c, runlen=k, tail=tail))
        print('rec %5d t=%-14d %s head=%s  run %s^%d  tail(%d)=%s' % (p, t, a.side[0].upper(), s['state'], c or '-', k, len(tail), tail if len(tail) <= 60 else tail[:57] + '...'))
    res = analyse(rows); res['rows'] = rows
    ts = [r['t'] for r in rows]; res['time_ratios'] = growth_ratios(ts)
    print('record time ratios (per %d records): %s' % (a.every, ', '.join('%.3f' % x for x in res['time_ratios'][:8])))
    print('run length fit: ' + '; '.join(res['runlen_fit'])); print('tail length: %s' % res['taillen'])
    if not res['readings']: print('no reading common to all tails (tails use >2 symbols or change shape): decode by hand; see the tails above')
    for nm, d in res['readings'].items():
        print('reading %-28s values %s' % (nm, d['values'][:6]))
        for f in d['fits']: print('     fit: ' + f)
    wd = os.path.join(ROOT, 'work', '%06d' % a.n); os.makedirs(wd, exist_ok=True); json.dump(res, open(os.path.join(wd, 'decode.json'), 'w'), indent=1, default=str)
    return 0
