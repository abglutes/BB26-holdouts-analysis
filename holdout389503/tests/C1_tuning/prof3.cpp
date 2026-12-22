#include "cfarlib.h"
#include <x86intrin.h>
// time phases of the kernel using a local copy with rdtsc counters
static u64 c_setup=0,c_pass=0,c_start=0,c_calls=0,c_passes=0,c_bits=0,c_pre=0;
template <int WT>
static bool kv(const Dfa& D, const Frame& F, int Wdyn) {
  u64 t0=__rdtsc();
  const int n = D.n, N = 2 * n + 1, H = 2 * n, W = WT ? WT : Wdyn;
  static vector<u64> Rv; Rv.assign((size_t)6 * N * W, 0); u64* R = Rv.data();
  auto row = [&](int s, int i) { return R + ((size_t)s * N + i) * W; };
  for (int s = 0; s < 6; s++) row(s, H)[H >> 6] |= 1ULL << (H & 63);
  struct LT { int q, s, w, q2; }; LT left[12]; int nl = 0;
  for (int q = 0; q < 2; q++) for (int s = 0; s < 6; s++) { int k = q * 6 + s;
    if (F.n[k] < 0) { for (int d = 0; d < n; d++) row(s, 2 * d + q)[H >> 6] |= 1ULL << (H & 63); }
    else if (F.d[k] == 1) { for (int d = 0; d < n; d++) { int t = 2 * D.delta[d * 6 + F.w[k]] + F.n[k]; row(s, 2 * d + q)[t >> 6] |= 1ULL << (t & 63); } }
    else left[nl++] = {q, s, F.w[k], F.n[k]}; }
  u64 t1=__rdtsc(); c_setup+=t1-t0;
  auto sa = [&]() -> bool { u64 a=__rdtsc();
    u64 seen[WT ? WT : 16] = {0}; u64 fr[WT ? WT : 16] = {0}; seen[0] = fr[0] = 1; bool res;
    for (;;) { u64 nw[WT ? WT : 16] = {0}; bool any = false;
      for (int k = 0; k < W; k++) { u64 m = fr[k]; while (m) { int i = k * 64 + __builtin_ctzll(m); m &= m - 1; const u64* r = row(0, i); for (int z = 0; z < W; z++) nw[z] |= r[z]; } }
      for (int z = 0; z < W; z++) { u64 add = nw[z] & ~seen[z]; fr[z] = add; seen[z] |= add; any |= add != 0; }
      if ((seen[H >> 6] >> (H & 63)) & 1) { res=true; break; } if (!any) { res=false; break; } }
    c_start+=__rdtsc()-a; return res; };
  c_calls++;
  if (sa()) return false;
  for (int pass = 1;; pass++) { c_passes++; u64 a=__rdtsc(); bool ch = false;
    for (int li = 0; li < nl; li++) { const LT& t = left[li];
      for (int d = 0; d < n; d++) { u64* dst = row(t.s, 2 * d + t.q); u64 acc[WT ? WT : 16]; for (int z = 0; z < W; z++) acc[z] = dst[z];
        for (int pi = D.pstart[d]; pi < D.pstart[d + 1]; pi++) { c_pre++; int d0 = D.pre[pi] / 6, b = D.pre[pi] % 6; const u64* mask = row(b, 2 * d0 + t.q2);
          for (int k = 0; k < W; k++) { u64 mk = mask[k]; while (mk) { c_bits++; int j = k * 64 + __builtin_ctzll(mk); mk &= mk - 1; const u64* r = row(t.w, j); for (int z = 0; z < W; z++) acc[z] |= r[z]; } } }
        u64 diff = 0; for (int z = 0; z < W; z++) { diff |= acc[z] ^ dst[z]; dst[z] = acc[z]; } if (diff) ch = true; } }
    c_pass+=__rdtsc()-a; if (!ch) return true; if (sa()) return false; }
}
int main(int argc, char** argv) {
  vector<string> lines; { ifstream f(argv[1]); string l; while (getline(f, l)) if (!l.empty()) lines.push_back(l); }
  vector<u32> ids; { ifstream f(argv[2]); u64 x; while (f >> x) ids.push_back(x); }
  vector<Dfa> pool; { ifstream f(argv[3]); string l; while (getline(f, l)) { stringstream ss(l); string a, b; getline(ss, a, '\t'); getline(ss, b, '\t'); Dfa p; p.n = atoi(a.c_str());
      stringstream rs(b); string row; while (getline(rs, row, '|')) { stringstream cs(row); string v; while (getline(cs, v, '.')) p.delta.push_back(atoi(v.c_str())); } p.finish(); pool.push_back(p); } }
  int idp[6]={0,1,2,3,4,5}; mt19937_64 rng(5);
  for (int i=0;i<150000;i++){ TM m; parseTM(lines[ids[rng()%ids.size()]], m); const Dfa& D=pool[rng()%pool.size()]; Frame F=makeFrame(m,rng()&1,idp); int N=2*D.n+1,W=(N+63)/64;
    if(W==1) kv<1>(D,F,1); else if(W==2) kv<2>(D,F,2); else if(W==3) kv<3>(D,F,3); else if(W==4) kv<4>(D,F,4); else kv<0>(D,F,W); }
  double tot=c_setup+c_pass+c_start; printf("per call cycles: setup %.0f pass %.0f startcheck %.0f  total %.0f ; passes/call %.2f pre-iters/call %.0f bits/call %.0f\n", (double)c_setup/c_calls,(double)c_pass/c_calls,(double)c_start/c_calls,tot/c_calls,(double)c_passes/c_calls,(double)c_pre/c_calls,(double)c_bits/c_calls);
}
