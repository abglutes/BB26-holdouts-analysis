// ctl.c -- CLOSED TAPE LANGUAGE prover (narrow class: machines whose reachable tapes form a regular, locally-testable language).
// Over-approximates the reachable configurations by (state, head cell, nL-1 cells left, nR-1 cells right) where the left (right) tape read outward from the head
// must have all its nL-grams (nR-grams) in a set GL (GR) that grows as the machine writes.  The abstraction is closed under the machine's transitions iff
// a fixpoint is reached; if no reachable abstract configuration contains an undefined (halting) cell the machine NEVER HALTS (rigorous; status nonhalt_ctl).
// Otherwise the result is "unknown".  It "simulates" any 2-symbol machine (answers unknown for most).  Build: gcc -O3 -march=native -o ctl ctl.c
// Use: ctl [--nl N --nr N] [-t secs] MACHINE        (2-symbol machines only; N <= 11)
#include "tmcommon.h"
static TM M;
int main(int argc, char** argv) {
  int nl = 6, nr = 6; double tmax = 60; const char* ms = NULL;
  for (int i = 1; i < argc; i++) { if (!strcmp(argv[i], "--nl")) nl = atoi(argv[++i]); else if (!strcmp(argv[i], "--nr")) nr = atoi(argv[++i]); else if (!strcmp(argv[i], "-t")) tmax = atof(argv[++i]); else if (!strcmp(argv[i], "-n")) ++i; else ms = argv[i]; }
  if (!ms || parse_tm(ms, &M) || M.nY != 2 || nl < 2 || nr < 2 || nl > 11 || nr > 11) { fprintf(stderr, "usage: ctl [--nl N --nr N] [-t secs] MACHINE (2 symbols)\n"); return 1; }
  double t0 = now_s(); int NS = M.nS; int lb = nl - 1, rb = nr - 1;     // context bit widths
  u64 nctx = 1ULL << (lb + rb); u64 total = (u64)NS * 2 * nctx;
  unsigned char* vis = calloc((total + 7) / 8 + 1, 1); unsigned char* GL = calloc(1ULL << nl, 1); unsigned char* GR = calloc(1ULL << nr, 1);
  u64* stack = malloc(sizeof(u64) * (total < 40000000 ? total : 40000000)); u64 sp = 0;
  // context encodings: lctx bit i = i-th cell to the left (i=0 nearest); rctx bit j = j-th cell to the right.  gram bit k = k-th cell outward (k=0 nearest/first).
  #define IDX(q, c, l, r) ((((u64)(q) * 2 + (c)) << (lb + rb)) | ((u64)(r) << lb) | (u64)(l))
  GL[0] = 1; GR[0] = 1; u64 s0 = IDX(0, 0, 0, 0); vis[s0 >> 3] |= 1 << (s0 & 7); stack[sp++] = s0; u64 nvis = 1; int halt = 0, changed = 1, passes = 0; const char* st = "closed";
  u64* list = malloc(sizeof(u64) * (total < 40000000 ? total : 40000000)); u64 nl_ = 0; list[nl_++] = s0;
  while (changed && !halt) {
    changed = 0; passes++;
    for (u64 li = 0; li < nl_ && !halt; li++) {
      u64 id = list[li]; u64 l = id & ((1ULL << lb) - 1), r = (id >> lb) & ((1ULL << rb) - 1), qc = id >> (lb + rb); int c = qc & 1, q = (int)(qc >> 1);
      const Tr* t = &M.t[q][c]; if (t->ns < 0) { halt = 1; break; }
      int b = t->w;
      if (t->d == 1) {      // move right: b joins the left side; new head = nearest right cell; right context gains an outward cell x
        u64 ng = (l << 1 | (u64)b) & ((1ULL << nl) - 1);     // n-gram (b, l0..l_{nl-2}) : bit0=b
        // recompute: gram bit k = k-th cell outward starting at b: bit0 = b, bit k = l_{k-1}
        ng = (u64)b | (l << 1); ng &= (1ULL << nl) - 1;
        if (!GL[ng]) { GL[ng] = 1; changed = 1; }
        int c2 = (int)(r & 1); u64 l2 = ((l << 1) | (u64)b) & ((1ULL << lb) - 1); l2 = (u64)b | ((l << 1) & ((1ULL << lb) - 1)); 
        for (int x = 0; x < 2; x++) { u64 gr = (r & ((1ULL << rb) - 1)) | ((u64)x << rb);    // gram (r0..r_{rb-1}, x): bit k = r_k, bit rb = x
          // the right sequence starting at the OLD head's right neighbour r0 has gram (r0..r_{nr-1}); new context: r1..r_{rb-1}, x ; required gram: (r0, ..., r_{rb-1}, x)
          if (!GR[gr & ((1ULL << nr) - 1)]) continue;
          u64 r2 = (r >> 1) | ((u64)x << (rb - 1));
          u64 nid = IDX(t->ns, c2, l2, r2); if (!(vis[nid >> 3] & (1 << (nid & 7)))) { vis[nid >> 3] |= 1 << (nid & 7); list[nl_++] = nid; changed = 1; nvis++; } }
      } else {              // move left
        u64 ng = (u64)b | (r << 1); ng &= (1ULL << nr) - 1;
        if (!GR[ng]) { GR[ng] = 1; changed = 1; }
        int c2 = (int)(l & 1); u64 r2 = (u64)b | ((r << 1) & ((1ULL << rb) - 1));
        for (int x = 0; x < 2; x++) { u64 gl = (l & ((1ULL << lb) - 1)) | ((u64)x << lb);
          if (!GL[gl & ((1ULL << nl) - 1)]) continue;
          u64 l2 = (l >> 1) | ((u64)x << (lb - 1));
          u64 nid = IDX(t->ns, c2, l2, r2); if (!(vis[nid >> 3] & (1 << (nid & 7)))) { vis[nid >> 3] |= 1 << (nid & 7); list[nl_++] = nid; changed = 1; nvis++; } } }
      if (nl_ >= (total < 40000000 ? total : 40000000) - 4) { st = "overflow"; goto out; } }
    if (now_s() - t0 > tmax) { st = "timeout"; goto out; } }
out:
  if (halt) st = "unknown_halt_reachable";
  else if (!strcmp(st, "closed")) st = "nonhalt_ctl";
  printf("{\"tool\":\"ctl\",\"machine\":\"%s\",\"status\":\"%s\",\"nl\":%d,\"nr\":%d,\"configs\":%llu,\"passes\":%d,\"gl\":%d,\"secs\":%.3f}\n", ms, st, nl, nr, (unsigned long long)nvis, passes, 0, now_s() - t0);
  return 0; }
