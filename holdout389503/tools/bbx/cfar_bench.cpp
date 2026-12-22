// cfar_bench: pure certificate transfer benchmark. usage: cfar_bench LIST IDS POOL [nmach] [perm]
#include "farcore.h"
int main(int argc, char** argv) {
  vector<string> lines; { ifstream f(argv[1]); string l; while (getline(f, l)) if (!l.empty()) lines.push_back(l); }
  vector<u32> ids; { ifstream f(argv[2]); u64 x; while (f >> x) ids.push_back(x); }
  struct P { int n; vector<int> d; string src; };
  vector<P> pool; { ifstream f(argv[3]); string l; while (getline(f, l)) { stringstream ss(l); string a, b, c; getline(ss, a, '\t'); getline(ss, b, '\t'); getline(ss, c, '\t'); P p; p.n = atoi(a.c_str()); p.src = c;
      stringstream rs(b); string row; while (getline(rs, row, '|')) { stringstream cs(row); string v; while (getline(cs, v, '.')) p.d.push_back(atoi(v.c_str())); } pool.push_back(p); } }
  int nm = argc > 4 ? atoi(argv[4]) : 1000; int off = argc > 5 ? atoi(argv[5]) : 0; mt19937_64 rng(12345); shuffle(ids.begin(), ids.end(), rng);
  double t0 = cpuMs(); u64 calls = 0; int found = 0;
  for (int i = off; i < off + nm; i++) {
    TM m; parseTM(lines[ids[i]], m); TM mm = m; for (int k = 0; k < 12; k++) mm.d[k] = -m.d[k];
    bool ok = false; int by = -1, bymir = 0;
    for (size_t pi = 0; pi < pool.size() && !ok; pi++) for (int mir = 0; mir < 2 && !ok; mir++) { calls++; if (verify(mir ? mm : m, pool[pi].d.data(), pool[pi].n)) { ok = true; by = pi; bymir = mir; } }
    if (ok) { found++; printf("id %u proved by pool %d (%s) mir=%d\n", ids[i], by, pool[by].src.c_str(), bymir); }
  }
  double dt = cpuMs() - t0; printf("machines %d found %d calls %llu cpu %.1fs  %.2f us/call\n", nm, found, (unsigned long long)calls, dt / 1e3, dt * 1e3 / calls);
}
