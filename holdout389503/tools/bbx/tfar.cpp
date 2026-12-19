// tfar -- two-sided generalised FAR ("bidirectional learned FAR") non-halting decider for 2-state 6-symbol machines (session 12).
//
// One-sided FAR (lfar.cpp) abstracts the tape LEFT of the head by a DFA and leaves the right side unconstrained. Here BOTH sides get a DFA:
// DL reads the tape left of the head from the far left, DR reads the tape right of the head (head cell excluded) from the far right towards the
// head. An abstract configuration is (dL, q, s, dR). The abstract step relation over-approximates the real one:
//   write w, move R, to q2 : (dL,q,s,dR) -> (DL[dL][w], q2, s', dR')   for every (dR',s') with DR[dR'][s'] = dR
//   write w, move L, to q2 : (dL,q,s,dR) -> (dL', q2, b, DR[dR][w])    for every (dL',b)  with DL[dL'][b]  = dL
// Start (0,A,0,0) (both DFAs ignore blanks from state 0: delta[0][0]=0). If the forward closure never reaches a halting cell (q,s undefined)
// the machine never halts. A "N" rests only on that exact closure, re-checkable from the certificate with verify_tfar.py (separate code).
//
// DFA sources (all total in the certificate):
//   learned   (default)  DL, DR learned from the machine's own run exactly as in lfar (--levels=W:h[:mode[:period[:cap]]]), pairs tried cheapest first
//   --fill=sink|self|zero|s0|s1|s2   how unobserved transitions are completed (s<k> = successor of the k-th most similar state)
//   --search=P --K=k     conflict-driven completion: undefined transitions assigned on demand inside one closure pass (candidates ranked by state
//                        similarity), a counterexample path bans its most recent assignment (nogood), at most P passes; remaining holes -> dead state
//   --window=mL:mR,...   fixed context-window DFAs (state = started-bit + last m cells), no learning (add --nolearn=1)
//   --cegar=IT --cnmax=N counterexample-guided context-tree refinement (CR-FAR), no learning (add --nolearn=1)
//   --diag=1             UNSOUND diagnostic only (unobserved transitions dropped; never reported as N)
// Session-12 pilots: every mode decided 0 on >= 32,000 random leftovers of the 389,503 list (see reports/report_session12_tfar.md).
//
// Usage: tfar --list=F [--ids=F] --out=F [--part=p --nparts=n] [--levels=...] [--steps=S] [--nmax=N] [--fill=...] [--pairs=all|diag]
// Output (TSV, same as lfar): id status steps cpu_ms info $   (N proved non-halting, H halted while sampling, U undecided)
// Restartable: ids already present in --out are skipped; every result is flushed when written.
#include "common.h"

static inline u64 mix(u64 x) { x += 0x9E3779B97F4A7C15ULL; x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9ULL; x = (x ^ (x >> 27)) * 0x94D049BB133111EBULL; return x ^ (x >> 31); }

// ------------------------------------------------------------------------------------------------ sampling
struct Cfg { u32 off; uint16_t nl, nr; u8 q, s; };
struct Sample { vector<u8> a; vector<Cfg> c; vector<u64> seen; u64 mask = 0; u64 steps = 0; bool halted = false; };

static void sample(const TM& m, int maxw, u64 maxsteps, Sample& S) {
  S.a.clear(); S.c.clear(); S.halted = false;
  size_t hsz = 1; while (hsz < 2 * maxsteps + 16) hsz <<= 1;
  if (S.seen.size() != hsz) S.seen.assign(hsz, 0); else std::fill(S.seen.begin(), S.seen.end(), 0);
  S.mask = S.seen.size() - 1;
  vector<u8> t(2 * maxw + 20, 0); int p = maxw + 10, lo = p, hi = p, q = 0; u64 step = 0;
  int lnz = p + 1, rnz = p - 1;   // bounds of the nonzero cells (maintained lazily)
  for (; step < maxsteps; step++) {
    while (lnz <= hi && !t[lnz]) lnz++; while (rnz >= lo && !t[rnz]) rnz--;
    int l0 = min(lnz, p), r0 = max(rnz, p);
    int nl = p - l0, nr = r0 - p; u8 s = t[p];
    u64 h = mix(((u64)q << 40) ^ ((u64)s << 32) ^ ((u64)nl << 16) ^ (u64)nr);
    for (int i = l0; i < p; i++) h = (h ^ t[i]) * 0x100000001B3ULL;
    for (int i = p + 1; i <= r0; i++) h = (h ^ (t[i] + 8)) * 0x100000001B3ULL;
    h = mix(h) | 1;
    u64 j = h & S.mask; while (S.seen[j] && S.seen[j] != h) j = (j + 1) & S.mask;
    if (!S.seen[j]) {
      S.seen[j] = h; Cfg c{(u32)S.a.size(), (uint16_t)nl, (uint16_t)nr, (u8)q, s};
      S.a.insert(S.a.end(), t.begin() + l0, t.begin() + p); S.a.insert(S.a.end(), t.begin() + p + 1, t.begin() + r0 + 1); S.c.push_back(c);
    }
    int k = q * 6 + s; if (m.n[k] < 0) { S.halted = true; break; }
    u8 w = m.w[k]; t[p] = w; if (w) { if (p < lnz) lnz = p; if (p > rnz) rnz = p; }
    p += m.d[k]; q = m.n[k];
    if (p < lo) lo = p; if (p > hi) hi = p;
    if (hi - lo + 1 > maxw) break;
  }
  S.steps = step;
}

// ------------------------------------------------------------------------------------------------ learning
struct Node { int ch[6]; u64 sig; u32 cnt; int depth; };
struct PairSet {   // open-addressing set of 64-bit keys (dedupes (prefix, item) pairs in the k-tails mode)
  vector<u64> t; vector<u32> used; size_t mask = 0;
  void clear() { if (t.empty()) { t.assign(1 << 14, 0); mask = t.size() - 1; } for (u32 i : used) t[i] = 0; used.clear(); }
  bool insert(u64 k) { k |= 1; size_t j = k & mask; while (t[j]) { if (t[j] == k) return false; j = (j + 1) & mask; } t[j] = k; used.push_back(j); if (used.size() * 2 > t.size()) grow(); return true; }
  void grow() { vector<u64> old; for (u32 i : used) old.push_back(t[i]); t.assign(t.size() * 2, 0); mask = t.size() - 1; used.clear(); for (u64 k : old) { size_t j = k & mask; while (t[j]) j = (j + 1) & mask; t[j] = k; used.push_back(j); } }
};

// returns false if the DFA would need more than nmax states.  delta: n*6, -1 = never observed
static bool learn(const Sample& S, int mirror, int W, int h, int mode, int per, int cap, int nmax, vector<Node>& T, vector<int>& delta, int& n) {
  int maxk = mode == 1 ? W - 1 : W - h; if (maxk < 1) return false;
  static PairSet seenPairs; if (mode == 1) seenPairs.clear();
  T.clear(); T.push_back(Node{{0, 0, 0, 0, 0, 0}, 0, 0, 0});
  vector<u8> A, B; vector<int> path;
  size_t used = cap > 0 ? min((size_t)cap, S.c.size()) : S.c.size();   // cap = use only the first `cap` distinct configurations
  for (size_t ci = 0; ci < used; ci++) {
    const Cfg& c = S.c[ci];
    const u8* L = S.a.data() + c.off; const u8* R = L + c.nl;
    if (c.nl + 1 + c.nr > W) continue;
    A.clear(); B.clear(); B.push_back(c.s);
    if (!mirror) { A.assign(L, L + c.nl); B.insert(B.end(), R, R + c.nr); }
    else { for (int i = c.nr - 1; i >= 0; i--) A.push_back(R[i]); for (int i = c.nl - 1; i >= 0; i--) B.push_back(L[i]); }
    while (!B.empty() && !B.back()) B.pop_back();
    int na = A.size(), nb = B.size();
    int kmin = mode == 1 ? 0 : max(0, na + nb - h), kmax = min(na, maxk); if (kmin > kmax) continue;
    path.resize(kmax + 1); path[0] = 0;
    for (int k = 0; k < kmax; k++) {
      int u = path[k], v = T[u].ch[A[k]];
      if (!v) { v = T.size(); T.push_back(Node{{0, 0, 0, 0, 0, 0}, 0, 0, k + 1}); T[u].ch[A[k]] = v; }
      path[k + 1] = v;
    }
    if (mode == 1) {          // k-tails: the next h cells towards (and past) the head, not the whole remainder of the tape
      for (int k = 0; k <= kmax; k++) {
        u64 x = 0x1234567; int left = h, i = k;
        for (; i < na && left > 0; i++, left--) x = mix(x * 7 + A[i] + 1);
        if (left > 0) { x = mix(x ^ (0xABCD00ULL + c.q)); int j = 0; for (; j < nb && left > 0; j++, left--) x = mix(x * 7 + B[j] + 1); if (left > 0) x = mix(x ^ 0xEEEEULL); }
        u64 y = mix(x); Node& N = T[path[k]];
        if (seenPairs.insert(mix(y ^ mix(path[k] + 1)))) { N.sig += y; N.cnt++; }
      }
      continue;
    }
    u64 x = mix(mode == 2 ? 1 : c.q + 1); for (int i = nb - 1; i >= 0; i--) x = mix(x * 7 + B[i] + 1);
    x = mix(x ^ 0x55555555ULL);
    for (int k = na; k >= kmin; k--) {
      if (k <= kmax) { T[path[k]].sig += mix(x); T[path[k]].cnt++; }
      if (k) x = mix(x * 7 + A[k - 1] + 1);
    }
  }
  unordered_map<u64, int> st; vector<int> rep{0}; st.reserve(512); st[(mix(T[0].sig) ^ T[0].cnt) + mix(0x777ULL) * (per > 1)] = 0; delta.clear();
  for (size_t i = 0; i < rep.size(); i++) {
    for (int c = 0; c < 6; c++) {
      if (i == 0 && c == 0) { delta.push_back(0); continue; }
      int v = T[rep[i]].ch[c];
      if (!v || !T[v].cnt) { delta.push_back(-1); continue; }
      u64 key = (mix(T[v].sig) ^ T[v].cnt) + mix(0x777ULL + T[v].depth % per) * (per > 1);
      auto it = st.find(key);
      if (it == st.end()) {
        if ((int)rep.size() >= nmax) return false;
        it = st.emplace(key, (int)rep.size()).first; rep.push_back(v);
      }
      delta.push_back(it->second);
    }
  }
  n = rep.size();
  return true;
}

// ------------------------------------------------------------------------------------------------ two-sided closure
struct Two {
  vector<int> preS, preL;   // preS[d]..: flattened lists
  void clear() {}
};
// d1 = DL (n1 states x 6), d2 = DR (n2 x 6). returns true iff the forward closure from the blank start never reaches a halting cell.
static int tclose2(const TM& m, const int* d1, int n1, const int* d2, int n2, u64& visited_cnt, u64 cfg_limit, int* hole) {
  static vector<int> p1s, p1v, p2s, p2v; static vector<u8> seen; static vector<u32> stk;
  auto build = [](const int* d, int n, vector<int>& ps, vector<int>& pv) {
    ps.assign(n + 1, 0); for (int i = 0; i < 6 * n; i++) if (d[i] >= 0) ps[d[i] + 1]++;
    for (int x = 0; x < n; x++) ps[x + 1] += ps[x];
    pv.assign(6 * n, 0); vector<int> f(ps.begin(), ps.end() - 1); for (int i = 0; i < 6 * n; i++) if (d[i] >= 0) pv[f[d[i]]++] = i;   // entry = d0*6+b
  };
  build(d1, n1, p1s, p1v); build(d2, n2, p2s, p2v);
  size_t total = (size_t)n1 * 12 * n2; seen.assign(total, 0); stk.clear();
  auto idx = [&](int a, int q, int s, int b) { return (((size_t)a * 2 + q) * 6 + s) * n2 + b; };
  seen[idx(0, 0, 0, 0)] = 1; stk.push_back((u32)idx(0, 0, 0, 0)); visited_cnt = 1;
  while (!stk.empty()) {
    u32 c = stk.back(); stk.pop_back();
    int b = c % n2; u32 r = c / n2; int s = r % 6; r /= 6; int q = r % 2; int a = r / 2;
    int k = q * 6 + s; if (m.n[k] < 0) return 1;
    int w = m.w[k], q2 = m.n[k];
    if (m.d[k] == 1) {
      int a2 = d1[a * 6 + w]; if (a2 < 0) { if (hole) { hole[0] = 0; hole[1] = a; hole[2] = w; return 2; } continue; }
      for (int i = p2s[b]; i < p2s[b + 1]; i++) { int e = p2v[i]; size_t j = idx(a2, q2, e % 6, e / 6); if (!seen[j]) { seen[j] = 1; stk.push_back((u32)j); } }
    } else {
      int b2 = d2[b * 6 + w]; if (b2 < 0) { if (hole) { hole[0] = 1; hole[1] = b; hole[2] = w; return 2; } continue; }
      for (int i = p1s[a]; i < p1s[a + 1]; i++) { int e = p1v[i]; size_t j = idx(e / 6, q2, e % 6, b2); if (!seen[j]) { seen[j] = 1; stk.push_back((u32)j); } }
    }
    visited_cnt++;
    if (cfg_limit && visited_cnt > cfg_limit) return 1;
  }
  return 0;
}
static bool tclose(const TM& m, const int* d1, int n1, const int* d2, int n2, u64& vc, u64 lim) { return tclose2(m, d1, n1, d2, n2, vc, lim, nullptr) == 0; }


// ---- completion search: fill undefined transitions of two partial DFAs on demand, by similarity-ranked candidates with a call budget
struct Comp {
  const TM* m; vector<int> d[2]; int n[2]; int calls = 0, maxcalls = 0, K = 3, halts = 0, maxd = 0; u64 lim = 0;
  vector<int> rank[2];   // not used
  // candidate targets for hole (side,a,w): successors on w of states similar to a, then self, then 0
  void cands(int side, int a, int w, vector<int>& out) {
    out.clear(); const vector<int>& D = d[side]; int N = n[side];
    vector<pair<double, int>> sim;
    for (int x = 0; x < N; x++) {
      if (x == a) continue; int ag = 0, cf = 0;
      for (int c = 0; c < 6; c++) { int u = D[a * 6 + c], v = D[x * 6 + c]; if (u >= 0 && v >= 0) { if (u == v) ag++; else cf++; } }
      if (D[x * 6 + w] < 0) continue;
      sim.push_back({-(double)(ag + 0.01) / (ag + cf + 1.0) - 0.001 * (ag), x});
    }
    sort(sim.begin(), sim.end());
    for (auto& p : sim) { int t = D[p.second * 6 + w]; if (find(out.begin(), out.end(), t) == out.end()) out.push_back(t); if ((int)out.size() >= K) break; }
    if ((int)out.size() < K + 2) { if (find(out.begin(), out.end(), a) == out.end()) out.push_back(a); if (find(out.begin(), out.end(), 0) == out.end()) out.push_back(0); }
  }
  bool go(int depth) {   // true iff the partial DFAs can be completed so that the closure is safe
    if (calls >= maxcalls) return false;
    calls++; int hole[3]; u64 vc;
    int r = tclose2(*m, d[0].data(), n[0], d[1].data(), n[1], vc, lim, hole);
    if (r == 0) return true;
    if (r == 1) { halts++; return false; }
    if (depth > maxd) maxd = depth;
    vector<int> cs; cands(hole[0], hole[1], hole[2], cs);
    for (int t : cs) { d[hole[0]][hole[1] * 6 + hole[2]] = t; if (go(depth + 1)) return true; }
    d[hole[0]][hole[1] * 6 + hole[2]] = -1; return false;
  }
};

// ---- conflict-driven completion: one closure pass assigns undefined transitions on demand (first non-banned candidate); a counterexample path to a
// halting cell bans the most recent assignment on it (nogood), then the pass restarts. Sound because the caller re-verifies the completed total DFAs.
struct CDS {
  const TM* m; int n[2]; vector<int> raw[2], cur[2];
  vector<vector<int>> cand[2];            // lazily built candidate lists per (state*6+sym)
  vector<char> candDone[2];
  unordered_set<u64> banned;              // (side,state,sym,target)
  vector<int> atime[2];                   // assignment time of each transition in this pass (-1 = original)
  vector<vector<int>> pre[2];             // pre[side][t] = list of x*6+c with cur[side][x*6+c] == t
  vector<vector<u32>> byL, byR;           // processed configs by DL state / DR state
  vector<u8> seen; vector<u32> par, eA, eB; vector<u32> stk;
  int K = 3, passes = 0, maxpass = 0; u64 total = 0;
  inline size_t idx(int a, int q, int s, int b) const { return (((size_t)a * 2 + q) * 6 + s) * n[1] + b; }
  void cands(int side, int a, int w, vector<int>& out) {
    out.clear(); const vector<int>& D = raw[side]; int N = n[side];
    vector<pair<double, int>> sim;
    for (int x = 0; x < N; x++) {
      if (x == a) continue; int ag = 0, cf = 0;
      for (int c = 0; c < 6; c++) { int u = D[a * 6 + c], v = D[x * 6 + c]; if (u >= 0 && v >= 0) { if (u == v) ag++; else cf++; } }
      if (D[x * 6 + w] < 0) continue;
      sim.push_back({-(double)(ag + 0.01) / (ag + cf + 1.0) - 0.001 * ag, x});
    }
    sort(sim.begin(), sim.end());
    for (auto& p : sim) { int t = D[p.second * 6 + w]; if (find(out.begin(), out.end(), t) == out.end()) out.push_back(t); if ((int)out.size() >= K) break; }
    if (find(out.begin(), out.end(), a) == out.end()) out.push_back(a);
    if (find(out.begin(), out.end(), 0) == out.end()) out.push_back(0);
  }
  static u64 bk(int side, int x, int c, int t) { return ((u64)side << 40) | ((u64)x << 24) | ((u64)c << 16) | (u64)t; }
  // assign hole; returns false if every candidate is banned
  bool assign(int side, int x, int c, int& timeCtr, int& tout) {
    int key = x * 6 + c;
    if (!candDone[side][key]) { cands(side, x, c, cand[side][key]); candDone[side][key] = 1; }
    for (int t : cand[side][key]) {
      if (banned.count(bk(side, x, c, t))) continue;
      cur[side][key] = t; atime[side][key] = timeCtr++; pre[side][t].push_back(key); tout = t; return true;
    }
    return false;
  }
  // returns 0 safe, 1 hard failure, 2 conflict (nogood added; retry)
  int pass() {
    int n0 = n[0], n1 = n[1]; passes++;
    for (int sd = 0; sd < 2; sd++) { cur[sd] = raw[sd]; atime[sd].assign(raw[sd].size(), -1); pre[sd].assign(n[sd], {}); for (int i = 0; i < n[sd] * 6; i++) if (cur[sd][i] >= 0) pre[sd][cur[sd][i]].push_back(i); }
    byL.assign(n0, {}); byR.assign(n1, {});
    size_t tot = (size_t)n0 * 12 * n1; seen.assign(tot, 0); par.assign(tot, 0); eA.assign(tot, 0); eB.assign(tot, 0); stk.clear();
    int timeCtr = 0; size_t st0 = idx(0, 0, 0, 0); seen[st0] = 1; par[st0] = (u32)st0; stk.push_back((u32)st0);
    auto conflict = [&](u32 c) -> int {
      // walk the counterexample path, ban the most recent assigned transition on it
      int bestT = -1, bs = 0, bx = 0, bc = 0, bt = 0;
      u32 x = c;
      for (int guard = 0; guard < 20000000; guard++) {
        for (u32 e : {eA[x], eB[x]}) if (e) { int sd = (e >> 24) - 1, key = e & 0xFFFFFF; if (atime[sd][key] > bestT) { bestT = atime[sd][key]; bs = sd; bx = key / 6; bc = key % 6; bt = cur[sd][key]; } }
        if (par[x] == x) break; x = par[x];
      }
      if (bestT < 0) return 1;
      banned.insert(bk(bs, bx, bc, bt)); return 2;
    };
    auto push = [&](size_t j, u32 parent, u32 ea, u32 eb) { if (!seen[j]) { seen[j] = 1; par[j] = parent; eA[j] = ea; eB[j] = eb; stk.push_back((u32)j); } };
    while (!stk.empty()) {
      u32 c = stk.back(); stk.pop_back(); total++;
      int b = c % n1; u32 r = c / n1; int s = r % 6; r /= 6; int q = r % 2; int a = r / 2;
      int k = q * 6 + s; if ((*m).n[k] < 0) return conflict(c);
      int w = (*m).w[k], q2 = (*m).n[k];
      byL[a].push_back(c); byR[b].push_back(c);
      if ((*m).d[k] == 1) {
        u32 fe = (1u << 24) | (a * 6 + w);   // side 0 + 1
        if (cur[0][a * 6 + w] < 0) {
          int t; if (!assign(0, a, w, timeCtr, t)) return 1;
          // retroactive: processed LEFT-moving configs with dL == t gain the preimage edge (a,w)
          for (u32 cc : byL[t]) {
            int bb = cc % n1; u32 rr = cc / n1; int ss = rr % 6; rr /= 6; int qq = rr % 2; int kk = qq * 6 + ss;
            if ((*m).d[kk] != -1 || (*m).n[kk] < 0) continue;
            int b2 = cur[1][bb * 6 + (*m).w[kk]]; if (b2 < 0) continue;
            push(idx(a, (*m).n[kk], w, b2), cc, (2u << 24) | (bb * 6 + (*m).w[kk]), (1u << 24) | (a * 6 + w));
          }
          if (!stk.empty() && stk.back() == (u32)-1) {}
        }
        int a2 = cur[0][a * 6 + w];
        for (int e : pre[1][b]) push(idx(a2, q2, e % 6, e / 6), c, fe, (2u << 24) | e);
      } else {
        u32 fe = (2u << 24) | (b * 6 + w);
        if (cur[1][b * 6 + w] < 0) {
          int t; if (!assign(1, b, w, timeCtr, t)) return 1;
          for (u32 cc : byR[t]) {   // processed RIGHT-moving configs with dR == t gain the preimage edge (b,w)
            int aa = cc / n1 / 12; u32 rr = cc / n1; int ss = rr % 6; rr /= 6; int qq = rr % 2; int kk = qq * 6 + ss;
            if ((*m).d[kk] != 1 || (*m).n[kk] < 0) continue;
            int a2 = cur[0][aa * 6 + (*m).w[kk]]; if (a2 < 0) continue;
            push(idx(a2, (*m).n[kk], w, b), cc, (1u << 24) | (aa * 6 + (*m).w[kk]), (2u << 24) | (b * 6 + w));
          }
        }
        int b2 = cur[1][b * 6 + w];
        for (int e : pre[0][a]) push(idx(e / 6, q2, e % 6, b2), c, fe, (1u << 24) | e);
      }
      if (maxpass && total > 400000000ULL) return 1;
    }
    return 0;
  }
  bool run(const TM& mm, int maxp) {
    m = &mm; maxpass = maxp; passes = 0; total = 0;
    for (int sd = 0; sd < 2; sd++) { cand[sd].assign(raw[sd].size(), {}); candDone[sd].assign(raw[sd].size(), 0); }
    while (passes < maxp) { int r = pass(); if (r == 0) return true; if (r == 1) return false; }
    return false;
  }
};

// ================================================================== counterexample-guided context refinement (CR-FAR)
// Each side is a context-tree automaton: state = leaf of a suffix tree over the (blank-normalised) string read so far, newest symbol first;
// child 0..5 = next older symbol, child 6 = "string ends here" (exact short strings). Total by construction. A leaf is split when the closure's
// counterexample path to a halting cell passes through it; splits are cascaded until delta(leaf,x) is determined for every leaf/symbol.
struct CTree {
  vector<array<int, 7>> ch; vector<int> par, psym, dep;
  void clear() { ch.clear(); par.clear(); psym.clear(); dep.clear(); newNode(-1, -1); split(0); }
  int newNode(int p, int sy) { ch.push_back({-1, -1, -1, -1, -1, -1, -1}); par.push_back(p); psym.push_back(sy); dep.push_back(p < 0 ? 0 : dep[p] + 1); return (int)ch.size() - 1; }
  void split(int v) { for (int c = 0; c < 7; c++) { int u = newNode(v, c); ch[v][c] = u; } }
  bool isLeaf(int v) const { return ch[v][0] < 0; }
  bool exact(int v) const { return psym[v] == 6; }
  void ctx(int v, vector<int>& out) const { out.clear(); for (int u = v; par[u] >= 0; u = par[u]) out.push_back(psym[u]); reverse(out.begin(), out.end()); }
  vector<int> leaves, sid;   // state -> node ; node -> state
  vector<int> delta;         // n*6
  // build the DFA; split leaves while some transition is ambiguous. returns false if more than nmax states.
  bool build(int nmax) {
    vector<int> C, L;
    for (;;) {
      leaves.clear(); sid.assign(ch.size(), -1);
      // state 0 = the empty-string leaf (root -> child 6)
      int e = ch[0][6]; leaves.push_back(e); sid[e] = 0;
      for (int v = 0; v < (int)ch.size(); v++) if (isLeaf(v) && v != e) { sid[v] = leaves.size(); leaves.push_back(v); }
      if ((int)leaves.size() > nmax) return false;
      int n = leaves.size(); delta.assign((size_t)n * 6, -1); vector<int> toSplit;
      for (int i = 0; i < n; i++) {
        int v = leaves[i]; ctx(v, C); bool amb = false;
        for (int x = 0; x < 6; x++) {
          if (i == 0 && x == 0) { delta[0] = 0; continue; }
          L.clear(); L.push_back(x); for (int y : C) L.push_back(y);
          int node = 0; for (int sy : L) { if (isLeaf(node)) break; node = ch[node][sy]; }
          if (!isLeaf(node)) { amb = true; break; }
          delta[(size_t)i * 6 + x] = sid[node];
        }
        if (amb) toSplit.push_back(v);
      }
      if (toSplit.empty()) return true;
      for (int v : toSplit) split(v);
    }
  }
};

// closure that also returns a counterexample: -1 = safe, otherwise the halting config id; par/seen kept in statics
static vector<u32> g_par;
static long long tclosePath(const TM& m, const int* d1, int n1, const int* d2, int n2, u64& visited, size_t& startIdx) {
  static vector<int> p1s, p1v, p2s, p2v; static vector<u8> seen; static vector<u32> stk;
  auto build = [](const int* d, int n, vector<int>& ps, vector<int>& pv) {
    ps.assign(n + 1, 0); for (int i = 0; i < 6 * n; i++) ps[d[i] + 1]++;
    for (int x = 0; x < n; x++) ps[x + 1] += ps[x];
    pv.assign(6 * n, 0); vector<int> f(ps.begin(), ps.end() - 1); for (int i = 0; i < 6 * n; i++) pv[f[d[i]]++] = i;
  };
  build(d1, n1, p1s, p1v); build(d2, n2, p2s, p2v);
  size_t total = (size_t)n1 * 12 * n2; seen.assign(total, 0); g_par.assign(total, 0); stk.clear();
  auto idx = [&](int a, int q, int s, int b) { return (((size_t)a * 2 + q) * 6 + s) * n2 + b; };
  startIdx = idx(0, 0, 0, 0); seen[startIdx] = 1; g_par[startIdx] = (u32)startIdx; stk.push_back((u32)startIdx); visited = 1;
  while (!stk.empty()) {
    u32 c = stk.back(); stk.pop_back();
    int b = c % n2; u32 r = c / n2; int s = r % 6; r /= 6; int q = r % 2; int a = r / 2;
    int k = q * 6 + s; if (m.n[k] < 0) return c;
    int w = m.w[k], q2 = m.n[k]; visited++;
    if (m.d[k] == 1) { int a2 = d1[a * 6 + w]; for (int i = p2s[b]; i < p2s[b + 1]; i++) { int e = p2v[i]; size_t j = idx(a2, q2, e % 6, e / 6); if (!seen[j]) { seen[j] = 1; g_par[j] = c; stk.push_back((u32)j); } } }
    else { int b2 = d2[b * 6 + w]; for (int i = p1s[a]; i < p1s[a + 1]; i++) { int e = p1v[i]; size_t j = idx(e / 6, q2, e % 6, b2); if (!seen[j]) { seen[j] = 1; g_par[j] = c; stk.push_back((u32)j); } } }
  }
  return -1;
}

// returns true and fills D1/D2 (n, delta) when a safe pair of context automata is found within maxit refinements
static bool crfar(const TM& m, int maxit, int nmax, int pick, vector<int>& D1, int& n1, vector<int>& D2, int& n2, int& iters) {
  CTree T[2]; T[0].clear(); T[1].clear();
  for (iters = 0; iters < maxit; iters++) {
    if (!T[0].build(nmax) || !T[1].build(nmax)) return false;
    u64 vis; size_t st0;
    long long h = tclosePath(m, T[0].delta.data(), T[0].leaves.size(), T[1].delta.data(), T[1].leaves.size(), vis, st0);
    if (h < 0) { D1 = T[0].delta; n1 = T[0].leaves.size(); D2 = T[1].delta; n2 = T[1].leaves.size(); return true; }
    // counterexample path: choose the splittable leaf of least depth (ties: nearest the halting end)
    int nn2 = T[1].leaves.size(); int best = 1 << 30, bs = -1, bnode = -1; int pos = 0;
    for (u32 c = (u32)h;; c = g_par[c], pos++) {
      int b = c % nn2; u32 r = c / nn2; r /= 12; int a = r;   // c = (((a*2+q)*6+s)*n2+b)
      for (int sd = 0; sd < 2; sd++) {
        int stt = sd ? b : a; int node = T[sd].leaves[stt]; if (T[sd].exact(node)) continue;
        int key = T[sd].dep[node] * 1000 + (pick ? pos : 0);   // pick=1: prefer nearest the halting end among equal depth; 0: first found
        if (key < best) { best = key; bs = sd; bnode = node; }
      }
      if (g_par[c] == c) break;
    }
    if (bs < 0) return false;
    T[bs].split(bnode);
  }
  return false;
}

struct Dfa { int n; vector<int> d; u64 h; int lvl; vector<int> raw; int rawn; };
static bool complete(const vector<int>& delta, int n, const string& f, Dfa& out, int lvl) {
  out.raw = delta; out.rawn = n; out.d = delta; out.n = n; bool undef = false; for (int x : delta) if (x < 0) { undef = true; break; }
  if (undef) {
    if (f == "sink") { for (auto& x : out.d) if (x < 0) x = n; for (int c = 0; c < 6; c++) out.d.push_back(n); out.n = n + 1; }
    else if (f == "self") { for (int i = 0; i < n * 6; i++) if (out.d[i] < 0) out.d[i] = i / 6; }
    else if (f.size() == 2 && f[0] == 's') {   // similarity fill: s<k>
      int kk = f[1] - '0'; Comp C; C.n[0] = n; C.d[0] = out.d; C.K = kk + 1;
      for (int a = 0; a < n; a++) for (int w = 0; w < 6; w++) if (C.d[0][a * 6 + w] < 0) {
        vector<int> cs; C.cands(0, a, w, cs); int t = cs.empty() ? a : cs[min((int)cs.size() - 1, kk)]; C.d[0][a * 6 + w] = t;
      }
      out.d = C.d[0];
    }
    else { for (auto& x : out.d) if (x < 0) x = 0; }
  }
  u64 h = out.n; for (int x : out.d) h = mix(h * 31 + x + 2); out.h = h; out.lvl = lvl; return true;
}

static Dfa windowDfa(int mw) {   // state 0 = only blanks read so far; state 1+x = (a nonblank was read) and the last mw symbols read are x (base 6, newest least significant)
  Dfa D; int pw = 1; for (int i = 0; i < mw; i++) pw *= 6; int n = 1 + pw; D.n = n; D.d.assign((size_t)n * 6, 0);
  for (int c = 0; c < 6; c++) D.d[c] = c == 0 ? 0 : 1 + (mw == 0 ? 0 : c % pw);
  for (int x = 0; x < pw; x++) for (int c = 0; c < 6; c++) D.d[(size_t)(1 + x) * 6 + c] = 1 + (mw == 0 ? 0 : (x * 6 + c) % pw);
  D.raw = D.d; D.rawn = n; D.h = 0; D.lvl = mw; return D;
}
static string dfastr(const Dfa& D) { string s; for (int i = 0; i < D.n * 6; i++) { if (i) s += (i % 6 ? '.' : '|'); s += to_string(D.d[i]); } return s; }

int main(int argc, char** argv) {
  Args A; A.parse(argc, argv, 1);
  u64 maxsteps = A.u("steps", 1000000); int nmax = A.i("nmax", 300); u64 cfglim = A.u("cfglim", 0);
  struct Lv { int first, second, mode, per, cap; };
  auto parseLv = [](const string& s) { vector<Lv> v; stringstream ss(s); string t; while (getline(ss, t, ',')) { int w, h, md = 0, pr = 1, cp = 0; if (sscanf(t.c_str(), "%d:%d:%d:%d:%d", &w, &h, &md, &pr, &cp) >= 2) v.push_back({w, h, md, max(1, pr), cp}); } return v; };
  vector<Lv> levels = parseLv(A.s("levels", "48:18"));
  vector<string> fills; { string s = A.s("fill", "sink"); stringstream ss(s); string t; while (getline(ss, t, ',')) fills.push_back(t); }
  string pairs = A.s("pairs", "all"); int maxcalls = A.i("search", 0), Kc = A.i("K", 3); int cegar = A.i("cegar", 0), cnmax = A.i("cnmax", 250);
  vector<pair<int,int>> windows; { string w = A.s("window", ""); stringstream ss(w); string t; while (getline(ss, t, ',')) { int a, b; if (sscanf(t.c_str(), "%d:%d", &a, &b) == 2) windows.push_back({a, b}); } sort(windows.begin(), windows.end(), [](auto& x, auto& y) { return x.first + x.second < y.first + y.second; }); }
  int maxw = 0; for (auto& l : levels) maxw = max(maxw, l.first);
  signal(SIGINT, onsig); signal(SIGTERM, onsig);
  vector<string> lines; { ifstream f(A.s("list")); string l; while (getline(f, l)) { if (!l.empty() && l.back() == '\r') l.pop_back(); if (!l.empty()) lines.push_back(l); } }
  vector<u32> ids;
  if (A.s("ids") != "") { ifstream f(A.s("ids")); u64 x; while (f >> x) ids.push_back(x); } else for (u32 i = 0; i < lines.size(); i++) ids.push_back(i);
  int part = A.i("part", 0), nparts = A.i("nparts", 1);
  string out = A.s("out"); unordered_set<u32> done;
  { ifstream f(out); string l; while (getline(f, l)) { if (l.empty() || l.back() != '$') continue; done.insert((u32)atoll(l.c_str())); } }
  FILE* fo = fopen(out.c_str(), "a"); if (!fo) { perror("out"); return 1; }
  Sample S; vector<Node> T; vector<int> delta;
  u64 nrun = 0, nn = 0; double tot = 0;
  for (size_t kk = 0; kk < ids.size() && !g_stop; kk++) {
    if ((int)(kk % nparts) != part || done.count(ids[kk])) continue;
    u32 id = ids[kk]; TM m; if (!parseTM(lines[id], m)) { fprintf(stderr, "bad line %u\n", id); continue; }
    double t0 = cpuMs(); char st = 'U'; string info, dbg; int tried = 0, bign = 0;
    sample(m, maxw, maxsteps, S);
    if (!S.halted && windows.size()) {
      for (auto& wp : windows) {
        if (st != 'U') break;
        Dfa DLw = windowDfa(wp.first), DRw = windowDfa(wp.second);
        if ((double)DLw.n * 12 * DRw.n > 6.5e7) continue;
        u64 vc = 0; tried++;
        if (tclose(m, DLw.d.data(), DLw.n, DRw.d.data(), DRw.n, vc, 0)) {
          st = 'N'; info = "type=tfarW mL=" + to_string(wp.first) + " mR=" + to_string(wp.second) + " nL=" + to_string(DLw.n) + " nR=" + to_string(DRw.n) + " visited=" + to_string(vc) + " dfaL=" + dfastr(DLw) + " dfaR=" + dfastr(DRw);
        }
      }
      if (st == 'U' && A.i("nolearn", 0)) info = "reason=window tried=" + to_string(tried);
    }
    if (st == 'U' && !S.halted && cegar > 0) {
      vector<int> D1, D2; int n1, n2, it = 0; tried++;
      if (crfar(m, cegar, cnmax, 1, D1, n1, D2, n2, it)) {
        u64 vc = 0;
        if (tclose(m, D1.data(), n1, D2.data(), n2, vc, 0)) {
          st = 'N'; Dfa a, b; a.n = n1; a.d = D1; b.n = n2; b.d = D2;
          info = "type=tfarC it=" + to_string(it) + " nL=" + to_string(n1) + " nR=" + to_string(n2) + " visited=" + to_string(vc) + " dfaL=" + dfastr(a) + " dfaR=" + dfastr(b);
        } else dbg += " CVERIFYFAIL";
      } else dbg += " cit=" + to_string(it);
    }
    int nl = 0, nr = 0;
    if (st != 'U') {}
    else if (S.halted) { st = 'H'; info = "type=sample"; }
    else if (A.i("nolearn", 0)) {}
    else {
      vector<Dfa> DL, DR; set<u64> hl, hr;
      for (int li = 0; li < (int)levels.size(); li++) {
        auto& lv = levels[li];
        for (int mir = 0; mir < 2; mir++) {
          int n = 0; if (!learn(S, mir, lv.first, lv.second, lv.mode, lv.per, lv.cap, nmax, T, delta, n)) { bign++; continue; }
          for (auto& f : fills) {
            Dfa D; complete(delta, n, f, D, li);
            if ((mir ? hr : hl).insert(D.h).second) (mir ? DR : DL).push_back(D);
          }
        }
      }
      nl = DL.size(); nr = DR.size();
      // pair order: cheapest (smallest product) first
      struct Pr { size_t cost; int i, j; }; vector<Pr> prs;
      for (int i = 0; i < nl; i++) for (int j = 0; j < nr; j++) { if (pairs == "diag" && DL[i].lvl != DR[j].lvl) continue; prs.push_back({(size_t)DL[i].n * DR[j].n, i, j}); }
      sort(prs.begin(), prs.end(), [](const Pr& a, const Pr& b) { return a.cost < b.cost; });
      u64 vc = 0; int nsearch = 0;
      for (auto& p : prs) {
        if (A.i("skipplain", 0)) break;
        tried++;
        if (tclose(m, DL[p.i].d.data(), DL[p.i].n, DR[p.j].d.data(), DR[p.j].n, vc, cfglim)) {
          st = 'N';
          info = "type=tfar lvlL=" + to_string(DL[p.i].lvl) + " lvlR=" + to_string(DR[p.j].lvl) + " nL=" + to_string(DL[p.i].n) + " nR=" + to_string(DR[p.j].n) + " visited=" + to_string(vc) + " dfaL=" + dfastr(DL[p.i]) + " dfaR=" + dfastr(DR[p.j]);
          break;
        }
      }
      if (st == 'U' && maxcalls > 0) {
        for (auto& p : prs) {
          if (st != 'U') break;
          static CDS C; C.n[0] = DL[p.i].rawn; C.n[1] = DR[p.j].rawn; C.raw[0] = DL[p.i].raw; C.raw[1] = DR[p.j].raw; C.K = Kc; C.banned.clear();
          if (!C.run(m, maxcalls)) { nsearch++; dbg += " p=" + to_string(C.passes) + "/" + to_string(C.banned.size()); continue; }
          Dfa X[2];
          for (int sd = 0; sd < 2; sd++) {
            vector<int> dd = C.cur[sd]; int nn0 = C.n[sd]; bool holes = false; for (int x : dd) if (x < 0) holes = true;
            if (holes) { for (auto& x : dd) if (x < 0) x = nn0; for (int c = 0; c < 6; c++) dd.push_back(nn0); X[sd].n = nn0 + 1; } else X[sd].n = nn0;
            X[sd].d = dd;
          }
          u64 vc = 0; tried++;
          if (tclose(m, X[0].d.data(), X[0].n, X[1].d.data(), X[1].n, vc, 0)) {
            st = 'N';
            info = "type=tfarS lvlL=" + to_string(DL[p.i].lvl) + " lvlR=" + to_string(DR[p.j].lvl) + " nL=" + to_string(X[0].n) + " nR=" + to_string(X[1].n) + " passes=" + to_string(C.passes) + " visited=" + to_string(vc) + " dfaL=" + dfastr(X[0]) + " dfaR=" + dfastr(X[1]);
          } else dbg += " VERIFYFAIL";
        }
      }
      if (st == 'U' && A.i("diag", 0) && nl && nr) {   // UNSOUND diagnostic only: unobserved transitions dropped (never reported as N)
        u64 v2 = 0; bool ok = tclose(m, DL[0].raw.data(), DL[0].rawn, DR[0].raw.data(), DR[0].rawn, v2, 0);
        info = string("diag=") + (ok ? "dropOK" : "dropHALT") + " ";
        int nundefL = 0, nundefR = 0; for (int x : DL[0].raw) nundefL += x < 0; for (int x : DR[0].raw) nundefR += x < 0; info += "undefL=" + to_string(nundefL) + " undefR=" + to_string(nundefR) + " ";
      }
      if (st == 'U') info += dbg + " reason=nodfa tried=" + to_string(tried) + " bign=" + to_string(bign) + " cfgs=" + to_string(S.c.size()) + " nL=" + to_string(nl) + " nR=" + to_string(nr);
    }
    if (info.empty() || (st == 'U' && info.rfind("reason=window",0)==0)) info += dbg;
    double dt = cpuMs() - t0; tot += dt; nrun++; nn += st == 'N';
    fprintf(fo, "%u\t%c\t%llu\t%.2f\t%s\t$\n", id, st, (unsigned long long)S.steps, dt, info.c_str()); fflush(fo);
  }
  fclose(fo);
  fprintf(stderr, "[tfar part %d/%d] ran=%llu N=%llu cpu=%.1fs%s\n", part, nparts, (unsigned long long)nrun, (unsigned long long)nn, tot / 1e3, g_stop ? " (interrupted; restartable)" : "");
  return 0;
}
