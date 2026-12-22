// cfar_pilot: pair-level yield estimation for certificate-variation families.
// usage: cfar_pilot --list=F --ids=F --pool=F --out=HITS.tsv --nmach=N --offset=O --variants=base,perm:0.2,par2:1,... [--seed=S] [--part=p --nparts=n]
// Every variant spec is NAME[:FRAC]; FRAC = fraction of the pool (selected by hash of the pool index, unbiased) the variant is applied to.
#include "cfarlib.h"
#include <x86intrin.h>
int main(int argc, char** argv) {
  Args A; A.parse(argc, argv, 1);
  vector<string> lines; { ifstream f(A.s("list")); string l; while (getline(f, l)) if (!l.empty()) lines.push_back(l); }
  vector<u32> ids; { ifstream f(A.s("ids")); u64 x; while (f >> x) ids.push_back(x); }
  vector<Dfa> pool; vector<string> psrc; loadPool(A.s("pool"), pool, &psrc);
  u64 seed = A.u("seed", 1); mt19937_64 rng(seed); shuffle(ids.begin(), ids.end(), rng);
  int nm = A.i("nmach", 100), off = A.i("offset", 0), part = A.i("part", 0), nparts = A.i("nparts", 1);
  struct V { string name; int reps = 1; double frac; u64 calls = 0, hits = 0, cyc = 0; u64 passHist[8] = {0}; u64 hitPass[8] = {0}; };
  vector<V> vs; { stringstream ss(A.s("variants", "base")); string t; while (getline(ss, t, ',')) { V v; size_t c = t.find(':'); v.name = t.substr(0, c); { size_t at = v.name.find('@'); if (at != string::npos) { v.reps = atoi(v.name.c_str() + at + 1); v.name = v.name.substr(0, at); } } v.frac = c == string::npos ? 1.0 : atof(t.c_str() + c + 1); vs.push_back(v); } }
  vector<string> small; vector<int> smallIdx; for (size_t i = 0; i < pool.size(); i++) if (pool[i].n <= 7) smallIdx.push_back(i);
  FILE* fo = fopen(A.s("out").c_str(), "a");
  int idp[6] = {0, 1, 2, 3, 4, 5};
  map<string, pair<int, vector<int>>> trk; for (auto& v : vs) { int k; vector<int> tr; if (tracker(v.name, k, tr)) trk[v.name] = {k, tr}; }
  map<pair<int, string>, Dfa> prodCache;   // (pool idx, tracker) -> product (pools are small enough for the pilot)
  double tsc = 0; { timespec a, b; clock_gettime(CLOCK_MONOTONIC, &a); u64 t0 = __rdtsc(); do clock_gettime(CLOCK_MONOTONIC, &b); while ((b.tv_sec - a.tv_sec) + (b.tv_nsec - a.tv_nsec) * 1e-9 < 0.2); u64 t1 = __rdtsc(); tsc = (t1 - t0) / ((b.tv_sec - a.tv_sec) + (b.tv_nsec - a.tv_nsec) * 1e-9); }
  for (int mi = off; mi < off + nm && mi < (int)ids.size(); mi++) {
    if (mi % nparts != part) continue;
    u32 id = ids[mi]; TM t; parseTM(lines[id], t);
    for (size_t pi = 0; pi < pool.size(); pi++) {
      u64 hp = mix64(pi * 0x9E37 + 12345);
      // base pass count (needed for gating statistics): computed once per (pair, frame) when 'base' is among the variants
      for (size_t vi = 0; vi < vs.size(); vi++) {
        V& v = vs[vi]; if ((hp >> 11) * (1.0 / 9007199254740992.0) >= v.frac * (v.name == "base" ? 1 : 1)) { if (v.name != "base") continue; }
        if (v.name == "base" && (hp >> 11) * (1.0 / 9007199254740992.0) >= v.frac) continue;
        for (int rep = 0; rep < v.reps; rep++) for (int mir = 0; mir < 2; mir++) {
          u64 rs = mix64(((u64)id << 32) ^ (pi * 2 + mir) ^ (vi * 0x1234567ULL) ^ seed ^ (rep * 0xABCDEF1ULL));
          const Dfa* D = &pool[pi]; Dfa tmp; int perm[6] = {0, 1, 2, 3, 4, 5}; string mut = v.name;
          if (v.name == "base") {}
          else if (v.name == "perm") { int p[5] = {1, 2, 3, 4, 5}; for (int i = 4; i > 0; i--) swap(p[i], p[rs % (i + 1)]), rs = mix64(rs); for (int i = 0; i < 5; i++) perm[i + 1] = p[i]; mut = "perm"; for (int i = 1; i < 6; i++) mut += to_string(perm[i]); }
          else if (trk.count(v.name)) { if ((long)D->n * trk[v.name].first > 300) continue; auto key = make_pair((int)pi, v.name); auto it = prodCache.find(key); if (it == prodCache.end()) it = prodCache.emplace(key, product(*D, trk[v.name].first, trk[v.name].second)).first; D = &it->second; }
          else if (v.name == "sink0" || v.name == "sinkS") {
            vector<int> sk = sinks(*D); if (sk.empty()) continue;
            vector<int> d = D->delta; for (int s = 0; s < D->n; s++) for (int c = 0; c < 6; c++) if (find(sk.begin(), sk.end(), d[s * 6 + c]) != sk.end()) d[s * 6 + c] = v.name == "sink0" ? 0 : s;
            tmp = canon(d, D->n); D = &tmp;
          }
          else if (v.name == "edge") { vector<int> d = D->delta; int e = rs % (6 * D->n); if (e == 0) e = 1; rs = mix64(rs); d[e] = rs % D->n; tmp = canon(d, D->n); D = &tmp; mut = "edge" + to_string(e) + ">" + to_string(d[e]); }
          else if (v.name == "edge2") { vector<int> d = D->delta; for (int r = 0; r < 2; r++) { int e = rs % (6 * D->n); if (e == 0) e = 1; rs = mix64(rs); d[e] = rs % D->n; rs = mix64(rs); } tmp = canon(d, D->n); D = &tmp; mut = "edge2"; }
          else if (v.name == "merge") { if (D->n < 3) continue; int a = 1 + rs % (D->n - 1); rs = mix64(rs); int b = rs % D->n; if (a == b) continue; vector<int> d = D->delta; for (auto& x : d) if (x == a) x = b; for (int c = 0; c < 6; c++) d[a * 6 + c] = D->delta[b * 6 + c]; tmp = canon(d, D->n); D = &tmp; mut = "merge" + to_string(a) + "-" + to_string(b); }
          else if (v.name == "xsmall") { if (smallIdx.empty()) continue; const Dfa& B = pool[smallIdx[rs % smallIdx.size()]]; if ((long)D->n * B.n > 300) continue; vector<int> tr(B.n * 6); for (int e = 0; e < B.n; e++) for (int c = 0; c < 6; c++) tr[e * 6 + c] = B.delta[e * 6 + c]; tmp = product(*D, B.n, tr); D = &tmp; }
          else continue;
          Frame F = makeFrame(t, mir, perm); Kstat ks; u64 c0 = __rdtsc(); bool ok = kverifyAny(*D, F, &ks); v.cyc += __rdtsc() - c0; v.calls++;
          int pb = min(ks.passes, 7); v.passHist[pb]++;
          if (ok) { v.hits++; v.hitPass[pb]++; fprintf(fo, "%u\tN\t0\t0\t%s\t$\n", id, certInfo(psrc[pi].substr(0, psrc[pi].find(',')), mut, mir, *D, perm).c_str()); fflush(fo); }
        }
      }
    }
  }
  for (auto& v : vs) { double s = v.cyc / tsc; fprintf(stderr, "VARIANT %-8s frac %.3f calls %llu hits %llu cpu %.1fs  us/call %.2f  hits/core-h %.2f  passhist(fail passes 1..7:", v.name.c_str(), v.frac, (unsigned long long)v.calls, (unsigned long long)v.hits, s, s * 1e6 / max<u64>(1, v.calls), v.hits / max(1e-9, s / 3600));
    for (int i = 1; i < 8; i++) fprintf(stderr, " %llu", (unsigned long long)v.passHist[i]); fprintf(stderr, ")\n"); }
}
