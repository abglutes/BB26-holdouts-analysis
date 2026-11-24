// ind.c -- exact macro-block simulator with INDUCTIVE RULE PROOFS and VARIABLE RE-BLOCKING.
//
// Engine: tape = two stacks of runs (block, count) of K-cell blocks (as msim); macro transition per (state, block, entry side) memoised
// (one table per K); chain step over a run of identical blocks crossed in an unchanged state.  Everything above is exact simulation.
//
// Prover (--prove sel|aggr):  at every "arrival" (head about to enter the blank beyond the frontier) the tape shape (sequence of block ids,
// run boundaries, state, side) and the run counts are recorded.  If the same shape recurs with counts c, c+D, c+2D, ... (lag Q occurrences,
// checked over 5 occurrences, plus polynomial fits of the step counter and the left end) a candidate rule  S(m) -> S(m+1),  S(m) = shape with
// counts c + m*D  is handed to a SYMBOLIC EXECUTOR: the same macro machine run on affine counts (a + b*m [+ c*t]) in which every decision that
// depends on a count is recorded as a linear constraint  g(m,t) >= 0  (peeling one block off a symbolic run needs count >= 2; crossing a whole
// symbolic run in an unchanged state is a chain step, valid for count >= 1).  If the executor returns to the same shape with counts
// c + (m+1)*D after Q occurrences, the rule is PROVED for every m in [0, mmax] where mmax comes from the constraints (infinite if none).
//   * mmax = infinity  =>  the machine never halts (status nonhalt_inductive: S(0) is the real configuration).
//   * finite mmax      =>  an exact EPOCH JUMP: apply the rule M times in O(1) (steps = sum of a quadratic fitted on observed iterations, checked),
//                          then continue concretely through the exit region and re-detect.
// Multi-level (aggr): when the executor meets a repeating inner event (same shape, counts differing by constants delta) it proves the inner rule
// S'(t) -> S'(t+1) with a second variable t, derives the exact iteration count T(m) from the constraints with negative t-coefficient
// (needs |a_t| to divide a_m, else the proof fails), jumps the symbolic configuration to S'(T) and goes on.  One inner level (two variables).
// Variable re-blocking (--reblock): every so often the live tape is exactly re-tiled with another block size K' (head alignment fixes the offset)
// and short probes on copies pick the fastest K'.
//
// Build: gcc -O3 -march=native -o ind ind.c -lm
// Use:   ind [--k K --off O | --auto KMAX] [--prove none|sel|aggr] [--reblock] [--qmax N] [-n STEPS] [-t SECS] [--rle] [--json] MACHINE
#include "tmcommon.h"
#include <math.h>
typedef long long i64; typedef __int128 i128;
#define MAXK 14
static TM M; static int NS, NY;

/* ------------------------------------------------------------------ macro block tables (one per K) */
typedef struct { u64 key; u32 nb; u32 steps; u8 ns, ex, halt, used, stuck; } ME;
typedef struct { ME* HT; u64 mask, cnt; } MTab;
static MTab MT[MAXK + 1]; static u64 CAP = 2000000;
static inline u64 hh(u64 x) { x ^= x >> 31; x *= 0x9E3779B97F4A7C15ULL; x ^= x >> 29; x *= 0xBF58476D1CE4E5B9ULL; x ^= x >> 32; return x; }
static void mt_ensure(int K) { if (!MT[K].HT) { MT[K].mask = (1 << 16) - 1; MT[K].HT = calloc(MT[K].mask + 1, sizeof(ME)); MT[K].cnt = 0; } }
static void dec(int K, u32 v, unsigned char* c) { for (int i = 0; i < K; i++) { c[i] = v % NY; v /= NY; } }
static u32 enc(int K, const unsigned char* c) { u32 v = 0; for (int i = K - 1; i >= 0; i--) v = v * NY + c[i]; return v; }
static int brent(int K, unsigned char* c, int pos, int st) {
  unsigned char s0[32]; memcpy(s0, c, K); int sp = pos, ss = st; u64 pw = 1, lam = 1, tot = 0;
  for (;;) { const Tr* t = &M.t[st][c[pos]]; if (t->ns < 0) return 0; c[pos] = t->w; pos += t->d ? 1 : -1; st = t->ns; tot++; if (pos < 0 || pos >= K) return 0;
    if (pos == sp && st == ss && !memcmp(c, s0, K)) return 1; if (lam == pw) { memcpy(s0, c, K); sp = pos; ss = st; pw *= 2; lam = 0; } lam++; if (tot > CAP * 50) return 0; } }
// entry e: 0 -> cell 0 (from the left), 1 -> cell K-1 (from the right), 2+j -> start at cell j (uncached)
static ME blk(int K, u32 v, int s, int e, int cache) {
  MTab* T = &MT[K]; u64 key = ((u64)v * NS + s) * 18 + e + 1; u64 h = hh(key) & T->mask;
  if (cache) { while (T->HT[h].used) { if (T->HT[h].key == key) return T->HT[h]; h = (h + 1) & T->mask; } }
  unsigned char c[32]; dec(K, v, c); int pos = e == 0 ? 0 : e == 1 ? K - 1 : e - 2; ME m; memset(&m, 0, sizeof m); m.key = key; u64 steps = 0; int st = s;
  unsigned char c0[32]; memcpy(c0, c, K); int p0 = pos;
  for (;;) { const Tr* t = &M.t[st][c[pos]]; if (t->ns < 0) { m.halt = 1; break; } c[pos] = t->w; pos += t->d ? 1 : -1; st = t->ns; steps++;
    if (pos < 0) { m.ex = 0; break; } if (pos >= K) { m.ex = 1; break; } if (steps >= CAP) { m.stuck = 1; break; } }
  if (m.stuck) { memcpy(c, c0, K); m.stuck = brent(K, c, p0, s) ? 2 : 1; }
  m.nb = enc(K, c); m.steps = (u32)steps; m.ns = st;
  if (cache) {
    if ((T->cnt + 1) * 2 > T->mask) { u64 os = T->mask + 1; ME* o = T->HT; T->mask = os * 2 - 1; T->HT = calloc(os * 2, sizeof(ME)); T->cnt = 0;
      for (u64 i = 0; i < os; i++) if (o[i].used) { u64 g = hh(o[i].key) & T->mask; while (T->HT[g].used) g = (g + 1) & T->mask; T->HT[g] = o[i]; T->cnt++; } free(o);
      h = hh(key) & T->mask; while (T->HT[h].used) h = (h + 1) & T->mask; }
    m.used = 1; T->HT[h] = m; T->cnt++; }
  return m;
}

/* ------------------------------------------------------------------ concrete configuration */
typedef struct { u32 b; u64 n; } Run;
typedef struct { Run* a; long len, cap; } Stk;
static inline void spush(Stk* s, u32 b, u64 n) {
  if (s->len == 0 && b == 0) return;                 // blank at the far end of an empty stack is implicit
  if (s->len && s->a[s->len - 1].b == b) { s->a[s->len - 1].n += n; return; }
  if (s->len == s->cap) { s->cap = s->cap ? s->cap * 2 : 64; s->a = realloc(s->a, s->cap * sizeof(Run)); }
  s->a[s->len].b = b; s->a[s->len].n = n; s->len++; }
typedef struct { Stk S[2]; int s, x; u128 tot; i64 bi; int K, off; } Cfg;   // S[0] left of head, S[1] right; head about to enter top block of S[x] (blank if empty) from side 1-x
// status: 0 ok, 1 halt, 2 translated cycler, 3 window cycle, 4 stuck(unknown)
static int init_cfg(Cfg* c, int K, int off) {
  memset(c, 0, sizeof *c); c->K = K; c->off = off; mt_ensure(K);
  ME m = blk(K, 0, 0, 2 + off, 0); if (m.stuck) return m.stuck == 2 ? 3 : 4; c->tot = m.steps; if (m.halt) return 1;
  c->s = m.ns; c->x = m.ex; spush(&c->S[1 - m.ex], m.nb, 1); c->bi = m.ex == 1 ? 1 : -1; return 0; }
static int adv(Cfg* c, int chain) {
  int x = c->x, e = 1 - x, s = c->s, K = c->K; Stk* src = &c->S[x]; Stk* dst = &c->S[1 - x]; u32 b = 0;
  if (src->len == 0) { ME f = blk(K, 0, s, e, 1); if (f.stuck) return f.stuck == 2 ? 3 : 4; if (chain && !f.halt && f.ex == x && f.ns == s) return 2; }
  else { Run* t = &src->a[src->len - 1]; b = t->b;
    if (chain && t->n >= 2) { ME f = blk(K, b, s, e, 1);
      if (!f.stuck && !f.halt && f.ex == x && f.ns == s) { u64 n = t->n; c->tot += (u128)n * f.steps; src->len--; spush(dst, f.nb, n); c->bi += x == 1 ? (i64)n : -(i64)n; return 0; } }
    if (--t->n == 0) src->len--; }
  ME f = blk(K, b, s, e, 1); if (f.stuck) return f.stuck == 2 ? 3 : 4;
  c->tot += f.steps; if (f.halt) return 1;
  c->s = f.ns; spush(&c->S[1 - f.ex], f.nb, 1); c->bi += f.ex == 1 ? 1 : -1; c->x = f.ex; return 0; }
static i64 head_cell(const Cfg* c) { return c->x == 1 ? c->bi * c->K - c->off : c->bi * c->K - c->off + c->K - 1; }
static void cfg_free(Cfg* c) { free(c->S[0].a); free(c->S[1].a); c->S[0].a = c->S[1].a = NULL; }
static void cfg_copy(Cfg* d, const Cfg* s) { *d = *s; for (int i = 0; i < 2; i++) { d->S[i].a = malloc((s->S[i].cap ? s->S[i].cap : 1) * sizeof(Run)); if (s->S[i].len) memcpy(d->S[i].a, s->S[i].a, s->S[i].len * sizeof(Run)); } }

/* ------------------------------------------------------------------ affine counts, constraints */
typedef struct { i64 c0, cm, ct; } Aff;        // c0 + cm*m + ct*t
static inline Aff A_const(i64 v) { Aff a = { v, 0, 0 }; return a; }
static inline int A_isc(Aff a) { return a.cm == 0 && a.ct == 0; }
static inline Aff A_add(Aff a, Aff b) { Aff r = { a.c0 + b.c0, a.cm + b.cm, a.ct + b.ct }; return r; }
static inline Aff A_sub(Aff a, Aff b) { Aff r = { a.c0 - b.c0, a.cm - b.cm, a.ct - b.ct }; return r; }
static inline int A_eq(Aff a, Aff b) { return a.c0 == b.c0 && a.cm == b.cm && a.ct == b.ct; }
#define MAXSR 1500
#define MAXC 512
typedef struct { u32 b; Aff n; } SRun;
typedef struct { SRun a[MAXSR]; int len; } SStk;
typedef struct { SStk S[2]; int s, x; } SCfg;
typedef struct { Aff g[MAXC]; int n; } Cons;
static int KK;                                  // block size used by the symbolic executor
static int addc(Cons* C, Aff g) { if (A_isc(g)) return g.c0 < 0; if (C->n >= MAXC) return 1; C->g[C->n++] = g; return 0; }
static int spushS(SStk* s, u32 b, Aff n) {
  if (s->len == 0 && b == 0) return 0;
  if (s->len && s->a[s->len - 1].b == b) { s->a[s->len - 1].n = A_add(s->a[s->len - 1].n, n); return 0; }
  if (s->len >= MAXSR) return 1; s->a[s->len].b = b; s->a[s->len].n = n; s->len++; return 0; }
// one macro iteration on the symbolic configuration; 0 ok, else failure code
static int sym_adv(SCfg* c, Cons* C) {
  int x = c->x, e = 1 - x, s = c->s; SStk* src = &c->S[x]; SStk* dst = &c->S[1 - x]; u32 b = 0;
  if (src->len == 0) { ME f = blk(KK, 0, s, e, 1); if (f.stuck) return 11; if (!f.halt && f.ex == x && f.ns == s) return 12; }
  else { SRun* t = &src->a[src->len - 1]; b = t->b;
    if (A_isc(t->n)) { i64 n = t->n.c0;
      if (n >= 2) { ME f = blk(KK, b, s, e, 1); if (!f.stuck && !f.halt && f.ex == x && f.ns == s) { src->len--; return spushS(dst, f.nb, A_const(n)) ? 13 : 0; } }
      if (n == 1) src->len--; else t->n.c0--; }
    else { ME f = blk(KK, b, s, e, 1); if (f.stuck) return 11; if (f.halt) return 14;
      if (f.ex == x && f.ns == s) { if (addc(C, A_sub(t->n, A_const(1)))) return 15; Aff n = t->n; src->len--; return spushS(dst, f.nb, n) ? 13 : 0; }
      if (addc(C, A_sub(t->n, A_const(2)))) return 15; t->n.c0--; } }
  ME f = blk(KK, b, s, e, 1); if (f.stuck) return 11; if (f.halt) return 14;
  c->s = f.ns; if (spushS(&c->S[1 - f.ex], f.nb, A_const(1))) return 13; c->x = f.ex; return 0; }
static int same_shape(const SCfg* a, const SCfg* b) {
  if (a->x != b->x || a->s != b->s) return 0;
  for (int st = 0; st < 2; st++) { if (a->S[st].len != b->S[st].len) return 0; for (int i = 0; i < a->S[st].len; i++) if (a->S[st].a[i].b != b->S[st].a[i].b) return 0; }
  return 1; }
static u64 shash(const SCfg* c) {
  u64 h = 1469598103934665603ULL; h = (h ^ (u64)c->x) * 1099511628211ULL; h = (h ^ (u64)c->s) * 1099511628211ULL;
  for (int st = 0; st < 2; st++) { for (int i = 0; i < c->S[st].len; i++) h = (h ^ c->S[st].a[i].b) * 1099511628211ULL; h = (h ^ 0xFFFFFULL) * 1099511628211ULL; }
  return h; }
static void normalize(SCfg* c) {    // drop constant-zero runs, merge equal neighbours, no zero block at the bottom
  for (int st = 0; st < 2; st++) { SStk* s = &c->S[st]; int w = 0;
    for (int i = 0; i < s->len; i++) { SRun r = s->a[i]; if (A_isc(r.n) && r.n.c0 == 0) continue;
      if (w == 0 && r.b == 0) continue;
      if (w && s->a[w - 1].b == r.b) { s->a[w - 1].n = A_add(s->a[w - 1].n, r.n); continue; } s->a[w++] = r; }
    s->len = w; } }
static long SYM_MAXSTEPS = 20000; static int ALLOW_INNER = 0;
typedef struct { u64 h; SCfg* cfg; } Ev;
// Run the symbolic executor from `start` until the Q-th return to the shape of `target` with exactly target's counts.  1 = proved.
static int sym_run(const SCfg* start, const SCfg* target, int Q, int inner_ok, Cons* C, long maxsteps, int* why, int* ninner) {
  SCfg* c = malloc(sizeof(SCfg)); memcpy(c, start, sizeof(SCfg)); int occ = 0; Ev ev[48]; int nev = 0, evhead = 0; memset(ev, 0, sizeof ev); int ok = 0; *why = 0;
  for (long step = 0; step <= maxsteps; step++) {
    if (step > 0 && same_shape(c, target)) { occ++;
      if (occ == Q) { ok = 1; for (int st = 0; st < 2 && ok; st++) for (int i = 0; i < c->S[st].len; i++) if (!A_eq(c->S[st].a[i].n, target->S[st].a[i].n)) { ok = 0; *why = 21; break; } break; } }
    if (inner_ok) { SStk* src = &c->S[c->x];
      if (src->len && !A_isc(src->a[src->len - 1].n)) {
        u64 h = shash(c); Ev* E1 = NULL; for (int i = 0; i < nev; i++) if (ev[i].h == h && same_shape(ev[i].cfg, c)) { E1 = &ev[i]; break; }
        if (E1) {
          int dok = 1, anynz = 0; static i64 dl[2][MAXSR];
          for (int st = 0; st < 2 && dok; st++) for (int i = 0; i < c->S[st].len; i++) { Aff d = A_sub(c->S[st].a[i].n, E1->cfg->S[st].a[i].n); if (d.cm || d.ct) { dok = 0; break; } dl[st][i] = d.c0; if (d.c0) anynz = 1; }
          if (!dok) { memcpy(E1->cfg, c, sizeof(SCfg)); }
          else if (!anynz) { *why = 22; break; }
          else {
            SCfg* ist = malloc(sizeof(SCfg)); SCfg* itg = malloc(sizeof(SCfg)); memcpy(ist, E1->cfg, sizeof(SCfg)); memcpy(itg, E1->cfg, sizeof(SCfg));
            for (int st = 0; st < 2; st++) for (int i = 0; i < ist->S[st].len; i++) { ist->S[st].a[i].n.ct = dl[st][i]; itg->S[st].a[i].n.ct = dl[st][i]; itg->S[st].a[i].n.c0 += dl[st][i]; }
            Cons* IC = malloc(sizeof(Cons)); IC->n = 0; int w2; int iok = sym_run(ist, itg, 1, 0, IC, maxsteps, &w2, NULL);
            free(ist); free(itg);
            if (!iok) { *why = 23; free(IC); break; }
            // iteration count: constraints with negative t-coefficient bound t
            int have = 0; Aff Tbest = A_const(0); int bad = 0;
            for (int k = 0; k < IC->n && !bad; k++) { Aff g = IC->g[k]; if (g.ct >= 0) continue;
              i64 a = -g.ct; if (g.cm % a != 0 || g.c0 < 0) { bad = 25; break; }
              Aff Tk = { g.c0 / a + 1, g.cm / a, 0 };
              if (!have) { Tbest = Tk; have = 1; }
              else if (Tk.c0 >= Tbest.c0 && Tk.cm >= Tbest.cm) { /* Tbest dominates */ }
              else if (Tbest.c0 >= Tk.c0 && Tbest.cm >= Tk.cm) Tbest = Tk;
              else bad = 26; }
            free(IC);
            if (bad) { *why = bad; break; }
            if (!have) { *why = 24; break; }
            if (addc(C, A_sub(Tbest, A_const(1)))) { *why = 15; break; }
            // jump the configuration to E1 + T*delta
            memcpy(c, E1->cfg, sizeof(SCfg));
            for (int st = 0; st < 2; st++) for (int i = 0; i < c->S[st].len; i++) { Aff n = c->S[st].a[i].n; i64 d = dl[st][i]; n.c0 += d * Tbest.c0; n.cm += d * Tbest.cm; c->S[st].a[i].n = n; }
            int neg = 0; for (int st = 0; st < 2; st++) for (int i = 0; i < c->S[st].len; i++) if (A_isc(c->S[st].a[i].n) && c->S[st].a[i].n.c0 < 0) neg = 1;
            if (neg) { *why = 27; break; }
            normalize(c); for (int i = 0; i < nev; i++) if (ev[i].cfg) { free(ev[i].cfg); ev[i].cfg = NULL; } nev = 0; evhead = 0; if (ninner) (*ninner)++;
            continue; } }
        else { int slot; if (nev < 48) slot = nev++; else { slot = evhead; evhead = (evhead + 1) % 48; }
          if (!ev[slot].cfg) ev[slot].cfg = malloc(sizeof(SCfg)); memcpy(ev[slot].cfg, c, sizeof(SCfg)); ev[slot].h = h; } } }
    int r = sym_adv(c, C); if (r) { *why = r; break; }
    if (step == maxsteps) *why = 20;
  }
  for (int i = 0; i < 48; i++) if (ev[i].cfg) free(ev[i].cfg);
  free(c); return ok; }

/* ------------------------------------------------------------------ occurrence history, rules */
typedef struct { int R; u32* b; u64* n; u128 T; i64 lo; } Snap;
#define MAXQ 64
#define NOCC (4 * MAXQ + 1)
typedef struct { u64 key; int x, s, R; u32* sh; long total; Snap* ring[NOCC]; long next_try; int used; } Ent;
#define HSZ 4096
static Ent* H = NULL; static int nent = 0;
static int QS_SEL[] = { 1, 2, 3, 4, 6, 8, 12, 0 }, QS_AGG[] = { 1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 32, 48, 64, 0 }; static int* QS; static int NQ_MAX;
static int PROVE = 0, RMAX = 1000;
static long st_arr = 0, st_cand = 0, st_try = 0, st_proved = 0, st_jumps = 0, st_inner = 0; static u128 st_jump_steps = 0; static int proved_nonhalt = 0;
static char rule_desc[4096]; static int why_hist[64];
static void snap_free(Snap* s) { if (s) { free(s->b); free(s->n); free(s); } }
static void hist_clear(void) { if (!H) return; for (int i = 0; i < HSZ; i++) if (H[i].used) { for (int j = 0; j < NOCC; j++) snap_free(H[i].ring[j]); free(H[i].sh); } memset(H, 0, sizeof(Ent) * HSZ); nent = 0; }
static inline Snap* occ(Ent* e, long i) { return e->ring[(e->total - 1 - i) % NOCC]; }   // i-th newest
static i128 i128abs(i128 v) { return v < 0 ? -v : v; }
// total steps of iterations m = a .. a+M-1 where P(m) = p0 + d1*m + d2*C(m,2); returns -1 on overflow
static i128 sum_steps(i128 p0, i128 d1, i128 d2, i128 a, i128 M) {
  i128 r = 0, t;
  if (__builtin_mul_overflow(p0, M, &t)) return -1; r = t;
  if (d1) { i128 n1 = a + M, n0 = a; i128 s1, s0; if (__builtin_mul_overflow(n1, n1 - 1, &s1) || __builtin_mul_overflow(n0, n0 - 1, &s0)) return -1; s1 /= 2; s0 /= 2; i128 u; if (__builtin_mul_overflow(d1, s1 - s0, &u) || __builtin_add_overflow(r, u, &r)) return -1; }
  if (d2) { i128 n1 = a + M, n0 = a, s1, s0, q; if (__builtin_mul_overflow(n1, n1 - 1, &q) || __builtin_mul_overflow(q, n1 - 2, &s1)) return -1; if (__builtin_mul_overflow(n0, n0 - 1, &q) || __builtin_mul_overflow(q, n0 - 2, &s0)) return -1; s1 /= 6; s0 /= 6;
    i128 u; if (__builtin_mul_overflow(d2, s1 - s0, &u) || __builtin_add_overflow(r, u, &r)) return -1; }
  return r; }
static i128 poly2(i128 p0, i128 d1, i128 d2, i128 m) { return p0 + d1 * m + d2 * (m * (m - 1) / 2); }
static void print_u128(u128 v, char* b);
// try to prove the candidate (entry e, multiplicity Q) and apply it to the live configuration.  returns 1 if a jump / proof happened.
static int try_rule(Cfg* cf, Ent* e, int Q, u128 budget) {
  if (e->R > MAXSR / 2) return 0;
  Snap* o[5]; for (int i = 0; i < 5; i++) o[i] = occ(e, (long)i * Q);      // o[0] newest (m=4) ... o[4] oldest (m=0)
  int R = e->R; i64* D = malloc(sizeof(i64) * R);
  int nz = 0; for (int j = 0; j < R; j++) { D[j] = (i64)o[0]->n[j] - (i64)o[1]->n[j]; if (D[j]) nz = 1; }
  for (int i = 1; i < 4; i++) for (int j = 0; j < R; j++) if ((i64)o[i]->n[j] - (i64)o[i + 1]->n[j] != D[j]) { free(D); return 0; }
  if (!nz) { free(D); return 0; }
  // step / left-end polynomials from the 5 samples (m = 0..4 are o[4]..o[0])
  i128 T[5], L[5]; for (int m = 0; m < 5; m++) { T[m] = (i128)o[4 - m]->T; L[m] = o[4 - m]->lo; }
  i128 P[4]; for (int m = 0; m < 4; m++) P[m] = T[m + 1] - T[m];
  i128 d1 = P[1] - P[0], d2 = P[2] - 2 * P[1] + P[0], d3 = P[3] - 3 * P[2] + 3 * P[1] - P[0];
  i128 l1 = L[1] - L[0], l2 = L[2] - 2 * L[1] + L[0], l3 = L[3] - 3 * L[2] + 3 * L[1] - L[0], l4 = L[4] - 4 * L[3] + 6 * L[2] - 4 * L[1] + L[0];
  if (d3 != 0 || l3 != 0 || l4 != 0) { free(D); return 0; }
  st_cand++;
  // symbolic proof from the oldest sample (m = 0)
  KK = cf->K; SCfg* a = calloc(1, sizeof(SCfg)); SCfg* b = calloc(1, sizeof(SCfg)); a->x = b->x = e->x; a->s = b->s = e->s;
  SStk* sa = &a->S[1 - e->x]; SStk* sb = &b->S[1 - e->x]; sa->len = sb->len = R;
  for (int j = 0; j < R; j++) { sa->a[j].b = sb->a[j].b = e->sh[j]; sa->a[j].n.c0 = (i64)o[4]->n[j]; sa->a[j].n.cm = D[j]; sb->a[j].n.c0 = (i64)o[4]->n[j] + D[j]; sb->a[j].n.cm = D[j]; }
  Cons* C = malloc(sizeof(Cons)); C->n = 0; int why = 0, ninner = 0; st_try++;
  int ok = sym_run(a, b, Q, PROVE >= 2, C, SYM_MAXSTEPS, &why, &ninner);
  free(a); free(b);
  if (!ok) { if (why < 64) why_hist[why]++; free(C); free(D); return 0; }
  // domain m in [0, mmax]
  i128 mmax = -1; int bad = 0;
  for (int k = 0; k < C->n; k++) { Aff g = C->g[k]; if (g.ct != 0) { bad = 1; break; } if (g.c0 < 0) { bad = 1; break; } if (g.cm < 0) { i128 lim = g.c0 / (-g.cm); if (mmax < 0 || lim < mmax) mmax = lim; } }
  free(C); if (bad) { why_hist[30]++; free(D); return 0; }
  st_proved++;
  char desc[600]; snprintf(desc, sizeof desc, "{\"k\":%d,\"off\":%d,\"Q\":%d,\"R\":%d,\"inner\":%d,\"mmax\":%s,\"x\":%d,\"s\":%d}", cf->K, cf->off, Q, R, ninner, mmax < 0 ? "\"inf\"" : "\"finite\"", e->x, e->s);
  if (strlen(rule_desc) < 3000) { strcat(rule_desc, rule_desc[0] ? "," : ""); strcat(rule_desc, desc); }
  // apply from m = 4
  i128 rem = budget > cf->tot ? (i128)(budget - cf->tot) : 0;
  i128 Mcap = mmax < 0 ? (i128)4000000000000000000LL : (mmax >= 3 ? mmax - 3 : 0);
  if (mmax >= 0 && mmax < 4) { free(D); return 0; }
  // largest count growth allowed: counts and positions must stay within i64
  for (int j = 0; j < R; j++) if (D[j] > 0) { i128 lim = ((i128)3000000000000000000LL - (i128)o[0]->n[j]) / D[j]; if (lim < Mcap) Mcap = lim; }
  i128 lo = 0, hi = Mcap;
  while (lo < hi) { i128 mid = lo + (hi - lo + 1) / 2; i128 s = sum_steps(P[0], d1, d2, 4, mid); if (s >= 0 && s <= rem) lo = mid; else hi = mid - 1; }
  i128 Mj = lo; if (Mj <= 0) { free(D); if (mmax < 0) proved_nonhalt = 1; return mmax < 0; }
  i128 steps = sum_steps(P[0], d1, d2, 4, Mj);
  i128 mnew = 4 + Mj; i64 lonew = (i64)(L[0] + l1 * mnew + l2 * (mnew * (mnew - 1) / 2));
  Stk* tp = &cf->S[1 - e->x]; tp->len = 0; u64 sumn = 0;
  for (int j = 0; j < R; j++) { u64 nn = (u64)((i128)o[4]->n[j] + (i128)D[j] * mnew); spush(tp, e->sh[j], nn); sumn += nn; }
  cf->S[e->x].len = 0; cf->tot += (u128)steps;
  cf->bi = e->x == 1 ? lonew + (i64)sumn : lonew - 1;
  st_jumps++; st_jump_steps += (u128)steps; if (mmax < 0) proved_nonhalt = 1;
  free(D); return 1; }
static int DBG=0;
static void on_arrival(Cfg* c, u128 budget) {
  int x = c->x; Stk* tp = &c->S[1 - x]; if (c->S[x].len != 0) return; int R = (int)tp->len; if (R < 1 || R > RMAX) return;
  if (!H) H = calloc(HSZ, sizeof(Ent));
  u64 h = 1469598103934665603ULL; h = (h ^ (u64)x) * 1099511628211ULL; h = (h ^ (u64)c->s) * 1099511628211ULL; for (int i = 0; i < R; i++) h = (h ^ tp->a[i].b) * 1099511628211ULL;
  u64 slot = hh(h) & (HSZ - 1); Ent* e = NULL; int probes = 0;
  for (;; slot = (slot + 1) & (HSZ - 1)) { Ent* q = &H[slot];
    if (!q->used) { if (nent > HSZ / 2) { hist_clear(); slot = hh(h) & (HSZ - 1); q = &H[slot]; }
      q->used = 1; q->key = h; q->x = x; q->s = c->s; q->R = R; q->sh = malloc(sizeof(u32) * R); for (int i = 0; i < R; i++) q->sh[i] = tp->a[i].b; q->total = 0; q->next_try = 0; nent++; e = q; break; }
    if (q->key == h && q->x == x && q->s == c->s && q->R == R) { int same = 1; for (int i = 0; i < R; i++) if (q->sh[i] != tp->a[i].b) { same = 0; break; } if (same) { e = q; break; } }
    if (++probes > 64) return; }
  Snap* sn = malloc(sizeof(Snap)); sn->R = R; sn->b = NULL; sn->n = malloc(sizeof(u64) * R); sn->T = c->tot; u64 sumn = 0; for (int i = 0; i < R; i++) { sn->n[i] = tp->a[i].n; sumn += tp->a[i].n; }
  sn->lo = x == 1 ? c->bi - (i64)sumn : c->bi + 1;
  if (DBG && (e->total<12)) { char bb[64]; fprintf(stderr,"arr x=%d s=%d R=%d T=%s ent_total=%ld n:",x,c->s,R,u128s(c->tot,bb),e->total); for(int i=0;i<R&&i<6;i++) fprintf(stderr," %llu",(unsigned long long)tp->a[i].n); fprintf(stderr,"\n"); }
  snap_free(e->ring[e->total % NOCC]); e->ring[e->total % NOCC] = sn; e->total++; st_arr++;
  if (PROVE == 0 || e->total < 5 || e->total < e->next_try) return;
  for (int* q = QS; *q; q++) { int Q = *q; if (e->total < 4L * Q + 1) break;
    Snap* o0 = occ(e, 0); (void)o0;
    int okc = 1; i64 D0 = 0; (void)D0;
    for (int j = 0; j < R && okc; j++) { i64 d = (i64)occ(e, 0)->n[j] - (i64)occ(e, Q)->n[j]; for (int i = 1; i < 4; i++) if ((i64)occ(e, (long)i * Q)->n[j] - (i64)occ(e, (long)(i + 1) * Q)->n[j] != d) { okc = 0; break; } }
    if (!okc) continue;
    if (try_rule(c, e, Q, budget)) { hist_clear(); return; }
    e->next_try = e->total + 4L * Q + e->total / 2; return; }
  e->next_try = e->total + 1 + e->total / 8; }

/* ------------------------------------------------------------------ re-tiling (variable re-blocking) */
typedef struct { u8 sym; u64 n; } CRun;
static int to_cells(const Cfg* c, CRun** out, long* nout, u64 maxcells) {
  unsigned char cell[32]; long cap = 1024, n = 0; CRun* r = malloc(cap * sizeof(CRun)); u64 total = 0;
  #define PUSHC(sy, cnt) do { if (n && r[n-1].sym == (sy)) r[n-1].n += (cnt); else { if (n == cap) { cap *= 2; r = realloc(r, cap * sizeof(CRun)); } r[n].sym = (sy); r[n].n = (cnt); n++; } } while (0)
  for (int side = 0; side < 2; side++) { const Stk* S = &c->S[side];
    for (long ii = 0; ii < S->len; ii++) { long i = side == 0 ? ii : S->len - 1 - ii; dec(c->K, S->a[i].b, cell); int uni = 1; for (int t = 1; t < c->K; t++) if (cell[t] != cell[0]) uni = 0;
      if (uni) { PUSHC(cell[0], S->a[i].n * c->K); total += S->a[i].n * c->K; }
      else { total += S->a[i].n * c->K; if (total > maxcells) { free(r); return -1; } for (u64 q = 0; q < S->a[i].n; q++) for (int t = 0; t < c->K; t++) PUSHC(cell[t], 1); } } }
  *out = r; *nout = n; return 0; }
// raw push (keeps leading blank blocks; used for index-exact temporary lists)
static inline void rpush(Stk* s, u32 b, u64 n) {
  if (!n) return; if (s->len && s->a[s->len - 1].b == b) { s->a[s->len - 1].n += n; return; }
  if (s->len == s->cap) { s->cap = s->cap ? s->cap * 2 : 64; s->a = realloc(s->a, s->cap * sizeof(Run)); }
  s->a[s->len].b = b; s->a[s->len].n = n; s->len++; }
static inline i64 fdiv(i64 a, i64 b) { i64 q = a / b; if ((a % b != 0) && ((a < 0) != (b < 0))) q--; return q; }
// re-tile the tape of c into blocks of K2 cells; the head (about to enter a block from side 1-x) must sit at an edge cell, which fixes the offset.
static int retile(Cfg* d, const Cfg* c, int K2, u64 maxcells) {
  CRun* r; long nr; if (to_cells(c, &r, &nr, maxcells)) return -1;
  i64 hp = head_cell(c); int x = c->x;
  int off2 = x == 1 ? (int)(((-hp) % K2 + K2) % K2) : (int)((((K2 - 1) - hp) % K2 + K2) % K2);
  u64 nl = 0; for (long i = 0; i < c->S[0].len; i++) nl += c->S[0].a[i].n * c->K;
  i64 first = x == 1 ? hp - (i64)nl : hp + 1 - (i64)nl;          // absolute cell of the first stored cell
  i64 pj = fdiv(hp + off2, K2);                                   // new pending block index
  i64 jb0 = fdiv(first + off2, K2); if (pj < jb0) jb0 = pj;
  i64 startcell = jb0 * K2 - off2;
  memset(d, 0, sizeof *d); d->K = K2; d->off = off2; d->s = c->s; d->x = x; d->tot = c->tot; mt_ensure(K2);
  unsigned char* buf = calloc(K2, 1); int fill = 0; Stk tmp = { 0 };
  for (i64 q = 0; q < first - startcell; q++) { buf[fill++] = 0; if (fill == K2) { rpush(&tmp, enc(K2, buf), 1); fill = 0; } }
  for (long i = 0; i < nr; i++) { u64 cnt = r[i].n; u8 sy = r[i].sym;
    while (cnt) { if (fill == 0 && cnt >= (u64)K2) { u64 nb = cnt / K2; unsigned char tc[32]; for (int t = 0; t < K2; t++) tc[t] = sy; rpush(&tmp, enc(K2, tc), nb); cnt -= nb * K2; continue; }
      buf[fill++] = sy; cnt--; if (fill == K2) { rpush(&tmp, enc(K2, buf), 1); fill = 0; } } }
  if (fill) { while (fill < K2) buf[fill++] = 0; rpush(&tmp, enc(K2, buf), 1); }
  free(buf); free(r);
  i64 nleft = pj - jb0 + (x == 0 ? 1 : 0);
  i64 consumed = 0; Stk rest = { 0 };
  for (long i = 0; i < tmp.len; i++) { u64 n = tmp.a[i].n; u32 b = tmp.a[i].b;
    if (consumed + (i64)n <= nleft) { spush(&d->S[0], b, n); consumed += n; }
    else if (consumed >= nleft) rpush(&rest, b, n);
    else { u64 a1 = (u64)(nleft - consumed); spush(&d->S[0], b, a1); rpush(&rest, b, n - a1); consumed = nleft; } }
  if (consumed < nleft) spush(&d->S[0], 0, (u64)(nleft - consumed));
  for (long i = rest.len - 1; i >= 0; i--) spush(&d->S[1], rest.a[i].b, rest.a[i].n);
  free(tmp.a); free(rest.a); d->bi = pj; return 0; }

/* ------------------------------------------------------------------ output */
static void print_u128(u128 v, char* b) { u128s(v, b); }
static void emit_rle(const Cfg* c) {
  char buf[64]; i64 hp = head_cell(c);
  printf("RLEBEGIN state=%c pos=%lld steps=%s\n", 'A' + c->s, hp, u128s(c->tot, buf)); long long cs = -1, cc = 0; unsigned char cell[32]; long long outn = 0; int over = 0;
  #define PC(sy, n) do { if ((sy) == cs) cc += (n); else { if (cs >= 0) { printf("%lld:%lld ", cs, cc); outn++; } cs = (sy); cc = (n); } } while (0)
  for (int side = 0; side < 2; side++) { const Stk* S = &c->S[side];
    for (long ii = 0; ii < S->len; ii++) { long i = side == 0 ? ii : S->len - 1 - ii; dec(c->K, S->a[i].b, cell); int uni = 1; for (int t = 1; t < c->K; t++) if (cell[t] != cell[0]) uni = 0;
      if (uni) { PC(cell[0], (long long)S->a[i].n * c->K); }
      else { if (S->a[i].n * (u64)c->K > 3000000ULL) { over = 1; continue; } for (u64 q = 0; q < S->a[i].n; q++) for (int t = 0; t < c->K; t++) PC(cell[t], 1); }
      if (outn > 3000000) { over = 1; break; } } }
  if (cs >= 0) printf("%lld:%lld ", cs, cc); printf("\nRLEEND over=%d\n", over); }

/* ------------------------------------------------------------------ driver */
typedef struct { const char* status; int K, off; u128 steps; double secs; long iters; Cfg cfg; int have; } Out;
static const char* ST_NAMES[] = { "budget", "halt", "nonhalt_translated_cycler", "nonhalt_window_cycle", "stuck" };
static double RB_T0 = 1.0; static int REBLOCK = 0; static int RB_KS[16], RB_N = 0;
static Out run_one(int K, int off, double budget, double tmax, int chain) {
  Out o; memset(&o, 0, sizeof o); o.K = K; o.off = off; double t0 = now_s(); Cfg c; int r = init_cfg(&c, K, off); const char* st = "budget"; long it = 0;
  u128 bud = (u128)budget; double next_rb = RB_T0; double rb_gap = RB_T0;
  if (r) { st = ST_NAMES[r]; goto fin; }
  for (;;) {
    if (c.tot >= bud) break;
    if (PROVE && c.S[c.x].len == 0) { on_arrival(&c, bud); if (proved_nonhalt) { st = "nonhalt_inductive"; break; } if (c.tot >= bud) break; }
    r = adv(&c, chain); if (r) { st = ST_NAMES[r]; break; }
    if (((++it) & 0x3FFF) == 0) { double now = now_s(); if (now - t0 > tmax) { st = "timeout"; break; }
      if (REBLOCK && now - t0 > next_rb) {
        // probe candidate block sizes on exact re-tilings of the live tape; keep the fastest
        double best = -1; int bestK = c.K; Cfg bestc; memset(&bestc, 0, sizeof bestc); int havebest = 0;
        for (int ci = 0; ci < RB_N; ci++) { int K2 = RB_KS[ci]; Cfg d; if (retile(&d, &c, K2, 40000000ULL)) continue;
          double tp0 = now_s(); u128 s0 = d.tot; long pit = 0; int pr = 0;
          while (now_s() - tp0 < 0.06) { for (int q = 0; q < 2000; q++) { pr = adv(&d, chain); if (pr) break; pit++; } if (pr) break; }
          double rate = (double)(d.tot - s0) / (now_s() - tp0 + 1e-9); (void)pit;
          if (pr == 1 || pr == 2 || pr == 3) { rate = 1e300; }
          if (rate > best) { best = rate; bestK = K2; } cfg_free(&d); }
        if (bestK != c.K) { Cfg d; if (!retile(&d, &c, bestK, 40000000ULL)) { cfg_free(&c); c = d; hist_clear(); } rb_gap = RB_T0; }
        else rb_gap *= 2;
        next_rb = now_s() - t0 + rb_gap * 2.0; if (getenv("RBDBG")) fprintf(stderr,"reblock at %.3f -> K=%d\n", now_s()-t0, c.K); (void)bestc; (void)havebest; } } }
fin:
  o.status = st; o.steps = c.tot; o.secs = now_s() - t0; o.iters = it; o.K = c.K; o.off = c.off; o.cfg = c; o.have = 1; return o; }

int main(int argc, char** argv) {
  double budget = 1e30, tmax = 60; int k = 6, off = 3, auto_k = 0, chain = 1, rle = 0, json = 1; const char* ms = NULL; const char* prove = "none"; int qmax = 0;
  const char* ks = NULL; double slice = 5;
  for (int i = 1; i < argc; i++) {
    if (!strcmp(argv[i], "-n")) budget = atof(argv[++i]); else if (!strcmp(argv[i], "-t")) tmax = atof(argv[++i]); else if (!strcmp(argv[i], "--k")) k = atoi(argv[++i]);
    else if (!strcmp(argv[i], "--off")) off = atoi(argv[++i]); else if (!strcmp(argv[i], "--auto")) auto_k = atoi(argv[++i]); else if (!strcmp(argv[i], "--no-chain")) chain = 0;
    else if (!strcmp(argv[i], "--prove")) prove = argv[++i]; else if (!strcmp(argv[i], "--reblock")) REBLOCK = 1; else if (!strcmp(argv[i], "--qmax")) qmax = atoi(argv[++i]);
    else if (!strcmp(argv[i], "--rle")) rle = 1; else if (!strcmp(argv[i], "--cap")) CAP = (u64)atof(argv[++i]); else if (!strcmp(argv[i], "--symsteps")) SYM_MAXSTEPS = atol(argv[++i]);
    else if (!strcmp(argv[i], "--ks")) ks = argv[++i]; else if (!strcmp(argv[i], "--slice")) slice = atof(argv[++i]); else if (!strcmp(argv[i], "--rbt0")) RB_T0 = atof(argv[++i]); else if (!strcmp(argv[i], "--dbg")) DBG=1; else if (!strcmp(argv[i], "--rmax")) RMAX = atoi(argv[++i]);
    else ms = argv[i]; }
  if (!ms || parse_tm(ms, &M)) { fprintf(stderr, "usage: ind [--k K --off O|--auto KMAX] [--prove none|sel|aggr] [--reblock] [-n steps] [-t secs] [--rle] MACHINE\n"); return 1; }
  NS = M.nS; NY = M.nY; PROVE = !strcmp(prove, "sel") ? 1 : !strcmp(prove, "aggr") ? 2 : 0; QS = PROVE == 2 ? QS_AGG : QS_SEL;
  if (qmax) { static int qq[MAXQ + 2]; int n = 0; for (int* q = QS; *q; q++) if (*q <= qmax) qq[n++] = *q; qq[n] = 0; QS = qq; }
  { int n = 0; for (int kk = 2; kk <= 12; kk += (kk < 6 ? 1 : 2)) if ((n = n) >= 0) RB_KS[RB_N++] = kk; (void)n; }
  for (int i = 1; i <= MAXK; i++) { mt_ensure(i); }
  Out best; memset(&best, 0, sizeof best); double t0 = now_s(); int bk = k, bo = off;
  if (ks) {   // portfolio: try each (k,off=k/2) for `slice` seconds from scratch, keep the one that went furthest (or proved), then run it for the rest
    char* s = strdup(ks); u128 bs = 0; double used = 0; int first = 1; char* tk = strtok(s, ",");
    while (tk) { int kk = atoi(tk); tk = strtok(NULL, ","); if (kk < 1 || kk > MAXK) continue;
      for (int oo = 0; oo < (PROVE == 2 ? 2 : 1); oo++) { int of = oo == 0 ? kk / 2 : 0; hist_clear(); proved_nonhalt = 0; rule_desc[0] = 0;
        double lim = slice; if (now_s() - t0 + lim > tmax) lim = tmax - (now_s() - t0) - 0.01; if (lim <= 0.05) break;
        Out o = run_one(kk, of, budget, lim, chain); used += o.secs;
        if (first || o.steps > bs || !strncmp(o.status, "nonhalt", 7) || !strcmp(o.status, "halt")) { if (!first) cfg_free(&best.cfg); best = o; bs = o.steps; bk = kk; bo = of; first = 0; if (strncmp(o.status, "budget", 6) && strcmp(o.status, "timeout")) goto done; } else cfg_free(&o.cfg); } }
    free(s);
  } else {
    if (auto_k) { double bestsc = -1; for (int kk = 1; kk <= auto_k && kk <= MAXK; kk++) for (int oo = 0; oo < kk; oo++) { hist_clear(); Out o = run_one(kk, oo, 1e30, 0.25, chain); double sc = (double)o.steps / (o.secs + 1e-3);
        if (!strcmp(o.status, "halt") || !strncmp(o.status, "nonhalt", 7)) sc = 1e300; if (sc > bestsc) { bestsc = sc; bk = kk; bo = oo; } cfg_free(&o.cfg); } }
    hist_clear(); proved_nonhalt = 0; rule_desc[0] = 0; double left = tmax - (now_s() - t0); best = run_one(bk, bo, budget, left, chain); }
done:;
  char b[64], jb[64]; 
  printf("{\"tool\":\"ind\",\"machine\":\"%s\",\"status\":\"%s\",\"steps\":\"%s\",\"secs\":%.3f,\"k\":%d,\"off\":%d,\"prove\":\"%s\",\"reblock\":%d,\"final_k\":%d,\"arrivals\":%ld,\"candidates\":%ld,\"tried\":%ld,\"proved\":%ld,\"jumps\":%ld,\"jump_steps\":\"%s\",\"steps_per_s\":%.4g,\"rules\":[%s],\"why\":[",
    ms, best.status, u128s(best.steps, b), now_s() - t0, bk, bo, prove, REBLOCK, best.cfg.K, st_arr, st_cand, st_try, st_proved, st_jumps, u128s(st_jump_steps, jb), u128d(best.steps) / (now_s() - t0 + 1e-9), rule_desc);
  { int first = 1; for (int i = 0; i < 64; i++) if (why_hist[i]) { printf("%s[%d,%d]", first ? "" : ",", i, why_hist[i]); first = 0; } } printf("]}\n");
  if (rle && best.have && strcmp(best.status, "halt")) emit_rle(&best.cfg);
  return 0; }
