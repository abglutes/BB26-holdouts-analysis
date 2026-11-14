#!/usr/bin/env python3
"""bbfast.py -- front end for fastsim (exact accelerated TM simulator) for the BB(2,6) holdout workflow.

  bbfast.py run MACHINE [-n 1e12] [-t SECS] [--dump] [--usage] [--records N] [--checkpoints]
  bbfast.py triage LISTFILE A-B [-n 1e10] [-t 20] [--out triage.jsonl]   one JSON line per machine
  bbfast.py validate MACHINE... | -f LISTFILE [-n 3e6]   fast vs naive on exact fields (state,pos,steps,tape,usage,records)
  bbfast.py fuzz [-k COUNT] [--seed S]                   random machines + random initial tapes, fast vs naive
Simulation is never a proof: 'halt' is an exact step count, 'budget'/'timeout' proves nothing, and
'nonhalt_translated_cycler' is a proof only of that pattern (head runs through blank tape in a repeating state cycle).
"""
import argparse, json, os, random, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
BIN = os.path.join(HERE, "fastsim")

def ensure_built():
    src = os.path.join(HERE, "fastsim.c")
    if not os.path.exists(BIN) or os.path.getmtime(BIN) < os.path.getmtime(src):
        subprocess.check_call(["gcc", "-O3", "-march=native", "-o", BIN, src, "-lm"])

def sh(args, timeout=None):
    return subprocess.run([BIN] + args, capture_output=True, text=True, timeout=timeout).stdout

STRIP = re.compile(r" secs=[0-9.]+| blocks=\d+ ops=\d+ chains=\d+ chain_cells=\d+")
def exact(out):  # drop timing/engine-internal counters so fast and naive outputs are comparable
    return STRIP.sub("", out)

def compare(machine, n, extra=()):
    base = ["--no-detect", "-n", str(n), "--dense", "--usage", "--records", "3000", "--at", "777,5000,123456," + str(n)] + list(extra) + [machine]
    a = exact(sh(base)); b = exact(sh(["--naive"] + base))
    return a == b, a, b

def rand_machine(rng, S, K, halt_p):
    rows = []
    for s in range(S):
        row = ""
        for c in range(K):
            if rng.random() < halt_p: row += "---"
            else: row += str(rng.randrange(K)) + rng.choice("LR") + chr(65 + rng.randrange(S))
        rows.append(row)
    return "_".join(rows)

def rand_tape(rng, K):
    toks, total = [], 0
    for _ in range(rng.randrange(1, 4)):
        L = rng.randrange(1, 7); pat = "".join(str(rng.randrange(K)) for _ in range(L))
        n = rng.randrange(1, 60) if rng.random() < .5 else rng.randrange(1, 4) * L + rng.randrange(0, L)
        n = max(n, 1); toks.append("%sx%d" % (pat, n)); total += n
    return ",".join(toks), rng.randrange(total), total

def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("run"); r.add_argument("machine"); r.add_argument("rest", nargs=argparse.REMAINDER)
    t = sp.add_parser("triage"); t.add_argument("listfile"); t.add_argument("lines"); t.add_argument("-n", default="1e10"); t.add_argument("-t", default="20"); t.add_argument("--out")
    v = sp.add_parser("validate"); v.add_argument("machines", nargs="*"); v.add_argument("-f"); v.add_argument("-n", default="3e6"); v.add_argument("--engine", default="auto"); v.add_argument("--blk", default="0"); v.add_argument("--phase", default="-1"); v.add_argument("--hb", default="0")
    f = sp.add_parser("fuzz"); f.add_argument("-k", type=int, default=300); f.add_argument("--seed", type=int, default=1); f.add_argument("-n", default="200000"); f.add_argument("--engine", default="auto"); f.add_argument("--blk", default="0"); f.add_argument("--phase", default="-1"); f.add_argument("--hb", default="0"); f.add_argument("--switchy", action="store_true", help="force frequent block<->flat engine switches")
    a = ap.parse_args(); ensure_built()
    if a.cmd == "run":
        print(sh(a.rest + [a.machine]), end="")
    elif a.cmd == "triage":
        out = open(a.out, "w") if a.out else sys.stdout
        res = sh(["-f", a.listfile, "-l", a.lines, "-n", a.n, "-t", a.t, "--json"])
        counts = {}
        for line in res.splitlines():
            try: d = json.loads(line)
            except ValueError: continue
            counts[d["status"]] = counts.get(d["status"], 0) + 1; out.write(line + "\n")
            if d["status"] == "halt": print("HALT line", d["id"], d["machine"], "steps", d["steps"], file=sys.stderr)
        print("triage:", counts, file=sys.stderr)
    elif a.cmd == "validate":
        ms = list(a.machines)
        if a.f: ms += [l.strip() for l in open(a.f) if l.strip() and not l.startswith("#")]
        bad = 0
        for m in ms:
            ok, x, y = compare(m, a.n, ["--engine", a.engine, "--blk", a.blk, "--phase", a.phase, "--hb", a.hb])
            if not ok: bad += 1; print("DIFF", m)
        print("validated %d machines, %d mismatches" % (len(ms), bad)); sys.exit(1 if bad else 0)
    elif a.cmd == "fuzz":
        rng = random.Random(a.seed); bad = 0
        for i in range(a.k):
            S = rng.choice([2, 2, 3, 4]); K = rng.choice([2, 3, 4, 6]); m = rand_machine(rng, S, K, rng.choice([0, .03, .1]))
            extra = []
            if rng.random() < .7:
                spec, head, total = rand_tape(rng, K); extra = ["--tape", spec, "--head", str(head), "--state", chr(65 + rng.randrange(S))]
            sw = ["--flat-epoch", str(rng.choice([500, 3000, 20000])), "--probe-ops", str(rng.choice([30, 300, 3000])), "--raccel", str(rng.choice([1, 6, 1000]))] if a.engine == "auto" and a.switchy else []
            ok, x, y = compare(m, a.n, extra + ["--engine", a.engine, "--blk", a.blk, "--phase", a.phase, "--hb", a.hb] + sw)
            if not ok:
                bad += 1; print("DIFF", m, extra)
                if bad <= 3: print("fast:\n" + x[:600] + "\nnaive:\n" + y[:600])
        print("fuzz: %d cases, %d mismatches" % (a.k, bad)); sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
