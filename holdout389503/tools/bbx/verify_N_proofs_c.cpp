// verify_N_proofs_c.cpp -- independent C++ replay of the cycler / translated-cycler proofs written by d2 (session 5).
// Same criterion as verify_N_proofs.py, but fast enough to replay 1e9..2e9-step proofs:
//   simulate t1 steps naively -> snapshot C1, state s1, head p1; simulate t2-t1 more steps tracking the head range [m,M];
//   require state == s1, head == p1 + shift, and
//     shift>0: C1[x] == C2[x+shift] for every x >= m ;  shift<0: for every x <= M ;  shift==0: C1 == C2 (whole tape);
//   then run 3 more detected periods without reaching an undefined transition.
// No tricks (no batching, no lanes, no cmov table): a plain interpreter, so it shares no code with d2 / direct2.h.
// usage: verify_N_proofs_c LIST RESULTS.tsv [IDS_FILE] [part nparts]   -> prints one line per id:  id  OK|FAIL|OOB  detail
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>
#include <map>
#include <fstream>
#include <sstream>
#include <algorithm>
using namespace std;
typedef uint64_t u64; typedef int64_t i64;
static const i64 CAP = 1LL << 28, OFF = CAP / 2;

struct Rule { int w, d, ns; bool def; };
static bool parse(const string& t, Rule R[2][6]) {
  int s = 0; size_t i = 0;
  for (s = 0; s < 2; s++) {
    if (s == 1) { if (i >= t.size() || t[i] != '_') return false; i++; }
    for (int a = 0; a < 6; a++, i += 3) {
      if (i + 3 > t.size()) return false;
      if (t[i] == '-') { R[s][a] = {0, 0, 0, false}; continue; }
      R[s][a] = {t[i] - '0', t[i + 1] == 'R' ? 1 : -1, t[i + 2] - 'A', true};
    }
  }
  return true;
}

int main(int argc, char** argv) {
  if (argc < 3) { fprintf(stderr, "usage\n"); return 2; }
  vector<string> M; { ifstream f(argv[1]); string l; while (getline(f, l)) M.push_back(l); }
  map<u64, string> res;   // id -> info for N rows
  { ifstream f(argv[2]); string l; while (getline(f, l)) { if (l.empty() || l.back() != '$') continue;
      vector<string> x; string c; stringstream ss(l); while (getline(ss, c, '\t')) x.push_back(c);
      if (x.size() >= 5 && x[1] == "N") res[strtoull(x[0].c_str(), 0, 10)] = x[4]; } }
  vector<u64> ids;
  if (argc >= 4 && string(argv[3]) != "-") { ifstream f(argv[3]); u64 v; while (f >> v) ids.push_back(v); }
  else for (auto& kv : res) ids.push_back(kv.first);
  int part = argc >= 6 ? atoi(argv[4]) : 0, np = argc >= 6 ? atoi(argv[5]) : 1;
  vector<uint8_t> tape(CAP);
  for (size_t q = 0; q < ids.size(); q++) {
    if ((int)(q % np) != part) continue;
    u64 id = ids[q]; auto it = res.find(id); if (it == res.end()) { printf("%llu\tFAIL\tno N row\n", (unsigned long long)id); continue; }
    map<string, string> kv; { stringstream ss(it->second); string t; while (ss >> t) { size_t e = t.find('='); if (e != string::npos) kv[t.substr(0, e)] = t.substr(e + 1); } }
    i64 P = atoll(kv["period"].c_str()), D = atoll(kv["shift"].c_str()); u64 t1 = strtoull(kv["t1"].c_str(), 0, 10), t2 = strtoull(kv["t2"].c_str(), 0, 10);
    Rule R[2][6]; if (!parse(M[id], R)) { printf("%llu\tFAIL\tparse\n", (unsigned long long)id); continue; }
    fill(tape.begin(), tape.end(), 0);
    int s = 0; i64 p = OFF, lo = OFF, hi = OFF; bool ok = true, oob = false; const char* why = "";
    auto run = [&](u64 n, i64& mn, i64& mx) -> bool {
      for (u64 k = 0; k < n; k++) {
        const Rule& r = R[s][tape[p]];
        if (!r.def) return false;
        tape[p] = r.w; p += r.d; s = r.ns;
        if (p < mn) mn = p; if (p > mx) mx = p;
        if (p < 64 || p >= CAP - 64) { oob = true; return false; }
      }
      return true;
    };
    ok = run(t1, lo, hi);
    if (!ok) why = oob ? "oob@t1" : "halt@t1";
    int s1 = s; i64 p1 = p; i64 lo1 = lo, hi1 = hi;
    vector<uint8_t> C1;
    if (ok) C1.assign(tape.begin() + lo1, tape.begin() + hi1 + 1);
    i64 m = p, Mx = p;
    if (ok) { i64 a = lo, b = hi; ok = run(t2 - t1, m, Mx); (void)a; (void)b; if (!ok) why = oob ? "oob@t2" : "halt@t1..t2"; }
    if (ok && !(s == s1 && p - p1 == D)) { ok = false; why = "state/head mismatch"; }
    if (ok) {
      // tape snapshot t2 is live in `tape`; widen the examined window to everything ever touched
      i64 L = min(lo, m), H = max(hi, Mx);   // cells touched anywhere (lo/hi were updated by run via mn/mx for t1..t2? no: m/Mx only) -> recompute from m/Mx and lo1/hi1
      auto c1 = [&](i64 x) -> int { return (x >= lo1 && x <= hi1) ? C1[x - lo1] : 0; };
      auto c2 = [&](i64 x) -> int { return (x >= 0 && x < CAP) ? tape[x] : 0; };
      i64 lo2 = min(lo1, m), hi2 = max(hi1, Mx);
      (void)L; (void)H;
      if (D > 0) { for (i64 x = m; x <= max(hi1, hi2 - D) && ok; x++) if (c1(x) != c2(x + D)) { ok = false; why = "tape mismatch (D>0)"; } }
      else if (D < 0) { for (i64 x = min(lo1, lo2 - D); x <= Mx && ok; x++) if (c1(x) != c2(x + D)) { ok = false; why = "tape mismatch (D<0)"; } }
      else { for (i64 x = lo2; x <= hi2 && ok; x++) if (c1(x) != c2(x)) { ok = false; why = "tape mismatch (D=0)"; } }
    }
    if (ok) { i64 a = p, b = p; ok = run(3 * (u64)P, a, b); if (!ok) why = oob ? "oob@+3P" : "halt@+3P"; }
    printf("%llu\t%s\t%s type=%s period=%lld shift=%lld t1=%llu t2=%llu\n", (unsigned long long)id, ok ? "OK" : (oob ? "OOB" : "FAIL"), ok ? "" : why,
           kv["type"].c_str(), (long long)P, (long long)D, (unsigned long long)t1, (unsigned long long)t2);
    fflush(stdout);
  }
  return 0;
}
