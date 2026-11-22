/*
 * fastsim.c -- exact accelerated simulator for n-state, k-symbol Turing machines
 *              (built for the BB(2,6) holdout work: machines like 1RB3RB0LB4RA3LA4LA_2LA---4RB3RB5LB5RA).
 *
 * "Accelerated" here means EXACT: every number printed (step count, head position, tape, transition usage,
 * record times) is identical to what a one-step-at-a-time simulator gives.  Nothing is extrapolated.
 *
 * How it is fast
 *   * The tape is two stacks of periodic blocks (pattern, length, phase).  A block is a run of cells
 *     u[ph], u[ph+1], ... cyclically, so 3^500 and (1140404)^1000 are one block each.
 *   * Chain step: when the head moves in one direction into a block it is about to cross, the machine state at
 *     the start of each pattern period is a deterministic function of the previous one, so (with at most S
 *     states) the period-entry states become periodic after <= S periods.  The routine simulates those periods
 *     explicitly, then skips the whole remaining block in O(1), writing the result as one block, and adds the
 *     exact step count and exact transition-usage counts.  A turn or halt inside the block is detected during
 *     the explicit part (it cannot appear later: periods repeat), so the skip never crosses a turn.
 *   * Sweeping into the infinite blank tape with a repeating state cycle that never turns is a proof of
 *     non-halting (translated cycler) and is reported as such.
 *   * The step budget is exact: a chain is truncated at the budget, so a run to N steps leaves exactly the
 *     configuration after N steps.  --naive runs a plain one-cell-at-a-time engine for validation.
 *
 * Build: gcc -O3 -march=native -o fastsim fastsim.c -lm
 */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <time.h>
#include <ctype.h>
#include <unistd.h>

typedef unsigned __int128 u128;
typedef unsigned long long u64;
typedef long long i64;
typedef uint32_t u32;

#define MAXS 8
#define MAXK 16
#define MAXP 64            /* longest block pattern */
#define MAXCYC (MAXS * MAXP)
#define BIGN ((u64)1 << 62)

/* ---------------------------------------------------------------- utilities */
static char *U(u128 v) {
    static char bufs[8][48]; static int bi = 0;
    char *b = bufs[bi++ & 7]; char tmp[48]; int n = 0, k = 0;
    if (v == 0) tmp[n++] = '0';
    while (v) { tmp[n++] = '0' + (int)(v % 10); v /= 10; }
    while (n) b[k++] = tmp[--n];
    b[k] = 0; return b;
}
static u128 parse_u128(const char *s) {
    /* accepts 123456, 1e9, 2.5e10, 3E+8 */
    u128 mant = 0; int dec = 0, seen_dot = 0; const char *p = s;
    for (; *p && *p != 'e' && *p != 'E'; p++) {
        if (*p == '.') { seen_dot = 1; continue; }
        if (!isdigit((unsigned char)*p)) { fprintf(stderr, "bad number: %s\n", s); exit(2); }
        mant = mant * 10 + (*p - '0'); if (seen_dot) dec++;
    }
    int ex = 0; if (*p == 'e' || *p == 'E') ex = atoi(p + 1);
    ex -= dec;
    while (ex > 0) { mant *= 10; ex--; }
    while (ex < 0) { mant /= 10; ex++; }
    return mant;
}
static double now_s(void) { struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts); return ts.tv_sec + ts.tv_nsec * 1e-9; }
static char symch(int s) { return s < 10 ? '0' + s : 'a' + (s - 10); }

/* ---------------------------------------------------------------- machine */
typedef struct { int def, w, d, ns; } Trans;           /* d: 0 = L, 1 = R; ns = -1 means halt after the move */

/* ---------------------------------------------------------------- pattern table */
typedef struct Pat { int len; uint8_t sym[MAXP]; } Pat;
static Pat **ptab = NULL; static size_t ptab_cap = 0, ptab_cnt = 0;
static const Pat *single_pat[MAXK];

static u64 hash_bytes(const uint8_t *s, int len) {
    u64 h = 1469598103934665603ULL; for (int i = 0; i < len; i++) { h ^= s[i]; h *= 1099511628211ULL; }
    h ^= (u64)len * 0x9E3779B97F4A7C15ULL; return h;
}
static void ptab_grow(void) {
    size_t nc = ptab_cap ? ptab_cap * 2 : 1024; Pat **nt = calloc(nc, sizeof(Pat *));
    for (size_t i = 0; i < ptab_cap; i++) if (ptab[i]) {
        size_t j = hash_bytes(ptab[i]->sym, ptab[i]->len) & (nc - 1);
        while (nt[j]) j = (j + 1) & (nc - 1);
        nt[j] = ptab[i];
    }
    free(ptab); ptab = nt; ptab_cap = nc;
}
static const Pat *intern(const uint8_t *s, int len) {
    if (ptab_cnt * 2 >= ptab_cap) ptab_grow();
    size_t j = hash_bytes(s, len) & (ptab_cap - 1);
    while (ptab[j]) { if (ptab[j]->len == len && !memcmp(ptab[j]->sym, s, len)) return ptab[j]; j = (j + 1) & (ptab_cap - 1); }
    Pat *p = malloc(sizeof(Pat)); p->len = len; memcpy(p->sym, s, len); ptab[j] = p; ptab_cnt++; return p;
}
/* u[0..L): symbols in near-to-far order.  Returns the canonical (primitive, least-rotation) pattern X with
 * X[k] = u[(k+rot)%p]; NULL if the primitive length exceeds MAXP. */
static const Pat *canon(const uint8_t *u, int L, int *rot, int *plen) {
    int p = L;
    for (int d = 1; d <= L / 2; d++) if (L % d == 0) {
        int ok = 1; for (int i = 0; i + d < L; i++) if (u[i] != u[i + d]) { ok = 0; break; }
        if (ok) { p = d; break; }
    }
    if (p > MAXP) return NULL;
    int best = 0;
    for (int r = 1; r < p; r++) {
        int cmp = 0;
        for (int k = 0; k < p; k++) { int a = u[(k + r) % p], b = u[(k + best) % p]; if (a != b) { cmp = a < b ? -1 : 1; break; } }
        if (cmp < 0) best = r;
    }
    uint8_t X[MAXP]; for (int k = 0; k < p; k++) X[k] = u[(k + best) % p];
    *rot = best; *plen = p; return intern(X, p);
}

/* ---------------------------------------------------------------- stacks of blocks */
typedef struct { const Pat *pt; u64 n; int ph; } Block;
typedef struct { Block *b; size_t cnt, cap; } Stack;

static int PD = 6;              /* longest period found by merging single cells (<= 8) */
static int THR_MULT = 2;        /* a chain is attempted when the block has >= THR_MULT*(S+2)*p cells */

static inline void stk_pushblock(Stack *s, Block b) {
    if (s->cnt == s->cap) { s->cap = s->cap ? s->cap * 2 : 64; s->b = realloc(s->b, s->cap * sizeof(Block)); }
    s->b[s->cnt++] = b;
}
static inline int stk_pop(Stack *s) {
    if (!s->cnt) return 0;
    Block *B = &s->b[s->cnt - 1]; const Pat *pt = B->pt; int sym = pt->sym[B->ph];
    if (--B->n == 0) s->cnt--;
    else if (pt->len > 1) { if (++B->ph == pt->len) B->ph = 0; }
    return sym;
}
static void detect_periodic(Stack *s) {
    uint8_t c[2 * 8]; int m = 0; int lim = 2 * PD;
    for (size_t k = s->cnt; k > 0 && m < lim; k--) { const Block *B = &s->b[k - 1]; if (B->n != 1) break; c[m++] = B->pt->sym[B->ph]; }
    for (int q = 2; 2 * q <= m; q++) {
        if (c[0] != c[q]) continue;
        int ok = 1; for (int i = 1; i < q; i++) if (c[i] != c[i + q]) { ok = 0; break; }
        if (!ok) continue;
        int rot, p; const Pat *X = canon(c, q, &rot, &p); if (!X) return;
        s->cnt -= 2 * q;
        Block nb = { X, (u64)(2 * q), (p - rot % p) % p };
        stk_pushblock(s, nb); return;
    }
}
static void stk_push(Stack *s, int y) {
    if (s->cnt) {
        Block *B = &s->b[s->cnt - 1]; const Pat *pt = B->pt;
        int prev = B->ph ? B->ph - 1 : pt->len - 1;
        if (pt->sym[prev] == y) { B->ph = prev; B->n++; return; }
    } else if (y == 0) return;         /* blank at the far end of an empty stack is implicit */
    Block nb = { single_pat[y], 1, 0 };
    stk_pushblock(s, nb);
    if (PD >= 2) detect_periodic(s);
}
/* push M cells, in time order c_k = x[k % L] (so c_{M-1} ends nearest the head) */
static void push_run(Stack *s, const uint8_t *x, int L, u64 M) {
    if (M == 0) return;
    if (M <= (u64)(2 * L) || M <= 8) { for (u64 k = 0; k < M; k++) stk_push(s, x[k % L]); return; }
    uint8_t v[MAXCYC]; u64 base = (M - 1) % L;
    for (int j = 0; j < L; j++) v[j] = x[(base + L - (u64)j % L) % L];
    int rot, p; const Pat *X = canon(v, L, &rot, &p);
    if (!X) { for (u64 k = 0; k < M; k++) stk_push(s, x[k % L]); return; }
    int ph = (p - rot % p) % p;
    if (!s->cnt && p == 1 && X->sym[0] == 0) return;
    if (s->cnt) {
        Block *T = &s->b[s->cnt - 1];
        if (T->pt == X && (int)((ph + M % p) % p) == T->ph) { T->n += M; T->ph = ph; return; }
    }
    Block nb = { X, M, ph }; stk_pushblock(s, nb);
}

/* ---------------------------------------------------------------- simulator state */
typedef struct { i64 pos; u128 step; } Rec;
typedef struct {
    int S, K; Trans tr[MAXS][MAXK];
    Stack stk[2];                 /* 0 = left of head, 1 = right of head; index 0 = cell next to the head */
    int cur, st;
    i64 pos, minpos, maxpos;
    u128 steps;
    u128 usage[MAXS][MAXK];
    int status;                   /* 0 running, 1 halted, 2 non-halting (translated cycler), 3 time limit */
    int halt_state, halt_sym;
    u64 ops, chains;
    int prefer_flat, flat_b; u64 probe_len, ops_stop;     /* engine controller state */
    u64 switches;
    u128 chain_cells;
    Rec *rec[2]; size_t nrec[2], caprec; u64 nrec_total[2];   /* [0]=left records, [1]=right records */
    double deadline;
    char note[160];
} Sim;
static int ACCEL = 1;
static int NODETECT = 0;   /* --no-detect: never stop on the blank-sweep proof, run to the budget (for validation) */

static inline void record(Sim *m, int side, i64 pos, u128 step) {
    m->nrec_total[side]++;
    if (m->nrec[side] < m->caprec) { m->rec[side][m->nrec[side]].pos = pos; m->rec[side][m->nrec[side]].step = step; m->nrec[side]++; }
}

/* Try to cross the top block of the source stack (direction d) with a chain step.
 * Returns the number of cells (= steps) consumed, 0 if not applicable.  `target` is the exact step limit. */
static u64 chain(Sim *m, int d, u128 target) {
    Stack *src = &m->stk[d], *dst = &m->stk[1 - d];
    const Pat *pt; u64 N; int ph0, blank = 0; Block *B = NULL;
    static const uint8_t zero1[1] = { 0 };
    static const Pat *blankpat = NULL; if (!blankpat) blankpat = intern(zero1, 1);
    if (src->cnt) {
        B = &src->b[src->cnt - 1]; pt = B->pt; int p = pt->len;
        ph0 = B->ph ? B->ph - 1 : p - 1;
        if (m->cur != pt->sym[ph0]) return 0;           /* cur must be the cell just before the block */
        N = B->n + 1;
    } else {
        if (m->cur != 0) return 0;
        pt = blankpat; N = BIGN; ph0 = 0; blank = 1;
    }
    const int p = pt->len, S = m->S, K = m->K;
    u128 bl = target - m->steps;
    u64 maxc = bl < (u128)N ? (u64)bl : N;

    uint8_t W[2 * (MAXS + 2) * MAXP + 64]; int wl = 0, L1 = -1, cyc_start = 0, cyc_len = 0; u64 reps = 0;
    int seen[MAXS]; for (int i = 0; i < S; i++) seen[i] = -1;
    u128 usnap[MAXS + 2][MAXS * MAXK];   /* usage at the start of each explicit period */
    int st = m->st; u64 i = 0; int skipped = 0;
    u128 usage_before[MAXS][MAXK];
    if (blank && !NODETECT) memcpy(usage_before, m->usage, sizeof usage_before);

    while (i < maxc) {
        if (!skipped && (i % p) == 0 && i + p <= maxc) {
            int j = (int)(i / p);
            if (j > S + 1) { fprintf(stderr, "internal: no cycle found\n"); exit(3); }
            if (seen[st] >= 0) {
                int a = seen[st], q = j - a;
                u64 rem = (maxc - i) / p, rp = rem / q;
                skipped = 1;
                if (rp >= 1) {
                    if (blank && !NODETECT) { memcpy(m->usage, usage_before, sizeof usage_before); m->status = 2; snprintf(m->note, sizeof m->note,
                                 "translated cycler: head runs through blank tape forever (state cycle of %d period(s), pattern period %d)", q, p); return 0; }
                    if ((u64)q * p <= MAXCYC) {
                        L1 = wl; cyc_start = a * p; cyc_len = q * p; reps = rp;
                        for (int s = 0; s < S; s++) for (int k = 0; k < K; k++)
                            m->usage[s][k] += (u128)rp * (m->usage[s][k] - usnap[a][s * K + k]);
                        i += rp * (u64)q * p;
                    }
                }
                continue;
            }
            seen[st] = j;
            for (int s = 0; s < S; s++) for (int k = 0; k < K; k++) usnap[j][s * K + k] = m->usage[s][k];
        }
        int sym = pt->sym[(ph0 + i) % p];
        const Trans *t = &m->tr[st][sym];
        if (!t->def || t->d != d || t->ns < 0) break;
        if (wl >= (int)sizeof W) { fprintf(stderr, "internal: W overflow\n"); exit(3); }
        W[wl++] = (uint8_t)t->w; m->usage[st][sym]++; st = t->ns; i++;
    }
    if (i == 0) return 0;

    /* push writes onto the destination stack in time order */
    if (L1 < 0) { for (int k = 0; k < wl; k++) stk_push(dst, W[k]); }
    else {
        for (int k = 0; k < L1; k++) stk_push(dst, W[k]);
        push_run(dst, W + cyc_start, cyc_len, reps * (u64)cyc_len);
        for (int k = L1; k < wl; k++) stk_push(dst, W[k]);
    }
    /* consume i cells of V = (cur, block): the block loses i-1 cells */
    if (B) {
        u64 lose = i - 1;
        if (lose >= B->n) src->cnt--;
        else { B->n -= lose; B->ph = (int)((B->ph + lose) % p); }
    }
    m->cur = stk_pop(src);
    /* head bookkeeping */
    i64 p0 = m->pos; u128 s0 = m->steps;
    if (d) {
        m->pos = p0 + (i64)i;
        if (m->pos > m->maxpos) { for (i64 q = m->maxpos + 1; q <= m->pos; q++) { if (m->nrec[1] >= m->caprec) { m->nrec_total[1] += (u64)(m->pos - q + 1); break; } record(m, 1, q, s0 + (u128)(q - p0)); } m->maxpos = m->pos; }
    } else {
        m->pos = p0 - (i64)i;
        if (m->pos < m->minpos) { for (i64 q = m->minpos - 1; q >= m->pos; q--) { if (m->nrec[0] >= m->caprec) { m->nrec_total[0] += (u64)(q - m->pos + 1); break; } record(m, 0, q, s0 + (u128)(p0 - q)); } m->minpos = m->pos; }
    }
    m->steps += i; m->st = st; m->chains++; m->chain_cells += i;
    return i;
}

static void run_block(Sim *m, u128 target) {
    while (m->steps < target && m->status == 0) {
        if (m->ops_stop && m->ops >= m->ops_stop) break;
        m->ops++;
        if ((m->ops & 0xFFFF) == 0 && m->deadline > 0 && now_s() > m->deadline) { m->status = 3; break; }
        int s = m->st, c = m->cur;
        const Trans *t = &m->tr[s][c];
        if (!t->def) { m->status = 1; m->halt_state = s; m->halt_sym = c; break; }
        int d = t->d; Stack *src = &m->stk[d];
        if (ACCEL) {
            if (src->cnt) {
                const Block *B = &src->b[src->cnt - 1];
                if (B->n + 1 >= (u64)(THR_MULT * (m->S + 2) * B->pt->len) && chain(m, d, target)) continue;
            } else if (c == 0) { if (chain(m, d, target)) continue; if (m->status) break; }
        }
        m->usage[s][c]++;
        stk_push(&m->stk[1 - d], t->w);
        m->cur = stk_pop(src);
        m->steps++;
        if (d) { if (++m->pos > m->maxpos) { m->maxpos = m->pos; record(m, 1, m->pos, m->steps); } }
        else   { if (--m->pos < m->minpos) { m->minpos = m->pos; record(m, 0, m->pos, m->steps); } }
        if (t->ns < 0) { m->status = 1; m->halt_state = s; m->halt_sym = c; strcpy(m->note, "halt state entered"); break; }
        m->st = t->ns;
    }
}


/* ---------------------------------------------------------------- flat macro engine
 * For machines whose work is local (counters: short sweeps over an aperiodic tape) the block stacks give no
 * skip.  Here the tape is a flat byte array, grouped into aligned blocks of B cells (B = 2, 4 or 8).  When the
 * head ENTERS a block from outside (always at an edge cell), the whole stay inside the block is a function of
 * (block contents, state, entry side).  It is simulated once, cached (hash table of FEnt) and replayed:
 * new contents, exit side, exit state, exact step count and exact per-transition usage.  Exactness notes:
 *   - a block is only used if it lies entirely inside the already-visited range, so no new extreme (record)
 *     can happen inside it; the single move that leaves the block may create one and is recorded at the
 *     exact step;  - a step budget that is smaller than the cached step count falls back to single steps;
 *   - blocks in which the machine halts, reads an undefined cell, or stays > FL_CAP steps are not cached
 *     (status 1) and are executed one step at a time.  */
#if !defined(__BYTE_ORDER__) || __BYTE_ORDER__ != __ORDER_LITTLE_ENDIAN__
#error "fastsim flat engine assumes a little-endian machine"
#endif
#define FL_CAP (1u << 16)
typedef struct { u64 key0, newword, hits; u32 n; uint8_t key1, status, ns, exitleft, valid; } FEnt;
typedef struct {
    int b, tb, SK; size_t tmask; FEnt *tab; u32 *upool;
    uint8_t *T; size_t cap; i64 org, lo, hi;       /* cell x lives in T[org + x]; org is a multiple of b */
    u64 ru[MAXS * MAXK];
    u64 macro_steps, raw_steps, misses, evict;
} Flat;
static Flat FL;
static int FLAT_B = 0;          /* 0 = default for K */
static int ENGINE = 0;          /* 0 auto, 1 block, 2 flat */
static u64 FLAT_EPOCH = (u64)1 << 30;   /* steps in the flat engine before the block engine is probed again */
static u64 PROBE0 = (u64)1 << 20;       /* first probe length (operations) of the block engine */
static double R_ACCEL = 6.0;    /* block engine is kept if it skips >= R_ACCEL steps per operation */

static void flat_reset(void) { free(FL.tab); free(FL.upool); free(FL.T); memset(&FL, 0, sizeof FL); }
static int flat_default_b(int K) { return K <= 3 ? 8 : 4; }
static void flat_alloc_tables(const Sim *m, Flat *f) {
    f->b = m->flat_b ? m->flat_b : FLAT_B ? FLAT_B : flat_default_b(m->K);
    f->SK = m->S * m->K; f->tb = f->SK <= 16 ? 18 : 16; f->tmask = ((size_t)1 << f->tb) - 1;
    f->tab = calloc((size_t)1 << f->tb, sizeof(FEnt));
    f->upool = calloc(((size_t)1 << f->tb) * f->SK, sizeof(u32));
}
static inline u64 ldw(const uint8_t *p, int B) {
    if (B == 2) { uint16_t v; memcpy(&v, p, 2); return v; }
    if (B == 4) { uint32_t v; memcpy(&v, p, 4); return v; }
    u64 v; memcpy(&v, p, 8); return v;
}
static inline void stw(uint8_t *p, u64 v, int B) {
    if (B == 2) { uint16_t w = (uint16_t)v; memcpy(p, &w, 2); }
    else if (B == 4) { uint32_t w = (uint32_t)v; memcpy(p, &w, 4); }
    else memcpy(p, &v, 8);
}
static int flat_load(Sim *m, Flat *f) {
    { int want = m->flat_b ? m->flat_b : FLAT_B ? FLAT_B : flat_default_b(m->K);
      if (f->tab && f->b != want) { free(f->tab); free(f->upool); f->tab = NULL; f->upool = NULL; } }
    if (!f->tab) flat_alloc_tables(m, f);
    const int B = f->b; u64 nl = 0, nr = 0;
    for (size_t k = 0; k < m->stk[0].cnt; k++) nl += m->stk[0].b[k].n;
    for (size_t k = 0; k < m->stk[1].cnt; k++) nr += m->stk[1].b[k].n;
    i64 lo = m->pos - (i64)nl, hi = m->pos + (i64)nr;
    if (m->minpos < lo) lo = m->minpos;
    if (m->maxpos > hi) hi = m->maxpos;
    if (hi - lo + 1 > (1LL << 26)) return -1;
    const i64 G = 1LL << 20;
    i64 org = ((G - lo) + B - 1) / B * B; if (org < 0) org = 0;
    size_t cap = (size_t)(org + hi + G + 64); cap = (cap + 63) & ~(size_t)63;
    free(f->T); f->T = aligned_alloc(64, cap); memset(f->T, 0, cap);
    f->cap = cap; f->org = org; f->lo = lo; f->hi = hi; memset(f->ru, 0, sizeof f->ru);
    i64 x = m->pos - (i64)nl;
    for (size_t k = 0; k < m->stk[0].cnt; k++) { const Block *Bk = &m->stk[0].b[k]; for (u64 i = Bk->n; i > 0; i--) f->T[org + x++] = Bk->pt->sym[(Bk->ph + (i - 1)) % Bk->pt->len]; }
    f->T[org + x++] = (uint8_t)m->cur;
    for (size_t k = m->stk[1].cnt; k > 0; k--) { const Block *Bk = &m->stk[1].b[k - 1]; for (u64 i = 0; i < Bk->n; i++) f->T[org + x++] = Bk->pt->sym[(Bk->ph + i) % Bk->pt->len]; }
    return 0;
}
static void flat_regrow(Flat *f, int left, int right) {
    const size_t G = (size_t)1 << 20; size_t add_l = left ? G : 0, add_r = right ? G : 0;
    size_t ncap = f->cap + add_l + add_r; uint8_t *nt = aligned_alloc(64, ncap); memset(nt, 0, ncap);
    memcpy(nt + add_l, f->T, f->cap); free(f->T); f->T = nt; f->cap = ncap; f->org += (i64)add_l;
}
static void flat_flush(Sim *m, Flat *f) {
    const int K = m->K, SK = f->SK;
    for (int j = 0; j < SK; j++) { m->usage[j / K][j % K] += f->ru[j]; f->ru[j] = 0; }
    for (size_t h = 0; h <= f->tmask; h++) { FEnt *e = &f->tab[h]; if (e->valid && e->hits) {
        const u32 *u = f->upool + h * (size_t)SK;
        for (int j = 0; j < SK; j++) m->usage[j / K][j % K] += (u128)e->hits * u[j];
        e->hits = 0; } }
}
static void flat_store(Sim *m, Flat *f) {
    m->stk[0].cnt = 0; m->stk[1].cnt = 0;
    i64 lo = f->lo < m->minpos ? f->lo : m->minpos, hi = f->hi > m->maxpos ? f->hi : m->maxpos;
    for (i64 x = lo; x < m->pos; x++) stk_push(&m->stk[0], f->T[f->org + x]);
    for (i64 x = hi; x > m->pos; x--) stk_push(&m->stk[1], f->T[f->org + x]);
    m->cur = f->T[f->org + m->pos];
}
static void fent_compute(Sim *m, Flat *f, size_t slot, u64 word, int s, int side) {
    FEnt *e = &f->tab[slot]; const int B = f->b, K = m->K, SK = f->SK;
    u32 *u = f->upool + slot * (size_t)SK;
    if (e->valid) { if (e->hits) for (int j = 0; j < SK; j++) m->usage[j / K][j % K] += (u128)e->hits * u[j]; f->evict++; }
    memset(u, 0, (size_t)SK * sizeof(u32));
    uint8_t cells[8]; for (int i = 0; i < B; i++) cells[i] = (uint8_t)(word >> (8 * i));
    e->valid = 1; e->hits = 0; e->key0 = word; e->key1 = (uint8_t)(s * 2 + side); e->n = 0; e->newword = 0; e->status = 1;
    int p = side ? B - 1 : 0, st = s; u32 n = 0;
    for (;;) {
        int c = cells[p]; const Trans *t = &m->tr[st][c];
        if (!t->def || t->ns < 0 || n >= FL_CAP) break;
        u[st * K + c]++; cells[p] = (uint8_t)t->w; n++;
        int np = p + (t->d ? 1 : -1); st = t->ns;
        if (np < 0 || np >= B) {
            u64 nw = 0; for (int i = 0; i < B; i++) nw |= (u64)cells[i] << (8 * i);
            e->newword = nw; e->n = n; e->ns = (uint8_t)st; e->exitleft = np < 0; e->status = 0; break;
        }
        p = np;
    }
    f->misses++;
}
static inline __attribute__((always_inline)) void flat_chunk_impl(Sim *m, Flat *f, u64 rem, const int B) {
    const int K = m->K; uint8_t *T = f->T; const i64 org = f->org;
    int s = m->st; i64 x = m->pos; u128 steps = m->steps; i64 minp = m->minpos, maxp = m->maxpos;
    int arrived = 0, side = 0;
    while (rem) {
        if (arrived) {
            i64 idx0 = org + x - (side ? B - 1 : 0), x0 = idx0 - org;
            if (x0 >= minp && x0 + B - 1 <= maxp) {
                u64 word = ldw(T + idx0, B); unsigned k1 = (unsigned)s * 2 + (unsigned)side;
                size_t h = (size_t)((((word * 0x9E3779B97F4A7C15ULL) ^ ((u64)(k1 + 1) * 0xC2B2AE3D27D4EB4FULL)) * 0xFF51AFD7ED558CCDULL) >> (64 - f->tb));
                FEnt *e = &f->tab[h];
                if (__builtin_expect(!e->valid || e->key0 != word || e->key1 != k1, 0)) fent_compute(m, f, h, word, s, side);
                if (e->status == 0 && e->n <= rem) {
                    stw(T + idx0, e->newword, B);
                    e->hits++; rem -= e->n; steps += e->n; s = e->ns; f->macro_steps++;
                    if (e->exitleft) { x = x0 - 1; side = 1; if (x < minp) { minp = x; record(m, 0, x, steps); } }
                    else             { x = x0 + B; side = 0; if (x > maxp) { maxp = x; record(m, 1, x, steps); } }
                    continue;
                }
            }
            arrived = 0;
        }
        i64 idx = org + x; int c = T[idx]; const Trans *t = &m->tr[s][c];
        if (!t->def) { m->status = 1; m->halt_state = s; m->halt_sym = c; break; }
        f->ru[s * K + c]++; T[idx] = (uint8_t)t->w; steps++; rem--; f->raw_steps++;
        int d = t->d; x += d ? 1 : -1; idx += d ? 1 : -1;
        if (d) { if (x > maxp) { maxp = x; record(m, 1, x, steps); } } else { if (x < minp) { minp = x; record(m, 0, x, steps); } }
        if (t->ns < 0) { m->status = 1; m->halt_state = s; m->halt_sym = c; strcpy(m->note, "halt state entered"); break; }
        s = t->ns;
        if (d) { if (((unsigned)idx & (B - 1)) == 0) { arrived = 1; side = 0; } }
        else   { if (((unsigned)idx & (B - 1)) == (unsigned)(B - 1)) { arrived = 1; side = 1; } }
    }
    m->st = s; m->pos = x; m->steps = steps; m->minpos = minp; m->maxpos = maxp;
}
static void flat_chunk8(Sim *m, Flat *f, u64 r) { flat_chunk_impl(m, f, r, 8); }
static void flat_chunk4(Sim *m, Flat *f, u64 r) { flat_chunk_impl(m, f, r, 4); }
static void flat_chunk2(Sim *m, Flat *f, u64 r) { flat_chunk_impl(m, f, r, 2); }

/* run the flat engine until `stop` steps (exact), halting, or the deadline; returns 0 if the tape is too wide */
static int run_flat(Sim *m, u128 stop) {
    if (flat_load(m, &FL) < 0) return 0;
    Flat *f = &FL; const i64 MARG = (1LL << 18) + 128; unsigned chunks = 0;
    while (m->steps < stop && m->status == 0) {
        i64 idx = f->org + m->pos;
        int gl = idx < MARG + 64, gr = (i64)f->cap - idx < MARG + 64;
        if (gl || gr) flat_regrow(f, gl, gr);
        u128 left = stop - m->steps; u64 r = left > ((u128)1 << 18) ? ((u64)1 << 18) : (u64)left;
        if (f->b == 8) flat_chunk8(m, f, r); else if (f->b == 4) flat_chunk4(m, f, r); else flat_chunk2(m, f, r);
        if ((++chunks & 63) == 0 && m->deadline > 0 && now_s() > m->deadline) { m->status = 3; break; }
    }
    flat_flush(m, f); flat_store(m, f);
    return 1;
}


/* pick the block size by timing 2^26 steps of each candidate on a throw-away clone of the machine state */
static u128 BUDGET_HINT = 0;
static int autotune_flat_b(const Sim *m) {
    static const int cand[3] = { 8, 4, 2 }; double best = -1; int bestb = flat_default_b(m->K);
    Flat saved = FL; memset(&FL, 0, sizeof FL);
    for (int ci = 0; ci < 3; ci++) {
        Sim *c = malloc(sizeof *c); *c = *m;
        for (int i = 0; i < 2; i++) { c->stk[i].b = malloc((m->stk[i].cap ? m->stk[i].cap : 1) * sizeof(Block)); if (m->stk[i].cnt) memcpy(c->stk[i].b, m->stk[i].b, m->stk[i].cnt * sizeof(Block)); }
        c->caprec = 0; c->rec[0] = c->rec[1] = NULL; c->nrec[0] = c->nrec[1] = 0; c->deadline = 0; c->flat_b = cand[ci];
        double rate = -1;
        if (run_flat(c, c->steps + ((u128)1 << 25)) && c->status == 0) {
            u128 s0 = c->steps; double t0 = now_s();
            if (run_flat(c, s0 + ((u128)1 << 25)) && c->steps - s0 == ((u128)1 << 25)) { double dt = now_s() - t0; rate = (double)(c->steps - s0) / (dt > 1e-9 ? dt : 1e-9); }
        }
        if (rate > best) { best = rate; bestb = cand[ci]; }
        free(c->stk[0].b); free(c->stk[1].b); free(c);
    }
    flat_reset(); FL = saved;
    return bestb;
}

/* engine controller: block engine (exact skips over periodic blocks) vs flat macro engine (counter-like work) */
static void run(Sim *m, u128 target) {
    if (ENGINE == 1 || !ACCEL) { m->ops_stop = 0; run_block(m, target); return; }
    if (ENGINE == 2 && m->probe_len == 0) m->prefer_flat = 1;
    if (m->probe_len == 0) m->probe_len = PROBE0;
    while (m->steps < target && m->status == 0) {
        if (m->prefer_flat) {
            if (ENGINE != 1 && FLAT_B == 0 && m->flat_b == 0 && m->steps >= ((u128)1 << 27)) {
                m->flat_b = (BUDGET_HINT > m->steps + ((u128)1 << 29)) ? autotune_flat_b(m) : flat_default_b(m->K);
                if (getenv("FASTSIM_DEBUG")) fprintf(stderr, "autotune: b=%d at step %s\n", m->flat_b, U(m->steps));
            }
            u128 stop = target;
            if (ENGINE != 2) { u128 ep = m->steps + ((u128)FLAT_EPOCH); if (ep < stop) stop = ep; }
            if (!run_flat(m, stop)) { m->prefer_flat = 0; m->probe_len = PROBE0; ENGINE = ENGINE == 2 ? 0 : ENGINE; continue; }
            if (m->steps < target && m->status == 0) { m->prefer_flat = 0; m->probe_len = PROBE0; m->switches++; }
        } else {
            u64 ops0 = m->ops; u128 s0 = m->steps;
            m->ops_stop = ops0 + m->probe_len; run_block(m, target); m->ops_stop = 0;
            if (m->steps < target && m->status == 0) {
                double per = (double)(m->steps - s0) / (double)(m->ops - ops0 ? m->ops - ops0 : 1);
                if (per < R_ACCEL) { m->prefer_flat = 1; m->switches++; }
                else if (m->probe_len < ((u64)1 << 34)) m->probe_len *= 4;
            }
        }
    }
}

/* ---------------------------------------------------------------- naive engine (reference) */
typedef struct {
    int S, K; Trans tr[MAXS][MAXK];
    uint8_t *tape; size_t cap; size_t org;     /* cell at position x is tape[org + x] */
    int st; i64 pos, minpos, maxpos; u128 steps; u128 usage[MAXS][MAXK];
    int status, halt_state, halt_sym; u64 ops;
    Rec *rec[2]; size_t nrec[2], caprec; u64 nrec_total[2];
    double deadline; char note[160];
} Naive;

static void nv_ensure(Naive *n, i64 x) {
    i64 idx = (i64)n->org + x;
    while (idx < 0 || idx >= (i64)n->cap) {
        size_t nc = n->cap * 2, shift = (idx < 0) ? n->cap : 0;
        uint8_t *nt = calloc(nc, 1); memcpy(nt + shift, n->tape, n->cap); free(n->tape);
        n->tape = nt; n->org += shift; n->cap = nc; idx = (i64)n->org + x;
    }
}
static void nv_run(Naive *n, u128 target) {
    while (n->steps < target && n->status == 0) {
        n->ops++;
        if ((n->ops & 0xFFFFF) == 0 && n->deadline > 0 && now_s() > n->deadline) { n->status = 3; break; }
        nv_ensure(n, n->pos);
        uint8_t *cell = &n->tape[n->org + n->pos]; int c = *cell, s = n->st;
        const Trans *t = &n->tr[s][c];
        if (!t->def) { n->status = 1; n->halt_state = s; n->halt_sym = c; break; }
        n->usage[s][c]++; *cell = (uint8_t)t->w; n->steps++;
        if (t->d) { n->pos++; if (n->pos > n->maxpos) { n->maxpos = n->pos; n->nrec_total[1]++; if (n->nrec[1] < n->caprec) n->rec[1][n->nrec[1]++] = (Rec){ n->pos, n->steps }; } }
        else      { n->pos--; if (n->pos < n->minpos) { n->minpos = n->pos; n->nrec_total[0]++; if (n->nrec[0] < n->caprec) n->rec[0][n->nrec[0]++] = (Rec){ n->pos, n->steps }; } }
        if (t->ns < 0) { n->status = 1; n->halt_state = s; n->halt_sym = c; strcpy(n->note, "halt state entered"); break; }
        n->st = t->ns;
    }
}

/* ---------------------------------------------------------------- parsing */
static int parse_machine(const char *str, Trans tr[MAXS][MAXK], int *S, int *K) {
    char buf[512]; strncpy(buf, str, 511); buf[511] = 0;
    int ns = 0; char *parts[MAXS]; char *p = buf;
    parts[ns++] = p;
    for (; *p; p++) if (*p == '_') { *p = 0; if (ns >= MAXS) return -1; parts[ns++] = p + 1; }
    int len = (int)strlen(parts[0]); if (len % 3) return -1;
    int k = len / 3; if (k > MAXK || k < 1) return -1;
    for (int s = 0; s < ns; s++) {
        if ((int)strlen(parts[s]) != len) return -1;
        for (int c = 0; c < k; c++) {
            const char *e = parts[s] + 3 * c; Trans *t = &tr[s][c];
            if (e[0] == '-' && e[1] == '-' && e[2] == '-') { t->def = 0; continue; }
            int w = isdigit((unsigned char)e[0]) ? e[0] - '0' : (e[0] >= 'a' ? e[0] - 'a' + 10 : -1);
            if (w < 0 || w >= k) return -1;
            if (e[1] != 'L' && e[1] != 'R') return -1;
            int nx = e[2] == 'Z' ? -1 : e[2] - 'A';
            if (nx >= ns || (nx < 0 && e[2] != 'Z')) return -1;
            t->def = 1; t->w = w; t->d = e[1] == 'R'; t->ns = nx;
        }
    }
    *S = ns; *K = k; return 0;
}

typedef struct { char pat[MAXP + 1]; int L; u64 n; } Tok;
static int parse_tape(const char *spec, Tok *toks, int *ntok) {
    /* tokens "PATxN" separated by commas, PAT = string of symbols 0-9a-f, N cells (default = len) */
    char buf[4096]; strncpy(buf, spec, 4095); buf[4095] = 0; int n = 0;
    for (char *tk = strtok(buf, ","); tk; tk = strtok(NULL, ",")) {
        char *x = strchr(tk, 'x'); Tok *t = &toks[n++];
        int L = x ? (int)(x - tk) : (int)strlen(tk); if (L < 1 || L > MAXP) return -1;
        memcpy(t->pat, tk, L); t->pat[L] = 0; t->L = L; t->n = x ? strtoull(x + 1, NULL, 10) : (u64)L;
        for (int i = 0; i < L; i++) t->pat[i] = isdigit((unsigned char)tk[i]) ? tk[i] - '0' : tk[i] - 'a' + 10;
        if (t->n == 0) n--;
    }
    *ntok = n; return 0;
}

/* ---------------------------------------------------------------- output helpers */
static void print_block_display(const Block *B, int left_side) {
    int p = B->pt->len; char s[MAXP + 1];
    for (int k = 0; k < p; k++) {
        u64 idx = left_side ? (u64)((B->ph + (B->n - 1) % p + p - k % p) % p) : (u64)((B->ph + k) % p);
        s[k] = symch(B->pt->sym[idx]);
    }
    s[p] = 0; printf("%sx%llu", s, B->n);
}
static void dump_structure(const Sim *m) {
    printf("tape:");
    for (size_t k = 0; k < m->stk[0].cnt; k++) { printf(" "); print_block_display(&m->stk[0].b[k], 1); }
    printf(" <%c:%c>", 'A' + m->st, symch(m->cur));
    for (size_t k = m->stk[1].cnt; k > 0; k--) { printf(" "); print_block_display(&m->stk[1].b[k - 1], 0); }
    printf("\n");
}
/* dense canonical tape: lo hi string, from the first non-blank cell (or head) to the last */
static int dense_dump_buf(const Sim *m, i64 *lo, i64 *hi, char **out) {
    u64 nl = 0, nr = 0;
    for (size_t k = 0; k < m->stk[0].cnt; k++) nl += m->stk[0].b[k].n;
    for (size_t k = 0; k < m->stk[1].cnt; k++) nr += m->stk[1].b[k].n;
    if (nl + nr > 400000000ULL) return -1;
    char *buf = malloc(nl + nr + 2); u64 w = 0;
    for (size_t k = 0; k < m->stk[0].cnt; k++) { const Block *B = &m->stk[0].b[k]; for (u64 i = B->n; i > 0; i--) buf[w++] = symch(B->pt->sym[(B->ph + (i - 1)) % B->pt->len]); }
    buf[w++] = symch(m->cur);
    for (size_t k = m->stk[1].cnt; k > 0; k--) { const Block *B = &m->stk[1].b[k - 1]; for (u64 i = 0; i < B->n; i++) buf[w++] = symch(B->pt->sym[(B->ph + i) % B->pt->len]); }
    i64 start = m->pos - (i64)nl;  /* position of buf[0] */
    i64 a = 0, b = (i64)w - 1, h = (i64)nl;
    while (a < h && buf[a] == '0') a++;
    while (b > h && buf[b] == '0') b--;
    *lo = start + a; *hi = start + b; *out = buf; (void)lo;
    memmove(buf, buf + a, b - a + 1); buf[b - a + 1] = 0; return 0;
}
static int naive_dense(const Naive *n, i64 *lo, i64 *hi, char **out) {
    i64 a = n->pos, b = n->pos;
    for (size_t k = 0; k < n->cap; k++) if (n->tape[k]) { i64 x = (i64)k - (i64)n->org; if (x < a) a = x; if (x > b) b = x; }
    char *buf = malloc((size_t)(b - a + 2));
    for (i64 x = a; x <= b; x++) buf[x - a] = symch(n->tape[n->org + x]);
    buf[b - a + 1] = 0; *lo = a; *hi = b; *out = buf; return 0;
}

static void usage(void) {
    fprintf(stderr,
"fastsim -- exact accelerated Turing machine simulator\n"
"usage: fastsim [options] MACHINE            e.g. 1RB3RB0LB4RA3LA4LA_2LA---4RB3RB5LB5RA\n"
"       fastsim [options] -f LISTFILE -l A-B   batch mode: machines on lines A..B (1-based; '#' lines ignored)\n"
"  -n STEPS      step budget (default 1e9; accepts 5e12, 1e20 ...)\n"
"  -t SECS       wall-clock limit per machine\n"
"  --naive       plain one-step engine (reference, for validation)\n"
"  --ckpt FILE   checkpoint file: resume from it if present; saved every --save-every SECS (default 60) and at exit\n"
"  --no-accel    macro engine without chain steps\n"
"  --engine E    auto (default) | block | flat   (flat = block-memoizing flat tape engine for counters)\n"
"  --blk N       flat engine block size 2, 4 or 8 (default 8 for <=3 symbols, else 4)\n"
"  --no-detect   do not stop on the blank-sweep (translated cycler) proof; run to the budget (validation)\n"
"  --json        one JSON object per machine (default is key=value text)\n"
"  --checkpoints print a line at every doubling of the step count (from 1024)\n"
"  --at LIST     comma-separated step counts: stop there and print the configuration (with --dump/--dense)\n"
"  --dump        print the tape as periodic blocks (pattern x cells) at the end / at --at stops\n"
"  --dense       print the dense tape 'lo hi string' (for validation, width <= 4e8)\n"
"  --records N   print the first N left and right records (position, step)\n"
"  --usage       print transition usage counts\n"
"  --tape SPEC --head H --state X   start from a given tape: SPEC = PATxN,PATxN,... (left to right), head on cell H\n"
"  --pd N        merge single cells into periods <= N (default 6, max 8);  --thr N  chain threshold multiplier (default 2)\n");
    exit(2);
}

typedef struct { const char *tapespec; int head; int state0; } Init;
static Tok toks[256]; static int ntok = 0;

static void init_sim(Sim *m, const Trans tr[MAXS][MAXK], int S, int K, const Init *in, size_t caprec) {
    flat_reset(); memset(m, 0, sizeof *m); memcpy(m->tr, tr, sizeof m->tr); m->S = S; m->K = K; m->caprec = caprec;
    for (int s = 0; s < 2; s++) if (caprec) m->rec[s] = malloc(caprec * sizeof(Rec));
    m->st = in->state0;
    if (!in->tapespec) { m->pos = m->minpos = m->maxpos = 0; return; }
    /* expand tokens into left cells (pushed left->right), the head cell, right cells (pushed right->left) */
    u64 total = 0; for (int t = 0; t < ntok; t++) total += toks[t].n;
    u64 H = (u64)in->head; if (H >= total) { fprintf(stderr, "head outside tape\n"); exit(2); }
    u64 g = 0;
    uint8_t x[MAXP];
    for (int t = 0; t < ntok; t++) {
        u64 a = g, b = g + toks[t].n; g = b;
        /* left part [a, min(b,H)) */
        u64 hi = b < H ? b : H;
        if (hi > a) { int L = toks[t].L; for (int k = 0; k < L; k++) x[k] = (uint8_t)toks[t].pat[k % L]; push_run(&m->stk[0], x, L, hi - a); }
    }
    {   u64 gg = 0;
        for (int t = 0; t < ntok; t++) { u64 a = gg, b = gg + toks[t].n; gg = b; if (H >= a && H < b) m->cur = toks[t].pat[(H - a) % toks[t].L]; } }
    /* right part, tokens from the far end: cells (H, total) reversed */
    {   u64 ge = total;
        for (int t = ntok - 1; t >= 0; t--) {
            u64 b = ge, a = ge - toks[t].n; ge = a;
            u64 lo = a > H + 1 ? a : H + 1;
            if (b > lo) {
                int L = toks[t].L; u64 N = b - lo;
                /* cells lo..b-1 of the token, reversed: r_k = pat[(b-1-k - a) mod L] */
                for (int j = 0; j < L; j++) x[j] = (uint8_t)toks[t].pat[((b - 1 - a) + L - (u64)j % L) % L];
                push_run(&m->stk[1], x, L, N);
            }
        }
    }
    m->pos = m->minpos = m->maxpos = in->head;
}
static void init_naive(Naive *n, const Trans tr[MAXS][MAXK], int S, int K, const Init *in, size_t caprec) {
    memset(n, 0, sizeof *n); memcpy(n->tr, tr, sizeof n->tr); n->S = S; n->K = K; n->caprec = caprec;
    for (int s = 0; s < 2; s++) if (caprec) n->rec[s] = malloc(caprec * sizeof(Rec));
    n->cap = 1 << 16; n->tape = calloc(n->cap, 1); n->org = n->cap / 2; n->st = in->state0;
    if (!in->tapespec) return;
    u64 g = 0;
    for (int t = 0; t < ntok; t++) for (u64 k = 0; k < toks[t].n; k++, g++) { nv_ensure(n, (i64)g); n->tape[n->org + g] = (uint8_t)toks[t].pat[k % toks[t].L]; }
    n->pos = n->minpos = n->maxpos = in->head;
}

/* ---------------------------------------------------------------- driver */
typedef struct { int json, checkpoints, dump, dense, usage_out, naive; size_t nrec; u128 budget; double secs; u128 at[256]; int nat; const char *ckpt; double save_every; } Opt;



/* ---------------------------------------------------------------- checkpoint / resume (bb6 extension)
 * --ckpt FILE [--save-every SECS]: the whole simulator state (block stacks, head, step count, usage, records,
 * engine-controller state, doubling checkpoints, accumulated wall time) is written atomically (tmp+rename) every SECS
 * seconds and at exit; if FILE exists at start the run RESUMES from it (the machine string must match).  Exactness is
 * unaffected: the state is saved only at operation boundaries, where the stacks are the complete tape.  */
#define CKMAGIC 0x3130303031534b46ULL
typedef struct { u128 step; i64 width; } CP;
static void ckw(FILE *f, const void *p, size_t n) { if (fwrite(p, 1, n, f) != n) { perror("ckpt write"); exit(4); } }
static int ckr(FILE *f, void *p, size_t n) { return fread(p, 1, n, f) == n; }
static void save_ckpt(const char *path, const char *name, const Sim *m, const CP *cps, int ncp, u128 nextcp, double secs_total, u64 segs) {
    char tmp[1200]; snprintf(tmp, sizeof tmp, "%s.tmp", path); FILE *f = fopen(tmp, "wb"); if (!f) { perror(tmp); exit(4); }
    u64 magic = CKMAGIC; ckw(f, &magic, 8); int nl = (int)strlen(name); ckw(f, &nl, 4); ckw(f, name, nl);
    int status = m->status == 3 ? 0 : m->status;
    ckw(f, &m->cur, sizeof m->cur); ckw(f, &m->st, sizeof m->st); ckw(f, &m->pos, 8); ckw(f, &m->minpos, 8); ckw(f, &m->maxpos, 8);
    ckw(f, &m->steps, 16); ckw(f, m->usage, sizeof m->usage); ckw(f, &status, 4); ckw(f, &m->halt_state, 4); ckw(f, &m->halt_sym, 4);
    ckw(f, &m->ops, 8); ckw(f, &m->chains, 8); ckw(f, &m->prefer_flat, 4); ckw(f, &m->flat_b, 4); ckw(f, &m->probe_len, 8); ckw(f, &m->switches, 8);
    ckw(f, &m->chain_cells, 16); ckw(f, m->note, sizeof m->note);
    for (int s = 0; s < 2; s++) {
        ckw(f, &m->nrec[s], 8); ckw(f, &m->nrec_total[s], 8); if (m->nrec[s]) ckw(f, m->rec[s], m->nrec[s] * sizeof(Rec));
        u64 cnt = m->stk[s].cnt; ckw(f, &cnt, 8);
        for (size_t k = 0; k < m->stk[s].cnt; k++) { const Block *B = &m->stk[s].b[k]; int L = B->pt->len; ckw(f, &L, 4); ckw(f, B->pt->sym, L); ckw(f, &B->n, 8); ckw(f, &B->ph, 4); }
    }
    ckw(f, &ncp, 4); ckw(f, cps, sizeof(CP) * (size_t)ncp); ckw(f, &nextcp, 16); ckw(f, &secs_total, 8); ckw(f, &segs, 8);
    u64 endm = magic ^ 0xFFFF; ckw(f, &endm, 8);
    if (fflush(f) || fsync(fileno(f))) { perror("fsync"); exit(4); }
    fclose(f); if (rename(tmp, path)) { perror("rename"); exit(4); }
}
static int load_ckpt(const char *path, const char *name, Sim *m, CP *cps, int *ncp, u128 *nextcp, double *secs_total, u64 *segs) {
    FILE *f = fopen(path, "rb"); if (!f) return 0;
    u64 magic; int nl; char nm[600];
    if (!ckr(f, &magic, 8) || magic != CKMAGIC || !ckr(f, &nl, 4) || nl <= 0 || nl > 590 || !ckr(f, nm, nl)) { fprintf(stderr, "bad checkpoint %s\n", path); exit(4); }
    nm[nl] = 0; if (strcmp(nm, name)) { fprintf(stderr, "checkpoint %s is for machine %s, not %s\n", path, nm, name); exit(4); }
    int ok = 1;
    ok &= ckr(f, &m->cur, sizeof m->cur); ok &= ckr(f, &m->st, sizeof m->st); ok &= ckr(f, &m->pos, 8); ok &= ckr(f, &m->minpos, 8); ok &= ckr(f, &m->maxpos, 8);
    ok &= ckr(f, &m->steps, 16); ok &= ckr(f, m->usage, sizeof m->usage); ok &= ckr(f, &m->status, 4); ok &= ckr(f, &m->halt_state, 4); ok &= ckr(f, &m->halt_sym, 4);
    ok &= ckr(f, &m->ops, 8); ok &= ckr(f, &m->chains, 8); ok &= ckr(f, &m->prefer_flat, 4); ok &= ckr(f, &m->flat_b, 4); ok &= ckr(f, &m->probe_len, 8); ok &= ckr(f, &m->switches, 8);
    ok &= ckr(f, &m->chain_cells, 16); ok &= ckr(f, m->note, sizeof m->note);
    for (int s = 0; s < 2 && ok; s++) {
        u64 nr, nt; ok &= ckr(f, &nr, 8); ok &= ckr(f, &nt, 8);
        if (!ok) break;
        Rec *tmp = nr ? malloc(nr * sizeof(Rec)) : NULL; if (nr) ok &= ckr(f, tmp, nr * sizeof(Rec));
        size_t keep = nr < m->caprec ? (size_t)nr : m->caprec; if (keep) memcpy(m->rec[s], tmp, keep * sizeof(Rec)); free(tmp);
        m->nrec[s] = keep; m->nrec_total[s] = nt;
        u64 cnt; ok &= ckr(f, &cnt, 8); if (!ok) break;
        for (u64 k = 0; k < cnt && ok; k++) {
            int L; uint8_t sy[MAXP]; u64 n; int ph; ok &= ckr(f, &L, 4); if (!ok || L < 1 || L > MAXP) { ok = 0; break; }
            ok &= ckr(f, sy, L); ok &= ckr(f, &n, 8); ok &= ckr(f, &ph, 4);
            Block b = { intern(sy, L), n, ph }; stk_pushblock(&m->stk[s], b);
        }
    }
    int nc; ok &= ckr(f, &nc, 4); if (ok && (nc < 0 || nc > 200)) ok = 0;
    if (ok) { ok &= ckr(f, cps, sizeof(CP) * (size_t)nc); *ncp = nc; }
    ok &= ckr(f, nextcp, 16); ok &= ckr(f, secs_total, 8); ok &= ckr(f, segs, 8);
    u64 endm; ok &= ckr(f, &endm, 8); if (ok && endm != (magic ^ 0xFFFF)) ok = 0;
    fclose(f); if (!ok) { fprintf(stderr, "corrupt checkpoint %s\n", path); exit(4); }
    return 1;
}

static void print_status(int json, int status, const char *note, u128 steps, int hs, int hc) {
    const char *name = status == 1 ? "halt" : status == 2 ? "nonhalt_translated_cycler" : status == 3 ? "timeout" : "budget";
    if (json) { printf("\"status\":\"%s\",\"steps\":%s", name, U(steps)); if (status == 1) printf(",\"halt_read\":\"%c%c\"", 'A' + hs, symch(hc)); if (note && *note) printf(",\"note\":\"%s\"", note); }
    else { printf("status=%s steps=%s", name, U(steps)); if (status == 1) printf(" halt_read=%c%c", 'A' + hs, symch(hc)); if (note && *note) printf(" note=\"%s\"", note); printf("\n"); }
}
static double fit_exponent(const CP *cp, int n, int *bounded) {
    *bounded = 0; if (n < 5) return NAN;
    int a = n / 2; double sx = 0, sy = 0, sxx = 0, sxy = 0; int m = 0;
    for (int i = a; i < n; i++) { double x = log((double)cp[i].step), y = log((double)cp[i].width); sx += x; sy += y; sxx += x * x; sxy += x * y; m++; }
    if (m < 3) return NAN;
    double den = m * sxx - sx * sx; if (fabs(den) < 1e-12) return NAN;
    if (cp[n - 1].width == cp[n - 3].width) *bounded = 1;
    return (m * sxy - sx * sy) / den;
}

static void report(const Opt *o, const char *name, int id, const Trans tr[MAXS][MAXK], int S, int K, const Init *in, Sim *m, Naive *nv, double secs, double expo, int bounded) {
    int usingnaive = nv != NULL;
    u128 steps = usingnaive ? nv->steps : m->steps;
    i64 pos = usingnaive ? nv->pos : m->pos, mn = usingnaive ? nv->minpos : m->minpos, mx = usingnaive ? nv->maxpos : m->maxpos;
    int st = usingnaive ? nv->st : m->st, status = usingnaive ? nv->status : m->status;
    const char *note = usingnaive ? nv->note : m->note;
    int hs = usingnaive ? nv->halt_state : m->halt_state, hc = usingnaive ? nv->halt_sym : m->halt_sym;
    (void)tr; (void)S; (void)K; (void)in;
    if (o->json) {
        printf("{\"id\":%d,\"machine\":\"%s\",", id, name);
        print_status(1, status, note, steps, hs, hc);
        printf(",\"pos\":%lld,\"min\":%lld,\"max\":%lld,\"width\":%lld,\"state\":\"%c\"", pos, mn, mx, mx - mn + 1, 'A' + st);
        if (!usingnaive) {
            size_t nb = m->stk[0].cnt + m->stk[1].cnt;
            printf(",\"blocks\":%zu,\"ops\":%llu,\"chains\":%llu,\"chain_cells\":%s", nb, m->ops, m->chains, U(m->chain_cells));
            printf(",\"nL\":%llu,\"nR\":%llu", m->nrec_total[0], m->nrec_total[1]);
        } else printf(",\"ops\":%llu,\"nL\":%llu,\"nR\":%llu", nv->ops, nv->nrec_total[0], nv->nrec_total[1]);
        printf(",\"secs\":%.3f", secs);
        if (!isnan(expo)) printf(",\"exp\":%.4f,\"bounded\":%d", expo, bounded);
        printf("}\n");
        return;
    }
    printf("machine=%s\n", name);
    print_status(0, status, note, steps, hs, hc);
    printf("state=%c cur=%c pos=%lld min=%lld max=%lld width=%lld secs=%.3f", 'A' + st, symch(usingnaive ? nv->tape[nv->org + nv->pos] : m->cur), pos, mn, mx, mx - mn + 1, secs);
    if (!usingnaive) printf(" blocks=%zu ops=%llu chains=%llu chain_cells=%s", m->stk[0].cnt + m->stk[1].cnt, m->ops, m->chains, U(m->chain_cells));
    printf(" left_records=%llu right_records=%llu", usingnaive ? nv->nrec_total[0] : m->nrec_total[0], usingnaive ? nv->nrec_total[1] : m->nrec_total[1]);
    if (!isnan(expo)) printf(" width_exponent=%.3f%s", expo, bounded ? " (bounded)" : "");
    printf("\n");
}

static void side_outputs(const Opt *o, const Trans tr[MAXS][MAXK], int S, int K, Sim *m, Naive *nv) {
    (void)tr;
    if (o->dump && m) dump_structure(m);
    if (o->dense) {
        i64 lo, hi; char *buf = NULL; int rc = m ? dense_dump_buf(m, &lo, &hi, &buf) : naive_dense(nv, &lo, &hi, &buf);
        if (rc) printf("dense: too wide\n"); else { printf("dense %lld %lld %s\n", lo, hi, buf); free(buf); }
    }
    if (o->usage_out) {
        printf("usage:");
        for (int s = 0; s < S; s++) for (int c = 0; c < K; c++) { u128 u = m ? m->usage[s][c] : nv->usage[s][c]; if (u) printf(" %c%c=%s", 'A' + s, symch(c), U(u)); }
        printf("\n");
    }
    if (o->nrec) {
        for (int side = 0; side < 2; side++) {
            size_t n = m ? m->nrec[side] : nv->nrec[side]; const Rec *r = m ? m->rec[side] : nv->rec[side];
            printf("%s_records:", side ? "right" : "left");
            for (size_t i = 0; i < n; i++) printf(" %lld@%s", r[i].pos, U(r[i].step));
            printf("\n");
        }
    }
}

static int cmp_u128(const void *a, const void *b) { u128 x = *(const u128 *)a, y = *(const u128 *)b; return x < y ? -1 : x > y; }

static void run_one(const Opt *o, const char *name, int id, const Init *in) {
    Trans tr[MAXS][MAXK]; memset(tr, 0, sizeof tr); int S, K;
    if (parse_machine(name, tr, &S, &K)) { fprintf(stderr, "cannot parse machine: %s\n", name); exit(2); }
    for (int c = 0; c < K; c++) single_pat[c] = NULL;
    for (int c = 0; c < K; c++) { uint8_t b = (uint8_t)c; single_pat[c] = intern(&b, 1); }
    Sim m; Naive nv; Sim *ms = NULL; Naive *ns = NULL;
    if (o->naive) { init_naive(&nv, tr, S, K, in, o->nrec); ns = &nv; } else { init_sim(&m, tr, S, K, in, o->nrec); ms = &m; }
    BUDGET_HINT = o->budget;
    double t0 = now_s(), dl = o->secs > 0 ? t0 + o->secs : 0;
    if (ms) ms->deadline = dl; else ns->deadline = dl;
    u128 cur_steps = 0; (void)cur_steps;
    /* schedule of stops: --at list, doubling checkpoints, final budget */
    u128 ats[256]; int nat = o->nat; memcpy(ats, o->at, sizeof(u128) * nat); qsort(ats, nat, sizeof(u128), cmp_u128);
    int ai = 0; u128 nextcp = 1024; CP cps[200]; int ncp = 0;
    double secs_prev = 0, last_save = now_s(); u64 segs = 1; int resumed = 0;
    if (o->ckpt && ms) {
        resumed = load_ckpt(o->ckpt, name, ms, cps, &ncp, &nextcp, &secs_prev, &segs);
        if (resumed) { segs++; fprintf(stderr, "resumed %s at step %s (segment %llu, %.1f s so far)\n", o->ckpt, U(ms->steps), segs, secs_prev); }
        while (ai < nat && ats[ai] <= ms->steps) ai++;
    }
    for (;;) {
        u128 target = o->budget;
        if (ai < nat && ats[ai] < target) target = ats[ai];
        if (nextcp < target) target = nextcp;
        if (ms) {
            if (o->ckpt && o->save_every > 0) { double d2 = now_s() + o->save_every; ms->deadline = (dl > 0 && dl < d2) ? dl : d2; }
            run(ms, target);
            if (o->ckpt && ms->status == 3 && (dl <= 0 || now_s() < dl)) {   /* periodic save, not the real time limit */
                save_ckpt(o->ckpt, name, ms, cps, ncp, nextcp, secs_prev + (now_s() - t0), segs); last_save = now_s(); ms->status = 0; continue; }
        } else nv_run(ns, target);
        u128 steps = ms ? ms->steps : ns->steps; int status = ms ? ms->status : ns->status;
        i64 w = (ms ? ms->maxpos - ms->minpos : ns->maxpos - ns->minpos) + 1;
        if (steps == nextcp) {
            if (ncp < 200) { cps[ncp].step = steps; cps[ncp].width = w; ncp++; }
            if (o->checkpoints && !o->json) { printf("cp steps=%s width=%lld pos=%lld state=%c", U(steps), w, ms ? ms->pos : ns->pos, 'A' + (ms ? ms->st : ns->st)); if (ms) printf(" blocks=%zu ops=%llu", ms->stk[0].cnt + ms->stk[1].cnt, ms->ops); printf("\n"); }
            nextcp *= 2;
        }
        while (ai < nat && steps == ats[ai]) {
            printf("at %s state=%c pos=%lld min=%lld max=%lld\n", U(steps), 'A' + (ms ? ms->st : ns->st), ms ? ms->pos : ns->pos, ms ? ms->minpos : ns->minpos, ms ? ms->maxpos : ns->maxpos);
            side_outputs(o, tr, S, K, ms, ns); ai++;
        }
        if (status || steps >= o->budget) break;
    }
    double secs = now_s() - t0; int bounded = 0; double ex = fit_exponent(cps, ncp, &bounded);
    if (o->ckpt && ms) { save_ckpt(o->ckpt, name, ms, cps, ncp, nextcp, secs_prev + secs, segs); secs += secs_prev; (void)last_save; (void)resumed; }
    report(o, name, id, tr, S, K, in, ms, ns, secs, ex, bounded);
    if (!o->json) side_outputs(o, tr, S, K, ms, ns);
    else if (o->dump || o->dense || o->usage_out || o->nrec) side_outputs(o, tr, S, K, ms, ns);
    /* free */
    if (ms) { free(ms->stk[0].b); free(ms->stk[1].b); for (int s = 0; s < 2; s++) free(ms->rec[s]); }
    else { free(ns->tape); for (int s = 0; s < 2; s++) free(ns->rec[s]); }
}

int main(int argc, char **argv) {
    Opt o; memset(&o, 0, sizeof o); o.budget = parse_u128("1e9"); o.nrec = 0; o.save_every = 60;
    const char *machine = NULL, *listfile = NULL, *lines = NULL, *tapespec = NULL, *startst = "A"; int head = 0;
    for (int i = 1; i < argc; i++) {
        const char *a = argv[i];
        if (!strcmp(a, "-n") && i + 1 < argc) o.budget = parse_u128(argv[++i]);
        else if (!strcmp(a, "-t") && i + 1 < argc) o.secs = atof(argv[++i]);
        else if (!strcmp(a, "-f") && i + 1 < argc) listfile = argv[++i];
        else if (!strcmp(a, "-l") && i + 1 < argc) lines = argv[++i];
        else if (!strcmp(a, "--naive")) o.naive = 1;
        else if (!strcmp(a, "--ckpt") && i + 1 < argc) o.ckpt = argv[++i];
        else if (!strcmp(a, "--save-every") && i + 1 < argc) o.save_every = atof(argv[++i]);
        else if (!strcmp(a, "--no-accel")) ACCEL = 0;
        else if (!strcmp(a, "--no-detect")) NODETECT = 1;
        else if (!strcmp(a, "--engine") && i + 1 < argc) { const char *e = argv[++i]; ENGINE = !strcmp(e, "block") ? 1 : !strcmp(e, "flat") ? 2 : 0; }
        else if (!strcmp(a, "--blk") && i + 1 < argc) FLAT_B = atoi(argv[++i]);
        else if (!strcmp(a, "--flat-epoch") && i + 1 < argc) FLAT_EPOCH = (u64)parse_u128(argv[++i]);
        else if (!strcmp(a, "--probe-ops") && i + 1 < argc) PROBE0 = (u64)parse_u128(argv[++i]);
        else if (!strcmp(a, "--raccel") && i + 1 < argc) R_ACCEL = atof(argv[++i]);
        else if (!strcmp(a, "--json")) o.json = 1;
        else if (!strcmp(a, "--checkpoints")) o.checkpoints = 1;
        else if (!strcmp(a, "--dump")) o.dump = 1;
        else if (!strcmp(a, "--dense")) o.dense = 1;
        else if (!strcmp(a, "--usage")) o.usage_out = 1;
        else if (!strcmp(a, "--records") && i + 1 < argc) o.nrec = (size_t)atoll(argv[++i]);
        else if (!strcmp(a, "--at") && i + 1 < argc) { char *s = strdup(argv[++i]); for (char *tk = strtok(s, ","); tk && o.nat < 256; tk = strtok(NULL, ",")) o.at[o.nat++] = parse_u128(tk); }
        else if (!strcmp(a, "--tape") && i + 1 < argc) tapespec = argv[++i];
        else if (!strcmp(a, "--head") && i + 1 < argc) head = atoi(argv[++i]);
        else if (!strcmp(a, "--state") && i + 1 < argc) startst = argv[++i];
        else if (!strcmp(a, "--pd") && i + 1 < argc) { PD = atoi(argv[++i]); if (PD > 8) PD = 8; }
        else if (!strcmp(a, "--thr") && i + 1 < argc) THR_MULT = atoi(argv[++i]);
        else if (a[0] == '-' && a[1]) usage();
        else machine = a;
    }
    Init in = { tapespec, head, startst[0] - 'A' };
    if (tapespec && parse_tape(tapespec, toks, &ntok)) { fprintf(stderr, "bad --tape\n"); return 2; }
    if (listfile) {
        FILE *f = fopen(listfile, "r"); if (!f) { perror(listfile); return 2; }
        int la = 1, lb = 1 << 30; if (lines) { if (sscanf(lines, "%d-%d", &la, &lb) < 2) lb = la; }
        char line[1024]; int ln = 0;
        while (fgets(line, sizeof line, f)) {
            if (line[0] == '#' || line[0] == '\n') continue;
            ln++; if (ln < la) continue; if (ln > lb) break;
            line[strcspn(line, "\r\n")] = 0; run_one(&o, line, ln, &in); fflush(stdout);
        }
        fclose(f); return 0;
    }
    if (!machine) usage();
    run_one(&o, machine, 0, &in);
    return 0;
}
