// common.h -- shared types for the bbx accelerator suite (2-state, 6-symbol Turing machines)
#pragma once
#include <bits/stdc++.h>
#include <signal.h>
#include <time.h>
using namespace std;
typedef uint64_t u64; typedef unsigned __int128 u128; typedef uint32_t u32; typedef uint8_t u8;
typedef int8_t i8; typedef int64_t i64;
static const int NS = 2, NA = 6;

// transition table: index s*6+a.  n<0 => undefined (halt).  d=+1 right, -1 left.
struct TM {
  i8 w[12], d[12], n[12];
  int nundef = 0;
  string text;
};

static bool parseTM(const string& line, TM& m) {
  if (line.size() != 37 || line[18] != '_') return false;
  m.text = line; m.nundef = 0;
  for (int s = 0; s < NS; s++)
    for (int a = 0; a < NA; a++) {
      const char* p = line.c_str() + s * 19 + a * 3;
      int i = s * 6 + a;
      if (p[0] == '-') { m.w[i] = 0; m.d[i] = 1; m.n[i] = -1; m.nundef++; }
      else { m.w[i] = p[0] - '0'; m.d[i] = (p[1] == 'R') ? 1 : -1; m.n[i] = p[2] - 'A'; }
    }
  return true;
}

static string u128s(u128 v) {
  if (v == 0) return "0";
  string s; while (v) { s += char('0' + (int)(v % 10)); v /= 10; }
  reverse(s.begin(), s.end()); return s;
}

struct Args {
  map<string, string> kv;
  void parse(int argc, char** argv, int from) {
    for (int i = from; i < argc; i++) {
      string a = argv[i];
      if (a.rfind("--", 0) == 0) a = a.substr(2);
      size_t e = a.find('=');
      if (e == string::npos) kv[a] = "1"; else kv[a.substr(0, e)] = a.substr(e + 1);
    }
  }
  string s(const string& k, const string& d = "") const { auto it = kv.find(k); return it == kv.end() ? d : it->second; }
  // numeric with scientific suffixes: 1e6, 2^20, 10M
  double dbl(const string& k, double d) const {
    auto it = kv.find(k); if (it == kv.end()) return d;
    const string& v = it->second; size_t c = v.find('^');
    if (c != string::npos) return pow(atof(v.substr(0, c).c_str()), atof(v.substr(c + 1).c_str()));
    return atof(v.c_str());
  }
  u64 u(const string& k, u64 d) const { return (u64)dbl(k, (double)d); }
  int i(const string& k, int d) const { return (int)dbl(k, d); }
};

struct Res {
  char st = 'U';          // H = halted (reached undefined transition), N = proved non-halting, U = undecided
  u128 steps = 0; bool ovf = false; double lg = 0; // exact steps (if !ovf) / log2 approx
  string info;
};

static double g_t0 = 0;
static double cpuMs() { timespec ts; clock_gettime(CLOCK_THREAD_CPUTIME_ID, &ts); return ts.tv_sec * 1e3 + ts.tv_nsec / 1e6; }
static double elapsedMs();
static volatile sig_atomic_t g_stop = 0;
static void onsig(int) { g_stop = 1; }

typedef Res (*Engine)(const TM&, const Args&);

static double elapsedMs() { return cpuMs() - g_t0; }
