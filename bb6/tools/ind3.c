// ind3.c -- UNCAPPED macro-block simulator with inductive rule proofs (arbitrary-precision counts, steps and positions via GMP).
//
// Differences to ind.c: (1) every run count, the step counter and the block index are GMP integers: no 2^64 / 1e38 / 3e18 limits anywhere; the only
// limits are --maxdigits (decimal digits of the step counter, default 2e6), -t (seconds), -n (step budget, default unlimited) and --epochs.
// (2) Rules are proved on SCHEMAS: the symbolic executor works on affine forms c0 + cm*m + sum(coef_j * b_j) in the epoch variable m and the base counts b_j
// of the symbolic runs (a run is symbolic when its per-iteration difference D_j != 0 or its count exceeds 2^40; the other runs are small constants).
// Proof outcome + constraint list depend only on the schema (shape, constants, D vector), so they are cached; each later epoch with the same schema only
// evaluates the constraints on the actual (huge) base counts to get the exact domain [0, mmax].
// (3) mmax = infinity => `nonhalt_inductive` (never halts).  Finite mmax => exact O(1) epoch jump (step polynomial summed in GMP), continue, re-detect.
// Epoch statistics are reported (epochs, distinct schemas, growth per epoch).
// Build: gcc -O3 -march=native -include string.h -o ind3 ind3.c /usr/lib/x86_64-linux-gnu/libgmp.so.10 -lm
// Use:   ind3 [--k K --off O] [--prove sel|aggr] [--qmax N] [-n STEPS] [-t SECS] [--epochs N] [--maxdigits D] [--rle] [--rmax R] MACHINE
#include "tmcommon.h"
#include "gmpmini.h"
#include <math.h>
typedef long long i64;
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

/* ------------------------------------------------------------------ concrete configuration with GMP counts */
typedef struct { u32 b; mpz_t n; } Run;
typedef struct { Run* a; long len, cap; } Stk;
static void st_grow(Stk* s) { if (s->len == s->cap) { s->cap = s->cap ? s->cap * 2 : 64; s->a = realloc(s->a, s->cap * sizeof(Run)); } }
static void st_pop_free(Stk* s) { s->len--; mpz_clear(s->a[s->len].n); }
static void spush_ui(Stk* s, u32 b, unsigned long n) {
  if (s->len == 0 && b == 0) return;
  if (s->len && s->a[s->len - 1].b == b) { mpz_add_ui(s->a[s->len - 1].n, s->a[s->len - 1].n, n); return; }
  st_grow(s); s->a[s->len].b = b; mpz_init(s->a[s->len].n); mpz_set_ui(s->a[s->len].n, n); s->len++; }
static void spush_z(Stk* s, u32 b, mpz_srcptr n) {
  if (s->len == 0 && b == 0) return;
  if (s->len && s->a[s->len - 1].b == b) { mpz_add(s->a[s->len - 1].n, s->a[s->len - 1].n, n); return; }
  st_grow(s); s->a[s->len].b = b; mpz_init(s->a[s->len].n); mpz_set(s->a[s->len].n, n); s->len++; }
typedef struct { Stk S[2]; int s, x; mpz_t tot; mpz_t bi; unsigned long ta; long dbi; int K, off; } Cfg;
static void flush(Cfg* c) { if (c->ta) { mpz_add_ui(c->tot, c->tot, c->ta); c->ta = 0; } if (c->dbi) { if (c->dbi > 0) mpz_add_ui(c->bi, c->bi, c->dbi); else mpz_sub_ui(c->bi, c->bi, -c->dbi); c->dbi = 0; } }
static inline void addsteps(Cfg* c, u32 st) { c->ta += st; if (c->ta > (1UL << 60)) flush(c); }
static int init_cfg(Cfg* c, int K, int off) {
  memset(c, 0, sizeof *c); c->K = K; c->off = off; mt_ensure(K); mpz_init(c->tot); mpz_init(c->bi);
  ME m = blk(K, 0, 0, 2 + off, 0); if (m.stuck) return m.stuck == 2 ? 3 : 4; mpz_set_ui(c->tot, m.steps); if (m.halt) return 1;
  c->s = m.ns; c->x = m.ex; spush_ui(&c->S[1 - m.ex], m.nb, 1); mpz_set_si(c->bi, m.ex == 1 ? 1 : -1); return 0; }
static mpz_t TMP1;
// status: 0 ok, 1 halt, 2 translated cycler, 3 window cycle, 4 stuck
static int adv(Cfg* c, int chain) {
  int x = c->x, e = 1 - x, s = c->s, K = c->K; Stk* src = &c->S[x]; Stk* dst = &c->S[1 - x]; u32 b = 0;
  if (src->len == 0) { ME f = blk(K, 0, s, e, 1); if (f.stuck) return f.stuck == 2 ? 3 : 4; if (chain && !f.halt && f.ex == x && f.ns == s) return 2; }
  else { Run* t = &src->a[src->len - 1]; b = t->b;
    if (chain && mpz_cmp_ui(t->n, 2) >= 0) { ME f = blk(K, b, s, e, 1);
      if (!f.stuck && !f.halt && f.ex == x && f.ns == s) { flush(c); mpz_mul_ui(TMP1, t->n, f.steps); mpz_add(c->tot, c->tot, TMP1);
        if (x == 1) mpz_add(c->bi, c->bi, t->n); else mpz_sub(c->bi, c->bi, t->n);
        mpz_set(TMP1, t->n); st_pop_free(src); spush_z(dst, f.nb, TMP1); return 0; } }
    mpz_sub_ui(t->n, t->n, 1); if (mpz_cmp_ui(t->n, 0) == 0) st_pop_free(src); }
  ME f = blk(K, b, s, e, 1); if (f.stuck) return f.stuck == 2 ? 3 : 4;
  addsteps(c, f.steps); if (f.halt) return 1;
  c->s = f.ns; spush_ui(&c->S[1 - f.ex], f.nb, 1); c->dbi += f.ex == 1 ? 1 : -1; c->x = f.ex; return 0; }

/* ------------------------------------------------------------------ sparse affine forms: c0 + cm*m + sum coef*b_j */
#define NT 3
typedef struct { i64 c0, cm; int nt; int j[NT]; i64 co[NT]; } Aff;
static int aff_ovf = 0;
static inline Aff A_const(i64 v) { Aff a; memset(&a, 0, sizeof a); a.c0 = v; return a; }
static inline int A_isc(const Aff* a) { return a->nt == 0 && a->cm == 0; }
static Aff A_add(Aff a, Aff b) {
  a.c0 += b.c0; a.cm += b.cm;
  for (int i = 0; i < b.nt; i++) { int f = 0; for (int k = 0; k < a.nt; k++) if (a.j[k] == b.j[i]) { a.co[k] += b.co[i]; f = 1; break; }
    if (!f) { if (a.nt >= NT) { aff_ovf = 1; return a; } a.j[a.nt] = b.j[i]; a.co[a.nt] = b.co[i]; a.nt++; } }
  int w = 0; for (int k = 0; k < a.nt; k++) if (a.co[k]) { a.j[w] = a.j[k]; a.co[w] = a.co[k]; w++; } a.nt = w;
  // canonical order by j
  for (int p = 1; p < a.nt; p++) for (int q = p; q > 0 && a.j[q - 1] > a.j[q]; q--) { int tj = a.j[q]; a.j[q] = a.j[q - 1]; a.j[q - 1] = tj; i64 tc = a.co[q]; a.co[q] = a.co[q - 1]; a.co[q - 1] = tc; }
  return a; }
static Aff A_neg(Aff a) { a.c0 = -a.c0; a.cm = -a.cm; for (int i = 0; i < a.nt; i++) a.co[i] = -a.co[i]; return a; }
static inline Aff A_sub(Aff a, Aff b) { return A_add(a, A_neg(b)); }
static int A_eq(const Aff* a, const Aff* b) { if (a->c0 != b->c0 || a->cm != b->cm || a->nt != b->nt) return 0; for (int i = 0; i < a->nt; i++) if (a->j[i] != b->j[i] || a->co[i] != b->co[i]) return 0; return 1; }
#define MAXSR 1500
#define MAXC 400
typedef struct { u32 b; Aff n; } SRun;
typedef struct { SRun a[MAXSR]; int len; } SStk;
typedef struct { SStk S[2]; int s, x; } SCfg;
typedef struct { Aff g[MAXC]; int n; } Cons;
static int KK;
static int addc(Cons* C, Aff g) { if (A_isc(&g)) return g.c0 < 0; if (C->n >= MAXC) return 1; C->g[C->n++] = g; return 0; }
static int spushS(SStk* s, u32 b, Aff n) {
  if (s->len == 0 && b == 0) return 0;
  if (s->len && s->a[s->len - 1].b == b) { s->a[s->len - 1].n = A_add(s->a[s->len - 1].n, n); return aff_ovf ? 16 : 0; }
  if (s->len >= MAXSR) return 1; s->a[s->len].b = b; s->a[s->len].n = n; s->len++; return 0; }
static int sym_adv(SCfg* c, Cons* C) {
  int x = c->x, e = 1 - x, s = c->s; SStk* src = &c->S[x]; SStk* dst = &c->S[1 - x]; u32 b = 0;
  if (src->len == 0) { ME f = blk(KK, 0, s, e, 1); if (f.stuck) return 11; if (!f.halt && f.ex == x && f.ns == s) return 12; }
  else { SRun* t = &src->a[src->len - 1]; b = t->b;
    if (A_isc(&t->n)) { i64 n = t->n.c0;
      if (n >= 2) { ME f = blk(KK, b, s, e, 1); if (!f.stuck && !f.halt && f.ex == x && f.ns == s) { src->len--; return spushS(dst, f.nb, A_const(n)) ? 13 : 0; } }
      if (n == 1) src->len--; else t->n.c0--; }
    else { ME f = blk(KK, b, s, e, 1); if (f.stuck) return 11; if (f.halt) return 14;
      if (f.ex == x && f.ns == s) { if (addc(C, A_sub(t->n, A_const(1)))) return 15; Aff n = t->n; src->len--; return spushS(dst, f.nb, n) ? 13 : 0; }
      if (addc(C, A_sub(t->n, A_const(2)))) return 15; t->n.c0--; } }
  ME f = blk(KK, b, s, e, 1); if (f.stuck) return 11; if (f.halt) return 14;
  c->s = f.ns; if (spushS(&c->S[1 - f.ex], f.nb, A_const(1))) return 13; c->x = f.ex; return aff_ovf ? 16 : 0; }
static int same_shape(const SCfg* a, const SCfg* b) {
  if (a->x != b->x || a->s != b->s) return 0;
  for (int st = 0; st < 2; st++) { if (a->S[st].len != b->S[st].len) return 0; for (int i = 0; i < a->S[st].len; i++) if (a->S[st].a[i].b != b->S[st].a[i].b) return 0; }
  return 1; }
static long SYM_MAXSTEPS = 20000;
static int sym_run(const SCfg* start, const SCfg* target, int Q, Cons* C, long maxsteps, int* why) {
  SCfg* c = malloc(sizeof(SCfg)); memcpy(c, start, sizeof(SCfg)); int occ = 0, ok = 0; *why = 0; aff_ovf = 0;
  for (long step = 0; step <= maxsteps; step++) {
    if (step > 0 && same_shape(c, target)) { occ++;
      if (occ == Q) { ok = 1; for (int st = 0; st < 2 && ok; st++) for (int i = 0; i < c->S[st].len; i++) if (!A_eq(&c->S[st].a[i].n, &target->S[st].a[i].n)) { ok = 0; *why = 21; break; } break; } }
    int r = sym_adv(c, C); if (r) { *why = r; break; }
    if (step == maxsteps) *why = 20; }
  free(c); return ok; }

/* ------------------------------------------------------------------ schema cache */
typedef struct { u64 k1, k2; int used, ok, why, nc; Aff* g; } SchEnt;
#define SCH_SZ (1 << 16)
static SchEnt* SCH = NULL; static long nsch = 0, nsch_ok = 0;
static SchEnt* sch_find(u64 k1, u64 k2, int create) {
  if (!SCH) SCH = calloc(SCH_SZ, sizeof(SchEnt));
  u64 h = hh(k1 ^ (k2 << 1)) & (SCH_SZ - 1);
  for (int p = 0; p < SCH_SZ; p++, h = (h + 1) & (SCH_SZ - 1)) { SchEnt* e = &SCH[h]; if (!e->used) { if (!create) return NULL; if (nsch > SCH_SZ / 2) return NULL; e->used = 1; e->k1 = k1; e->k2 = k2; nsch++; return e; } if (e->k1 == k1 && e->k2 == k2) return e; }
  return NULL; }

/* ------------------------------------------------------------------ occurrence history */
typedef struct { int R; mpz_t* n; mpz_t T, lo; } Snap;
#define MAXQ 64
#define NOCC (4 * MAXQ + 1)
typedef struct { u64 key; int x, s, R; u32* sh; long total; Snap* ring[NOCC]; long next_try; int used; } Ent;
#define HSZ 4096
static Ent* H = NULL; static int nent = 0;
static int QS_SEL[] = { 1, 2, 3, 4, 6, 8, 12, 0 }, QS_AGG[] = { 1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 32, 48, 64, 0 }; static int* QS;
static int PROVE = 0, RMAX = 1000; static double BUDGET = 1e300; static long MAXEPOCHS = -1; static long MAXDIG = 2000000;
static long st_arr = 0, st_cand = 0, st_try = 0, st_proved = 0, st_jumps = 0, st_cachehit = 0; static int proved_nonhalt = 0; static int why_hist[64];
static char rule_desc[2048]; static double log10_first_jump = -1;
static void snap_free(Snap* s) { if (!s) return; for (int i = 0; i < s->R; i++) mpz_clear(s->n[i]); free(s->n); mpz_clear(s->T); mpz_clear(s->lo); free(s); }
static void hist_clear(void) { if (!H) return; for (int i = 0; i < HSZ; i++) if (H[i].used) { for (int j = 0; j < NOCC; j++) snap_free(H[i].ring[j]); free(H[i].sh); } memset(H, 0, sizeof(Ent) * HSZ); nent = 0; }
static inline Snap* occs(Ent* e, long i) { return e->ring[(e->total - 1 - i) % NOCC]; }
static mpz_t Z1, Z2, Z3, Z4;
// C(n,2)=n(n-1)/2 and C(n,3)=n(n-1)(n-2)/6 into r (n >= 0)
static void choose2(mpz_ptr r, mpz_srcptr n) { mpz_sub_ui(Z4, n, 1); mpz_mul(r, n, Z4); mpz_tdiv_q_ui(r, r, 2); }
static void choose3(mpz_ptr r, mpz_srcptr n) { mpz_sub_ui(Z4, n, 1); mpz_mul(r, n, Z4); mpz_sub_ui(Z4, n, 2); mpz_mul(r, r, Z4); mpz_tdiv_q_ui(r, r, 6); }
// total = sum_{m=a}^{a+M-1} P(m),  P(m) = p0 + d1*m + d2*C(m,2)
static void sum_steps(mpz_ptr r, mpz_srcptr p0, mpz_srcptr d1, mpz_srcptr d2, mpz_srcptr a, mpz_srcptr M) {
  mpz_t n1, u, v; mpz_init(n1); mpz_init(u); mpz_init(v);
  mpz_mul(r, p0, M); mpz_add(n1, a, M);
  if (mpz_cmp_ui(d1, 0)) { choose2(u, n1); choose2(v, a); mpz_sub(u, u, v); mpz_mul(u, u, d1); mpz_add(r, r, u); }
  if (mpz_cmp_ui(d2, 0)) { choose3(u, n1); choose3(v, a); mpz_sub(u, u, v); mpz_mul(u, u, d2); mpz_add(r, r, u); }
  mpz_clear(n1); mpz_clear(u); mpz_clear(v); }
static void print_sci(mpz_srcptr v, char* out, int cap) {   // d.dddde+N
  size_t nd = mpz_sizeinbase(v, 10); if (nd < 18) { char* s = mpz_get_str(NULL, 10, v); snprintf(out, cap, "%s", s); free(s); return; }
  mpz_t q; mpz_init(q); mpz_set_ui(Z4, 10); mpz_pow_ui(q, Z4, nd - 8); mpz_fdiv_q(q, v, q); char* s = mpz_get_str(NULL, 10, q); mpz_clear(q);
  snprintf(out, cap, "%c.%.6se+%zu", s[0], s + 1, nd - 1); free(s); }
static double log10z(mpz_srcptr v) { size_t nd = mpz_sizeinbase(v, 10); if (nd < 300) return log10(mpz_get_d(v) + 1e-300); mpz_t q; mpz_init(q); mpz_set_ui(Z4, 10); mpz_pow_ui(q, Z4, nd - 17); mpz_fdiv_q(q, v, q); double r = log10(mpz_get_d(q)) + (double)(nd - 17); mpz_clear(q); return r; }

static int try_rule(Cfg* cf, Ent* e, int Q) {
  int R = e->R; if (R > MAXSR / 2) return 0;
  Snap* o[5]; for (int i = 0; i < 5; i++) o[i] = occs(e, (long)i * Q);      // o[0] newest (m=4) .. o[4] oldest (m=0)
  i64* D = malloc(sizeof(i64) * R); int nz = 0; mpz_t d; mpz_init(d); int bad = 0;
  for (int j = 0; j < R && !bad; j++) { mpz_sub(d, o[0]->n[j], o[1]->n[j]); if (mpz_cmp_si(d, (long)1 << 40) > 0 || mpz_cmp_si(d, -((long)1 << 40)) < 0) { bad = 1; break; } D[j] = mpz_get_si(d); if (D[j]) nz = 1;
    for (int i = 1; i < 4; i++) { mpz_sub(d, o[i]->n[j], o[i + 1]->n[j]); if (mpz_cmp_si(d, D[j]) != 0) { bad = 1; break; } } }
  if (bad || !nz) { mpz_clear(d); free(D); return 0; }
  // step / left-end polynomials from the 5 samples (m = 0..4 are o[4]..o[0])
  mpz_t T[5], L[5], P[4], d1, d2, d3, l1, l2, l3, l4, t1; for (int i = 0; i < 5; i++) { mpz_init(T[i]); mpz_init(L[i]); mpz_set(T[i], o[4 - i]->T); mpz_set(L[i], o[4 - i]->lo); }
  for (int i = 0; i < 4; i++) { mpz_init(P[i]); mpz_sub(P[i], T[i + 1], T[i]); }
  mpz_init(d1); mpz_init(d2); mpz_init(d3); mpz_init(l1); mpz_init(l2); mpz_init(l3); mpz_init(l4); mpz_init(t1);
  mpz_sub(d1, P[1], P[0]); mpz_mul_si(t1, P[1], 2); mpz_sub(d2, P[2], t1); mpz_add(d2, d2, P[0]);
  mpz_mul_si(t1, P[2], 3); mpz_sub(d3, P[3], t1); mpz_mul_si(t1, P[1], 3); mpz_add(d3, d3, t1); mpz_sub(d3, d3, P[0]);
  mpz_sub(l1, L[1], L[0]); mpz_mul_si(t1, L[1], 2); mpz_sub(l2, L[2], t1); mpz_add(l2, l2, L[0]);
  mpz_mul_si(t1, L[2], 3); mpz_sub(l3, L[3], t1); mpz_mul_si(t1, L[1], 3); mpz_add(l3, l3, t1); mpz_sub(l3, l3, L[0]);
  mpz_mul_si(t1, L[3], 4); mpz_sub(l4, L[4], t1); mpz_mul_si(t1, L[2], 6); mpz_add(l4, l4, t1); mpz_mul_si(t1, L[1], 4); mpz_sub(l4, l4, t1); mpz_add(l4, l4, L[0]);
  int polyok = !mpz_cmp_ui(d3, 0) && !mpz_cmp_ui(l3, 0) && !mpz_cmp_ui(l4, 0);
  int result = 0;
  if (polyok) {
    st_cand++;
    // schema key
    u64 k1 = 1469598103934665603ULL, k2 = 0x9E3779B97F4A7C15ULL; unsigned char sym[MAXSR]; i64 cv[MAXSR];
    k1 = (k1 ^ e->x) * 1099511628211ULL; k1 = (k1 ^ e->s) * 1099511628211ULL; k1 = (k1 ^ Q) * 1099511628211ULL; k1 = (k1 ^ R) * 1099511628211ULL; k1 = (k1 ^ cf->K) * 1099511628211ULL; k2 = hh(k2 ^ k1);
    for (int j = 0; j < R; j++) { int big = mpz_cmp_ui(o[4]->n[j], 20) > 0; sym[j] = (D[j] != 0 || big); cv[j] = sym[j] ? 0 : (i64)mpz_get_si(o[4]->n[j]);
      u64 v = sym[j] ? (u64)(D[j] * 2 + 1) * 0x100000001B3ULL : (u64)cv[j] * 2;
      k1 = (k1 ^ e->sh[j]) * 1099511628211ULL; k1 = (k1 ^ v) * 1099511628211ULL; k2 = hh(k2 ^ v ^ ((u64)e->sh[j] << 32)); }
    SchEnt* se = sch_find(k1, k2, 1);
    if (!se) { why_hist[17]++; goto done; }
    if (!se->nc && !se->ok && !se->why) {   // new schema: prove
      KK = cf->K; SCfg* a = calloc(1, sizeof(SCfg)); SCfg* b = calloc(1, sizeof(SCfg)); a->x = b->x = e->x; a->s = b->s = e->s; SStk* sa = &a->S[1 - e->x]; SStk* sb = &b->S[1 - e->x]; sa->len = sb->len = R;
      for (int j = 0; j < R; j++) { sa->a[j].b = sb->a[j].b = e->sh[j];
        if (sym[j]) { Aff x0 = A_const(0); x0.cm = D[j]; x0.nt = 1; x0.j[0] = j; x0.co[0] = 1; Aff x1 = x0; x1.c0 = D[j]; sa->a[j].n = x0; sb->a[j].n = x1; }
        else { sa->a[j].n = A_const(cv[j]); sb->a[j].n = A_const(cv[j]); } }
      Cons* C = malloc(sizeof(Cons)); C->n = 0; int why = 0; st_try++;
      int ok = sym_run(a, b, Q, C, SYM_MAXSTEPS, &why); free(a); free(b);
      se->ok = ok; se->why = ok ? 0 : (why ? why : 99); if (ok) { se->nc = C->n; se->g = malloc(sizeof(Aff) * (C->n ? C->n : 1)); memcpy(se->g, C->g, sizeof(Aff) * C->n); nsch_ok++; if (!C->n) se->nc = -1; }
      free(C); }
    else st_cachehit++;
    if (!se->ok) { if (se->why < 64) why_hist[se->why]++; goto done; }
    // domain: evaluate constraints on the actual base counts (m=0 values are o[4])
    mpz_t mmax, G, lim; mpz_init(mmax); mpz_init(G); mpz_init(lim); int inf = 1, badc = 0;
    int nc = se->nc < 0 ? 0 : se->nc;
    badc = 0; inf = 1;
    for (int k = 0; k < nc && !badc; k++) { const Aff* g = &se->g[k]; mpz_set_si(G, g->c0);
      for (int t = 0; t < g->nt; t++) { mpz_mul_si(lim, o[4]->n[g->j[t]], g->co[t]); mpz_add(G, G, lim); }
      if (mpz_cmp_ui(G, 0) < 0) { badc = 1; break; }
      if (g->cm < 0) { mpz_tdiv_q_ui(lim, G, (unsigned long)(-g->cm)); if (inf || mpz_cmp(lim, mmax) < 0) { mpz_set(mmax, lim); inf = 0; } } }
    if (badc || (!inf && mpz_cmp_ui(mmax, 4) < 0)) { why_hist[30]++; mpz_clear(mmax); mpz_clear(G); mpz_clear(lim); goto done; }
    st_proved++;
    if (strlen(rule_desc) < 1500) { char desc[200]; snprintf(desc, sizeof desc, "%s{\"k\":%d,\"off\":%d,\"Q\":%d,\"R\":%d,\"nc\":%d,\"dom\":\"%s\"}", rule_desc[0] ? "," : "", cf->K, cf->off, Q, R, nc, inf ? "inf" : "finite"); strcat(rule_desc, desc); }
    if (inf) { proved_nonhalt = 1; result = 1; mpz_clear(mmax); mpz_clear(G); mpz_clear(lim); goto done; }
    // apply: Mj iterations from m=4 up to mnew = mmax+1 at most (Mj <= mmax-3), bounded by the step budget
    mpz_t Mj, a4, steps, rem, hi, lo2, mid; mpz_init(Mj); mpz_init(a4); mpz_init(steps); mpz_init(rem); mpz_init(hi); mpz_init(lo2); mpz_init(mid);
    mpz_set_ui(a4, 4); mpz_sub_ui(hi, mmax, 3);
    flush(cf);
    if (BUDGET < 1e299) { mpz_t bz; mpz_init(bz); char bs[400]; snprintf(bs, sizeof bs, "%.0f", BUDGET); mpz_set_ui(bz, 0); /* parse */ { mpz_t t; mpz_init(t); mpz_set_ui(t, 0); for (char* p = bs; *p; p++) { mpz_mul_ui(t, t, 10); mpz_add_ui(t, t, *p - '0'); } mpz_set(bz, t); mpz_clear(t); }
      if (mpz_cmp(bz, cf->tot) > 0) mpz_sub(rem, bz, cf->tot); else mpz_set_ui(rem, 0); mpz_clear(bz);
      // largest Mj in [0,hi] with sum_steps <= rem
      mpz_set_ui(lo2, 0);
      while (mpz_cmp(lo2, hi) < 0) { mpz_add(mid, lo2, hi); mpz_add_ui(mid, mid, 1); mpz_tdiv_q_ui(mid, mid, 2); sum_steps(steps, P[0], d1, d2, a4, mid); if (mpz_cmp(steps, rem) <= 0) mpz_set(lo2, mid); else { mpz_sub_ui(hi, mid, 1); } }
      mpz_set(Mj, lo2); }
    else mpz_set(Mj, hi);
    if (mpz_cmp_ui(Mj, 0) <= 0) { mpz_clear(Mj); mpz_clear(a4); mpz_clear(steps); mpz_clear(rem); mpz_clear(hi); mpz_clear(lo2); mpz_clear(mid); mpz_clear(mmax); mpz_clear(G); mpz_clear(lim); goto done; }
    sum_steps(steps, P[0], d1, d2, a4, Mj);
    mpz_t mnew, lonew, sumn, cnt; mpz_init(mnew); mpz_init(lonew); mpz_init(sumn); mpz_init(cnt);
    mpz_add(mnew, a4, Mj);
    // lo(m) = L0 + l1*m + l2*C(m,2)
    choose2(lonew, mnew); mpz_mul(lonew, lonew, l2); mpz_mul(cnt, mnew, l1); mpz_add(lonew, lonew, cnt); mpz_add(lonew, lonew, L[0]);
    Stk* tp = &cf->S[1 - e->x]; while (tp->len) st_pop_free(tp);
    for (int j = 0; j < R; j++) { if (sym[j]) { mpz_mul_si(cnt, mnew, D[j]); mpz_add(cnt, cnt, o[4]->n[j]); } else mpz_set(cnt, o[4]->n[j]); spush_z(tp, e->sh[j], cnt); mpz_add(sumn, sumn, cnt); }
    while (cf->S[e->x].len) st_pop_free(&cf->S[e->x]);
    mpz_add(cf->tot, cf->tot, steps);
    if (e->x == 1) mpz_add(cf->bi, lonew, sumn); else mpz_sub_ui(cf->bi, lonew, 1);
    st_jumps++; result = 1;
    if (log10_first_jump < 0) log10_first_jump = 0;
    mpz_clear(mnew); mpz_clear(lonew); mpz_clear(sumn); mpz_clear(cnt); mpz_clear(Mj); mpz_clear(a4); mpz_clear(steps); mpz_clear(rem); mpz_clear(hi); mpz_clear(lo2); mpz_clear(mid); mpz_clear(mmax); mpz_clear(G); mpz_clear(lim);
  }
done:
  for (int i = 0; i < 5; i++) { mpz_clear(T[i]); mpz_clear(L[i]); } for (int i = 0; i < 4; i++) mpz_clear(P[i]);
  mpz_clear(d1); mpz_clear(d2); mpz_clear(d3); mpz_clear(l1); mpz_clear(l2); mpz_clear(l3); mpz_clear(l4); mpz_clear(t1); mpz_clear(d); free(D); return result; }

static void on_arrival(Cfg* c) {
  int x = c->x; Stk* tp = &c->S[1 - x]; if (c->S[x].len != 0) return; int R = (int)tp->len; if (R < 1 || R > RMAX) return;
  if (!H) H = calloc(HSZ, sizeof(Ent));
  u64 h = 1469598103934665603ULL; h = (h ^ (u64)x) * 1099511628211ULL; h = (h ^ (u64)c->s) * 1099511628211ULL; for (int i = 0; i < R; i++) h = (h ^ tp->a[i].b) * 1099511628211ULL;
  u64 slot = hh(h) & (HSZ - 1); Ent* e = NULL; int probes = 0;
  for (;; slot = (slot + 1) & (HSZ - 1)) { Ent* q = &H[slot];
    if (!q->used) { if (nent > HSZ / 2) { hist_clear(); slot = hh(h) & (HSZ - 1); q = &H[slot]; }
      q->used = 1; q->key = h; q->x = x; q->s = c->s; q->R = R; q->sh = malloc(sizeof(u32) * R); for (int i = 0; i < R; i++) q->sh[i] = tp->a[i].b; q->total = 0; q->next_try = 0; nent++; e = q; break; }
    if (q->key == h && q->x == x && q->s == c->s && q->R == R) { int same = 1; for (int i = 0; i < R; i++) if (q->sh[i] != tp->a[i].b) { same = 0; break; } if (same) { e = q; break; } }
    if (++probes > 64) return; }
  flush(c);
  Snap* sn = malloc(sizeof(Snap)); sn->R = R; sn->n = malloc(sizeof(mpz_t) * R); mpz_init(sn->T); mpz_init(sn->lo); mpz_set(sn->T, c->tot);
  mpz_t sumn; mpz_init(sumn); for (int i = 0; i < R; i++) { mpz_init(sn->n[i]); mpz_set(sn->n[i], tp->a[i].n); mpz_add(sumn, sumn, tp->a[i].n); }
  if (x == 1) mpz_sub(sn->lo, c->bi, sumn); else mpz_add_ui(sn->lo, c->bi, 1); mpz_clear(sumn);
  snap_free(e->ring[e->total % NOCC]); e->ring[e->total % NOCC] = sn; e->total++; st_arr++;
  if (PROVE == 0 || e->total < 5 || e->total < e->next_try) return;
  for (int* q = QS; *q; q++) { int Q = *q; if (e->total < 4L * Q + 1) break;
    int okc = 1; mpz_t d, d0; mpz_init(d); mpz_init(d0);
    for (int j = 0; j < R && okc; j++) { mpz_sub(d0, occs(e, 0)->n[j], occs(e, Q)->n[j]); for (int i = 1; i < 4; i++) { mpz_sub(d, occs(e, (long)i * Q)->n[j], occs(e, (long)(i + 1) * Q)->n[j]); if (mpz_cmp(d, d0)) { okc = 0; break; } } }
    mpz_clear(d); mpz_clear(d0);
    if (!okc) continue;
    if (try_rule(c, e, Q)) { hist_clear(); return; }
    e->next_try = e->total + 4L * Q + e->total / 2; return; }
  e->next_try = e->total + 1 + e->total / 8; }

/* ------------------------------------------------------------------ output */
static void emit_rle(const Cfg* c) {
  unsigned char cell[32]; char* sb; mpz_t hp; mpz_init(hp); mpz_mul_ui(hp, c->bi, c->K);
  if (c->x == 1) mpz_sub_ui(hp, hp, c->off); else { mpz_sub_ui(hp, hp, c->off); mpz_add_ui(hp, hp, c->K - 1); }
  char tb[200]; sb = mpz_get_str(NULL, 10, hp); char* ts = mpz_get_str(NULL, 10, c->tot); (void)tb;
  printf("RLEBEGIN state=%c pos=%s steps=%s\n", 'A' + c->s, sb, ts); free(sb); free(ts); mpz_clear(hp);
  int cs = -1; mpz_t cc, t; mpz_init(cc); mpz_init(t); int over = 0; long outn = 0;
  #define PCZ(sy, nz) do { if ((sy) == cs) mpz_add(cc, cc, nz); else { if (cs >= 0) { char* q = mpz_get_str(NULL, 10, cc); printf("%d:%s ", cs, q); free(q); outn++; } cs = (sy); mpz_set(cc, nz); } } while (0)
  mpz_t one; mpz_init(one); mpz_set_ui(one, 1);
  for (int side = 0; side < 2; side++) { const Stk* S = &c->S[side];
    for (long ii = 0; ii < S->len; ii++) { long i = side == 0 ? ii : S->len - 1 - ii; dec(c->K, S->a[i].b, cell); int uni = 1; for (int q = 1; q < c->K; q++) if (cell[q] != cell[0]) uni = 0;
      if (uni) { mpz_mul_ui(t, S->a[i].n, c->K); PCZ(cell[0], t); }
      else { if (mpz_cmp_ui(S->a[i].n, 300000) > 0) { over = 1; continue; } unsigned long nn = mpz_get_si(S->a[i].n); for (unsigned long q = 0; q < nn; q++) for (int w = 0; w < c->K; w++) PCZ(cell[w], one); }
      if (outn > 3000000) { over = 1; break; } } }
  if (cs >= 0) { char* q = mpz_get_str(NULL, 10, cc); printf("%d:%s ", cs, q); free(q); } printf("\nRLEEND over=%d\n", over); }

static const char* ST_NAMES[] = { "budget", "halt", "nonhalt_translated_cycler", "nonhalt_window_cycle", "stuck" };
int main(int argc, char** argv) {
  double tmax = 60; int k = 6, off = 3, auto_k = 0, chain = 1, rle = 0; const char* ms = NULL; const char* prove = "none"; int qmax = 0;
  for (int i = 1; i < argc; i++) {
    if (!strcmp(argv[i], "-n")) BUDGET = atof(argv[++i]); else if (!strcmp(argv[i], "-t")) tmax = atof(argv[++i]); else if (!strcmp(argv[i], "--k")) k = atoi(argv[++i]);
    else if (!strcmp(argv[i], "--off")) off = atoi(argv[++i]); else if (!strcmp(argv[i], "--auto")) auto_k = atoi(argv[++i]); else if (!strcmp(argv[i], "--no-chain")) chain = 0;
    else if (!strcmp(argv[i], "--prove")) prove = argv[++i]; else if (!strcmp(argv[i], "--qmax")) qmax = atoi(argv[++i]); else if (!strcmp(argv[i], "--rle")) rle = 1;
    else if (!strcmp(argv[i], "--cap")) CAP = (u64)atof(argv[++i]); else if (!strcmp(argv[i], "--symsteps")) SYM_MAXSTEPS = atol(argv[++i]); else if (!strcmp(argv[i], "--rmax")) RMAX = atoi(argv[++i]);
    else if (!strcmp(argv[i], "--epochs")) MAXEPOCHS = atol(argv[++i]); else if (!strcmp(argv[i], "--maxdigits")) MAXDIG = atol(argv[++i]); else ms = argv[i]; }
  if (!ms || parse_tm(ms, &M)) { fprintf(stderr, "usage: ind3 [--k K --off O] [--prove none|sel|aggr] [-n steps] [-t secs] [--epochs N] [--maxdigits D] [--rle] MACHINE\n"); return 1; }
  NS = M.nS; NY = M.nY; PROVE = !strcmp(prove, "sel") ? 1 : !strcmp(prove, "aggr") ? 2 : 0; QS = PROVE == 2 ? QS_AGG : QS_SEL;
  if (qmax) { static int qq[MAXQ + 2]; int n = 0; for (int* q = QS; *q; q++) if (*q <= qmax) qq[n++] = *q; qq[n] = 0; QS = qq; }
  mpz_init(TMP1); mpz_init(Z1); mpz_init(Z2); mpz_init(Z3); mpz_init(Z4); for (int i = 1; i <= MAXK; i++) mt_ensure(i);
  double t0 = now_s(); int bk = k, bo = off;
  if (auto_k) { double bestsc = -1; for (int kk = 1; kk <= auto_k && kk <= MAXK; kk++) for (int oo = 0; oo < kk; oo++) { Cfg c; int r = init_cfg(&c, kk, oo); double ta = now_s(); long it = 0; while (!r && now_s() - ta < 0.1 && (++it)) r = adv(&c, chain); flush(&c);
      double sc = mpz_get_d(c.tot) / (now_s() - ta + 1e-3); if (r == 1 || r == 2 || r == 3) sc = 1e300; if (sc > bestsc) { bestsc = sc; bk = kk; bo = oo; } } }
  Cfg c; int r = init_cfg(&c, bk, bo); const char* st = "budget"; long it = 0; double next_chk = 0;
  if (r) st = ST_NAMES[r];
  else for (;;) {
    if (c.S[c.x].len == 0) {
      if (PROVE) { on_arrival(&c); if (proved_nonhalt) { st = "nonhalt_inductive"; break; } }
      if (MAXEPOCHS >= 0 && st_jumps >= MAXEPOCHS) { st = "epochs"; break; } }
    r = adv(&c, chain); if (r) { st = ST_NAMES[r]; break; }
    if (((++it) & 0x3FF) == 0) { double now = now_s() - t0; if (now > tmax) { st = "timeout"; break; }
      if (now >= next_chk) { next_chk = now + 0.05; flush(&c);
        if ((long)mpz_sizeinbase(c.tot, 10) > MAXDIG) { st = "maxdigits"; break; } if (BUDGET < 1e299 && mpz_get_d(c.tot) >= BUDGET) { st = "budget"; break; } } } }
  flush(&c);
  char sb[400], jb[64]; print_sci(c.tot, sb, sizeof sb); double lg = log10z(c.tot); (void)jb;
  double capped = lg < 299 ? mpz_get_d(c.tot) : 1e300; char* exact = mpz_sizeinbase(c.tot, 10) <= 300 ? mpz_get_str(NULL, 10, c.tot) : strdup("1e300");
  printf("{\"tool\":\"ind3\",\"machine\":\"%s\",\"status\":\"%s\",\"steps\":\"%s\",\"steps_sci\":\"%s\",\"log10_steps\":%.6f,\"digits\":%zu,\"secs\":%.3f,\"k\":%d,\"off\":%d,\"prove\":\"%s\",\"arrivals\":%ld,\"candidates\":%ld,\"tried\":%ld,\"proved\":%ld,\"jumps\":%ld,\"epochs\":%ld,\"schemas\":%ld,\"schemas_ok\":%ld,\"cache_hits\":%ld,\"steps_per_s\":%.4g,\"rules\":[%s],\"why\":[",
    ms, st, exact, sb, lg, mpz_sizeinbase(c.tot, 10), now_s() - t0, bk, bo, prove, st_arr, st_cand, st_try, st_proved, st_jumps, st_jumps, nsch, nsch_ok, st_cachehit, capped / (now_s() - t0 + 1e-9), rule_desc);
  { int first = 1; for (int i = 0; i < 64; i++) if (why_hist[i]) { printf("%s[%d,%d]", first ? "" : ",", i, why_hist[i]); first = 0; } } printf("]}\n");
  if (rle && strcmp(st, "halt")) emit_rle(&c);
  return 0; }
