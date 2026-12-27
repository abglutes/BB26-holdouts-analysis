// verify_tcyc -- independent checker for (translated) cycle certificates:  t1  t2  D.
// usage: verify_tcyc LIST RESULTS.tsv [--b=8] [--part=p --nparts=n]   (reads N rows: id N steps it "type=.. t1= t2= D= ..")
// output: id  OK|FAIL  detail
// Claim checked: with h(t) the head cell at step t, the state at t2 equals the state at t1, h(t2)-h(t1)=D, and the tape
// relative to the head agrees at t1 and t2 on every cell the machine can reach again from then on:
//   D>0: all cells right of the head, and left of it as far as the head went during [t1,t2];
//   D<0: mirrored;      D=0: the whole tape.
// By induction the run from t2 repeats the run from t1 shifted by D, for ever; so the machine never halts.
// Shares no code with the finder (own parser, own block simulator with its own block size, no offset, no shortcuts
// other than memoised blocks and whole-run crossing; excursion tracked to the exact cell).
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>
typedef __int128 I; typedef unsigned __int128 U;

static int B = 8;
struct Rule { int write, move, next; bool def; };
struct Machine { Rule r[2][6]; };
static bool load(const std::string& s, Machine& m) {
  std::stringstream ss(s); std::string half; int st = 0;
  while (std::getline(ss, half, '_')) {
    if (st > 1 || half.size() != 18) return false;
    for (int a = 0; a < 6; ++a) {
      std::string t = half.substr(3 * a, 3); Rule& r = m.r[st][a];
      if (t == "---") { r = {0, 0, 0, false}; continue; }
      if (t[0] < '0' || t[0] > '5' || (t[1] != 'L' && t[1] != 'R') || (t[2] != 'A' && t[2] != 'B')) return false;
      r = {t[0] - '0', t[1] == 'R' ? 1 : -1, t[2] - 'A', true};
    }
    ++st;
  }
  return st == 2;
}
struct Block { std::string c; };                  // B cells, left to right, characters 0..5
struct Run { std::string c; U n; };
struct Out { std::string c; int dir, state; uint64_t steps; int lo, hi; bool stuck; };
struct Sim {
  const Machine& m;
  std::vector<Run> half[2];                       // 0 = left of the head, 1 = right; back() is nearest
  std::string cur; int off = 0; bool inside = true;  // current block while the head is inside it
  int state = 0, heading = 1;                     // heading = side the head is about to enter when !inside
  U time = 0; I head = 0, lo = 0, hi = 0;
  std::unordered_map<uint64_t, Out> memo;
  explicit Sim(const Machine& m_) : m(m_), cur(B, 0) {}
  void see() { if (head < lo) lo = head; if (head > hi) hi = head; }
  void put(int side, const std::string& c, U n) {
    bool blank = c.find_first_not_of('\0') == std::string::npos;
    auto& v = half[side];
    if (!v.empty() && v.back().c == c) v.back().n += n; else if (!(v.empty() && blank)) v.push_back({c, n});
  }
  std::string take() {                            // one block from the side we are heading to
    auto& v = half[heading];
    if (v.empty()) return std::string(B, 0);
    std::string c = v.back().c; if (--v.back().n == 0) v.pop_back(); return c;
  }
  void enter() { cur = take(); off = heading ? 0 : B - 1; inside = true; }
  void leave(int dir) { put(1 - dir, cur, 1); heading = dir; inside = false; }
  // single steps inside the current block until it is left or `limit` is reached
  bool micro(U limit) {
    while (time < limit) {
      const Rule& r = m.r[state][(int)cur[off]];
      if (!r.def) return false;
      cur[off] = (char)r.write; state = r.next; off += r.move; head += r.move; ++time; see();
      if (off < 0 || off >= B) { leave(off < 0 ? 0 : 1); return true; }
    }
    return true;
  }
  const Out& block(int st, int dir, const std::string& c) {
    uint64_t key = 0; for (char ch : c) key = key * 6 + (uint64_t)ch; key = key * 4 + (uint64_t)(st * 2 + dir);
    auto it = memo.find(key); if (it != memo.end()) return it->second;
    Out o; o.c = c; int p = dir ? 0 : B - 1, p0 = p; o.lo = o.hi = 0; o.steps = 0; o.stuck = false; int s = st;
    while (p >= 0 && p < B) {
      const Rule& r = m.r[s][(int)o.c[p]];
      if (!r.def || o.steps > 50000000ULL) { o.stuck = true; break; }
      o.c[p] = (char)r.write; s = r.next; p += r.move; ++o.steps;
      o.lo = std::min(o.lo, p - p0); o.hi = std::max(o.hi, p - p0);
    }
    o.dir = p < 0 ? 0 : 1; o.state = s;
    if (memo.size() > 4000000) memo.clear();
    return memo.emplace(key, o).first->second;
  }
  // advance to exactly `target` steps and leave the head inside a block; false if the machine halts first
  bool to(U target) {
    if (inside && !micro(target)) return false;
    while (time < target) {
      auto& v = half[heading];
      std::string c = v.empty() ? std::string(B, 0) : v.back().c;
      const Out o = block(state, heading, c);
      if (!o.stuck && o.dir == heading && o.state == state) {          // cross a whole run at once
        U fit = (target - time) / o.steps;
        U n = v.empty() ? fit : std::min(fit, v.back().n);
        if (n) {
          if (!v.empty()) { v.back().n -= n; if (!v.back().n) v.pop_back(); }
          put(1 - heading, o.c, n);
          I d = heading ? 1 : -1;
          I first = head, last = head + d * (I)B * (I)(n - 1);
          lo = std::min(lo, std::min(first, last) + o.lo); hi = std::max(hi, std::max(first, last) + o.hi);
          head += d * (I)B * (I)n; time += n * (U)o.steps; see();
          continue;
        }
      } else if (!o.stuck && time + o.steps <= target) {
        take(); cur = o.c;
        lo = std::min(lo, head + o.lo); hi = std::max(hi, head + o.hi);
        head += o.dir == heading ? (heading ? B : -B) : (heading ? -1 : 1);
        time += o.steps; state = o.state; leave(o.dir); see();
        continue;
      }
      enter(); if (!micro(target)) return false;                        // partial block
    }
    if (!inside) enter();
    return true;
  }
};
// one half-tape as seen from the head: a literal prefix, then runs outward
struct View { std::string lit; std::vector<Run> runs; int side; };  // runs.back() nearest
static View view(const Sim& s, int side) {
  View v; v.side = side; v.runs = s.half[side];
  if (side) v.lit = s.cur.substr(s.off);                             // includes the head cell
  else { v.lit = s.cur.substr(0, s.off); std::reverse(v.lit.begin(), v.lit.end()); }
  return v;
}
struct Cursor {
  const View& v; size_t lp = 0; size_t i; U left = 0; int ph = 0;
  explicit Cursor(const View& v_) : v(v_), i(v_.runs.size()) { if (i) left = v.runs[i - 1].n; }
  bool literal() const { return lp < v.lit.size(); }
  bool blank() const { return !literal() && i == 0; }
  int get() const {
    if (literal()) return v.lit[lp];
    if (i == 0) return 0;
    const std::string& c = v.runs[i - 1].c; return c[v.side ? ph : B - 1 - ph];
  }
  void step() {
    if (literal()) { ++lp; return; }
    if (i == 0) return;
    if (++ph == B) { ph = 0; if (--left == 0) { if (--i) left = v.runs[i - 1].n; } }
  }
};
static const U ALL = ~(U)0;
static bool agree(const View& a, const View& b, U cells) {
  Cursor x(a), y(b); U done = 0; uint64_t work = 0;
  while (done < cells) {
    if (x.blank() && y.blank()) return true;
    if (!x.literal() && !y.literal() && x.i && y.i && x.ph == 0 && y.ph == 0 && a.runs[x.i - 1].c == b.runs[y.i - 1].c) {
      U n = std::min(x.left, y.left); if (cells != ALL) n = std::min(n, (cells - done) / B);
      if (n) {
        done += n * B; x.left -= n; y.left -= n;
        if (!x.left && --x.i) x.left = a.runs[x.i - 1].n;
        if (!y.left && --y.i) y.left = b.runs[y.i - 1].n;
        continue;
      }
    }
    if (x.get() != y.get()) return false;
    x.step(); y.step(); ++done;
    if (++work > 2000000000ULL) return false;
  }
  return true;
}
static U num(const std::string& s) { U v = 0; for (char c : s) if (c >= '0' && c <= '9') v = v * 10 + (c - '0'); return v; }

int main(int argc, char** argv) {
  if (argc < 3) { fprintf(stderr, "usage: verify_tcyc LIST RESULTS [--b=8] [--part=p --nparts=n]\n"); return 2; }
  int part = 0, nparts = 1;
  for (int i = 3; i < argc; ++i) {
    if (!strncmp(argv[i], "--b=", 4)) B = atoi(argv[i] + 4);
    if (!strncmp(argv[i], "--part=", 7)) part = atoi(argv[i] + 7);
    if (!strncmp(argv[i], "--nparts=", 9)) nparts = atoi(argv[i] + 9);
  }
  std::vector<std::string> list; { std::ifstream f(argv[1]); std::string l; while (std::getline(f, l)) if (!l.empty()) list.push_back(l); }
  std::ifstream f(argv[2]); std::string line; long k = 0, ok = 0, bad = 0;
  while (std::getline(f, line)) {
    std::vector<std::string> x; { std::stringstream ss(line); std::string c; while (std::getline(ss, c, '\t')) x.push_back(c); }
    if (x.size() < 5 || x[1] != "N") continue;
    if ((k++ % nparts) != part) continue;
    size_t id = (size_t)num(x[0]);
    std::map<std::string, std::string> kv; { std::stringstream ss(x[4]); std::string t; while (ss >> t) { size_t e = t.find('='); if (e != std::string::npos) kv[t.substr(0, e)] = t.substr(e + 1); } }
    const char* why = nullptr; Machine m;
    U t1 = 0, t2 = 0; I D = 0;
    if (id >= list.size() || !load(list[id], m)) why = "bad machine";
    else if (!kv.count("t1") || !kv.count("t2") || !kv.count("D")) why = "no certificate";
    else {
      t1 = num(kv["t1"]); t2 = num(kv["t2"]); D = (I)num(kv["D"]); if (kv["D"][0] == '-') D = -D;
      if (t2 <= t1) why = "t2<=t1";
    }
    if (!why) {
      Sim s(m);
      if (!s.to(t1)) why = "halts before t1";
      else {
        View l1 = view(s, 0), r1 = view(s, 1); int st1 = s.state; I h1 = s.head; s.lo = s.hi = s.head;
        if (!s.to(t2)) why = "halts before t2";
        else if (s.state != st1) why = "state differs";
        else if (s.head - h1 != D) why = "shift differs";
        else {
          View l2 = view(s, 0), r2 = view(s, 1);
          bool left = D > 0 ? agree(l1, l2, (U)(h1 - s.lo)) : agree(l1, l2, ALL);
          // the right view starts at the head cell, hence +1 when only the visited part must agree
          bool right = D < 0 ? agree(r1, r2, (U)(s.hi - h1) + 1) : agree(r1, r2, ALL);
          if (!left) why = "left tape differs"; else if (!right) why = "right tape differs";
        }
      }
    }
    if (why) { ++bad; printf("%zu\tFAIL\t%s\n", id, why); } else { ++ok; printf("%zu\tOK\t%s t1=%s t2=%s D=%s b=%d\n", id, kv["type"].c_str(), kv["t1"].c_str(), kv["t2"].c_str(), kv["D"].c_str(), B); }
    fflush(stdout);
  }
  fprintf(stderr, "verify_tcyc: %ld OK, %ld FAIL\n", ok, bad);
  return bad ? 1 : 0;
}
