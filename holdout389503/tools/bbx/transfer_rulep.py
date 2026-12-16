#!/usr/bin/env python3
"""transfer_rulep.py -- certificate transfer (idea from inductive_all.py's transfer_affine).
A rulep certificate only reads some of the 12 instructions. Every machine that agrees on those instructions has the
same proof. For each verified certificate record the instructions the checker read, look up all still-undecided
machines that agree on them, and RE-VERIFY the certificate against each such machine's own code.
usage: transfer_rulep.py LIST CANDIDATE_IDS OUT.jsonl CERTS.jsonl [...]"""
import sys, json, collections
import verify_rulep as V

class Track(list):
    used = None
    def __getitem__(self, i):
        self.used.add(i); return super().__getitem__(i)

_init = V.Block.__init__
def used_instructions(cert):
    used = set()
    def init(self, code, k):
        _init(self, code, k); self.t = Track(self.t); self.t.used = used
    V.Block.__init__ = init
    try: V.verify(cert)
    finally: V.Block.__init__ = _init
    return tuple(sorted(used))

def key(code, used):
    a = code.replace('_', ''); return tuple(a[3*i:3*i+3] for i in used)

def main():
    lst, idf, out, certs = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
    M = [l.strip() for l in open(lst)]
    cand = [int(x) for x in open(idf).read().split()]
    bank = collections.defaultdict(dict)
    have = set()
    for f in certs:
        for line in open(f):
            c = json.loads(line); have.add(c['id'])
            u = used_instructions(c)
            if len(u) < 12: bank[u].setdefault(key(c['code'], u), c)
    found = 0
    with open(out, 'w') as o:
        for i in cand:
            if i in have: continue
            for u, look in bank.items():
                seed = look.get(key(M[i], u))
                if not seed: continue
                c = dict(seed, id=i, code=M[i], seed_id=seed['id'])
                try: V.verify(c)
                except V.Bad: continue
                o.write(json.dumps(c, separators=(',', ':')) + '\n'); found += 1; break
    sizes = collections.Counter(len(u) for u, d in bank.items() for _ in d)
    print(f'seeds by number of instructions read: {dict(sorted(sizes.items()))}; transferred decisions: {found}')

if __name__ == '__main__': main()
