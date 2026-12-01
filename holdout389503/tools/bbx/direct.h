// direct.h -- optimised direct simulator with translated-cycler and bounded-cycler detection.
// Params: steps, tcyc(1), win(256), bcyc(0), tape, ms
#pragma once
#include "common.h"

static inline u64 splitmix(u64 x) { x += 0x9e3779b97f4a7c15ULL; x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL; x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL; return x ^ (x >> 31); }

static Res eng_direct(const TM& m, const Args& A) {
  const u64 maxsteps = A.u("steps", 1000000);
  const bool tcyc = A.i("tcyc", 1), bcyc = A.i("bcyc", 0);
  const int W = A.i("win", 256);
  const u64 maxtape = A.u("tape", 1ULL << 26);
  const double maxms = A.dbl("ms", 0);
  const i64 margin = tcyc ? W + 8 : 8;
  Res R;
  vector<u8> t(max<i64>(1 << 12, 4 * margin), 0);
  i64 pos = t.size() / 2, lo = pos, hi = pos, org = 0;
  int s = 0; u64 steps = 0;
  // translated-cycler records
  struct Rec { bool valid = false; int s = 0; i64 pos = 0, ext = 0; u64 step = 0; vector<u8> snap; };
  Rec rr, lr; i64 rmin = pos, lmax = pos;
  // bounded-cycler (Brent-style snapshots at powers of two)
  u64 h = 0, nextSnap = 1024; bool snapValid = false;
  struct Snap { int s; i64 abs; i64 alo, ahi; u64 h, step; vector<u8> tape; } sn;
  auto grow = [&]() -> bool {
    i64 ns = (i64)t.size() * 2; if ((u64)ns > maxtape) return false;
    vector<u8> nt(ns, 0); i64 off = ns / 4;
    memcpy(nt.data() + off, t.data(), t.size()); t.swap(nt);
    pos += off; lo += off; hi += off; org += off; rmin += off; lmax += off;
    if (rr.valid) rr.pos += off; if (lr.valid) lr.pos += off;
    return true;
  };
  auto cellh = [&](i64 p, int a) -> u64 { return a ? splitmix((u64)(p - org) * 8 + a) : 0; };
  i64 lowlim = margin, highlim = (i64)t.size() - margin;
  while (steps < maxsteps) {
    if (pos < lowlim || pos >= highlim) {
      if (!grow()) { R.info = "reason=tape"; R.steps = steps; return R; }
      lowlim = margin; highlim = (i64)t.size() - margin;
    }
    if (tcyc) {
      if (pos > hi) { // new right record
        hi = pos;
        if (rr.valid && rr.s == s) {
          i64 e = rr.pos - rmin;
          if (e <= W && e <= (i64)rr.snap.size() && memcmp(t.data() + pos - e, rr.snap.data() + (rr.snap.size() - e), e) == 0) {
            R.st = 'N'; R.steps = steps;
            R.info = "type=tcyc_R period=" + to_string(steps - rr.step) + " shift=" + to_string(pos - rr.pos); return R;
          }
        }
        rr.valid = true; rr.s = s; rr.pos = pos; rr.step = steps; rmin = pos; rr.snap.assign(t.begin() + pos - W, t.begin() + pos);
      } else if (pos < lo) { // new left record (mirror)
        lo = pos;
        if (lr.valid && lr.s == s) {
          i64 e = lmax - lr.pos;
          if (e <= W && e <= (i64)lr.snap.size() && memcmp(t.data() + pos + 1, lr.snap.data(), e) == 0) {
            R.st = 'N'; R.steps = steps;
            R.info = "type=tcyc_L period=" + to_string(steps - lr.step) + " shift=" + to_string(lr.pos - pos); return R;
          }
        }
        lr.valid = true; lr.s = s; lr.pos = pos; lr.step = steps; lmax = pos; lr.snap.assign(t.begin() + pos + 1, t.begin() + pos + 1 + W);
      }
      if (pos < rmin) rmin = pos;
      if (pos > lmax) lmax = pos;
    } else { if (pos > hi) hi = pos; if (pos < lo) lo = pos; }
    if (bcyc) {
      if (steps >= nextSnap) {
        sn.s = s; sn.abs = pos - org; sn.alo = lo - org; sn.ahi = hi - org; sn.h = h; sn.step = steps;
        sn.tape.assign(t.begin() + lo, t.begin() + hi + 1); snapValid = true; nextSnap = steps * 2;
      } else if (snapValid && h == sn.h && s == sn.s && pos - org == sn.abs) {
        bool eq = true; i64 a0 = min(lo - org, sn.alo), a1 = max(hi - org, sn.ahi);
        for (i64 c = a0; c <= a1 && eq; c++) {
          int x = (c >= lo - org && c <= hi - org) ? t[c + org] : 0;
          int y = (c >= sn.alo && c <= sn.ahi) ? sn.tape[c - sn.alo] : 0; if (x != y) eq = false;
        }
        if (eq) { R.st = 'N'; R.steps = steps; R.info = "type=cycler period=" + to_string(steps - sn.step); return R; }
      }
    }
    int a = t[pos], i = s * 6 + a;
    if (m.n[i] < 0) {
      R.st = 'H'; R.steps = steps; R.info = string("u=") + char('A' + s) + char('0' + a) + " nu=" + to_string(m.nundef) + " ext=" + to_string(hi - lo + 1);
      return R;
    }
    if (bcyc) h ^= cellh(pos, a) ^ cellh(pos, m.w[i]);
    t[pos] = m.w[i]; pos += m.d[i]; s = m.n[i]; steps++;
    if (maxms > 0 && (steps & 0xFFFFF) == 0 && elapsedMs() > maxms) { R.info = "reason=time"; R.steps = steps; return R; }
  }
  R.steps = steps; R.info = "reason=steps ext=" + to_string(hi - lo + 1) + " s=" + string(1, 'A' + s);
  return R;
}
