// d2pre -- exact preperiod / minimal period of proven (translated) cyclers.  Usage:
//   d2pre --list=F --in=RESULTS.tsv --out=OUT.tsv      (reads N rows of a d2 results file; restartable: ids already in OUT are skipped)
// For each N row (info: type= period= shift= t1= t2=):
//   1. replay to t1 (the certified cycle state), then find the minimal period P' (divisors of period; k=P/P' must divide shift) whose one-period
//      relation holds at t1:  same state, head moved by D'=shift/k, and  C(t1+P')[x+D'] == C(t1)[x]  for all x >= m (D'>0) / x <= M (D'<0) / all x (D'=0),
//      with m,M the EXACT min/max head position over [t1, t1+P'].  (same soundness argument as the sweep's proof, with the exact excursion)
//   2. preperiod = smallest t0 <= t1 for which that relation holds (it is monotone in t0 because once the cycle is running it keeps running);
//      found by bisection with incremental re-simulation.
// Output: id type period_min shift_min preperiod t_detect(t2) period_detected excursion_width verified $
#include "common.h"
struct Sim {
  vector<u8> t; i64 org = 0, pos = 0; int s = 0; u64 steps = 0; i64 mn = 0, mx = 0;
};
static TM M_;
static void grow(Sim& S) { size_t n = S.t.size(); vector<u8> nt(n * 2, 0); size_t off = n / 2; memcpy(nt.data() + off, S.t.data(), n); S.t.swap(nt); S.pos += off; S.org += off; }
static bool adv(Sim& S, u64 n) {
  const i8 *w = M_.w, *d = M_.d, *nx = M_.n; u8* p; i64 pos = S.pos; int s = S.s;
  while (n) {
    if (pos < 64 || pos + 64 >= (i64)S.t.size()) { S.pos = pos; grow(S); pos = S.pos; }
    u64 room = min<u64>(n, (u64)min<i64>(pos - 32, (i64)S.t.size() - pos - 32)); if (room == 0) room = 1;
    p = S.t.data(); i64 mn = pos, mx = pos;
    for (u64 k = 0; k < room; k++) {
      int i = s * 6 + p[pos]; if (nx[i] < 0) { S.pos = pos; S.s = s; return false; }
      p[pos] = w[i]; pos += d[i]; s = nx[i]; if (pos < mn) mn = pos; if (pos > mx) mx = pos;
    }
    S.mn = min(S.mn, mn - S.org); S.mx = max(S.mx, mx - S.org); S.steps += room; n -= room;
  }
  S.pos = pos; S.s = s; return true;
}
static void ext_(const Sim& S, i64& lo, i64& hi) {
  i64 a = 0, b = (i64)S.t.size() - 1; while (a <= b && !S.t[a]) a++; while (b >= a && !S.t[b]) b--;
  if (a > b) { lo = 1; hi = 0; } else { lo = a - S.org; hi = b - S.org; }
}
static inline u8 cell(const Sim& S, i64 x) { i64 i = x + S.org; return (i >= 0 && i < (i64)S.t.size()) ? S.t[i] : 0; }
// relation between A (time tA) and B (= A advanced by P', with exact head range tracked in B.mn/B.mx relative to abs coords)
static bool rel(const Sim& A, const Sim& B, i64 D, i64 mn, i64 mx) {
  if (A.s != B.s || (B.pos - B.org) - (A.pos - A.org) != D) return false;
  i64 al, ah, bl, bh; ext_(A, al, ah); ext_(B, bl, bh); i64 lo, hi;
  if (D > 0) { lo = mn; hi = max(ah, bh - D); }
  else if (D < 0) { lo = min(al, bl - D); hi = mx; }
  else { lo = min(al, bl); hi = max(ah, bh); }
  for (i64 x = lo; x <= hi; x++) if (cell(A, x) != cell(B, x + D)) return false;
  return true;
}
// does the one-period relation hold at the state A for period P, shift D ?   (A is not modified)
static bool holds(const Sim& A, u64 P, i64 D, i64* width = nullptr) {
  Sim B = A; B.mn = B.mx = B.pos - B.org; if (!adv(B, P)) return false;
  bool ok = rel(A, B, D, B.mn, B.mx); if (ok && width) *width = B.mx - B.mn + 1; return ok;
}
int main(int argc, char** argv) {
  Args A; A.parse(argc, argv, 1);
  vector<string> lines; { ifstream f(A.s("list")); string l; while (getline(f, l)) { if (!l.empty() && l.back() == '\r') l.pop_back(); if (!l.empty()) lines.push_back(l); } }
  unordered_set<u32> done; { ifstream f(A.s("out")); string l; while (getline(f, l)) if (!l.empty() && l.back() == '$') done.insert((u32)atoll(l.c_str())); }
  FILE* fo = fopen(A.s("out").c_str(), "a"); ifstream fi(A.s("in")); string l; u64 nd = 0;
  while (getline(fi, l)) {
    if (l.empty() || l.back() != '$') continue; vector<string> x; { stringstream ss(l); string c; while (getline(ss, c, '\t')) x.push_back(c); }
    if (x.size() < 5 || x[1] != "N") continue; u32 id = atoll(x[0].c_str()); if (done.count(id)) continue;
    map<string, string> kv; { stringstream ss(x[4]); string c; while (ss >> c) { size_t e = c.find('='); if (e != string::npos) kv[c.substr(0, e)] = c.substr(e + 1); } }
    u64 P = atoll(kv["period"].c_str()), t1 = atoll(kv["t1"].c_str()), t2 = atoll(kv["t2"].c_str()); i64 D = atoll(kv["shift"].c_str());
    TM m; if (!parseTM(lines[id], m)) continue; M_ = m;
    Sim S; S.t.assign(1 << 12, 0); S.pos = S.t.size() / 2; S.org = 0; S.mn = S.mx = 0;
    // minimal period: replay to t1, test divisors ascending
    Sim base = S; bool ok = adv(base, t1); u64 Pm = P; i64 Dm = D, width = 0; bool ver = false;
    if (ok) {
      vector<u64> divs; for (u64 q = 1; q * q <= P; q++) if (P % q == 0) { divs.push_back(q); if (q != P / q) divs.push_back(P / q); } sort(divs.begin(), divs.end());
      for (u64 q : divs) { u64 k = P / q; if (D % (i64)k != 0) continue; if (holds(base, q, D / (i64)k, &width)) { Pm = q; Dm = D / (i64)k; ver = true; break; } }
      if (ver) { // preperiod bisection over t0 in [0,t1]
        u64 pre; Sim b0 = S; b0.steps = 0;
        if (holds(b0, Pm, Dm)) pre = 0;
        else {
          u64 fail = 0, hi = t1; Sim bs = b0; // bs = state at time `fail`
          while (hi - fail > 1) {
            u64 mid = fail + (hi - fail) / 2; Sim cur = bs; adv(cur, mid - fail);
            if (holds(cur, Pm, Dm)) hi = mid; else { fail = mid; bs = cur; }
          }
          pre = hi;
        }
        fprintf(fo, "%u\t%s\t%llu\t%lld\t%llu\t%llu\t%llu\t%lld\t1\t$\n", id, kv["type"].c_str(), (unsigned long long)Pm, (long long)Dm, (unsigned long long)pre, (unsigned long long)t2, (unsigned long long)P, (long long)width);
      } else fprintf(fo, "%u\t%s\t%llu\t%lld\t-1\t%llu\t%llu\t0\t0\t$\n", id, kv["type"].c_str(), (unsigned long long)P, (long long)D, (unsigned long long)t2, (unsigned long long)P);
    } else fprintf(fo, "%u\t%s\t%llu\t%lld\t-1\t%llu\t%llu\t0\t0\t$\n", id, kv["type"].c_str(), (unsigned long long)P, (long long)D, (unsigned long long)t2, (unsigned long long)P);
    fflush(fo); nd++;
  }
  fclose(fo); fprintf(stderr, "d2pre: processed %llu\n", (unsigned long long)nd); return 0;
}
