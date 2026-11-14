#!/usr/bin/env python3
"""smartsim.py -- portfolio front end for fastsim (exact accelerated BB(2,6) simulator).

What it adds on top of `fastsim` (all exact; nothing here is a proof):
  1. CLASSIFY   short probe -> bouncer-like (block engine skips many steps per operation) vs counter-like.
  2. ARM RACE   (opt-in; benchmarked: loses to plain auto) equal-wall-time slices of several engine configurations (auto, block with different chain
                thresholds / period caps, flat with the top block-size/phase candidates).  Successive halving:
                the best half continues with a longer slice, the winner runs the full budget.  Fastsim's own
                autotune is one of the arms, so the race can only lose the (small) slice cost.
  3. LEADS      sweep records (new-extreme runs) are compressed to run starts/lengths; a Berlekamp-Massey
                linear-recurrence fit (exact rationals) on the first 2/3 is checked on the last 1/3.  A fit that
                predicts the held-out sweeps exactly is reported as a LEAD ("verified-law", polynomial or
                exponential growth with the recurrence).  It is never a halt / non-halt verdict.
  4. REPORT     one JSON line per machine: status (exact), steps, engine arm, rate, class, leads.

usage:
  smartsim.py MACHINE [-n 1e11] [-t 60] [--race] [--no-leads]
  smartsim.py -f LISTFILE -l A-B [...]            machines on lines A..B (1-based, '#' ignored)
  smartsim.py --bench LISTFILE [-t 12 -n 6e9]       compare original auto vs smartsim on every line
"""
import argparse, json, os, subprocess, sys, time, re, math
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
BIN = os.path.join(HERE, "fastsim")


def ensure_built():
    src = os.path.join(HERE, "fastsim.c")
    if not os.path.exists(BIN) or os.path.getmtime(BIN) < os.path.getmtime(src):
        subprocess.check_call(["gcc", "-O3", "-march=native", "-o", BIN, src, "-lm"])


def fs(args, binp=None, timeout=None):
    r = subprocess.run([binp or BIN] + args, capture_output=True, text=True, timeout=timeout)
    return r.stdout


def fs_json(args, binp=None):
    out = fs(args + ["--json"], binp)
    for line in out.splitlines():
        if line.startswith("{"):
            return json.loads(line)
    return None


# ----------------------------------------------------------------------------------------- arms
ARMS = {
    "auto":      ["--engine", "auto"],                 # fastsim controller + autotune (block <-> flat, size x phase)
    "block":     ["--engine", "block"],
    "block_pd8": ["--engine", "block", "--pd", "8"],
    "block_t1":  ["--engine", "block", "--thr", "1"],
    "block_t4":  ["--engine", "block", "--thr", "4"],
    "flat8":     ["--engine", "flat", "--blk", "8", "--autotune", "0"],
    "flat4":     ["--engine", "flat", "--blk", "4", "--autotune", "0"],
}


def arm_run(machine, arm, secs, n="1e18", extra=None):
    t0 = time.time()
    d = fs_json(["--no-detect", "-n", n, "-t", str(secs)] + ARMS[arm] + (extra or []) + [machine])
    d["wall"] = time.time() - t0
    return d


def phase_arms(machine, secs):
    """flat8 with each phase for `secs` each (cheap: 8 short runs) -> best phase for the forced-flat arms."""
    best = None
    for ph in range(8):
        d = fs_json(["--no-detect", "-n", "1e18", "-t", str(secs), "--engine", "flat", "--blk", "8", "--phase", str(ph), machine])
        if d and (best is None or int(d["steps"]) > best[1]):
            best = (ph, int(d["steps"]))
    return best


# ----------------------------------------------------------------------------------------- classify
def classify(machine, probe_secs=1.0):
    d = fs_json(["--no-detect", "-n", "3e8", "-t", str(probe_secs), "--engine", "block", machine])
    if d is None:
        return {"class": "unknown"}
    steps = int(d["steps"]); ops = max(int(d.get("ops", 1)), 1)
    skip = steps / ops
    cls = "bouncer-like" if skip >= 6 else "counter-like"
    if d["status"] == "halt":
        cls = "halts"
    return {"class": cls, "skip_per_op": round(skip, 2), "width": d.get("width"), "exp": d.get("exp"), "status": d["status"], "steps": steps}


# ----------------------------------------------------------------------------------------- race
ARMS_BY_CLASS = {"bouncer-like": ("auto", "block", "block_pd8", "block_t1", "block_t4"), "counter-like": ("auto", "flat8", "flat4")}


def race(machine, secs=1.5, arms=("auto", "block", "block_pd8", "block_t1", "block_t4", "flat8", "flat4"), rounds=2):
    """Successive halving by steps reached in equal wall time.  Returns (winner, table, decided_result_or_None)."""
    alive = list(arms); table = []
    s = secs
    for r in range(rounds):
        res = []
        for a in alive:
            d = arm_run(machine, a, s)
            st = int(d["steps"]) if d else 0
            done = d is not None and d["status"] in ("halt", "budget")
            res.append((a, st, done, d))
            table.append({"round": r, "arm": a, "secs": s, "steps": st, "status": d["status"] if d else None})
            if d and d["status"] == "halt":
                return a, table, d       # decided exactly during the race
        res.sort(key=lambda x: -x[1])
        alive = [a for a, _, _, _ in res[: max(1, min(2, (len(res) + 1) // 2))]]
        s *= 2
        if len(alive) == 1: break
    return alive[0], table, None


# ----------------------------------------------------------------------------------------- leads
def parse_records(txt):
    out = {}
    for line in txt.splitlines():
        m = re.match(r"(left|right)_records:(.*)", line)
        if m:
            out[m.group(1)] = [(int(a), int(b)) for a, b in (tok.split("@") for tok in m.group(2).split())]
    return out


def sweeps(recs):
    """compress consecutive new-extreme cells (pos +-1, step +1) into runs -> (start_step, length)."""
    runs = []
    for i, (p, t) in enumerate(recs):
        if runs and abs(p - runs[-1][2]) == 1 and t == runs[-1][3] + 1:
            runs[-1][1] += 1; runs[-1][2] = p; runs[-1][3] = t
        else:
            runs.append([t, 1, p, t])
    return [(r[0], r[1]) for r in runs]


def berlekamp_massey(a):
    """shortest linear recurrence over Q for sequence a (list of Fraction); returns coefficient list c with
    a[k] = sum_{i=1..L} c[i-1] * a[k-i]."""
    C = [Fraction(1)]; B = [Fraction(1)]; L = 0; m = 1; b = Fraction(1)
    for n in range(len(a)):
        d = a[n] + sum(C[i] * a[n - i] for i in range(1, L + 1))
        if d == 0:
            m += 1
        elif 2 * L <= n:
            T = C[:]; coef = d / b
            C = C + [Fraction(0)] * (len(B) + m - len(C))
            for i, v in enumerate(B): C[i + m] -= coef * v
            L = n + 1 - L; B = T; b = d; m = 1
        else:
            coef = d / b
            C = C + [Fraction(0)] * (len(B) + m - len(C))
            for i, v in enumerate(B): C[i + m] -= coef * v
            m += 1
    return [-c for c in C[1:L + 1]]


def predict(a, c, n):
    a = list(a)
    for _ in range(n):
        a.append(sum(c[i] * a[-1 - i] for i in range(len(c))))
    return a


def fit_sequence(seq, name):
    """fit on the first 2/3, require exact prediction of the last 1/3; order must be <= 1/4 of the sequence."""
    n = len(seq)
    if n < 16: return None
    cut = (2 * n) // 3
    tr = [Fraction(x) for x in seq[:cut]]
    c = berlekamp_massey(tr)
    if not c or len(c) > cut // 2 - 1: return None
    pred = predict(tr, c, n - cut)
    if any(p != Fraction(x) for p, x in zip(pred[cut:], seq[cut:])): return None
    # growth class from the recurrence: characteristic poly x^L - sum c_i x^{L-i}; all-roots-1 <=> (x-1)^L
    L = len(c)
    far = predict([Fraction(x) for x in seq], c, 2000)       # extend the exact recurrence and look at the growth
    a1, a2 = far[n + 999], far[n + 1999]
    if a2 == a1: growth = "bounded/constant"
    elif a1 > 0 and a2 > 0:
        r = a2 / a1
        if r < 64: growth = "polynomial (degree ~%.1f)" % math.log2(float(r))
        else: growth = "exponential (~x%.3g per term)" % (float(a2 / a1) ** (1 / 1000.0))
    else: growth = "mixed"
    return {"seq": name, "order": L, "coeffs": [str(x) for x in c], "train": cut, "held_out_exact": n - cut, "growth": growth}


def leads(machine, steps_budget="3e8", secs=5, max_sweeps=120):
    out = fs(["--no-detect", "-n", steps_budget, "-t", str(secs), "--records", "20000", machine])
    recs = parse_records(out)
    found = []
    for side in ("left", "right"):
        sw = sweeps(recs.get(side, []))
        # drop the possibly truncated last run
        sw = sw[:-1][:max_sweeps]
        for nm, seq in (("start_step", [s for s, _ in sw]), ("length", [l for _, l in sw])):
            f = fit_sequence(seq, "%s.%s" % (side, nm))
            if f and not (f["order"] == 1 and f["coeffs"] == ["1"] and len(set(seq)) == 1):   # constant sequence = trivial
                f["sweeps"] = len(sw); found.append(f)
    return found


# ----------------------------------------------------------------------------------------- main
def analyse(machine, budget, secs, race_secs, do_race, want_leads):
    t0 = time.time()
    cls = classify(machine)
    rep = {"machine": machine, "class": cls}
    if cls.get("class") == "halts":
        rep.update(status="halt", steps=cls["steps"], arm="probe", wall=time.time() - t0)
        return rep
    arm, table = "auto", []
    if do_race:
        arm, table, dec = race(machine, max(0.2, min(race_secs, 0.015 * secs)), ARMS_BY_CLASS.get(cls.get("class"), ("auto",)))
        rep["race"] = table
        if dec is not None:
            rep.update(status="halt", steps=int(dec["steps"]), arm=arm, wall=time.time() - t0)
            return rep
    left = max(secs - (time.time() - t0), 1)
    d = arm_run(machine, arm, left, budget)
    rep.update(status=d["status"], steps=int(d["steps"]), arm=arm, width=d["width"], exp=d.get("exp"), bounded=d.get("bounded"), fast_secs=d["secs"],
               rate_Msteps_s=round(int(d["steps"]) / max(d["secs"], 1e-9) / 1e6, 1), wall=round(time.time() - t0, 2))
    if d["status"] == "nonhalt_translated_cycler":
        rep["note"] = "proof of that behaviour only (blank-tape translated cycle)"
    if want_leads and d["status"] in ("budget", "timeout"):
        rep["leads"] = leads(machine)
        if rep["leads"]: rep["leads_note"] = "LEADS ONLY: exact held-out recurrence fits on sweep records; not a halt/non-halt verdict"
    return rep


def read_list(path, lines):
    ms = [l.strip() for l in open(path) if l.strip() and not l.startswith("#")]
    a, b = (lines.split("-") + [lines])[:2] if lines else ("1", str(len(ms)))
    return [(i, ms[i - 1]) for i in range(int(a), int(b) + 1)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("machine", nargs="?")
    ap.add_argument("-f"); ap.add_argument("-l")
    ap.add_argument("-n", default="1e18"); ap.add_argument("-t", type=float, default=30)
    ap.add_argument("--race-secs", type=float, default=1.0); ap.add_argument("--race", action="store_true", help="opt-in arm race (measured to LOSE to plain auto, see FASTSIM.md)")
    ap.add_argument("--no-leads", action="store_true"); ap.add_argument("--bench")
    ap.add_argument("--orig", default=os.path.join(HERE, "fastsim_orig"))
    a = ap.parse_args(); ensure_built()
    if a.bench:
        rows = read_list(a.bench, a.l)
        for i, m in rows:
            o = fs_json(["--no-detect", "-n", "1e30", "-t", str(a.t), m], a.orig)
            n = fs_json(["--no-detect", "-n", "1e30", "-t", str(a.t), m])
            t0 = time.time(); s = analyse(m, "1e30", a.t, a.race_secs, a.race, False)
            lg = lambda x: math.log10(max(int(x), 1))
            print(json.dumps({"line": i, "class": s["class"].get("class"), "orig_log10": round(lg(o["steps"]), 2), "newauto_log10": round(lg(n["steps"]), 2),
                              "smart_log10": round(lg(s["steps"]), 2), "smart_arm": s["arm"], "smart_wall": s["wall"], "orig_status": o["status"], "smart_status": s["status"]}), flush=True)
        return
    todo = read_list(a.f, a.l) if a.f else [(0, a.machine)]
    for i, m in todo:
        r = analyse(m, a.n, a.t, a.race_secs, a.race, not a.no_leads); r["line"] = i
        print(json.dumps(r), flush=True)


if __name__ == "__main__":
    main()
