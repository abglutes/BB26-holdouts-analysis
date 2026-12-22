// cfar -- "certificate-variation FAR" decider for 2-state 6-symbol machines.
//
// Idea: every non-halting proof found so far by lfar is a small DFA (a FAR certificate).  Machines in the holdout list are often
// near-relatives of decided machines, so a DFA that certifies one machine frequently certifies another, possibly after a small
// change.  cfar takes EVERY distinct known certificate (canonicalised, deduplicated, mirror flag dropped -- see make_pool.py), applies a
// fixed list of variation families to it, and tests each variant against the target machine in both tape frames with an exact closure
// check (cfarlib.h, identical semantics to lfar.cpp::verify / verify_lfar.py).  A valid variant is a proof that the target never halts.
// All certificates are treated identically: the same families, the same fractions, no ordering by certificate quality.
//
// Usage: cfar --list=F --ids=F --pool=F --out=F [--part=p --nparts=n] --variants=NAME[@REPS][:FRAC],...  [--seed=S] [--maxn=N]
//   families: base (the certificate itself), perm (random symbol permutation, 0 fixed), edge / edge2 (retarget 1 / 2 random DFA edges),
//   merge (merge two random states), last / par2 / mod3 / sat3 / has1 / odd1 (product with a small tracker automaton), xsmall (product with a
//   random pool DFA of <= 7 states), sink0 / sinkS (redirect absorbing states).  FRAC = fraction of the pool the family is applied to
//   (chosen by a hash of the pool index, so the same pool subset for every machine).  Variants are tried family by family in the given order;
//   the first valid one decides the machine (status N), otherwise status U.
// Output (TSV): id status 0 cpu_ms info $   -- info is a verify_lfar.py-compatible certificate (type=cfar ... mirror= n= dfa=).
// Restartable: ids already in --out are skipped; every result is flushed.
#include "cfarlib.h"

int main(int argc, char** argv) {
  Args A; A.parse(argc, argv, 1);
  vector<string> lines; { ifstream f(A.s("list")); string l; while (getline(f, l)) if (!l.empty()) lines.push_back(l); }
  vector<u32> ids; { ifstream f(A.s("ids")); u64 x; while (f >> x) ids.push_back(x); }
  vector<Dfa> pool; vector<string> psrc; if (!loadPool(A.s("pool"), pool, &psrc)) { fprintf(stderr, "cannot read pool\n"); return 1; }
  u64 seed = A.u("seed", 1); int part = A.i("part", 0), nparts = A.i("nparts", 1); int maxn = A.i("maxn", 500);
  struct V { string name; int reps = 1; double frac = 1; };
  vector<V> vs; { stringstream ss(A.s("variants", "base")); string t; while (getline(ss, t, ',')) { V v; size_t c = t.find(':'); v.name = t.substr(0, c); size_t at = v.name.find('@'); if (at != string::npos) { v.reps = atoi(v.name.c_str() + at + 1); v.name = v.name.substr(0, at); } v.frac = c == string::npos ? 1.0 : atof(t.c_str() + c + 1); vs.push_back(v); } }
  vector<int> smallIdx; for (size_t i = 0; i < pool.size(); i++) if (pool[i].n <= 7) smallIdx.push_back(i);
  map<string, pair<int, vector<int>>> trk; for (auto& v : vs) { int k; vector<int> tr; if (tracker(v.name, k, tr)) trk[v.name] = {k, tr}; }
  string out = A.s("out"); unordered_set<u32> done;
  { ifstream f(out); string l; while (getline(f, l)) { if (l.empty() || l.back() != '$') continue; done.insert((u32)atoll(l.c_str())); } }
  FILE* fo = fopen(out.c_str(), "a"); if (!fo) { perror("out"); return 1; }
  signal(SIGINT, onsig); signal(SIGTERM, onsig);
  u64 nrun = 0, nn = 0; double tot = 0; vector<u64> famHit(vs.size()), famCalls(vs.size());
  for (size_t kk = 0; kk < ids.size() && !g_stop; kk++) {
    if ((int)(kk % nparts) != part || done.count(ids[kk])) continue;
    u32 id = ids[kk]; TM t; if (!parseTM(lines[id], t)) continue;
    double t0 = cpuMs(); string info = "reason=novariant"; char st = 'U';
    int idp[6] = {0, 1, 2, 3, 4, 5};
    for (size_t vi = 0; vi < vs.size() && st == 'U'; vi++) {
      const V& v = vs[vi];
      for (size_t pi = 0; pi < pool.size() && st == 'U'; pi++) {
        u64 hp = mix64(pi * 0x9E37 + 12345 + (u64)(vi + 1) * 0x51ED270BULL); if ((hp >> 11) * (1.0 / 9007199254740992.0) >= v.frac) continue;
        for (int rep = 0; rep < v.reps && st == 'U'; rep++) for (int mir = 0; mir < 2 && st == 'U'; mir++) {
          u64 rs = mix64(((u64)id << 32) ^ (pi * 2 + mir) ^ (vi * 0x1234567ULL) ^ seed ^ (rep * 0xABCDEF1ULL));
          const Dfa* D = &pool[pi]; Dfa tmp; int perm[6] = {0, 1, 2, 3, 4, 5}; string mut = v.name;
          if (v.name == "base") {}
          else if (v.name == "perm") { int p[5] = {1, 2, 3, 4, 5}; for (int i = 4; i > 0; i--) { swap(p[i], p[rs % (i + 1)]); rs = mix64(rs); } for (int i = 0; i < 5; i++) perm[i + 1] = p[i]; mut = "perm"; for (int i = 1; i < 6; i++) mut += to_string(perm[i]); }
          else if (trk.count(v.name)) { if ((long)D->n * trk[v.name].first > maxn) continue; tmp = product(*D, trk[v.name].first, trk[v.name].second); D = &tmp; }
          else if (v.name == "sink0" || v.name == "sinkS") { vector<int> sk = sinks(*D); if (sk.empty()) continue; vector<int> d = D->delta; for (int s = 0; s < D->n; s++) for (int c = 0; c < 6; c++) if (find(sk.begin(), sk.end(), d[s * 6 + c]) != sk.end()) d[s * 6 + c] = v.name == "sink0" ? 0 : s; tmp = canon(d, D->n); D = &tmp; }
          else if (v.name == "edge") { vector<int> d = D->delta; int e = rs % (6 * D->n); if (e == 0) e = 1; rs = mix64(rs); d[e] = rs % D->n; tmp = canon(d, D->n); D = &tmp; mut = "edge" + to_string(e) + ">" + to_string(d[e]); }
          else if (v.name == "edge2") { vector<int> d = D->delta; for (int r = 0; r < 2; r++) { int e = rs % (6 * D->n); if (e == 0) e = 1; rs = mix64(rs); d[e] = rs % D->n; rs = mix64(rs); } tmp = canon(d, D->n); D = &tmp; mut = "edge2"; }
          else if (v.name == "merge") { if (D->n < 3) continue; int a = 1 + rs % (D->n - 1); rs = mix64(rs); int b = rs % D->n; if (a == b) continue; vector<int> d = D->delta; for (auto& x : d) if (x == a) x = b; for (int c = 0; c < 6; c++) d[a * 6 + c] = D->delta[b * 6 + c]; tmp = canon(d, D->n); D = &tmp; mut = "merge" + to_string(a) + "-" + to_string(b); }
          else if (v.name == "xsmall") { if (smallIdx.empty()) continue; const Dfa& B = pool[smallIdx[rs % smallIdx.size()]]; if ((long)D->n * B.n > maxn) continue; tmp = product(*D, B.n, B.delta); D = &tmp; }
          else continue;
          famCalls[vi]++;
          if (kverifyAny(*D, makeFrame(t, mir, perm))) { st = 'N'; famHit[vi]++; info = certInfo(psrc[pi].substr(0, psrc[pi].find(',')), mut, mir, *D, perm); }
        }
      }
    }
    double dt = cpuMs() - t0; tot += dt; nrun++; nn += st == 'N';
    fprintf(fo, "%u\t%c\t0\t%.2f\t%s\t$\n", id, st, dt, info.c_str()); fflush(fo);
  }
  fclose(fo);
  fprintf(stderr, "[cfar part %d/%d] ran=%llu N=%llu cpu=%.1fs%s |", part, nparts, (unsigned long long)nrun, (unsigned long long)nn, tot / 1e3, g_stop ? " (interrupted; restartable)" : "");
  for (size_t i = 0; i < vs.size(); i++) fprintf(stderr, " %s:%llu/%llu", vs[i].name.c_str(), (unsigned long long)famHit[i], (unsigned long long)famCalls[i]);
  fprintf(stderr, "\n");
  return 0;
}
