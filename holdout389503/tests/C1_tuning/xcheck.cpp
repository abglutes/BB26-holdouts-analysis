#include "farcore.h"
#include "cfarlib.h"
int main(int argc, char** argv) {
  vector<string> lines; { ifstream f(argv[1]); string l; while (getline(f, l)) if (!l.empty()) lines.push_back(l); }
  vector<u32> ids; { ifstream f(argv[2]); u64 x; while (f >> x) ids.push_back(x); }
  vector<Dfa> pool; { ifstream f(argv[3]); string l; while (getline(f, l)) { stringstream ss(l); string a, b; getline(ss, a, '\t'); getline(ss, b, '\t'); Dfa p; p.n = atoi(a.c_str());
      stringstream rs(b); string row; while (getline(rs, row, '|')) { stringstream cs(row); string v; while (getline(cs, v, '.')) p.delta.push_back(atoi(v.c_str())); } p.finish(); pool.push_back(p); } }
  int idp[6] = {0, 1, 2, 3, 4, 5};
  mt19937_64 rng(99); long bad = 0, pos = 0, tot = 0; double tOld = 0, tNew = 0;
  auto test = [&](const string& ml, const Dfa& D, int mir) {
    TM m; parseTM(ml, m); TM mm = m; for (int k = 0; k < 12; k++) mm.d[k] = -m.d[k];
    double t0 = cpuMs(); bool a = verify(mir ? mm : m, D.delta.data(), D.n); double t1 = cpuMs(); bool b = kverifyAny(D, makeFrame(m, mir, idp)); double t2 = cpuMs();
    tOld += t1 - t0; tNew += t2 - t1; tot++; pos += a; if (a != b) { bad++; if (bad < 5) printf("MISMATCH old=%d new=%d machine %s n=%d mir=%d\n", a, b, ml.c_str(), D.n, mir); } };
  for (int i = 0; i < 150000; i++) test(lines[ids[rng() % ids.size()]], pool[rng() % pool.size()], rng() & 1);
  // known positives from the proxy run: file lines "id\tms\tpool:mir:n pool:mir:n ..."
  { ifstream f(argv[4]); string l; int cnt = 0; while (getline(f, l) && cnt < 3000) { stringstream ss(l); string id, ms, hs; getline(ss, id, '\t'); getline(ss, ms, '\t'); getline(ss, hs, '\t'); stringstream hh(hs); string h;
      while (hh >> h && cnt < 3000) { int a, b, c; sscanf(h.c_str(), "%d:%d:%d", &a, &b, &c); test(lines[atoi(id.c_str())], pool[a], b); cnt++; } } }
  printf("tests %ld positives %ld mismatches %ld   old %.1f us/call  new %.1f us/call\n", tot, pos, bad, tOld * 1e3 / tot, tNew * 1e3 / tot);
}
