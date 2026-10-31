#!/usr/bin/env python3
"""zoo_regularity.py FASTSIM machines.json OUT.json [-n 3e9] [-t 30] [-j 3]
Regularity test of record times: for each side, the smallest (degree d<=4, period p<=24) such that the (d+1)-th finite difference of every residue-class
subsequence t[r::p] vanishes after a burn-in of 8 terms (exact integer arithmetic).  Also tries exponential-type: linear recurrence of order <=4 with integer-ish
rational coefficients is NOT tested here.  Result 'none' means no quasi-polynomial of those sizes explains the records (irregular, or exponential/recurrent).
Quasi-polynomial record times are the signature of the proven bouncers (#24, #26, #29); chaotic/irregular machines should return none."""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
def recs(binp, mach, n, t, nrec=2000):
    out = subprocess.run([binp, "-n", str(int(n)), "-t", str(t), "--records", str(nrec), mach], capture_output=True, text=True).stdout
    L = R = []
    for line in out.splitlines():
        if line.startswith("left_records:"): L = [int(b) for a, b in re.findall(r"(-?\d+)@(\d+)", line)]
        if line.startswith("right_records:"): R = [int(b) for a, b in re.findall(r"(-?\d+)@(\d+)", line)]
    return L, R
def diff(a, k):
    for _ in range(k): a = [y - x for x, y in zip(a, a[1:])]
    return a
def qp(ts, burn=8):
    n = len(ts)
    if n < 60: return None
    for tot in range(1, 5 * 24 + 1):          # increasing complexity: degree + period
        for d in range(0, 5):
            p = tot - d
            if p < 1 or p > 24 or n // p < d + 1 + burn + 6: continue
            ok = True
            for r in range(p):
                sub = ts[r::p][burn:]
                if any(v != 0 for v in diff(sub, d + 1)): ok = False; break
            if ok: return {"degree": d, "period": p, "terms": n}
    return "none"
def one(binp, m, n, t):
    L, R = recs(binp, m["machine"], n, t)
    return {"index": m["index"], "nL": len(L), "nR": len(R), "left": qp(L), "right": qp(R)}
if __name__ == "__main__":
    a = sys.argv[1:]; n, t, j = 3e9, 30, 3; pos = []
    i = 0
    while i < len(a):
        if a[i] == "-n": n = float(a[i + 1]); i += 2
        elif a[i] == "-t": t = float(a[i + 1]); i += 2
        elif a[i] == "-j": j = int(a[i + 1]); i += 2
        else: pos.append(a[i]); i += 1
    ms = json.load(open(pos[1]))
    with ThreadPoolExecutor(j) as ex: res = list(ex.map(lambda m: one(pos[0], m, n, t), ms))
    json.dump(res, open(pos[2], "w"), indent=1); print("wrote", pos[2])
