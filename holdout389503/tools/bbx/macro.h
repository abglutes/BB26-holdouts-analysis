// macro.h -- block-macro accelerator: tape recoded into k-cell blocks (grid offset `off`), run-length encoded,
// lazily memoised block transitions, "chain steps" (a whole run of identical blocks crossed in one move),
// blank-runaway detection, in-block infinite-loop proofs.
// Params: k=3 (list ok: k=2,3,4)  off=0 (list ok)  ms=1e8 (macro iterations)  steps=1e30 (micro cap)  memo=2e6  memopol=clear|stop
//         runs=1e6 (max runs per side)  icap=auto  tms=0 (cpu ms)
#pragma once
#include "common.h"

struct BlkRes { u32 v; i8 dir, ns, halt, us, ua, loop; u32 steps; bool ok = false; };

struct MacroSim {
  const TM& m; int k; u32 P6[14]; u64 icap; size_t memocap; bool clearPol;
  unordered_map<u64, u32> memo; vector<BlkRes> store; u64 memoClears = 0; bool icapProof; vector<BlkRes> flat; bool useFlat = false;
  MacroSim(const TM& m_, int k_, u64 icap_, size_t mc, bool cp) : m(m_), k(k_), icap(icap_), memocap(mc), clearPol(cp) {
    P6[0] = 1; for (int i = 1; i < 14; i++) P6[i] = (u64)P6[i - 1] * 6 > 0xffffffffULL ? 0 : P6[i - 1] * 6;
    u64 bound = 2ULL * k * P6[k] + 2; icapProof = icap >= bound;
    if (k <= 6 && P6[k]) { useFlat = true; flat.assign((size_t)P6[k] * 4, BlkRes()); }
  }
  // run micro machine inside block v from (s,pos) until exit/halt/cap
  BlkRes run(int s, int pos, u32 v) {
    u8 c[14]; for (int i = 0; i < k; i++) { c[i] = v % 6; v /= 6; }
    u64 st = 0; BlkRes r{}; r.halt = 0; r.loop = 0;
    while (true) {
      if (pos < 0 || pos >= k) { r.dir = pos < 0 ? -1 : 1; break; }
      int a = c[pos], i = s * 6 + a;
      if (m.n[i] < 0) { r.halt = 1; r.us = s; r.ua = a; r.dir = 0; break; }
      c[pos] = m.w[i]; pos += m.d[i]; s = m.n[i]; st++;
      if (st > icap) { r.loop = 1; break; }
    }
    u32 nv = 0; for (int i = k - 1; i >= 0; i--) nv = nv * 6 + c[i];
    r.v = nv; r.ns = s; r.steps = (u32)st; return r;
  }
  const BlkRes& edge(int s, int side, u32 v) { // side 0: enter at cell 0 (moving right), side 1: at cell k-1
    u64 key = ((u64)v * 2 + side) * 2 + s;
    if (useFlat) { BlkRes& f = flat[key]; if (!f.ok) { f = run(s, side ? k - 1 : 0, v); f.ok = true; } return f; }
    auto it = memo.find(key);
    if (it != memo.end()) return store[it->second];
    if (memo.size() >= memocap) { if (clearPol) { memo.clear(); store.clear(); memoClears++; } else { static BlkRes tmp; tmp = run(s, side ? k - 1 : 0, v); return tmp; } }
    store.push_back(run(s, side ? k - 1 : 0, v)); memo[key] = store.size() - 1; return store.back();
  }
};

struct Run { u32 v; u128 c; };

static Res macro_one(const TM& m, int k, int off, const Args& A) {
  Res R;
  const u64 maxIter = A.u("ms", 100000000ULL);
  const u128 maxSteps = (u128)A.dbl("steps", 1e30);
  const size_t runCap = A.u("runs", 1000000);
  const double tms = A.dbl("tms", 0);
  u64 bound = 2ULL * k * (u64)pow(6, k) + 2;
  u64 icap = A.u("icap", min<u64>(bound, 20000000ULL));
  MacroSim S(m, k, icap, A.u("memo", 2000000), A.s("memopol", "clear") != "stop");
  vector<Run> st[2]; // st[0] = left of head (back = nearest), st[1] = right
  u128 total = 0; bool ovf = false;
  auto fin = [&](char c, const string& info) { R.st = c; R.info = info; R.steps = total; R.ovf = ovf; if (ovf) R.lg = 127; return R; };
  auto push = [&](int side, u32 v, u128 c) -> bool { // false on overflow
    auto& s = st[side];
    if (!s.empty() && s.back().v == v) { u128 x; if (__builtin_add_overflow(s.back().c, c, &x)) return false; s.back().c = x; }
    else if (!(s.empty() && v == 0)) s.push_back({v, c});
    return true;
  };
  // initial: head at cell `off` of block 0, state A
  BlkRes r0 = S.run(0, off, 0);
  total += r0.steps;
  if (r0.halt) return fin('H', string("u=") + char('A' + r0.us) + char('0' + r0.ua) + " nu=" + to_string(m.nundef) + " k=" + to_string(k));
  if (r0.loop) return fin(S.icapProof ? 'N' : 'U', S.icapProof ? "type=blockloop" : "reason=blockcap");
  int d = r0.dir > 0 ? 1 : 0, s = r0.ns; // moving direction (1 right)
  if (!push(1 - d, r0.v, 1)) return fin('U', "reason=big");
  u64 it = 0;
  string tag = " k=" + to_string(k) + " off=" + to_string(off);
  while (true) {
    if (g_stop) return fin('U', "reason=stop" + tag);
    if (++it > maxIter) return fin('U', "reason=iters runs=" + to_string(st[0].size() + st[1].size()) + tag);
    if ((it & 0xFFFF) == 0 && tms > 0 && elapsedMs() > tms) return fin('U', "reason=time" + tag);
    if (total > maxSteps) return fin('U', "reason=steps" + tag);
    auto& src = st[d]; int side = d ? 0 : 1;
    u32 v2 = src.empty() ? 0 : src.back().v;
    BlkRes r = S.edge(s, side, v2);
    if (r.halt) { total += r.steps; return fin('H', string("u=") + char('A' + r.us) + char('0' + r.ua) + " nu=" + to_string(m.nundef) + " mi=" + to_string(it) + tag); }
    if (r.loop) return fin(S.icapProof ? 'N' : 'U', (S.icapProof ? "type=blockloop" : "reason=blockcap") + tag);
    int nd = r.dir > 0 ? 1 : 0;
    if (nd == d && r.ns == s) { // chain step
      if (src.empty()) return fin('N', "type=runaway" + tag);
      u128 c = src.back().c, add;
      if (__builtin_mul_overflow(c, (u128)r.steps, &add) || __builtin_add_overflow(total, add, &total)) { ovf = true; return fin('U', "reason=big" + tag); }
      src.pop_back(); if (!push(1 - d, r.v, c)) { ovf = true; return fin('U', "reason=big" + tag); }
      continue;
    }
    total += r.steps;
    if (!src.empty()) { if (--src.back().c == 0) src.pop_back(); }
    if (!push(1 - nd, r.v, 1)) { ovf = true; return fin('U', "reason=big" + tag); }
    d = nd; s = r.ns;
    if (st[0].size() + st[1].size() > runCap) return fin('U', "reason=runs" + tag);
  }
}

static vector<int> parseList(const string& s, int d) { vector<int> v; stringstream ss(s); string t; while (getline(ss, t, ',')) if (!t.empty()) v.push_back(atoi(t.c_str())); if (v.empty()) v.push_back(d); return v; }

static Res eng_macro(const TM& m, const Args& A) {
  vector<int> ks = parseList(A.s("k", "3"), 3), offs = parseList(A.s("off", "0"), 0);
  Res last;
  for (int k : ks) for (int o : offs) {
    if (o >= k) continue;
    Res r = macro_one(m, k, o, A); last = r;
    if (r.st != 'U') return r;
  }
  return last;
}
