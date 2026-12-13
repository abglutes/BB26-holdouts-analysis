// lfar -- "learned FAR" decider for 2-state 6-symbol machines (non-halting proofs by a finite automaton).
//
// Idea: standard FAR (finite automata reduction) proves a machine never halts if there is a DFA reading one side of the tape for
// which the induced NFA closure does not accept the blank start configuration. Enumerating DFAs is hopeless beyond ~5 states with
// 6 symbols; here the DFA is LEARNED from the machine's own run instead: configurations seen in the first steps are collected, and
// two tape prefixes (read from the far end towards the head) are merged iff they were seen with the same set of completions of
// length <= h (Myhill-Nerode residuals). mode 0 = that rule (tapes of width <= W); mode 1 = "k-tails": two prefixes merge iff
// they were followed by the same sets of next-h cells (head/state marked). period p>1 keeps prefix length mod p in the state. The learned DFA is then verified exactly. Learning is only a heuristic: a "N" result
// rests solely on the verification (re-checkable from the certificate with verify_lfar.py).
//
// Usage: lfar --list=F [--ids=F] --out=F [--part=p --nparts=n] [--levels=W:h[:mode[:period[:cap]]],...] [--steps=S] [--nmax=N] [--fill=sink,self,zero] [--levels2=... --steps2=S]
// Output (TSV, same as bbx/d2): id status steps cpu_ms info $   (N proved non-halting, H halted while sampling, U undecided)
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

int main(int argc, char** argv) {
  Args A; A.parse(argc, argv, 1);
  u64 maxsteps = A.u("steps", 300000); int nmax = A.i("nmax", 96);
  struct Lv { int first, second, mode, per, cap; };
  auto parseLv = [](const string& s) { vector<Lv> v; stringstream ss(s); string t; while (getline(ss, t, ',')) { int w, h, md = 0, pr = 1, cp = 0; if (sscanf(t.c_str(), "%d:%d:%d:%d:%d", &w, &h, &md, &pr, &cp) >= 2) v.push_back({w, h, md, max(1, pr), cp}); } return v; };
  vector<Lv> levels = parseLv(A.s("levels", "16:6,28:12")), levels2 = parseLv(A.s("levels2", ""));
  u64 maxsteps2 = A.u("steps2", 0);
  vector<string> fills; { string s = A.s("fill", "sink"); stringstream ss(s); string t; while (getline(ss, t, ',')) fills.push_back(t); }
  int maxw = 0; for (auto& l : levels) maxw = max(maxw, l.first);
  int maxw2 = 0; for (auto& l : levels2) maxw2 = max(maxw2, l.first);
  signal(SIGINT, onsig); signal(SIGTERM, onsig);
  vector<string> lines; { ifstream f(A.s("list")); string l; while (getline(f, l)) { if (!l.empty() && l.back() == '\r') l.pop_back(); if (!l.empty()) lines.push_back(l); } }
  vector<u32> ids;
  if (A.s("ids") != "") { ifstream f(A.s("ids")); u64 x; while (f >> x) ids.push_back(x); } else for (u32 i = 0; i < lines.size(); i++) ids.push_back(i);
  int part = A.i("part", 0), nparts = A.i("nparts", 1);
  string out = A.s("out"); unordered_set<u32> done;
  { ifstream f(out); string l; while (getline(f, l)) { if (l.empty() || l.back() != '$') continue; done.insert((u32)atoll(l.c_str())); } }
  FILE* fo = fopen(out.c_str(), "a"); if (!fo) { perror("out"); return 1; }
  Sample S, S1; vector<Node> T; vector<int> delta, d2;
  u64 nrun = 0, nn = 0; double tot = 0;
  for (size_t kk = 0; kk < ids.size() && !g_stop; kk++) {
    if ((int)(kk % nparts) != part || done.count(ids[kk])) continue;
    u32 id = ids[kk]; TM m; if (!parseTM(lines[id], m)) { fprintf(stderr, "bad line %u\n", id); continue; }
    double t0 = cpuMs(); char st = 'U'; string info = "reason=nodfa";
    TM mm = m; for (int i = 0; i < 12; i++) mm.d[i] = -m.d[i];
    sample(m, maxw, maxsteps, S1);
    int bign = 0, tried = 0;
    if (S1.halted) { st = 'H'; info = "type=sample"; }
    else {
      // stage 2 only for narrow-tape (counter-like) machines: the first sample ended on the step cap, not on the width cap
      for (int stage = 0; stage < 2 && st == 'U'; stage++) {
      if (stage == 1) {
        if (levels2.empty() || maxsteps2 <= maxsteps || S1.steps < maxsteps) break;
        sample(m, maxw2, maxsteps2, S);
        if (S.halted) { st = 'H'; info = "type=sample"; break; }
      }
      set<pair<int, u64>> triedh;
      for (auto& lv : stage ? levels2 : levels) {
        for (int mir = 0; mir < 2 && st == 'U'; mir++) {
          int n = 0; if (!learn(stage ? S : S1, mir, lv.first, lv.second, lv.mode, lv.per, lv.cap, nmax, T, delta, n)) { bign++; continue; }
          u64 dh = n; for (int x : delta) dh = mix(dh * 31 + x + 2);
          if (!triedh.insert({mir, dh}).second) continue;   // same DFA already refuted
          bool undef = false; for (int x : delta) if (x < 0) { undef = true; break; }
          for (auto& f : fills) {
            d2 = delta; int nn2 = n;
            if (undef) {
              if (f == "sink") { for (auto& x : d2) if (x < 0) x = n; for (int c = 0; c < 6; c++) d2.push_back(n); nn2 = n + 1; }
              else if (f == "self") { for (int i = 0; i < n * 6; i++) if (d2[i] < 0) d2[i] = i / 6; }
              else { for (auto& x : d2) if (x < 0) x = 0; }
            }
            tried++;
            if (verify(mir ? mm : m, d2.data(), nn2)) {
              st = 'N';
              info = "type=lfar lvl=" + to_string(lv.first) + ":" + to_string(lv.second) + ":" + to_string(lv.mode) + ":" + to_string(lv.per) + ":" + to_string(lv.cap) + " mirror=" + to_string(mir) + " fill=" + f + " n=" + to_string(nn2) + " dfa=";
              for (int i = 0; i < nn2 * 6; i++) { if (i) info += (i % 6 ? "." : "|"); info += to_string(d2[i]); }
              break;
            }
            if (!undef) break;
          }
        }
        if (st != 'U') break;
      }
      }
      if (st == 'U') info = "reason=nodfa tried=" + to_string(tried) + " bign=" + to_string(bign) + " cfgs=" + to_string(S1.c.size());
    }
    double dt = cpuMs() - t0; tot += dt; nrun++; nn += st == 'N';
    fprintf(fo, "%u\t%c\t%llu\t%.2f\t%s\t$\n", id, st, (unsigned long long)S1.steps, dt, info.c_str()); fflush(fo);
  }
  fclose(fo);
  fprintf(stderr, "[lfar part %d/%d] ran=%llu N=%llu cpu=%.1fs%s\n", part, nparts, (unsigned long long)nrun, (unsigned long long)nn, tot / 1e3, g_stop ? " (interrupted; restartable)" : "");
  return 0;
}
