"""generate.spacetime - space-time pictures of a machine, pure Python (no PIL/numpy), written as paletted PNGs.

Two pictures per machine, both simulated here with the plain stepper (never fastsim, so the site builds anywhere):
  early  every step of the first EARLY steps, one image row per step   - the local mechanics: sweeps, zones, carries
  long   LONG_ROWS snapshots at geometrically spaced times up to LONG_T - the large-scale shape: how the structure and the width grow
Colours: blank = dark slate, symbols 1..5 = a fixed colour-blind-safe set, never-visited cells = transparent.  Files are cached by a hash of the machine string and parameters."""
import hashlib, os, struct, zlib

EARLY = 700; LONG_ROWS = 260; LONG_T = 120000; MAXW = 760
PALETTE = [(24, 32, 44), (86, 180, 233), (230, 159, 0), (0, 158, 115), (204, 121, 167), (240, 228, 66), (0, 0, 0)]   # 0..5 symbols, 6 = never visited (transparent)

def parse(machine):
    tab = {}
    for s, row in enumerate(machine.split('_')):
        for c in range(len(row) // 3):
            e = row[3 * c:3 * c + 3]; tab[(s, c)] = None if e == '---' else (int(e[0]), 1 if e[1] == 'R' else -1, ord(e[2]) - 65)
    return tab

def simulate(machine, early=EARLY, rows=LONG_ROWS, tmax=LONG_T):
    """-> dict(early=[(lo, bytes)], long=[(lo, bytes)], lo, hi, steps, halted); snapshots are the visited window at that time"""
    tab = parse(machine); N = tmax + 4; tape = bytearray([255]) * (2 * N + 8); pos = N + 2; st = 0; lo = hi = pos; tape[pos] = 0
    snaps_t = sorted({int(round(tmax ** (i / (rows - 1)))) for i in range(rows)} | {tmax}); si = 0
    E, L = [], []; t = 0; halted = False
    while t <= tmax:
        if t < early: E.append((lo, bytes(tape[lo:hi + 1])))
        while si < len(snaps_t) and snaps_t[si] <= t: L.append((lo, bytes(tape[lo:hi + 1]))); si += 1
        if t == tmax: break
        v = tape[pos]; v = 0 if v == 255 else v; r = tab.get((st, v))
        if r is None: halted = True; break
        tape[pos] = r[0]; pos += r[1]; st = r[2]; t += 1
        if pos < lo: lo = pos
        if pos > hi: hi = pos
        if tape[pos] == 255: tape[pos] = 0              # a visited blank cell is blank, not 'never visited'
    return dict(early=E, long=L, lo=lo, hi=hi, steps=t, halted=halted)

def _png(rows, w, h, palette):
    raw = b''.join(b'\x00' + r for r in rows)
    def chunk(k, d): c = struct.pack('>I', len(d)) + k + d; return c + struct.pack('>I', zlib.crc32(k + d) & 0xffffffff)
    plte = b''.join(bytes(c) for c in palette); trns = bytes([255] * (len(palette) - 1) + [0])
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 3, 0, 0, 0)) + chunk(b'PLTE', plte) + chunk(b'tRNS', trns) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')

def _image(snaps, lo, hi, vstretch=1):
    """crop every snapshot to the final window [lo, hi]; pad the left/right with 'never visited'; horizontal scale chosen to fit MAXW"""
    n = hi - lo + 1; stride = max(1, -(-n // MAXW)); scale = max(1, min(8, MAXW // max(1, n))) if stride == 1 else 1; rows = []
    for l0, b in snaps:
        row = bytearray([6]) * (l0 - lo) + bytearray(6 if x == 255 else x for x in b); row += bytearray([6]) * (n - len(row))
        if stride > 1: row = row[::stride]
        if scale > 1: row = bytearray(x for x in row for _ in range(scale))
        for _ in range(vstretch): rows.append(bytes(row))
    w = len(rows[0]) if rows else 1
    return _png(rows, w, len(rows), PALETTE), w, len(rows)

def render(n, machine, outdir):
    """write st_<n>_<hash>_{early,long}.png into outdir (cached) -> dict(early=name, long=name, steps, halted, width) """
    key = hashlib.sha1(('%s|%d|%d|%d|%d|v2' % (machine, EARLY, LONG_ROWS, LONG_T, MAXW)).encode()).hexdigest()[:8]
    names = {k: 'st_%06d_%s_%s.png' % (n, key, k) for k in ('early', 'long')}; meta = os.path.join(outdir, 'st_%06d_%s.meta' % (n, key))
    os.makedirs(outdir, exist_ok=True)
    if all(os.path.exists(os.path.join(outdir, v)) for v in names.values()) and os.path.exists(meta):
        steps, halted, width = open(meta).read().split(); return dict(names, steps=int(steps), halted=halted == '1', width=int(width))
    for f in os.listdir(outdir):                                        # drop stale pictures of this machine
        if f.startswith('st_%06d_' % n): os.remove(os.path.join(outdir, f))
    s = simulate(machine); lo, hi = s['lo'], s['hi']; out = {}
    e_lo, e_hi = (min(l for l, _ in s['early']), max(l + len(b) - 1 for l, b in s['early'])) if s['early'] else (lo, hi)
    for k, (snaps, a, b, vs) in dict(early=(s["early"], e_lo, e_hi, 1), long=(s['long'], lo, hi, 2)).items():
        data, w, h = _image(snaps, a, b, vs); open(os.path.join(outdir, names[k]), 'wb').write(data)
    open(meta, 'w').write('%d %d %d' % (s['steps'], int(s['halted']), hi - lo + 1))
    return dict(names, steps=s['steps'], halted=s['halted'], width=hi - lo + 1)
