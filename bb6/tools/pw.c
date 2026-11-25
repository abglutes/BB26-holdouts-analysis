// pw.c -- PERIODIC-WORD RUN-LENGTH TAPE with TRANSDUCER PASSES (a different accelerator family from block/macro, HashLife and Cascade).
//
// Tape = two stacks of runs (w, n): the cells of the word w repeated n times (w <= 32 cells, reading order = nearest cell to the head first, n a GMP integer).
// Cells are never grouped on a fixed grid: periods are discovered ONLINE (a cell written behind the head is folded into a repeated word when the last
// 2p cells repeat (p <= 8) or when it continues the run below it).  The head passing over n copies of w in one direction is a deterministic transducer:
// the state at copy boundaries is eventually periodic (pre-period p, period r <= #states), so n copies are passed in O(p+r) time by emitting the prefix
// cells, then (output word)^q, then the remaining cells, adding n*|w| steps (GMP arithmetic) -- exactly, for any n.  If the head turns inside a word the
// generic one-cell step runs.  Passing the infinite blank in a state cycle without turning is a translated cycler (rigorous non-halt).
// Counts, steps and the position are arbitrary precision (the only limits are -t, -n and --maxdigits).
// Build: gcc -O3 -march=native -include string.h -I. -o pw pw.c /usr/lib/x86_64-linux-gnu/libgmp.so.10 -lm
// Use:   pw [-n STEPS] [-t SECS] [--maxdigits D] [--maxw W] [--maxp P] [--nobulk] [--rle] MACHINE
#include "tmcommon.h"
#include "gmpmini.h"
#include <math.h>
typedef long long i64;
static TM M; static int NS, NY;
#define MAXW 32
static int MAXWL = 32, MAXP = 8, NOBULK = 0;
static inline u64 hmix(u64 x) { x ^= x >> 31; x *= 0x9E3779B97F4A7C15ULL; x ^= x >> 29; x *= 0xBF58476D1CE4E5B9ULL; x ^= x >> 32; return x; }

/* ------------------------------------------------------------------ word table */
typedef struct { int len; int allzero; unsigned char c[MAXW]; } Word;
static Word* WT = NULL; static int nW = 0, capW = 0; static int* WH = NULL; static u64 WHS = 0; static int CELLW[16];
static u64 whash(const unsigned char* c, int len) { u64 h = 1469598103934665603ULL ^ (u64)len; for (int i = 0; i < len; i++) h = (h ^ (u64)(c[i] + 1)) * 1099511628211ULL; return hmix(h); }
static void wh_rebuild(void) { free(WH); WHS *= 2; WH = malloc(sizeof(int) * WHS); memset(WH, -1, sizeof(int) * WHS); for (int i = 0; i < nW; i++) { u64 h = whash(WT[i].c, WT[i].len) & (WHS - 1); while (WH[h] >= 0) h = (h + 1) & (WHS - 1); WH[h] = i; } }
static int word_id(const unsigned char* c, int len) {
  if (!WH) { WHS = 1 << 12; WH = malloc(sizeof(int) * WHS); memset(WH, -1, sizeof(int) * WHS); capW = 1 << 12; WT = malloc(sizeof(Word) * capW); }
  u64 h = whash(c, len) & (WHS - 1);
  while (WH[h] >= 0) { Word* w = &WT[WH[h]]; if (w->len == len && !memcmp(w->c, c, len)) return WH[h]; h = (h + 1) & (WHS - 1); }
  if (nW == capW) { capW *= 2; WT = realloc(WT, sizeof(Word) * capW); }
  Word* w = &WT[nW]; w->len = len; memcpy(w->c, c, len); w->allzero = 1; for (int i = 0; i < len; i++) if (c[i]) w->allzero = 0;
  WH[h] = nW; nW++; if ((u64)nW * 2 > WHS) wh_rebuild(); return nW - 1; }
static int rev_word(int w) { unsigned char t[MAXW]; int L = WT[w].len; for (int i = 0; i < L; i++) t[i] = WT[w].c[L - 1 - i]; return word_id(t, L); }
static int primroot(const unsigned char* c, int L) { for (int d = 1; d < L; d++) if (L % d == 0) { int ok = 1; for (int i = d; i < L; i++) if (c[i] != c[i - d]) { ok = 0; break; } if (ok) return d; } return L; }

/* ------------------------------------------------------------------ runs with small/big counts */
typedef struct { int w; u64 n; mpz_t* z; } Run;     // z != NULL: value in *z (n unused)
typedef struct { Run* a; long len, cap; } Stk;
static void st_grow(Stk* s) { if (s->len == s->cap) { s->cap = s->cap ? s->cap * 2 : 64; s->a = realloc(s->a, s->cap * sizeof(Run)); } }
static void run_free(Run* r) { if (r->z) { mpz_clear(*r->z); free(r->z); r->z = NULL; } }
static void run_getz(mpz_ptr out, const Run* r) { if (r->z) mpz_set(out, *r->z); else mpz_set_ui(out, r->n); }
static void run_setz(Run* r, mpz_srcptr v) { if (mpz_fits_slong_p(v) && mpz_cmp_ui(v, 1UL << 60) < 0) { run_free(r); r->n = mpz_get_si(v); } else { if (!r->z) { r->z = malloc(sizeof(mpz_t)); mpz_init(*r->z); } mpz_set(*r->z, v); } }
static int run_ge(const Run* r, unsigned long k) { return r->z ? mpz_cmp_ui(*r->z, k) >= 0 : r->n >= k; }
static int run_is1(const Run* r) { return !r->z && r->n == 1; }
static void run_dec1(Run* r) { if (r->z) { mpz_sub_ui(*r->z, *r->z, 1); } else r->n--; }
static int run_iszero(const Run* r) { return r->z ? mpz_cmp_ui(*r->z, 0) == 0 : r->n == 0; }
static void run_addz(Run* r, mpz_srcptr v) {
  if (!r->z && mpz_fits_slong_p(v) && mpz_cmp_ui(v, 1UL << 60) < 0 && r->n + (u64)mpz_get_si(v) < (1UL << 60)) { r->n += (u64)mpz_get_si(v); return; }
  if (!r->z) { r->z = malloc(sizeof(mpz_t)); mpz_init(*r->z); mpz_set_ui(*r->z, r->n); } mpz_add(*r->z, *r->z, v); }
static void st_pop(Stk* s) { s->len--; run_free(&s->a[s->len]); }
// push a run (word, count in v); merges with the top run of the same word; blank words onto an empty stack vanish
static void push_run(Stk* s, int w, mpz_srcptr v) {
  if (s->len == 0 && WT[w].allzero) return;
  if (s->len && s->a[s->len - 1].w == w) { run_addz(&s->a[s->len - 1], v); return; }
  st_grow(s); Run* r = &s->a[s->len]; r->w = w; r->z = NULL; r->n = 0; run_setz(r, v); s->len++; }
static void push_run1(Stk* s, int w, unsigned long n) {
  if (s->len == 0 && WT[w].allzero) return;
  if (s->len && s->a[s->len - 1].w == w) { Run* t = &s->a[s->len - 1]; if (!t->z && t->n + n < (1UL << 60)) { t->n += n; return; } mpz_t v; mpz_init(v); mpz_set_ui(v, n); run_addz(t, v); mpz_clear(v); return; }
  st_grow(s); Run* r = &s->a[s->len]; r->w = w; r->z = NULL; r->n = n; s->len++; }
// fold the trailing single cells of s into repeated words
static void try_fold(Stk* s) {
  for (;;) {
    int t = 0; long L0 = s->len; while (t < 40 && t < L0 && WT[s->a[L0 - 1 - t].w].len == 1 && run_is1(&s->a[L0 - 1 - t])) t++;
    if (t == 0) return;
    unsigned char z[48]; for (int k = 0; k < t; k++) z[k] = WT[s->a[L0 - t + k].w].c[0];     // z[k]: bottom->top (push order)
    // (a) continue the run below
    long idx = L0 - t - 1; int did = 0;
    if (idx >= 0) { int w2 = s->a[idx].w; int L2 = WT[w2].len;
      if (L2 >= 1 && L2 <= MAXWL && t >= L2) { int ok = 1; for (int k = 0; k < L2; k++) if (z[k] != WT[w2].c[L2 - 1 - k]) { ok = 0; break; }
        if (ok) { for (int k = 0; k < L2; k++) run_free(&s->a[idx + 1 + k]);
          memmove(&s->a[idx + 1], &s->a[idx + 1 + L2], sizeof(Run) * (s->len - (idx + 1 + L2))); s->len -= L2;
          mpz_t one; mpz_init(one); mpz_set_ui(one, 1); run_addz(&s->a[idx], one); mpz_clear(one); did = 1; } } }
    if (did) continue;
    // (b) fold a new repeat
    for (int p = 1; p <= MAXP && 2 * p <= t; p++) {
      if (memcmp(z + t - 2 * p, z + t - p, p)) continue;
      unsigned char v[MAXW]; for (int k = 0; k < p; k++) v[k] = z[t - 1 - k];          // reading order = reverse of push order
      if (primroot(v, p) != p) continue;
      for (int k = 0; k < 2 * p; k++) st_pop(s);
      int w = word_id(v, p); if (s->len == 0 && WT[w].allzero) { did = 1; break; }
      if (s->len && s->a[s->len - 1].w == w) { mpz_t two; mpz_init(two); mpz_set_ui(two, 2); run_addz(&s->a[s->len - 1], two); mpz_clear(two); } else push_run1(s, w, 2);
      did = 1; break; }
    if (!did) return; } }
static void push_cell(Stk* s, int b) {
  if (s->len == 0 && b == 0) return;
  st_grow(s); Run* r = &s->a[s->len]; r->w = CELLW[b]; r->z = NULL; r->n = 1; s->len++; try_fold(s); }

/* ------------------------------------------------------------------ transducer recipes */
#define MAXCOPY 20
typedef struct { u64 key; int used, type, p, r, L; int sst[MAXCOPY + 1]; unsigned char out[MAXCOPY][MAXW]; } Rec;     // type 1 TURN/halt, 2 CYCLE, 3 TOO LONG
static Rec** RT = NULL; static u64 RTS = 0, nRT = 0;
static Rec* get_rec(int wid, int s, int x) {
  u64 key = ((u64)wid << 8) | ((u64)s << 1) | (u64)x; if (!RT) { RTS = 1 << 14; RT = calloc(RTS, sizeof(Rec*)); }
  u64 h = hmix(key) & (RTS - 1); while (RT[h]) { if (RT[h]->key == key) return RT[h]; h = (h + 1) & (RTS - 1); }
  if (nRT * 2 > RTS) { u64 os = RTS; Rec** o = RT; RTS *= 2; RT = calloc(RTS, sizeof(Rec*)); for (u64 i = 0; i < os; i++) if (o[i]) { u64 g = hmix(o[i]->key) & (RTS - 1); while (RT[g]) g = (g + 1) & (RTS - 1); RT[g] = o[i]; } free(o); h = hmix(key) & (RTS - 1); while (RT[h]) h = (h + 1) & (RTS - 1); }
  Rec* r = calloc(1, sizeof(Rec)); r->key = key; r->used = 1; int L = WT[wid].len; r->L = L; int away = x == 1 ? 1 : 0; int st = s; int lim = NS + 2; if (lim > MAXCOPY) lim = MAXCOPY; r->type = 0;
  r->sst[0] = st;
  for (int i = 0; i < lim && !r->type; i++) {
    for (int j = 0; j < L; j++) { const Tr* t = &M.t[st][WT[wid].c[j]]; if (t->ns < 0 || t->d != away) { r->type = 1; break; } r->out[i][j] = (unsigned char)t->w; st = t->ns; }
    if (r->type) break;
    r->sst[i + 1] = st;
    for (int j = 0; j <= i; j++) if (r->sst[j] == st) { r->p = j; r->r = i + 1 - j; r->type = 2; break; } }
  if (!r->type) r->type = 1;
  if (r->type == 2 && r->r * L > MAXW) r->type = 3;
  RT[h] = r; nRT++; return r; }

/* ------------------------------------------------------------------ simulation */
typedef struct { Stk S[2]; int s, x; mpz_t tot, pos; unsigned long ta; long dpos; } Cfg;     // S[0] = left cells, S[1] = right cells; head cell = top of S[x]
static void flush(Cfg* c) { if (c->ta) { mpz_add_ui(c->tot, c->tot, c->ta); c->ta = 0; } if (c->dpos) { if (c->dpos > 0) mpz_add_ui(c->pos, c->pos, c->dpos); else mpz_sub_ui(c->pos, c->pos, -c->dpos); c->dpos = 0; } }
static long st_bulk = 0, st_cells = 0, st_maxruns = 0;
static mpz_t Z1, Z2, Z3, Z4;
// returns 0 ok, 1 halt, 2 translated cycler (nonhalt)
static int step(Cfg* c) {
  int x = c->x, s = c->s; Stk* X = &c->S[x]; Stk* Y = &c->S[1 - x]; int away = x == 1 ? 1 : 0;
  if (X->len == 0) {                                   // infinite blank run
    if (!NOBULK) { Rec* r = get_rec(CELLW[0], s, x); if (r->type == 2) return 2; }
    const Tr* t = &M.t[s][0]; if (t->ns < 0) return 1; c->ta++; if (c->ta > (1UL << 60)) flush(c);
    int b = t->w; c->s = t->ns;
    if (t->d == away) { push_cell(Y, b); c->dpos += away ? 1 : -1; }
    else { push_cell(X, b); c->x = 1 - x; c->dpos += away ? -1 : 1; }
    st_cells++; return 0; }
  Run* top = &X->a[X->len - 1];
  if (!NOBULK && run_ge(top, 3) && WT[top->w].len <= MAXWL) {
    Rec* r = get_rec(top->w, s, x);
    if (r->type == 2) {
      run_getz(Z1, top);                                  // n
      mpz_set_ui(Z2, r->p + r->r);
      if (mpz_cmp(Z1, Z2) >= 0) {
        int L = r->L; int w = top->w; (void)w;
        mpz_sub_ui(Z2, Z1, r->p); mpz_set_ui(Z3, r->r); mpz_fdiv_q(Z4, Z2, Z3); mpz_fdiv_r(Z2, Z2, Z3);   // Z4 = q, Z2 = rem
        unsigned long rem = mpz_get_si(Z2);
        // steps and position
        flush(c); mpz_mul_ui(Z3, Z1, L); mpz_add(c->tot, c->tot, Z3); if (away) mpz_add(c->pos, c->pos, Z3); else mpz_sub(c->pos, c->pos, Z3);
        st_pop(X);
        for (int i = 0; i < r->p; i++) for (int j = 0; j < L; j++) push_cell(Y, r->out[i][j]);
        { unsigned char P[MAXW]; int PL = 0; for (int i = 0; i < r->r; i++) for (int j = 0; j < L; j++) P[PL++] = r->out[r->p + i][j];
          unsigned char v[MAXW]; for (int k = 0; k < PL; k++) v[k] = P[PL - 1 - k]; int d = primroot(v, PL); int wv = word_id(v, d);
          mpz_mul_ui(Z3, Z4, PL / d); push_run(Y, wv, Z3); }
        for (unsigned long i = 0; i < rem; i++) for (int j = 0; j < L; j++) push_cell(Y, r->out[r->p + i][j]);
        c->s = r->sst[r->p + rem]; st_bulk++; if (Y->len > st_maxruns) st_maxruns = Y->len; return 0; } } }
  // generic one-cell step
  int wid = top->w; int a = WT[wid].c[0]; int L = WT[wid].len;
  run_dec1(top); if (run_iszero(top)) st_pop(X);
  if (L > 1) { unsigned char tmpc[MAXW]; memcpy(tmpc, WT[wid].c + 1, L - 1); int sw = word_id(tmpc, L - 1); push_run1(X, sw, 1); }
  const Tr* t = &M.t[s][a]; if (t->ns < 0) { return 1; }
  c->ta++; if (c->ta > (1UL << 60)) flush(c);
  int b = t->w; c->s = t->ns;
  if (t->d == away) { push_cell(Y, b); c->dpos += away ? 1 : -1; }
  else { push_cell(X, b); c->x = 1 - x; c->dpos += away ? -1 : 1; }
  st_cells++; return 0; }
static void print_sci(mpz_srcptr v, char* out, int cap) {
  size_t nd = mpz_sizeinbase(v, 10); if (nd < 18) { char* s = mpz_get_str(NULL, 10, v); snprintf(out, cap, "%s", s); free(s); return; }
  mpz_t q; mpz_init(q); mpz_set_ui(Z4, 10); mpz_pow_ui(q, Z4, nd - 8); mpz_fdiv_q(q, v, q); char* s = mpz_get_str(NULL, 10, q); mpz_clear(q);
  snprintf(out, cap, "%c.%.6se+%zu", s[0], s + 1, nd - 1); free(s); }
static double log10z(mpz_srcptr v) { size_t nd = mpz_sizeinbase(v, 10); if (nd < 300) return log10(mpz_get_d(v) + 1e-300); mpz_t q; mpz_init(q); mpz_set_ui(Z4, 10); mpz_pow_ui(q, Z4, nd - 17); mpz_fdiv_q(q, v, q); double r = log10(mpz_get_d(q)) + (double)(nd - 17); mpz_clear(q); return r; }
static void emit_rle(Cfg* c) {
  flush(c); char* ps = mpz_get_str(NULL, 10, c->pos); char* ts = mpz_get_str(NULL, 10, c->tot);
  printf("RLEBEGIN state=%c pos=%s steps=%s\n", 'A' + c->s, ps, ts); free(ps); free(ts);
  int cs = -1; mpz_t cc, t, nn; mpz_init(cc); mpz_init(t); mpz_init(nn); int over = 0;
  #define PCZ(sy, nz) do { if ((sy) == cs) mpz_add(cc, cc, nz); else { if (cs >= 0) { char* q = mpz_get_str(NULL, 10, cc); printf("%d:%s ", cs, q); free(q); } cs = (sy); mpz_set(cc, nz); } } while (0)
  mpz_t one; mpz_init(one); mpz_set_ui(one, 1);
  for (int side = 0; side < 2; side++) { Stk* S = &c->S[side];
    for (long ii = 0; ii < S->len; ii++) { long i = side == 0 ? ii : S->len - 1 - ii; Run* r = &S->a[i]; Word* w = &WT[r->w]; run_getz(nn, r);
      int uni = 1; for (int q = 1; q < w->len; q++) if (w->c[q] != w->c[0]) uni = 0;
      if (uni) { mpz_mul_ui(t, nn, w->len); PCZ(w->c[0], t); }
      else { if (mpz_cmp_ui(nn, 300000) > 0) { over = 1; continue; } unsigned long n = mpz_get_si(nn);
        for (unsigned long q = 0; q < n; q++) for (int k = 0; k < w->len; k++) { int sy = side == 0 ? w->c[w->len - 1 - k] : w->c[k]; PCZ(sy, one); } } } }
  if (cs >= 0) { char* q = mpz_get_str(NULL, 10, cc); printf("%d:%s ", cs, q); free(q); } printf("\nRLEEND over=%d\n", over); }

int main(int argc, char** argv) {
  double tmax = 60, budget = 1e300; long maxdig = 2000000; int rle = 0; const char* ms = NULL;
  for (int i = 1; i < argc; i++) {
    if (!strcmp(argv[i], "-n")) budget = atof(argv[++i]); else if (!strcmp(argv[i], "-t")) tmax = atof(argv[++i]); else if (!strcmp(argv[i], "--maxdigits")) maxdig = atol(argv[++i]);
    else if (!strcmp(argv[i], "--maxw")) MAXWL = atoi(argv[++i]); else if (!strcmp(argv[i], "--maxp")) MAXP = atoi(argv[++i]); else if (!strcmp(argv[i], "--nobulk")) NOBULK = 1; else if (!strcmp(argv[i], "--rle")) rle = 1; else ms = argv[i]; }
  if (MAXWL > MAXW) MAXWL = MAXW; if (MAXP > 8) MAXP = 8;
  if (!ms || parse_tm(ms, &M)) { fprintf(stderr, "usage: pw [-n steps] [-t secs] [--maxdigits D] [--maxw W] [--maxp P] [--nobulk] [--rle] MACHINE\n"); return 1; }
  NS = M.nS; NY = M.nY; for (int b = 0; b < NY; b++) { unsigned char c = (unsigned char)b; CELLW[b] = word_id(&c, 1); }
  mpz_init(Z1); mpz_init(Z2); mpz_init(Z3); mpz_init(Z4);
  Cfg c; memset(&c, 0, sizeof c); mpz_init(c.tot); mpz_init(c.pos); c.x = 1; c.s = 0;
  double t0 = now_s(); const char* st = "budget"; long it = 0; int r;
  for (;;) {
    if (budget < 1e15 && mpz_get_d(c.tot) + (double)c.ta >= budget) { st = "budget"; break; }
    r = step(&c); if (r == 1) { st = "halt"; break; } if (r == 2) { st = "nonhalt_translated_cycler"; break; }
    if (((++it) & 0xFFF) == 0) { double now = now_s() - t0; if (now > tmax) { st = "timeout"; break; } flush(&c);
      if ((long)mpz_sizeinbase(c.tot, 10) > maxdig) { st = "maxdigits"; break; } if (budget < 1e299 && mpz_get_d(c.tot) >= budget) { st = "budget"; break; } } }
  flush(&c);
  char sb[400]; print_sci(c.tot, sb, sizeof sb); double lg = log10z(c.tot); char* exact = mpz_sizeinbase(c.tot, 10) <= 300 ? mpz_get_str(NULL, 10, c.tot) : strdup("1e300");
  long runsL = c.S[0].len, runsR = c.S[1].len;
  printf("{\"tool\":\"pw\",\"machine\":\"%s\",\"status\":\"%s\",\"steps\":\"%s\",\"steps_sci\":\"%s\",\"log10_steps\":%.6f,\"digits\":%zu,\"secs\":%.3f,\"bulk_passes\":%ld,\"cell_steps\":%ld,\"runs\":%ld,\"max_runs\":%ld,\"words\":%d,\"recipes\":%llu,\"maxw\":%d,\"maxp\":%d,\"nobulk\":%d,\"steps_per_s\":%.4g}\n",
    ms, st, exact, sb, lg, mpz_sizeinbase(c.tot, 10), now_s() - t0, st_bulk, st_cells, runsL + runsR, st_maxruns, nW, (unsigned long long)nRT, MAXWL, MAXP, NOBULK, (lg < 299 ? mpz_get_d(c.tot) : 1e300) / (now_s() - t0 + 1e-9));
  if (rle && strcmp(st, "halt")) emit_rle(&c);
  return 0; }
