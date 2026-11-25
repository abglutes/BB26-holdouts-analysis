// brd.c -- BACKWARD REASONING prover (narrow class).  Patterns = (state, 2W+1 cells around the head in {0,1,*}); the closure of the halting cells (state q, symbol a with an
// undefined transition) under predecessor steps is an over-approximation (cells beyond the window are forgotten = generalised) of ALL configurations that can reach a halt.
// If no pattern of the closure with state A is consistent with the all-blank start, the machine never halts (rigorous, status nonhalt_brd).
// Build: gcc -O3 -march=native -o brd brd.c     Use: brd [--w W] [-t secs] MACHINE   (2 symbols, W <= 7)
#include "tmcommon.h"
static TM M;
int main(int argc, char** argv) {
  int W = 4; double tmax = 60; const char* ms = NULL;
  for (int i = 1; i < argc; i++) { if (!strcmp(argv[i], "--w")) W = atoi(argv[++i]); else if (!strcmp(argv[i], "-t")) tmax = atof(argv[++i]); else if (!strcmp(argv[i], "-n")) ++i; else ms = argv[i]; }
  if (!ms || parse_tm(ms, &M) || M.nY != 2 || W < 1 || W > 7) { fprintf(stderr, "usage: brd [--w W] [-t secs] MACHINE\n"); return 1; }
  int NS = M.nS, C = 2 * W + 1; u64 P3 = 1; for (int i = 0; i < C; i++) P3 *= 3; u64 total = P3 * NS; double t0 = now_s();
  unsigned char* vis = calloc(total / 8 + 1, 1); u64* q = malloc(sizeof(u64) * (total < 60000000 ? total : 60000000)); u64 qh = 0, qt = 0;
  u64 pw3[16]; pw3[0] = 1; for (int i = 1; i < 16; i++) pw3[i] = pw3[i - 1] * 3;
  // pattern id = state * P3 + sum cell[k] * 3^k, k = 0..C-1 (cell index k <-> offset k-W), cell value 0,1,2(*)
  #define PUSH(id) do { u64 _i = (id); if (!(vis[_i >> 3] & (1 << (_i & 7)))) { vis[_i >> 3] |= 1 << (_i & 7); q[qt++] = _i; } } while (0)
  for (int s = 0; s < NS; s++) for (int a = 0; a < 2; a++) if (M.t[s][a].ns < 0) { u64 id = 0; for (int k = 0; k < C; k++) id += (u64)(k == W ? a : 2) * pw3[k]; PUSH((u64)s * P3 + id); }
  int hit = 0; const char* st = "closed";
  while (qh < qt) {
    u64 id = q[qh++]; int s = (int)(id / P3); u64 pat = id % P3; int cell[16]; { u64 p = pat; for (int k = 0; k < C; k++) { cell[k] = p % 3; p /= 3; } }
    // start-compatibility: state A (0) and no known 1
    if (s == 0) { int ok = 1; for (int k = 0; k < C; k++) if (cell[k] == 1) ok = 0; if (ok) { hit = 1; break; } }
    for (int pq = 0; pq < NS; pq++) for (int r = 0; r < 2; r++) { const Tr* t = &M.t[pq][r]; if (t->ns != s) continue;
      int w = t->w; int nc[16];
      if (t->d == 1) { // previous head one cell to the left; it wrote w at that cell, which is now P offset -1 (index W-1)
        int cl = cell[W - 1]; if (cl != 2 && cl != w) continue;
        for (int k = 1; k < C; k++) nc[k] = cell[k - 1]; nc[0] = 2; nc[W] = r; }
      else { int cr = cell[W + 1]; if (cr != 2 && cr != w) continue;
        for (int k = 0; k < C - 1; k++) nc[k] = cell[k + 1]; nc[C - 1] = 2; nc[W] = r; }
      u64 nid = 0; for (int k = 0; k < C; k++) nid += (u64)nc[k] * pw3[k]; PUSH((u64)pq * P3 + nid);
      if (qt >= 60000000) { st = "overflow"; goto out; } }
    if ((qh & 0xFFFF) == 0 && now_s() - t0 > tmax) { st = "timeout"; goto out; } }
out:
  if (hit) st = "unknown_start_in_closure"; else if (!strcmp(st, "closed")) st = "nonhalt_brd";
  printf("{\"tool\":\"brd\",\"machine\":\"%s\",\"status\":\"%s\",\"w\":%d,\"patterns\":%llu,\"secs\":%.3f}\n", ms, st, W, (unsigned long long)qt, now_s() - t0); return 0; }
