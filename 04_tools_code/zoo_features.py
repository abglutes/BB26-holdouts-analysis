#!/usr/bin/env python3
"""zoo_features.py -- reproducible zoology features for a BB(2,6) holdout, computed with fastsim (exact).

  zoo_features.py FASTSIM_BINARY machine "1RB3RB..." [-n 3e9] [-t 30]            -> one JSON object on stdout
  zoo_features.py FASTSIM_BINARY batch machines.json OUT.json [-n 3e9] [-t 30] [-j 2] [--only 24,25,26]

The features are *observations at a finite horizon*.  They support (never prove) a zoology label.
Everything below is deterministic given the fastsim binary and the budget.

Features
  status/steps/width   fastsim status (halt / budget / timeout / nonhalt_translated_cycler) and the final extent
  expL, expR           fitted exponent of |left extent| and right extent against steps (last half of doubling stops)
  sideL, sideR         frozen/log (<0.15), cuberoot (0.28-0.40), sqrt (0.42-0.58), other
  exp_width            exponent of total width (fastsim's own checkpoint fit is also kept)
  time_vs_width        d in  steps ~ width^d  (1/exp_width)
  rec_*                record-time law from the first N records per side: 'poly' (steps ~ n^d, d fitted) or 'exp' (ratio per record)
                       chosen by the better R^2 of log t vs log n  /  log t vs n   over the last half of the list
  usage                number of transitions used, rare ones (< 1e-4 of steps), share of the two busiest, never-read cells
  blocks               number of periodic blocks of the final tape (structuredness; ~log width for pure bouncers)
"""
import json, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

def fit(xs, ys):
    n = len(xs)
    if n < 3: return None
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs); sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys)); syy = sum((y - my) ** 2 for y in ys)
    if sxx == 0 or syy == 0: return (0.0, my, 1.0 if syy == 0 else 0.0)
    b = sxy / sxx; a = my - b * mx
    return (b, a, (sxy * sxy) / (sxx * syy))

def side_label(e):
    if e is None: return "n/a"
    if e < 0.15: return "frozen/log"
    if 0.28 <= e <= 0.40: return "cuberoot"
    if 0.42 <= e <= 0.58: return "sqrt"
    if e > 0.85: return "linear"
    return "other(%.2f)" % e

def run_fastsim(binp, machine, n, t, nrec):
    ats = []
    k = 12
    while 2 ** k < n:
        ats.append(2 ** k); k += 1
    cmd = [binp, "-n", str(int(n)), "-t", str(t), "--usage", "--records", str(nrec), "--at", ",".join(map(str, ats)), machine]
    return subprocess.run(cmd, capture_output=True, text=True).stdout

def parse(out):
    d = {"pts": [], "recL": [], "recR": [], "usage": {}}
    for line in out.splitlines():
        m = re.match(r"at (\d+) state=(\w) pos=(-?\d+) min=(-?\d+) max=(-?\d+)", line)
        if m: d["pts"].append((int(m.group(1)), int(m.group(4)), int(m.group(5)))); continue
        m = re.match(r"status=(\S+) steps=(\d+)", line)
        if m: d["status"] = m.group(1); d["steps"] = int(m.group(2))
        m = re.match(r"state=(\w) cur=(\w) pos=(-?\d+) min=(-?\d+) max=(-?\d+) width=(\d+).*?blocks=(\d+).*?left_records=(\d+) right_records=(\d+)", line)
        if m:
            d.update(min=int(m.group(4)), max=int(m.group(5)), width=int(m.group(6)), blocks=int(m.group(7)), nL=int(m.group(8)), nR=int(m.group(9)))
        if line.startswith("left_records:"): d["recL"] = [(int(a), int(b)) for a, b in re.findall(r"(-?\d+)@(\d+)", line)]
        if line.startswith("right_records:"): d["recR"] = [(int(a), int(b)) for a, b in re.findall(r"(-?\d+)@(\d+)", line)]
        if line.startswith("usage:"): d["usage"] = {k: int(v) for k, v in re.findall(r"([AB-H]\w)=(\d+)", line)}
    return d

def record_law(rec):
    """rec: [(pos, step)]; returns dict describing poly vs exp growth of the record times."""
    ts = [s for _, s in rec if s > 0]
    if len(ts) < 12: return {"n": len(ts), "law": "too few records"}
    h = ts[len(ts) // 2:]; idx = list(range(len(ts) - len(h) + 1, len(ts) + 1))
    lt = [math.log(x) for x in h]
    fp = fit([math.log(i) for i in idx], lt); fe = fit(idx, lt)
    out = {"n": len(ts), "poly_deg": round(fp[0], 3), "poly_R2": round(fp[2], 5), "exp_ratio": round(math.exp(fe[0]), 4), "exp_R2": round(fe[2], 5)}
    out["law"] = "poly" if fp[2] >= fe[2] else "exp"
    return out

def features(binp, machine, n=3e9, t=30, nrec=2000):
    d = parse(run_fastsim(binp, machine, n, t, nrec))
    f = {"machine": machine, "status": d.get("status"), "steps": d.get("steps"), "width": d.get("width"), "min": d.get("min"), "max": d.get("max"), "blocks": d.get("blocks"), "nL": d.get("nL"), "nR": d.get("nR")}
    pts = [p for p in d["pts"] if p[0] >= 2 ** 14]
    if len(pts) >= 6:
        h = pts[len(pts) // 2:]
        lt = [math.log(p[0]) for p in h]
        L = [max(1, -p[1]) for p in h]; R = [max(1, p[2]) for p in h]; Wd = [max(1, p[2] - p[1] + 1) for p in h]
        fL = fit(lt, [math.log(x) for x in L]); fR = fit(lt, [math.log(x) for x in R]); fW = fit(lt, [math.log(x) for x in Wd])
        f.update(expL=round(fL[0], 3), expR=round(fR[0], 3), exp_width=round(fW[0], 3), sideL=side_label(fL[0]), sideR=side_label(fR[0]))
        f["time_vs_width"] = round(1 / fW[0], 2) if fW[0] > 0.02 else None
        # local drift of the exponent (first vs second half of the fitted window)
        q = len(h) // 2
        if q >= 3:
            fW1 = fit(lt[:q], [math.log(x) for x in Wd[:q]]); fW2 = fit(lt[q:], [math.log(x) for x in Wd[q:]])
            f["exp_width_drift"] = [round(fW1[0], 3), round(fW2[0], 3)]
    f["rec_left"] = record_law(d["recL"]); f["rec_right"] = record_law(d["recR"])
    u = d["usage"]; tot = sum(u.values()) or 1
    top = sorted(u.values(), reverse=True)
    f["usage"] = {"used": len(u), "rare_lt_1e-4": sum(1 for v in u.values() if v < 1e-4 * tot), "top2_share": round(sum(top[:2]) / tot, 4), "top1_share": round(top[0] / tot, 4) if top else None}
    S = len(machine.split("_")); K = len(machine.split("_")[0]) // 3
    allcells = ["%s%s" % (chr(65 + s), c) for s in range(S) for c in "0123456789abcdef"[:K]]
    f["unused"] = [c for c in allcells if c not in u]
    f["halt_cells"] = [chr(65 + s) + "0123456789abcdef"[c] for s, row in enumerate(machine.split("_")) for c in range(K) if row[3 * c:3 * c + 3] == "---"]
    f["halt_unread"] = all(h not in u for h in f["halt_cells"])
    return f

def main(a):
    if len(a) < 3: print(__doc__); return
    binp, cmd = a[0], a[1]
    n, t, jobs, only = 3e9, 30, 2, None
    rest = a[2:]
    pos = []
    i = 0
    while i < len(rest):
        if rest[i] == "-n": n = float(rest[i + 1]); i += 2
        elif rest[i] == "-t": t = float(rest[i + 1]); i += 2
        elif rest[i] == "-j": jobs = int(rest[i + 1]); i += 2
        elif rest[i] == "--only": only = {int(x) for x in rest[i + 1].split(",")}; i += 2
        else: pos.append(rest[i]); i += 1
    if cmd == "machine":
        print(json.dumps(features(binp, pos[0], n, t), indent=1))
    elif cmd == "batch":
        ms = json.load(open(pos[0]))
        ms = [m for m in ms if only is None or m["index"] in only]
        with ThreadPoolExecutor(jobs) as ex:
            res = list(ex.map(lambda m: dict(index=m["index"], **features(binp, m["machine"], n, t)), ms))
        json.dump(res, open(pos[1], "w"), indent=1); print("wrote", pos[1], len(res), "machines")

if __name__ == "__main__":
    main(sys.argv[1:])
