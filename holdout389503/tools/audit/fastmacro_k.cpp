// fastmacro: same block-macro algorithm as macro.h (k=6, off=0) with a deterministic iteration cap,
// packed flat transition table and LANES machines interleaved per thread. Same output as `bbx macro --ms=CAP`.
// Falls back to the reference engine if a run count leaves 64 bits.
#include "common.h"
#include "macro.h"
#ifndef LANES
#define LANES 4
#endif
static int K = 6; static u32 NB = 46656;
struct E { u64 c; u32 v; };
struct Lane {
  TM m; u32 id; bool active = false; MacroSim* S = nullptr;
  vector<u64> T; E* tape[2] = {nullptr, nullptr}; E* top[2]; int d, s; u64 it; u128 total; double t0;
};
static const size_t CAPR = 1000000;
int main(int argc, char** argv) {
  Args A; A.parse(argc, argv, 1);
  const u64 cap = A.u("cap", 100000000ULL);
  K = A.i("k", 6); NB = 1; for (int i = 0; i < K; i++) NB *= 6;
  vector<string> lines; { ifstream f(A.s("list")); string l; while (getline(f, l)) if (!l.empty()) lines.push_back(l); }
  vector<u32> ids; { ifstream f(A.s("ids")); u64 x; while (f >> x) ids.push_back(x); }
  int part = A.i("part", 0), nparts = A.i("nparts", 1);
  unordered_set<u32> done; { ifstream f(A.s("out")); string l; while (getline(f, l)) if (!l.empty() && l.back() == '$') done.insert(atoll(l.c_str())); }
  FILE* fo = fopen(A.s("out").c_str(), "a"); if (!fo) return 1;
  signal(SIGINT, onsig); signal(SIGTERM, onsig);
  size_t next = 0;
  Lane L[LANES];
  for (auto& l : L) { l.T.assign((size_t)NB * 4, 0); for (int j = 0; j < 2; j++) l.tape[j] = new E[CAPR + 8]; }
  auto emit = [&](Lane& l, char st, u128 steps, const string& info) {
    fprintf(fo, "%u\t%c\t%s\t%llu\t%s\t$\n", l.id, st, u128s(steps).c_str(), (unsigned long long)l.it, info.c_str()); fflush(fo); l.active = false; };
  const string tag = " k=" + to_string(K) + " off=0";
  auto start = [&](Lane& l) {
    while (next < ids.size()) {
      size_t k = next++; if ((int)(k % nparts) != part) continue; u32 id = ids[k]; if (done.count(id)) continue;
      l.id = id; parseTM(lines[id], l.m); delete l.S; l.S = new MacroSim(l.m, K, min<u64>(2ULL * K * NB + 2, 20000000ULL), 2000000, true);
      memset(l.T.data(), 0, l.T.size() * 8); l.it = 0; l.total = 0; l.active = true;
      for (int j = 0; j < 2; j++) { l.tape[j][0] = {0, 0}; l.top[j] = l.tape[j]; }
      BlkRes r0 = l.S->run(0, 0, 0); l.total = r0.steps;
      if (r0.halt) { emit(l, 'H', l.total, string("u=") + char('A' + r0.us) + char('0' + r0.ua) + " nu=" + to_string(l.m.nundef) + " k=" + to_string(K)); continue; }
      if (r0.loop) { emit(l, 'N', l.total, "type=blockloop"); continue; }
      l.d = r0.dir > 0; l.s = r0.ns;
      if (r0.v) *++l.top[1 - l.d] = {1, r0.v};
      return;
    }
  };
  auto fallback = [&](Lane& l) { // exact reference engine with the same iteration cap
    Args B; B.kv["k"] = to_string(K); B.kv["off"] = "0"; B.kv["ms"] = to_string(cap);
    Res r = macro_one(l.m, K, 0, B); emit(l, r.st, r.steps, r.info + " fallback=1"); };
  for (auto& l : L) start(l);
  const int BURST = 1;
  while (!g_stop) {
    int live = 0;
    for (int q = 0; q < 4096; q++) {
#pragma GCC unroll 8
      for (int i = 0; i < LANES; i++) {
        Lane& l = L[i]; if (__builtin_expect(!l.active, 0)) continue;
        if (__builtin_expect(++l.it > cap, 0)) { emit(l, 'U', l.total, "reason=iters runs=" + to_string((l.top[0] - l.tape[0]) + (l.top[1] - l.tape[1])) + tag); start(l); continue; }
        int d = l.d, s = l.s; E* src = l.top[d]; u32 v = src->v; int side = d ^ 1;
        size_t key = ((size_t)v * 2 + side) * 2 + s; u64 e = l.T[key];
        if (__builtin_expect(!e, 0)) {
          BlkRes r = l.S->run(s, side ? K - 1 : 0, v);
          int nd = r.dir > 0;
          e = (u64)r.v | ((u64)nd << 16) | ((u64)r.ns << 17) | ((u64)(r.halt != 0) << 18) | ((u64)(r.loop != 0) << 19) | (1ULL << 20) | ((u64)(!r.halt && !r.loop && nd == d && r.ns == s) << 21) | ((u64)r.steps << 32);
          l.T[key] = e;
        }
        u32 nv = e & 0xffff; u64 st = e >> 32;
        if (__builtin_expect(e & (3ULL << 18), 0)) {
          if (e & (1ULL << 18)) { BlkRes r = l.S->run(s, side ? K - 1 : 0, v); l.total += r.steps; emit(l, 'H', l.total, string("u=") + char('A' + r.us) + char('0' + r.ua) + " nu=" + to_string(l.m.nundef) + " mi=" + to_string(l.it) + tag); }
          else emit(l, 'N', l.total, "type=blockloop" + tag);
          start(l); continue;
        }
        if (e & (1ULL << 21)) { // chain step
          if (__builtin_expect(src == l.tape[d], 0)) { emit(l, 'N', l.total, "type=runaway" + tag); start(l); continue; }
          u64 c = src->c; u128 add = (u128)c * st;
          if (__builtin_expect(__builtin_add_overflow(l.total, add, &l.total), 0)) { fallback(l); start(l); continue; }
          l.top[d] = src - 1;
          E* dst = l.top[side];
          if (dst->v == nv) { if (dst != l.tape[side] && __builtin_add_overflow(dst->c, c, &dst->c)) { fallback(l); start(l); continue; } }
          else { *++dst = {c, nv}; l.top[side] = dst; }
        } else {
          l.total += st;
          if (src != l.tape[d] && --src->c == 0) l.top[d] = src - 1;
          int nd = (e >> 16) & 1, ps = nd ^ 1;
          E* dst = l.top[ps];
          if (dst->v == nv) { if (dst != l.tape[ps] && __builtin_add_overflow(dst->c, (u64)1, &dst->c)) { fallback(l); start(l); continue; } }
          else { *++dst = {1, nv}; l.top[ps] = dst; }
          l.d = nd; l.s = (e >> 17) & 1;
          if (__builtin_expect((size_t)((l.top[0] - l.tape[0]) + (l.top[1] - l.tape[1])) > CAPR, 0)) { emit(l, 'U', l.total, "reason=runs" + tag); start(l); continue; }
        }
      }
    }
    for (auto& l : L) live += l.active;
    if (!live) break;
  }
  fclose(fo); return 0;
}
