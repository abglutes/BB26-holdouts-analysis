#!/usr/bin/env python3
"""final_tapes.py CERTS.jsonl -- for every H certificate, replay it with verify_rulex and print the large tape
exponents of the halting configuration exactly (integer, or formula (c0 + sum c*base^E)/den, nested).
Output: id <tab> tower height <tab> exponent <tab> exponent ...   (side:symbol^exponent, only exponents >= 2^31)"""
import sys, json
sys.set_int_max_str_digits(0)
import verify_rulex as V

def show(e):
    if type(e) is not V.F:
        return str(e)
    s = str(e.c0)
    for (b, x), c in e.t.items():
        s += f' + {c}*{b}^({show(x)})'
    return f'({s})/{e.den}' if e.den != 1 else f'({s})'

def height(e):
    if type(e) is not V.F:
        return 0
    return 1 + max(height(x) for (b, x) in e.t)

for line in open(sys.argv[1]):
    c = json.loads(line)
    if c['status'] != 'H':
        continue
    ctx = V.Ctx(c)
    for r in c['rules']:
        V.prove(ctx, r)
    cf = V.start(c, ctx)
    ctx.replay(cf, c['top'], 1)
    big = [(x, s, e) for x in (0, 1) for s, e in cf.side[x] if type(e) is V.F or e >= 1 << 31]
    print(c['id'], max([height(e) for _, _, e in big], default=0),
          *[f"{'LR'[x]}:{s}^{show(e)}" for x, s, e in big], sep='\t', flush=True)
