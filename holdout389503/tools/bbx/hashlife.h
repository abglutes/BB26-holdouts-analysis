// hashlife.h -- Hash-life style accelerator for Turing machines.
// Tape = hash-consed binary tree of 2^lvl-cell nodes (leaf level `base` holds 2^base cells as an integer).
// adv(node, entry side, state) -> (new node, exit side, exit state, steps) is memoised, so repeated sub-patterns
// are simulated once, whatever the number of steps they take. Top level doubles the root as the head escapes.
// Params: base=2 (leaf level 0..4)  nodes=2e6  memo=nodes  maxlev=200  loopcap=1e7  tms=0  icap=auto
// 2026-12 (session 4): containers replaced by flat open-addressing tables that are allocated once and reused
// across machines (generation stamps, no per-machine clearing or destruction). Same algorithm and results as
// the std::unordered_map version (hashlife_orig.h); ~40% time-cap overshoot from container teardown removed.
// On timeout/abort `steps` now reports the reach (steps completed at root level, a lower bound) instead of 0.
#pragma once
#include "common.h"

struct HNode { u64 a, b; u8 lvl; };
struct HRes { u32 node; i8 ex, ns, halt, us, ua, loop; u128 st; double ap; bool ovf; };
struct HAbort { const char* why; };

// flat hash table: (k1,k2) -> u32, generation-stamped so a new machine just bumps the generation
struct FlatTab {
  struct Slot { u64 k1, k2; u32 v, gen; };
  vector<Slot> t; u64 mask = 0; u32 gen = 0; u64 cnt = 0;
  void reserveFor(u64 cap) { u64 c = 1024; while (c < cap + cap / 2) c <<= 1; if (c > t.size()) { t.assign(c, Slot{0, 0, 0, 0}); mask = c - 1; gen = 0; } }
  void reset() { cnt = 0; if (++gen == 0) { for (auto& s : t) s.gen = 0; gen = 1; } }
  static u64 h(u64 a, u64 b) { return splitmix(a * 0x9E3779B97F4A7C15ULL ^ splitmix(b)); }
  // returns pointer to value slot; found=true if present
  Slot* find(u64 a, u64 b, bool& found) {
    u64 i = h(a, b) & mask;
    while (true) { Slot& s = t[i]; if (s.gen != gen) { found = false; return &s; } if (s.k1 == a && s.k2 == b) { found = true; return &s; } i = (i + 1) & mask; }
  }
};
static FlatTab g_cons, g_memo, g_top; static vector<HNode> g_N; static vector<HRes> g_store;

struct Hash {
  const TM& m; int base, K; u64 nodeCap, memoCap, icap, loopCap; double tms; bool icapProof;
  vector<HNode>& N = g_N; vector<HRes>& store = g_store; vector<u32> Z;
  u64 calls = 0;
  Hash(const TM& m_, int base_, u64 nc, u64 mc, u64 lc, double t, u64 ic) : m(m_), base(base_), K(1 << base_), nodeCap(nc), memoCap(mc), loopCap(lc), tms(t) {
    double bound = 2.0 * K * pow(6.0, K) + 2; icap = ic ? ic : (u64)min(bound, 5e6); icapProof = (double)icap >= bound;
    g_cons.reserveFor(nodeCap); g_memo.reserveFor(memoCap); g_cons.reset(); g_memo.reset();
    N.clear(); store.clear(); if (N.capacity() < nodeCap) N.reserve(nodeCap); if (store.capacity() < memoCap) store.reserve(memoCap);
  }
  u32 mk(u64 a, u64 b, u8 lvl) {
    bool f; auto* s = g_cons.find(a, (b << 8) | lvl, f); if (f) return s->v;
    if (N.size() >= nodeCap) throw HAbort{"nodes"};
    N.push_back({a, b, lvl}); s->k1 = a; s->k2 = (b << 8) | lvl; s->v = N.size() - 1; s->gen = g_cons.gen; g_cons.cnt++; return s->v;
  }
  u32 join(u32 l, u32 r) { return mk(l, r, N[l].lvl + 1); }
  u32 zero(int lvl) { while ((int)Z.size() <= lvl - base) Z.push_back(Z.empty() ? mk(0, 0, base) : join(Z.back(), Z.back())); return Z[lvl - base]; }
  static void addSt(HRes& t, const HRes& x) { u128 s; if (__builtin_add_overflow(t.st, x.st, &s) || t.ovf || x.ovf) t.ovf = true; else t.st = s; t.ap += x.ap; }
  HRes leaf(u32 id, int side, int s) {
    u64 v = N[id].a; u8 c[16]; for (int i = 0; i < K; i++) { c[i] = v % 6; v /= 6; }
    int pos = side ? K - 1 : 0; u64 st = 0; HRes r{};
    while (true) {
      if (pos < 0 || pos >= K) { r.ex = pos < 0 ? 0 : 1; break; }
      int a = c[pos], i = s * 6 + a;
      if (m.n[i] < 0) { r.halt = 1; r.us = s; r.ua = a; break; }
      c[pos] = m.w[i]; pos += m.d[i]; s = m.n[i]; st++;
      if (st > icap) { r.loop = icapProof ? 1 : 2; break; }
    }
    u64 nv = 0; for (int i = K - 1; i >= 0; i--) nv = nv * 6 + c[i];
    r.node = mk(nv, 0, base); r.ns = s; r.st = st; r.ap = st; return r;
  }
  HRes adv(u32 id, int side, int s) {
    u64 key = (u64)id * 4 + side * 2 + s; bool f; auto* slot = g_memo.find(key, 0, f); if (f) return store[slot->v];
    if ((++calls & 0x3FFF) == 0) { if (g_stop) throw HAbort{"stop"}; if (tms > 0 && elapsedMs() > tms) throw HAbort{"time"}; }
    HRes out;
    if (N[id].lvl == base) out = leaf(id, side, s);
    else {
      u32 A = N[id].a, B = N[id].b; HRes tot{}; int in = side ? 1 : 0, cside = side, cs = s; u64 iters = 0;
      set<tuple<u32, u32, int>> seen;
      while (true) {
        if (++iters > 8) { auto tk = make_tuple(A, B, in * 2 + cs); if (!seen.insert(tk).second) { tot.loop = 1; tot.node = id; out = tot; goto done; } }
        if (iters > loopCap) throw HAbort{"loopcap"};
        if ((iters & 0x3FF) == 0) { if (g_stop) throw HAbort{"stop"}; if (tms > 0 && elapsedMs() > tms) throw HAbort{"time"}; }
        HRes r = adv(in ? B : A, cside, cs);
        if (in) B = r.node; else A = r.node;
        addSt(tot, r);
        if (r.halt) { tot.halt = 1; tot.us = r.us; tot.ua = r.ua; tot.node = join(A, B); out = tot; goto done; }
        if (r.loop) { tot.loop = r.loop; tot.node = id; out = tot; goto done; }
        if (r.ex == (in ? 1 : 0)) { tot.ex = r.ex; tot.ns = r.ns; tot.node = join(A, B); out = tot; goto done; }
        in = 1 - in; cside = in ? 0 : 1; cs = r.ns;
      }
    }
  done:
    if (store.size() >= memoCap) throw HAbort{"memo"};
    // recursion may have inserted into the memo table; re-probe for our key's slot
    slot = g_memo.find(key, 0, f);
    store.push_back(out); slot->k1 = key; slot->k2 = 0; slot->v = store.size() - 1; slot->gen = g_memo.gen; g_memo.cnt++; return out;
  }
};

static Res eng_hash(const TM& m, const Args& A) {
  int base = A.i("base", 2); Res R;
  u64 nodes = A.u("nodes", 2000000);
  Hash H(m, base, nodes, A.u("memo", nodes), A.u("loopcap", 10000000), A.dbl("tms", 0), A.u("icap", 0));
  int maxlev = A.i("maxlev", 200); double A_tms = A.dbl("tms", 0);
  string tag = " base=" + to_string(base);
  string cps; int cpi = 0; const double cpT[4] = {250, 500, 1000, 2000};
  HRes tot{}; int J = base;  // kept outside try so a timeout can still report the reach (steps completed at root level, a lower bound)
  try {
    u32 a = H.zero(J), b = H.zero(J); int in = 1, cside = 0, cs = 0;
    g_top.reserveFor(nodes); g_top.reset();  // top-level configuration set (flat table; was std::set, ~9% of time)
    u64 topIt = 0, topCap = min<u64>(A.u("topit", 50000000), nodes);
    auto setSt = [&](char c, const string& info) { R.st = c; R.info = info + tag + " lev=" + to_string(J) + " nodes=" + to_string(H.N.size()) + cps;
      if (tot.ovf) { R.ovf = true; R.lg = log2(tot.ap); } R.steps = tot.st; };
    while (true) {
      if (g_stop) throw HAbort{"stop"};
      { double el = elapsedMs(); if (A_tms > 0 && el > A_tms) throw HAbort{"time"};
        // progress snapshots (first root-level return after 250/500/1000/2000 ms): cpT=level:log10(reach):nodes
        while (cpi < 4 && el >= cpT[cpi]) { char bf[64]; snprintf(bf, sizeof bf, " cp%d=%d:%.2f:%zu", (int)cpT[cpi], J, log10(max(1.0, tot.ap)), H.N.size()); cps += bf; cpi++; } }
      if (++topIt > topCap) throw HAbort{"topit"};
      { bool f; u64 k2 = ((u64)b << 2) | (u64)(in * 2 + cs); auto* ts = g_top.find(a, k2, f);
        if (f) { setSt('N', "type=toploop"); return R; }
        ts->k1 = a; ts->k2 = k2; ts->v = 1; ts->gen = g_top.gen; g_top.cnt++; }
      u32 blank = H.zero(J); bool wasBlank = (in ? b : a) == blank;
      HRes r = H.adv(in ? b : a, cside, cs);
      if (in) b = r.node; else a = r.node;
      Hash::addSt(tot, r);
      if (r.halt) { setSt('H', string("u=") + char('A' + r.us) + char('0' + r.ua) + " nu=" + to_string(m.nundef)); return R; }
      if (r.loop) { setSt(r.loop == 1 ? 'N' : 'U', r.loop == 1 ? "type=nodeloop" : "reason=leafcap"); return R; }
      if (wasBlank && r.ex == in && r.ns == cs) { setSt('N', "type=runaway"); return R; }
      if (r.ex == in) { // escaped the root on the side we were heading
        if (J >= maxlev) { setSt('U', "reason=maxlev lg=" + to_string((int)log2(max<double>(1, tot.ap)))); return R; }
        u32 root = H.join(a, b); u32 z = H.zero(J + 1);
        if (in) { a = root; b = z; cside = 0; } else { a = z; b = root; cside = 1; }
        J++; cs = r.ns;
      } else { in = 1 - in; cside = in ? 0 : 1; cs = r.ns; }
    }
  } catch (HAbort& e) {
    R.st = 'U'; R.info = string("reason=") + e.why + tag + " lev=" + to_string(J) + " nodes=" + to_string(H.N.size()) + " memo=" + to_string(H.store.size()) + cps;
    R.steps = tot.st; if (tot.ovf) { R.ovf = true; R.lg = log2(tot.ap); } return R;  // steps = reach lower bound
  }
}
