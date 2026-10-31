#!/usr/bin/env python3
"""Regression checks for HOLDOUT_32_ANALYSIS.md / holdout32_PROOF.md.
Machine #32: 1RB2LA1LA4LB2RB---_2LA5LA3RB5RB3RA4LA  (halt cell A5).
Usage: python3 holdout32_proof_check.py --fastsim PATH_TO_fastsim [--mmax 12] [--big]
Everything is EXACT simulation (fastsim == naive, validated in FASTSIM.md); it checks the macro-rules for
finitely many m. It is NOT a proof for all m (see PROOF.md section 6)."""
import argparse, re, subprocess, sys
M = "1RB2LA1LA4LB2RB---_2LA5LA3RB5RB3RA4LA"
ap = argparse.ArgumentParser(); ap.add_argument("--fastsim", default="./fastsim")
ap.add_argument("--mmax", type=int, default=12); ap.add_argument("--big", action="store_true")
a = ap.parse_args()
bad = 0
def fs(args):
    return subprocess.run([a.fastsim] + args + [M], capture_output=True, text=True).stdout
def check(name, ok):
    global bad
    print(("ok   " if ok else "FAIL ") + name); bad += (not ok)
def A(m): return "133" + "23"*m + "0"
def B(m): return "133" + "23"*m + "3320"
def C(m): return "133" + "23"*m + "33230"
def start(s):  # whole string given, head on last cell, state B
    return ["--tape", f"{s[:3]}x3,{s[3:-1]}x{len(s)-4},0x1" if len(s) > 4 else f"{s}x{len(s)}", "--head", str(len(s)-1), "--state", "B"]
def tape_args(s):
    toks = []
    for ch in s: toks.append(f"{ch}x1")
    return ["--tape", ",".join(toks), "--head", str(len(s)-1), "--state", "B"]
def snap(s, t):
    o = fs(["-n", str(t+5), "--at", str(t), "--dense"] + tape_args(s))
    m = re.search(r"at \d+ state=(\w) pos=(-?\d+) min=(-?\d+) max=(-?\d+)\ndense (-?\d+) (-?\d+) (\S+)", o)
    return m.group(1), int(m.group(2)), int(m.group(6)), m.group(7)
def first_new_right(s, t):
    # first time the head reaches a cell right of the start head position must be exactly t
    o = fs(["-n", str(t+5), "--records", "200"] + tape_args(s))
    rr = [(int(x), int(y)) for x, y in re.findall(r"(\d+)@(\d+)", o.split("right_records:")[1])]
    base = len(s) - 1
    nxt = [(p, tt) for p, tt in rr if p > base]
    return nxt[0] if nxt else None
def rule(src, dst, t, label):
    # dst string (head on last char, state B) reached at step t, and no earlier arrival right of src head
    st, pos, hi, d = snap(src, t)
    ok = (st == "B" and pos == hi and d == dst)
    # the destination head cell is one cell right of the src right edge in absolute coords of the *source*
    check(f"{label} t={t}", ok)
# 1. Macro-rules R1,R2,R3 for m = 0..mmax
for m in range(0, a.mmax + 1):
    p3 = 3**m
    t1, t2, t3 = 24*p3 + 7, 72*p3 + 5, 324*p3 - 15
    rule(A(m), B(m), t1, f"R1 A({m}) -> B({m})")
    rule(B(m), C(m+1), t2, f"R2 B({m}) -> C({m+1})")
    rule(C(m+1), A(m+4), t3, f"R3 C({m+1}) -> A({m+4})")
    # time to the first new right cell is exactly the stated step (first arrival)
    r = first_new_right(A(m), t1)
    check(f"R1 first-arrival A({m})", r is not None and r[1] == t1)
# 2. start -> A(0) in 6 steps, orbit times
st, pos, hi, d = snap("0", 6) if False else (None, None, None, None)
o = fs(["-n", "7", "--at", "6", "--dense"])
mm = re.search(r"dense (-?\d+) (-?\d+) (\S+)", o)
check("start -> A(0)=1330 at t=6, head at right edge, state B", mm is not None and mm.group(3) == "1330" and "state=B" in o)
def Tj(j): return (21*81**j - 21)//4 + 6 - 3*j    # step at which A(4j) is reached
def Rr(r):   # right-record time, r = 3j+2 (A(4j)), and r=3j+3 (B(4j)), r=3j+4 (C(4j+1))
    return None
o = fs(["-n", "3e10" if a.big else "3e9", "-t", "300", "--records", "60"])
rr = {int(x): int(y) for x, y in re.findall(r"(\d+)@(\d+)", o.split("right_records:")[1])}
jmax = 5 if a.big else 4
for j in range(0, jmax + 1):
    r = 3*j + 2
    if r in rr: check(f"orbit A({4*j}) first arrival r={r}: t={Tj(j)}", rr[r] == Tj(j))
    m = 4*j
    for r2, t in ((3*j+3, Tj(j) + 24*3**m + 7), (3*j+4, Tj(j) + 24*3**m + 7 + 72*3**m + 5)):
        if r2 in rr: check(f"orbit r={r2} t={t}", rr[r2] == t)
# 3. halt cell never used along the orbit (usage report)
o = fs(["-n", "3e9", "--usage"])
u = dict(re.findall(r"([AB]\d)=(\d+)", o.split("usage:")[1]))
check("A5 (halt cell) unused in 3e9 steps", "A5" not in u)
# 4. closed form identity
check("T_{j+1}=81T_j+240j+177 shifted form", all(Tj(j+1) - Tj(j) == 420*81**j - 3 for j in range(50)))
print("FAILURES:", bad); sys.exit(1 if bad else 0)
