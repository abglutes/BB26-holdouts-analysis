// direct2.h -- "d2": purely direct, multi-lane interleaved Turing-machine simulator (no macro / hash / skipping).
//
// Design (see reports/report_session5_direct2.md):
//  * Kernel: K machines ("lanes") are stepped in lock-step, B steps per batch, with NO per-step checks.
//      - one 4-byte table entry per (state,symbol): {write, dir, next-state-base, live}
//      - the cells left/right of the head are pre-loaded and selected with a cmov, so the loop-carried
//        dependency is  entry-load -> select -> index  (~7 cycles) instead of  entry-load -> add -> tape-load -> add
//      - interleaving K independent machines hides that latency (throughput-bound, not latency-bound)
//      - undefined transitions are absorbing "trap" rows (12 traps, one per undefined (state,symbol)); step counting
//        is exact: cnt += live, live=0 on the undefined cell and in every trap row.  So a halt is detected at the next
//        batch boundary with the exact step count and the exact undefined cell.
//  * Everything else happens at batch boundaries (every B steps): tape growth, halt decode, step cap, and proofs.
//      - Brent-style snapshots of the whole tape at geometrically spaced times, compared at every boundary.
//      - cycler (D=0): same state, same head position, identical tape.
//      - translated cycler (D!=0): same state, head moved by D, and  C2[x+D]==C1[x]  for all x>=m (D>0) / x<=M (D<0),
//        where m/M bound the head excursion between the two snapshots (sound bound from the boundary positions:
//        between boundaries the head cannot dip more than (B-|dp|)/2 beyond them).  By induction the whole run then
//        repeats forever shifted by D (right half-tape argument), i.e. a proof of non-halting.
//      - detection happens only at boundaries, so a (translated) cycler with period P is found once (t2-t1) is a
//        multiple of P that is also a multiple of B (and the snapshot is old enough); this is a completeness limit
//        only, every N reported is a proof.
#pragma once
#include "common.h"

struct Ent { u8 w; i8 d; u8 nb; u8 live; };
static const int NROWS = 14;               // 2 real states + 12 traps
static u64 g_d2_ncmp = 0;                  // number of full proof comparisons attempted (diagnostic)
static const int WIN = 32;                 // prefilter window half-width (cells around head)

struct Snap {
  bool valid = false; u64 steps = 0; i64 p = 0; int s = 0; i64 lo = 0, hi = -1; // abs coords of nonblank extent (hi<lo: empty)
  vector<u8> data; u8 win[2 * WIN + 1];
};

struct Lane {
  bool active = false; u32 id = 0; TM m; Ent T[NROWS * 6];
  u8* tape = nullptr; size_t size = 0; i64 pos = 0, org = 0;   // abs = index - org
  u32 idx = 0; u64 cnt = 0;
  i64 loB = 0, hiB = 0;       // conservative abs bounds of the touched region
  i64 prevp = 0;              // abs head position at previous boundary
  i64 mb = 0, Mb = 0;         // sound bounds of head excursion since the snapshot
  Snap sn; u64 nextSnap = 0; i64 credit = 0;
  double cpu = 0;             // amortised cpu ms
  u64 rounds = 0;
};

struct Out { char st = 'U'; u64 steps = 0; string info; double cpu = 0; u32 id = 0; };

struct D2Cfg {
  u64 maxsteps = 1000000000ULL; int K = 4; int B = 1024; bool tcyc = true, bcyc = true;
  u64 maxtape = 1ULL << 26; double maxms = 0; u64 snap0 = 8192; int ncmp = 0;
};

static void d2_setup(Lane& L, const TM& m) {
  L.m = m;
  for (int s = 0; s < 2; s++) for (int a = 0; a < 6; a++) {
    int i = s * 6 + a;
    if (m.n[i] < 0) { int tid = s * 6 + a; L.T[i] = Ent{(u8)a, 0, (u8)((2 + tid) * 6), 0}; }
    else L.T[i] = Ent{(u8)m.w[i], (i8)m.d[i], (u8)(m.n[i] * 6), 1};
  }
  for (int tid = 0; tid < 12; tid++) for (int a = 0; a < 6; a++) L.T[(2 + tid) * 6 + a] = Ent{(u8)a, 0, (u8)((2 + tid) * 6), 0};
}

static void d2_start(Lane& L, u32 id, const TM& m, const D2Cfg& C) {
  d2_setup(L, m); L.id = id; L.active = true;
  size_t want = 1 << 16;
  if (L.tape && L.size > (1u << 20)) { free(L.tape); L.tape = nullptr; }
  if (!L.tape) { L.size = want; L.tape = (u8*)calloc(L.size, 1); } else memset(L.tape, 0, L.size);
  L.org = 0; L.pos = L.size / 2; L.idx = 0; L.cnt = 0; L.cpu = 0; L.rounds = 0;
  L.loB = L.hiB = L.prevp = L.pos; L.mb = L.Mb = L.pos; L.sn.valid = false; L.nextSnap = C.snap0; L.credit = 1 << 20;
}

// make sure the head cannot leave the buffer during the next batch (grow + recentre); false if over the tape cap
static bool d2_room(Lane& L, const D2Cfg& C) {
  i64 need = C.B + 64;
  while (L.pos < need || L.pos + need >= (i64)L.size) {
    size_t ns = L.size * 2; if (ns > C.maxtape) return false;
    u8* nt = (u8*)calloc(ns, 1); size_t off = (ns - L.size) / 2;
    memcpy(nt + off, L.tape, L.size); free(L.tape); L.tape = nt; L.pos += off; L.org += off; L.size = ns;
  }
  return true;
}

// ---------------------------------------------------------------- kernel
#ifndef D2_VAR
#define D2_VAR 0
#endif
template <int K>
static void d2_kernel(Lane** ln, int B) {
  u8* p[K]; u32 idx[K]; u64 cnt[K]; const Ent* T[K];
  for (int k = 0; k < K; k++) { p[k] = ln[k]->tape + ln[k]->pos; idx[k] = ln[k]->idx; cnt[k] = ln[k]->cnt; T[k] = ln[k]->T; }
  for (int it = 0; it < B; it++) {
#pragma GCC unroll 8
    for (int k = 0; k < K; k++) {
      const Ent e = T[k][idx[k]];
#if D2_VAR == 0
      u8 Lc = p[k][-1], Rc = p[k][1];
      p[k][0] = e.w; cnt[k] += e.live;
      u8 c = e.d > 0 ? Rc : Lc;
      p[k] += e.d; idx[k] = e.nb + c;
#else
      p[k][0] = e.w; cnt[k] += e.live; p[k] += e.d; idx[k] = e.nb + p[k][0];
#endif
    }
  }
  for (int k = 0; k < K; k++) { ln[k]->pos = p[k] - ln[k]->tape; ln[k]->idx = idx[k]; ln[k]->cnt = cnt[k]; }
}
static void d2_run(Lane** ln, int K, int B) {
  switch (K) {
    case 1: d2_kernel<1>(ln, B); break; case 2: d2_kernel<2>(ln, B); break; case 3: d2_kernel<3>(ln, B); break;
    case 4: d2_kernel<4>(ln, B); break; case 5: d2_kernel<5>(ln, B); break; case 6: d2_kernel<6>(ln, B); break;
    case 8: d2_kernel<8>(ln, B); break; default: d2_kernel<4>(ln, B); break;
  }
}

// ---------------------------------------------------------------- boundary helpers
static inline u8 d2_cell(const Lane& L, i64 x) { i64 i = x + L.org; return (i >= 0 && i < (i64)L.size) ? L.tape[i] : 0; }
// nonblank extent of the current tape (abs coords); lo>hi if blank
static void d2_extent(const Lane& L, i64& lo, i64& hi) {
  i64 a = max<i64>(0, L.loB + L.org), b = min<i64>((i64)L.size - 1, L.hiB + L.org);
  while (a <= b && !L.tape[a]) a++;
  while (b >= a && !L.tape[b]) b--;
  lo = a - L.org; hi = b - L.org; if (a > b) { lo = 1; hi = 0; }
}
static void d2_snapshot(Lane& L, i64 pa, int s) {
  Snap& S = L.sn; i64 lo, hi; d2_extent(L, lo, hi);
  S.valid = true; S.steps = L.cnt; S.p = pa; S.s = s; S.lo = lo; S.hi = hi;
  S.data.assign(hi >= lo ? (size_t)(hi - lo + 1) : 0, 0);
  if (hi >= lo) memcpy(S.data.data(), L.tape + lo + L.org, hi - lo + 1);
  for (int j = -WIN; j <= WIN; j++) S.win[j + WIN] = d2_cell(L, pa + j);
  L.mb = L.Mb = pa;
}
static inline u8 snap_cell(const Snap& S, i64 x) { return (x >= S.lo && x <= S.hi) ? S.data[x - S.lo] : 0; }

// proof test:  C2[x+D] == C1[x]  for all x >= mb (D>0) / x <= Mb (D<0) / all x (D==0).  work counts cells compared.
static bool d2_shift_equal(const Lane& L, i64 D, i64& work) {
  const Snap& S = L.sn; i64 clo, chi; d2_extent(L, clo, chi);
  i64 a, b;
  if (D > 0) { a = L.mb; b = max(S.hi, chi - D); }
  else if (D < 0) { a = min(S.lo, clo - D); b = L.Mb; }
  else { a = min(S.lo, clo); b = max(S.hi, chi); }
  if (a > b) return true;
  // the lower end of the range is usually blank on both sides: jump to the first interesting cell
  i64 first = min(S.hi >= S.lo ? S.lo : (i64)1e18, chi >= clo ? clo - D : (i64)1e18);
  if (first > a) { work += 4; a = min(max(a, first), b + 1); }
  for (i64 x = a; x <= b; x++) {
    work++;
    if (snap_cell(S, x) != d2_cell(L, x + D)) return false;
  }
  return true;
}

// batch-boundary processing for one lane.  returns true if the lane is finished (Out filled)
static bool d2_boundary(Lane& L, const D2Cfg& C, Out& O) {
  O.id = L.id; O.cpu = L.cpu;
  int row = L.idx / 6; i64 pa = L.pos - L.org;
  if (row >= 2) {            // trapped: the undefined cell was reached within this batch
    int tid = row - 2, s = tid / 6, a = tid % 6;
    L.tape[L.pos] = (u8)a;   // trap rows overwrite the head cell; the true symbol is the undefined one
    i64 lo, hi; d2_extent(L, lo, hi);
    O.st = 'H'; O.steps = L.cnt;
    O.info = string("u=") + char('A' + s) + char('0' + a) + " nu=" + to_string(L.m.nundef) + " ext=" + to_string(hi >= lo ? hi - lo + 1 : 0);
    return true;
  }
  int s = L.idx / 6;  // == row (0/1)
  { // sound excursion bounds over the batch just run
    i64 dd = llabs(pa - L.prevp), slack = (C.B - dd) / 2; if (slack < 0) slack = 0;
    i64 lo_ = min(L.prevp, pa) - slack, hi_ = max(L.prevp, pa) + slack;
    L.mb = min(L.mb, lo_); L.Mb = max(L.Mb, hi_); L.loB = min(L.loB, lo_); L.hiB = max(L.hiB, hi_); L.prevp = pa;
  }
  L.credit = min<i64>(L.credit + C.B / 8, 1 << 24);
  if (C.tcyc || C.bcyc) {
    if (L.sn.valid && s == L.sn.s && L.credit > 0) {
      bool win = memcmp(L.tape + L.pos - WIN, L.sn.win, 2 * WIN + 1) == 0;
      if (win) {
        i64 D = pa - L.sn.p;
        if ((D == 0 && C.bcyc) || (D != 0 && C.tcyc)) {
          i64 work = 0; bool ok = d2_shift_equal(L, D, work); L.credit -= work; g_d2_ncmp++;
          if (ok) {
            O.st = 'N'; O.steps = L.cnt;
            O.info = string("type=") + (D == 0 ? "cycler" : D > 0 ? "tcyc_R" : "tcyc_L") + " period=" + to_string(L.cnt - L.sn.steps) +
                     " shift=" + to_string(D) + " t1=" + to_string(L.sn.steps) + " t2=" + to_string(L.cnt) + " exc=" + to_string(D >= 0 ? L.sn.p - L.mb : L.Mb - L.sn.p);
            return true;
          }
        }
      }
    }
    if (L.cnt >= L.nextSnap) { d2_snapshot(L, pa, s); L.nextSnap = L.cnt * 2; }
  }
  if (L.cnt >= C.maxsteps) {
    i64 lo, hi; d2_extent(L, lo, hi);
    O.st = 'U'; O.steps = L.cnt; O.info = "reason=steps ext=" + to_string(hi >= lo ? hi - lo + 1 : 0) + " s=" + string(1, 'A' + s); return true;
  }
  if (C.maxms > 0 && L.cpu > C.maxms) { O.st = 'U'; O.steps = L.cnt; O.info = "reason=time s=" + string(1, 'A' + s); return true; }
  if (!d2_room(L, C)) { O.st = 'U'; O.steps = L.cnt; O.info = "reason=tape s=" + string(1, 'A' + s); return true; }
  return false;
}
