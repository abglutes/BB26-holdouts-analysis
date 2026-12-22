// farcore.h -- exact FAR closure verifier shared by cfar (verbatim copy of lfar.cpp::verify, so cfar certificates are checked
// by the same semantics as verify_lfar.py).  TM m is in the frame of the DFA: the DFA reads the tape LEFT of the head.
#pragma once
#include "common.h"
// ------------------------------------------------------------------------------------------------ verification
// TM m is given in the frame of the DFA (mirrored if needed): the DFA reads the tape LEFT of the head from the far left.
// NFA states (dfa state d, head state q) = 2d+q, plus HALT = 2n.  R[s][i] = successor set of NFA state i on symbol s.
static bool verify(const TM& m, const int* delta, int n) {
  if (delta[0] != 0) return false;
  int N = 2 * n + 1, HALT = 2 * n, W = (N + 63) / 64;
  static vector<u64> R, v, a; R.assign((size_t)6 * N * W, 0); v.assign(W, 0); a.assign(W, 0);
  auto row = [&](int s, int i) { return R.data() + ((size_t)s * N + i) * W; };
  auto setb = [](u64* p, int i) { p[i >> 6] |= 1ULL << (i & 63); };
  for (int s = 0; s < 6; s++) setb(row(s, HALT), HALT);
  vector<int> pstart(n + 1, 0), pre(6 * n);   // pre[d] = list of (d0*6+b) with delta(d0,b)=d
  for (int i = 0; i < 6 * n; i++) pstart[delta[i] + 1]++;
  for (int d = 0; d < n; d++) pstart[d + 1] += pstart[d];
  { vector<int> fill(pstart.begin(), pstart.end()); for (int i = 0; i < 6 * n; i++) pre[fill[delta[i]]++] = i; }
  struct LT { int q, s, w, q2; }; vector<LT> left;
  for (int d = 0; d < n; d++)
    for (int q = 0; q < 2; q++)
      for (int s = 0; s < 6; s++) {
        int k = q * 6 + s;
        if (m.n[k] < 0) setb(row(s, 2 * d + q), HALT);
        else if (m.d[k] == 1) setb(row(s, 2 * d + q), 2 * delta[d * 6 + m.w[k]] + m.n[k]);
      }
  for (int q = 0; q < 2; q++) for (int s = 0; s < 6; s++) { int k = q * 6 + s; if (m.n[k] >= 0 && m.d[k] == -1) left.push_back({q, s, m.w[k], m.n[k]}); }
  setb(a.data(), HALT);
  auto closeA = [&]() {   // a = states from which HALT is reachable reading only blanks
    bool ch = true;
    while (ch) {
      ch = false;
      for (int i = 0; i < N; i++) {
        if (a[i >> 6] >> (i & 63) & 1) continue;
        const u64* r = row(0, i); for (int k = 0; k < W; k++) if (r[k] & a[k]) { setb(a.data(), i); ch = true; break; }
      }
    }
  };
  // semi-naive saturation: after the first pass only rows that changed in the previous pass are propagated
  static vector<u64> cur, nxt;               // cur/nxt[s*W..] = bitmask of NFA states whose row for symbol s changed
  cur.assign((size_t)6 * W, ~0ULL); nxt.assign((size_t)6 * W, 0);
  for (bool first = true;; first = false) {
    bool ch = false;
    for (const LT& t : left)
      for (int d = 0; d < n; d++) {
        int di = 2 * d + t.q; u64* dst = row(t.s, di);
        for (int pi = pstart[d]; pi < pstart[d + 1]; pi++) {
          int d0 = pre[pi] / 6, b = pre[pi] % 6, mi = 2 * d0 + t.q2;
          const u64* mask = row(b, mi);
          bool whole = first || ((cur[(size_t)b * W + (mi >> 6)] | nxt[(size_t)b * W + (mi >> 6)]) >> (mi & 63) & 1);
          bool any = false;
          for (int k = 0; k < W; k++) {
            u64 mk = mask[k]; if (!whole) mk &= cur[(size_t)t.w * W + k];
            while (mk) {
              if (!any) { std::fill(v.begin(), v.end(), 0); any = true; }
              int j = k * 64 + __builtin_ctzll(mk); mk &= mk - 1; const u64* r = row(t.w, j); for (int z = 0; z < W; z++) v[z] |= r[z];
            }
          }
          if (!any) continue;
          u64 diff = 0; for (int z = 0; z < W; z++) { diff |= v[z] & ~dst[z]; dst[z] |= v[z]; }
          if (diff) { nxt[(size_t)t.s * W + (di >> 6)] |= 1ULL << (di & 63); ch = true; }
        }
      }
    if (!ch) break;
    closeA();
    if (a[0] & 1) return false;   // monotone: start state (d=0, A) already accepting
    cur.swap(nxt); std::fill(nxt.begin(), nxt.end(), 0);
  }
  closeA();
  if (a[0] & 1) return false;
  return true;
}
