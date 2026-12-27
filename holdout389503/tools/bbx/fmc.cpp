// fmc -- fastmacro with generalised translated-cycler detection (session 14).
// Block macro machine (k cells per block, 1<=k<=9, grid offset off), run-length tape, chain steps, LANES machines
// interleaved per thread, deterministic iteration cap. Usage:
//   fmc --list=F --ids=F --out=F [--k=6 --off=0 --cap=N --part=p --nparts=n --win=4096 --cyc=1]
// Output (TSV): id status steps iterations info $        status H halt / N non-halting / U undecided
//
// Non-halting proofs.  Every N row carries a certificate t1 t2 D (micro steps, micro steps, cells):
//   the configuration at step t2 equals the one at step t1 translated by D cells, on everything the machine can
//   read from then on.  verify_tcyc.cpp re-checks exactly that by its own simulation.
// Detection sites (none of them touches the hot path):
//   * "blank events": the head is about to enter a block and that block and everything beyond it is blank.
//     With the same state and direction as at an earlier blank event, the two right (left) half-tapes are identical;
//     it remains to compare the blocks behind the head, as deep as the head went back in between.  Any shift,
//     including zero.  Snapshots: doubling in the event count, at 3*2^j as well, plus a short window.
//   * blank runaway with one or two states (decided at the blank event from the blank-block transitions).
//   * in-place cycler away from the blank ends: the whole block tape repeats (probe at doubling iteration counts).
//   * a loop inside a single block.
#include "common.h"
#include "macro.h"
#include <sys/mman.h>
#ifndef LANES
#define LANES 3
#endif
typedef __int128 i128;
struct E { u64 c; u32 v; };
static const size_t CAPR = 4000000;
static const size_t CAPT = 512;
static const u64 PROBE = 1ULL << 14;
static int K = 6; static u32 NB = 46656; static u64 ICAP;

struct BR { u32 v; int nd, ns; bool halt, loop; u64 steps; int us, ua; };
// run the micro machine inside one block from (state s, entry side) until it leaves, halts or exceeds icap
static BR runBlock(const TM& m, int s, int side, u32 v) {
  u8 c[16]; for (int i = 0; i < K; i++) { c[i] = v % 6; v /= 6; }
  int pos = side ? K - 1 : 0; u64 st = 0; BR r{};
  while (pos >= 0 && pos < K) {
    int i = s * 6 + c[pos];
    if (m.n[i] < 0) { r.halt = true; r.us = s; r.ua = c[pos]; break; }
    c[pos] = m.w[i]; pos += m.d[i]; s = m.n[i];
    if (++st > ICAP) { r.loop = true; break; }
  }
  u32 nv = 0; for (int i = K - 1; i >= 0; i--) nv = nv * 6 + c[i];
  r.v = nv; r.nd = pos >= K; r.ns = s; r.steps = st; return r;
}
// exact repeat inside a block (Brent); gives step offsets a<b with identical (state,pos,content)
static bool blockCycle(const TM& m, int s, int side, u32 v, u64& a, u64& b) {
  struct C { u8 c[16]; int pos, s; } cur{}, snap{};
  for (int i = 0; i < K; i++) { cur.c[i] = v % 6; v /= 6; }
  cur.pos = side ? K - 1 : 0; cur.s = s; snap = cur; u64 at = 0, t = 0, next = 1;
  while (t < 2000000000ULL) {
    int i = cur.s * 6 + cur.c[cur.pos]; if (m.n[i] < 0) return false;
    cur.c[cur.pos] = m.w[i]; cur.pos += m.d[i]; cur.s = m.n[i]; t++;
    if (cur.pos < 0 || cur.pos >= K) return false;
    if (cur.pos == snap.pos && cur.s == snap.s && !memcmp(cur.c, snap.c, K)) { a = at; b = t; return true; }
    if (t >= next) { snap = cur; at = t; next = t * 2; }
  }
  return false;
}

// table entry: nv(26) nd(1) ns(1) halt(1) loop(1) chain(1) valid(1) | steps(32) in the high half
static const u64 F_ND = 1ULL << 26, F_NS = 1ULL << 27, F_HALT = 1ULL << 28, F_LOOP = 1ULL << 29, F_CHAIN = 1ULL << 30, E_VALID = 1ULL << 31;

struct RecSnap { bool valid = false, cut = false; int s = 0; i64 pos = 0, far_ = 0; u128 steps = 0; vector<E> behind; u64 have = 0; };
struct Side { u64 n = 0, next2 = 1, next3 = 3; RecSnap q[3]; };


struct Lane {
  TM m; u32 id; bool active = false, det = false; u64 probeGap = 0;
  u64* T = nullptr; vector<u32> touched;
  E* tape[2] = {nullptr, nullptr}; E* top[2]; int d, s; u64 it; u128 total;
  u64 limit; i64 pos, lo, hi; // block index of the block about to be processed, and its range since the last blank event
  Side side[2]; BR blank[2][2]; bool haveBlank = false;
};

// compare the w blocks nearest the head of two run stacks (back = nearest, below index 0 is blank for ever)
static bool sameTop(const E* a, size_t na, const E* b, size_t nb, u64 w) {
  size_t i = na, j = nb; u64 ca = 0, cb = 0; u32 va = 0, vb = 0; const u64 INF = ~0ULL;
  while (w) {
    if (!ca) { if (i) { --i; va = a[i].v; ca = a[i].c; } else { va = 0; ca = INF; } }
    if (!cb) { if (j) { --j; vb = b[j].v; cb = b[j].c; } else { vb = 0; cb = INF; } }
    if (va != vb) return false;
    u64 t = min(min(ca, cb), w); ca -= t; cb -= t; w -= t;
  }
  return true;
}
static bool sameAll(const vector<E>& a, const E* lo, const E* top) {
  size_t n = top - lo; if (a.size() != n) return false;
  for (size_t i = n; i--;) if (a[i].v != lo[i + 1].v || a[i].c != lo[i + 1].c) return false;
  return true;
}
static void takeRec(RecSnap& q, const Lane& l, int beh, bool trunc) {
  q.valid = true; q.s = l.s; q.pos = q.far_ = l.pos; q.steps = l.total;
  const E* b = l.tape[beh] + 1; size_t n = l.top[beh] - l.tape[beh];
  q.cut = trunc && n > CAPT;
  if (q.cut) { q.behind.assign(b + n - CAPT, b + n); q.have = 0; for (auto& r : q.behind) q.have += r.c; }
  else q.behind.assign(b, b + n);
}

static string cert(const char* type, u128 t1, u128 t2, i128 D) {
  return string("type=") + type + " t1=" + u128s(t1) + " t2=" + u128s(t2) + " D=" + (D < 0 ? "-" + u128s((u128)(-D)) : u128s((u128)D));
}

int main(int argc, char** argv) {
  Args A; A.parse(argc, argv, 1);
  const u64 cap = A.u("cap", 100000000ULL);
  // detection runs only for the last A.det of the iteration budget (a cycle, once begun, never stops)
  const double detFrac = A.dbl("det", 0.5);
  K = A.i("k", 6); const int off = A.i("off", 0); const bool cyc = A.i("cyc", 1) != 0; const u64 WIN = A.u("win", 4096);
  if (K < 1 || K > 10 || off < 0 || off >= K) return 2;
  NB = 1; for (int i = 0; i < K; i++) NB *= 6;
  ICAP = min<u64>(2ULL * K * NB + 2, 20000000ULL);
  const bool icapProof = ICAP >= 2ULL * K * NB + 2;
  vector<string> lines; { ifstream f(A.s("list")); string l; while (getline(f, l)) if (!l.empty()) lines.push_back(l); }
  vector<u32> ids; { ifstream f(A.s("ids")); u64 x; while (f >> x) ids.push_back(x); }
  int part = A.i("part", 0), nparts = A.i("nparts", 1);
  unordered_set<u32> done; { ifstream f(A.s("out")); string l; while (getline(f, l)) if (!l.empty() && l.back() == '$') done.insert(atoll(l.c_str())); }
  FILE* fo = fopen(A.s("out").c_str(), "a"); if (!fo) return 1;
  signal(SIGINT, onsig); signal(SIGTERM, onsig);
  const string tag = " k=" + to_string(K) + " off=" + to_string(off);
  size_t next = 0;
  static Lane L[LANES];
  for (auto& l : L) { l.T = (u64*)mmap(nullptr, (size_t)NB * 32, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0); if (l.T == MAP_FAILED) l.T = nullptr; for (int j = 0; j < 2; j++) l.tape[j] = (E*)malloc(sizeof(E) * (CAPR + 8)); if (!l.T) return 3; }

  auto emit = [&](Lane& l, char st, u128 steps, const string& info) {
    fprintf(fo, "%u\t%c\t%s\t%llu\t%s%s\t$\n", l.id, st, u128s(steps).c_str(), (unsigned long long)l.it, info.c_str(), tag.c_str()); fflush(fo); l.active = false; };
  auto halted = [&](Lane& l, u128 steps, const BR& r) {
    emit(l, 'H', steps, string("u=") + char('A' + r.us) + char('0' + r.ua) + " nu=" + to_string(l.m.nundef)); };
  auto blockloop = [&](Lane& l, int s, int side, u32 v) {
    u64 a, b; if (blockCycle(l.m, s, side, v, a, b)) emit(l, 'N', l.total + b, cert("blockloop", l.total + a, l.total + b, 0));
    else emit(l, 'U', l.total, "reason=blockcap"); };

  auto push = [&](Lane& l, int sd, u32 v, u64 c) __attribute__((always_inline)) -> bool {
    E* t = l.top[sd];
    if (t->v == v) { if (t != l.tape[sd] && __builtin_add_overflow(t->c, c, &t->c)) return false; }
    else { if ((size_t)(t - l.tape[sd]) >= CAPR) return false; *++t = {c, v}; l.top[sd] = t; }
    return true;
  };
  auto start = [&](Lane& l) {
    while (next < ids.size()) {
      size_t n = next++; if ((int)(n % nparts) != part) continue; u32 id = ids[n]; if (done.count(id)) continue;
      l.id = id; if (!parseTM(lines[id], l.m)) continue;
      if (K >= 9) { madvise(l.T, (size_t)NB * 32, MADV_DONTNEED); } else for (u32 key : l.touched) l.T[key] = 0; l.touched.clear();
      l.it = 0; l.total = 0; l.active = true; l.haveBlank = false;
      for (int j = 0; j < 2; j++) { l.tape[j][0] = {0, 0}; l.top[j] = l.tape[j]; Side& S = l.side[j]; S.n = 0; S.next2 = 1; S.next3 = 3; for (auto& q : S.q) q.valid = false; }
      l.det = false; l.limit = cyc ? (u64)(cap * (1.0 - min(1.0, max(0.0, detFrac)))) : cap;
      // initial block: head at cell `off` of block 0, state A
      u8 c[16] = {0}; int s = 0, p = off; u64 st = 0; bool h = false;
      while (p >= 0 && p < K) {
        int i = s * 6 + c[p]; if (l.m.n[i] < 0) { h = true; break; }
        c[p] = l.m.w[i]; p += l.m.d[i]; s = l.m.n[i];
        if (++st > ICAP) break;
      }
      l.total = st;
      if (h) { BR r{}; r.us = s; r.ua = c[p]; halted(l, st, r); continue; }
      if (p >= 0 && p < K) { emit(l, 'U', st, "reason=firstblock"); continue; }
      u32 nv = 0; for (int i = K - 1; i >= 0; i--) nv = nv * 6 + c[i];
      l.d = p >= K; l.s = s; l.pos = l.d ? 1 : -1; l.lo = l.hi = l.pos;
      if (nv) push(l, 1 - l.d, nv, 1);
      return;
    }
  };
  auto fallback = [&](Lane& l) { // counts left 64 bits: exact reference engine; only its halts are kept
    Args B; B.kv["k"] = to_string(K); B.kv["off"] = to_string(off); B.kv["ms"] = to_string(cap);
    if (K > 6) { emit(l, 'U', l.total, "reason=big"); return; }
    Res r = macro_one(l.m, K, off, B);
    if (r.st == 'H') emit(l, 'H', r.steps, r.info.substr(0, r.info.find(" mi=")) + " fallback=1");
    else emit(l, 'U', r.steps, "reason=big fallback=1"); };

  // in-place cycler away from the blank ends: follow a copy of the configuration for up to PROBE moves
  auto probe = [&](Lane& l) __attribute__((noinline)) -> bool {
    static vector<E> t[2], z[2];
    for (int j = 0; j < 2; j++) { t[j].assign(l.tape[j], l.top[j] + 1); z[j] = t[j]; }
    if (t[0].size() + t[1].size() > 20000) return false;
    int d = l.d, s = l.s; i64 pos = 0; u128 total = 0;
    for (u64 n = 0; n < PROBE; n++) {
      int side = d ^ 1; u32 v = t[d].back().v;
      BR r = runBlock(l.m, s, side, v);
      if (r.halt || r.loop) return false;
      auto put = [&](int sd, u32 nv, u64 c) { E& b = t[sd].back(); if (b.v == nv) { if (t[sd].size() > 1) b.c += c; } else t[sd].push_back({c, nv}); };
      if (r.nd == d && r.ns == s) {
        if (t[d].size() == 1) return false;
        u64 c = t[d].back().c; t[d].pop_back(); put(side, r.v, c); total += (u128)c * r.steps; pos += d ? (i64)c : -(i64)c;
      } else {
        if (t[d].size() > 1 && --t[d].back().c == 0) t[d].pop_back();
        put(r.nd ^ 1, r.v, 1); total += r.steps; d = r.nd; s = r.ns; pos += 2 * r.nd - 1;
      }
      if (pos == 0 && d == l.d && s == l.s && t[0].size() == z[0].size() && t[1].size() == z[1].size()) {
        bool same = true;
        for (int j = 0; j < 2 && same; j++) for (size_t i = t[j].size(); i-- > 1;) if (t[j][i].v != z[j][i].v || t[j][i].c != z[j][i].c) { same = false; break; }
        if (same) { emit(l, 'N', l.total + total, cert("cycler", l.total, l.total + total, 0)); return true; }
      }
    }
    return false;
  };

  // the head is about to enter all-blank territory on side d; returns true if the lane was decided
  auto blankEvent = [&](Lane& l) __attribute__((noinline)) -> bool {
    const int d = l.d, beh = d ^ 1;
    for (int sd = 0; sd < 2; sd++) for (auto& q : l.side[sd].q) if (q.valid) q.far_ = sd ? min(q.far_, l.lo) : max(q.far_, l.hi);
    l.lo = l.hi = l.pos;
    // runaway: blank blocks never turn the head back
    {
      int side = d ^ 1;
      if (__builtin_expect(!l.haveBlank, 0)) { for (int x = 0; x < 2; x++) for (int y = 0; y < 2; y++) l.blank[x][y] = runBlock(l.m, x, y, 0); l.haveBlank = true; }
      const BR& a = l.blank[l.s][side];
      if (!a.halt && !a.loop && a.nd == d) {
        if (a.ns == l.s) { emit(l, 'N', l.total + a.steps, cert("runaway", l.total, l.total + a.steps, d ? K : -K)); return true; }
        const BR& b = l.blank[a.ns][side];
        if (!b.halt && !b.loop && b.nd == d) {
          if (b.ns == l.s) { emit(l, 'N', l.total + a.steps + b.steps, cert("runaway", l.total, l.total + a.steps + b.steps, d ? 2 * K : -2 * K)); return true; }
          if (b.ns == a.ns) { emit(l, 'N', l.total + a.steps + b.steps, cert("runaway", l.total + a.steps, l.total + a.steps + b.steps, d ? K : -K)); return true; }
        }
      }
    }
    Side& S = l.side[d];
    const E* b = l.tape[beh] + 1; const size_t nb = l.top[beh] - l.tape[beh];
    for (auto& q : S.q) {
      if (!q.valid || q.s != l.s) continue;
      // The blank edge must not have retreated towards the data: if it did, the machine goes on to read ever further
      // into the other half-tape, and comparing only the revisited blocks proves nothing.
      if (d ? l.pos < q.pos : l.pos > q.pos) continue;
      u64 w = (u64)(d ? q.pos - q.far_ : q.far_ - q.pos);   // blocks behind the snapshot position that were revisited
      if (q.cut && w > q.have) continue;
      if (sameTop(q.behind.data(), q.behind.size(), b, nb, w)) {
        i128 D = (i128)(l.pos - q.pos) * K;
        emit(l, 'N', l.total, cert(D > 0 ? "tcyc_R" : D < 0 ? "tcyc_L" : "cycler", q.steps, l.total, D)); return true;
      }
    }
    u64 n = ++S.n;
    if (n == S.next2) { takeRec(S.q[0], l, beh, false); S.next2 *= 2; }
    if (n == S.next3) { takeRec(S.q[1], l, beh, false); S.next3 *= 2; }
    if (WIN && n % WIN == 0) takeRec(S.q[2], l, beh, true);
    return false;
  };

  // one macro move of one lane.  DET: track position/excursion and test for cycles.
  auto step = [&]<bool DET>(Lane& l) __attribute__((always_inline)) {
    int d = l.d, s = l.s; E* src = l.top[d]; u32 v = src->v; int side = d ^ 1;
    if constexpr (DET) { if (__builtin_expect(src == l.tape[d], 0)) { if (blankEvent(l)) { start(l); return; } } }
    size_t key = ((size_t)v * 2 + side) * 2 + s; u64 e = l.T[key];
    if (__builtin_expect(!e, 0)) {
      BR r = runBlock(l.m, s, side, v);
      e = (u64)r.v | (r.nd ? F_ND : 0) | (r.ns ? F_NS : 0) | (r.halt ? F_HALT : 0) | (r.loop ? F_LOOP : 0) | E_VALID
          | ((!r.halt && !r.loop && r.nd == d && r.ns == s) ? F_CHAIN : 0) | (r.steps << 32);
      l.T[key] = e; l.touched.push_back((u32)key);
    }
    u32 nv = e & 0x3ffffff; u64 st = e >> 32;
    if (__builtin_expect(e & (F_HALT | F_LOOP), 0)) {
      if (e & F_HALT) { BR r = runBlock(l.m, s, side, v); halted(l, l.total + r.steps, r); }
      else blockloop(l, s, side, v);
      start(l); return;
    }
    if (e & F_CHAIN) {
      if (__builtin_expect(src == l.tape[d], 0)) { emit(l, 'N', l.total + st, cert("runaway", l.total, l.total + st, d ? K : -K)); start(l); return; }
      u64 c = src->c; u128 add = (u128)c * st;
      if (__builtin_expect(__builtin_add_overflow(l.total, add, &l.total), 0)) { fallback(l); start(l); return; }
      l.top[d] = src - 1;
      if constexpr (DET) l.pos += d ? (i64)c : -(i64)c;
      E* dst = l.top[side];
      if (dst->v == nv) { if (dst != l.tape[side] && __builtin_add_overflow(dst->c, c, &dst->c)) { fallback(l); start(l); return; } }
      else { *++dst = {c, nv}; l.top[side] = dst; }
    } else {
      l.total += st;
      if constexpr (DET) { l.lo = l.pos < l.lo ? l.pos : l.lo; l.hi = l.pos > l.hi ? l.pos : l.hi; }
      if (src != l.tape[d] && --src->c == 0) l.top[d] = src - 1;
      int nd = (e >> 26) & 1, ps = nd ^ 1;
      E* dst = l.top[ps];
      if (dst->v == nv) { if (dst != l.tape[ps] && __builtin_add_overflow(dst->c, (u64)1, &dst->c)) { fallback(l); start(l); return; } }
      else { *++dst = {1, nv}; l.top[ps] = dst; }
      l.d = nd; l.s = (e >> 27) & 1;
      if constexpr (DET) l.pos += 2 * nd - 1;
      if (__builtin_expect((size_t)((l.top[0] - l.tape[0]) + (l.top[1] - l.tape[1])) > CAPR, 0)) { emit(l, 'U', l.total, "reason=runs"); start(l); return; }
    }
  };
  // reached l.limit: end of the plain phase, a probe point, or the cap
  auto limit = [&](Lane& l) __attribute__((noinline)) -> bool {
    if (l.it >= cap) { emit(l, 'U', l.total, "reason=iters runs=" + to_string((l.top[0] - l.tape[0]) + (l.top[1] - l.tape[1]))); return true; }
    if (!l.det) { l.det = true; l.pos = l.lo = l.hi = 0; l.probeGap = 1ULL << 16; }
    else if (probe(l)) return true;
    l.limit = min<u64>(cap, l.it + l.probeGap); l.probeGap *= 2;
    return false;
  };

  for (auto& l : L) start(l);
  while (!g_stop) {
    int live = 0;
    for (int q = 0; q < 4096; q++) {
#pragma GCC unroll 8
      for (int i = 0; i < LANES; i++) {
        Lane& l = L[i]; if (__builtin_expect(!l.active, 0)) continue;
        if (__builtin_expect(l.it >= l.limit, 0)) { if (limit(l)) { start(l); continue; } }
        ++l.it;
        if (l.det) step.template operator()<true>(l); else step.template operator()<false>(l);
      }
    }
    for (auto& l : L) live += l.active;
    if (!live) break;
  }
  fclose(fo); return 0;
}
