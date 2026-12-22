// cfarlib.h -- fast exact FAR-closure kernel + certificate mutation operators for cfar.
//
// Semantics are IDENTICAL to farcore.h::verify (= lfar.cpp::verify = verify_lfar.py::check): a DFA (state 0 start, delta[0][0]==0)
// reads the tape LEFT of the head from the far left; NFA states are (dfa state d, head state q) = 2d+q plus HALT = 2n; the least
// closure of the transition relation under TM predecessors is computed and the blank start configuration must not reach HALT.
//
// What is faster than farcore.h: (1) everything that depends only on the DFA (predecessor lists) is computed once per DFA
// (struct Dfa), (2) rows are fixed-width bitsets (template W) instead of runtime-width vectors, (3) in-place (Gauss-Seidel)
// saturation with a cheap blank-reachability test after every pass.  Every proof that cfar emits is re-checked by the unchanged
// Python verifier (verify_lfar.py), so this kernel is a search accelerator, never the final authority.
#pragma once
#include "common.h"

struct Dfa {
  int n = 0;
  vector<int> delta;            // n*6
  vector<int> pstart, pre;      // pre[pstart[d]..pstart[d+1]) = d0*6+b with delta[d0][b]==d
  vector<int> pd0, pb;          // the same predecessor list split into d0 and b
  void finish() {
    pstart.assign(n + 1, 0); pre.assign(6 * n, 0);
    for (int i = 0; i < 6 * n; i++) pstart[delta[i] + 1]++;
    for (int d = 0; d < n; d++) pstart[d + 1] += pstart[d];
    vector<int> fill(pstart.begin(), pstart.end());
    for (int i = 0; i < 6 * n; i++) pre[fill[delta[i]]++] = i;
    pd0.resize(6 * n); pb.resize(6 * n); for (int i = 0; i < 6 * n; i++) { pd0[i] = pre[i] / 6; pb[i] = pre[i] % 6; }
  }
};

// A target machine in some frame (mirror and/or symbol permutation applied): cell k = q*6+s.
struct Frame { i8 w[12], d[12], n[12]; };

// frame for (mirror m, permutation pi of symbols with pi[0]=0): cell (q,pi[a]) of the frame holds (pi[w], dir*(m?-1:1), n) of cell (q,a)
static Frame makeFrame(const TM& t, int m, const int* pi) {
  Frame f;
  for (int q = 0; q < 2; q++) for (int a = 0; a < 6; a++) {
    int k = q * 6 + a, k2 = q * 6 + pi[a];
    f.n[k2] = t.n[k]; f.w[k2] = t.n[k] < 0 ? 0 : pi[t.w[k]]; f.d[k2] = m ? -t.d[k] : t.d[k];
  }
  return f;
}

struct Kstat { int passes = 0; };

template <int WT>
static bool kverify(const Dfa& D, const Frame& F, int Wdyn, Kstat* ks = nullptr) {
  const int n = D.n, N = 2 * n + 1, H = 2 * n, W = WT ? WT : Wdyn;
  static vector<u64> Rv; Rv.assign((size_t)6 * N * W, 0);
  u64* R = Rv.data();
  auto row = [&](int s, int i) { return R + ((size_t)s * N + i) * W; };
  for (int s = 0; s < 6; s++) row(s, H)[H >> 6] |= 1ULL << (H & 63);
  struct LT { int q, s, w, q2; }; LT left[12]; int nl = 0;
  for (int q = 0; q < 2; q++) for (int s = 0; s < 6; s++) {
    int k = q * 6 + s;
    if (F.n[k] < 0) { for (int d = 0; d < n; d++) row(s, 2 * d + q)[H >> 6] |= 1ULL << (H & 63); }
    else if (F.d[k] == 1) { for (int d = 0; d < n; d++) { int t = 2 * D.delta[d * 6 + F.w[k]] + F.n[k]; row(s, 2 * d + q)[t >> 6] |= 1ULL << (t & 63); } }
    else left[nl++] = {q, s, F.w[k], F.n[k]};
  }
  // forward blank reachability from the start state (d=0,q=0): does it reach HALT?
  auto startAccepting = [&]() -> bool {
    u64 seen[WT ? WT : 16] = {0}; u64 fr[WT ? WT : 16] = {0};
    seen[0] = fr[0] = 1;
    for (;;) {
      u64 nw[WT ? WT : 16] = {0}; bool any = false;
      for (int k = 0; k < W; k++) { u64 m = fr[k]; while (m) { int i = k * 64 + __builtin_ctzll(m); m &= m - 1; const u64* r = row(0, i); for (int z = 0; z < W; z++) nw[z] |= r[z]; } }
      for (int z = 0; z < W; z++) { u64 add = nw[z] & ~seen[z]; fr[z] = add; seen[z] |= add; any |= add != 0; }
      if ((seen[H >> 6] >> (H & 63)) & 1) return true;
      if (!any) return false;
    }
  };
  if (startAccepting()) return false;
  for (int pass = 1;; pass++) {
    if (ks) ks->passes = pass;
    bool ch = false;
    for (int li = 0; li < nl; li++) {
      const LT& t = left[li];
      for (int d = 0; d < n; d++) {
        u64* dst = row(t.s, 2 * d + t.q);
        u64 acc[WT ? WT : 16]; for (int z = 0; z < W; z++) acc[z] = dst[z];
        for (int pi = D.pstart[d]; pi < D.pstart[d + 1]; pi++) {
          int d0 = D.pd0[pi], b = D.pb[pi];
          const u64* mask = row(b, 2 * d0 + t.q2);
          for (int k = 0; k < W; k++) { u64 mk = mask[k]; while (mk) { int j = k * 64 + __builtin_ctzll(mk); mk &= mk - 1; const u64* r = row(t.w, j); for (int z = 0; z < W; z++) acc[z] |= r[z]; } }
        }
        u64 diff = 0; for (int z = 0; z < W; z++) { diff |= acc[z] ^ dst[z]; dst[z] = acc[z]; }
        if (diff) ch = true;
      }
      if (ch && li + 1 < nl && startAccepting()) return false;   // early exit inside the pass
    }
    if (!ch) return true;                 // fixpoint reached and the start was not accepting at the last test (see below)
    if (startAccepting()) return false;
  }
}

// dispatch on the row width; returns true iff the certificate (D, F) is valid
static bool kverifyAny(const Dfa& D, const Frame& F, Kstat* ks = nullptr) {
  int N = 2 * D.n + 1, W = (N + 63) / 64;
  switch (W) {
    case 1: return kverify<1>(D, F, 1, ks);
    case 2: return kverify<2>(D, F, 2, ks);
    case 3: return kverify<3>(D, F, 3, ks);
    case 4: return kverify<4>(D, F, 4, ks);
    default: return W <= 16 ? kverify<0>(D, F, W, ks) : false;   // DFAs with > 511 states are not handled
  }
}

// ------------------------------------------------------------------------------------------------ pool and mutation operators
static bool loadPool(const string& path, vector<Dfa>& pool, vector<string>* src = nullptr) {
  ifstream f(path); if (!f) return false; string l;
  while (getline(f, l)) {
    stringstream ss(l); string a, b, c; getline(ss, a, '\t'); getline(ss, b, '\t'); getline(ss, c, '\t'); Dfa p; p.n = atoi(a.c_str());
    stringstream rs(b); string row; while (getline(rs, row, '|')) { stringstream cs(row); string v; while (getline(cs, v, '.')) p.delta.push_back(atoi(v.c_str())); }
    if ((int)p.delta.size() != 6 * p.n) continue; p.finish(); pool.push_back(p); if (src) src->push_back(c);
  }
  return true;
}
static inline u64 mix64(u64 x) { x += 0x9E3779B97F4A7C15ULL; x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9ULL; x = (x ^ (x >> 27)) * 0x94D049BB133111EBULL; return x ^ (x >> 31); }

// keep only states reachable from 0 and renumber them in BFS order (canonical form)
static Dfa canon(const vector<int>& delta, int n) {
  vector<int> idx(n, -1), order{0}; idx[0] = 0;
  for (size_t i = 0; i < order.size(); i++) for (int c = 0; c < 6; c++) { int t = delta[order[i] * 6 + c]; if (idx[t] < 0) { idx[t] = order.size(); order.push_back(t); } }
  Dfa D; D.n = order.size(); D.delta.resize(6 * D.n);
  for (int i = 0; i < D.n; i++) for (int c = 0; c < 6; c++) D.delta[i * 6 + c] = idx[delta[order[i] * 6 + c]];
  D.finish(); return D;
}
// product with a deterministic tracker automaton (k states, tr[e*6+c], start 0, tr[0*6+0] must be 0)
static Dfa product(const Dfa& A, int k, const vector<int>& tr) {
  vector<int> d(A.n * k * 6);
  for (int x = 0; x < A.n; x++) for (int e = 0; e < k; e++) for (int c = 0; c < 6; c++) d[(x * k + e) * 6 + c] = A.delta[x * 6 + c] * k + tr[e * 6 + c];
  return canon(d, A.n * k);
}
// built-in trackers (all fix state 0 on a blank, so leading blanks stay ignored)
static bool tracker(const string& name, int& k, vector<int>& tr) {
  auto mk = [&](int kk, function<int(int, int)> f) { k = kk; tr.assign(kk * 6, 0); for (int e = 0; e < kk; e++) for (int c = 0; c < 6; c++) tr[e * 6 + c] = f(e, c); return true; };
  if (name == "par2") return mk(2, [](int e, int c) { return c ? e ^ 1 : e; });
  if (name == "mod3") return mk(3, [](int e, int c) { return c ? (e + 1) % 3 : e; });
  if (name == "sat3") return mk(4, [](int e, int c) { return c ? min(e + 1, 3) : e; });
  if (name == "last") return mk(6, [](int e, int c) { return c ? c : e; });
  if (name == "first") return mk(6, [](int e, int c) { return e ? e : c; });
  if (name == "max") return mk(6, [](int e, int c) { return max(e, c); });
  if (name == "lastpar") return mk(3, [](int e, int c) { return c ? 1 + (c % 2 == 0) : e; });
  if (name == "has1") return mk(2, [](int e, int c) { return c == 1 ? 1 : e; });
  if (name == "odd1") return mk(2, [](int e, int c) { return c == 1 ? e ^ 1 : e; });
  return false;
}
// absorbing states (all six transitions loop back) other than the start
static vector<int> sinks(const Dfa& D) { vector<int> v; for (int d = 1; d < D.n; d++) { bool s = true; for (int c = 0; c < 6; c++) if (D.delta[d * 6 + c] != d) s = false; if (s) v.push_back(d); } return v; }

// certificate line (info field) for the ORIGINAL machine: D'(d,a) = D(d,pi[a]); verify_lfar.py checks it with the stated mirror flag
static string certInfo(const string& src, const string& mut, int mir, const Dfa& D, const int* pi) {
  string s = "type=cfar src=" + src + " mut=" + mut + " mirror=" + to_string(mir) + " n=" + to_string(D.n) + " dfa=";
  for (int d = 0; d < D.n; d++) for (int a = 0; a < 6; a++) { if (d || a) s += (a ? "." : "|"); s += to_string(D.delta[d * 6 + pi[a]]); }
  return s;
}
