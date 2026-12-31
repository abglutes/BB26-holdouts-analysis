// rulex.cpp -- inductive rule prover with exact big / formula exponents and wider rules (session 15).
// Successor of rulep2.cpp. New relative to it:
//   * exponents are exact: int64 -> GMP -> formula form (num.h); no 2^50 cap
//   * GROUP symbols: a repeated group of runs G = (b1^e1 .. bp^ep) is folded to G^n and, when the head crosses a copy
//     and leaves it in the same state and direction, the whole G^n is swept in one step
//   * residue-class rule variables  e = mn + step*x
//   * geometric rules  e -> m*e + b  (applied K times in closed form, K limited by additive counters)
// Every N / H carries a certificate re-checked by verify_rulex.py (shares no code with this file).
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <string>
#include <vector>
#include <unordered_map>
#include <algorithm>
#include <chrono>
#include <map>
#include "num.h"
using std::vector; using std::string;
typedef long long ll;

static const int NV = 14;
struct Lin {
    ll c; ll a[NV];
    static Lin K(ll v) { Lin l; l.c = v; memset(l.a, 0, sizeof l.a); return l; }
};
static const ll CAP = 1LL << 50;           // symbolic constants / coefficients only
static const uint32_t GBASE = 3000000000u; // symbol ids >= GBASE are groups (6^12 < GBASE)

struct Opt {
    vector<std::pair<int,int>> ks = {{4,0}, {2,0}};
    int front = 1;
    ll ops = 100000;
    ll work = 1500000;
    int maxblocks = 150;
    int gen = 3;
    int hist = 4;
    int lags = 1;
    int maxrules = 400;
    int fold = 16;         // longest group period in runs (0 = no groups)
    int foldmin = 2;
    int geo = 1;           // geometric rules
    int res = 1;           // residue-class variables (max step = res_max)
    int resmax = 64;
    double tms = 30000;
    int maxshapes = 100000;
    int nest = 0;          // groups may contain groups, up to this depth
    int modes = 3;         // closure parameterisations tried
    int cps = 0;           // closed-set prover: 0 off, else the op number at which it is first tried (and every x4)
    int cpsm = 32;         // max members
    int cpsn = 1500;       // max proof-tree nodes per attempt
    int cpsa = 2;          // anchors passed before a new member is created
} opt;

// ---------------- machine -----------------
struct Tr { int8_t kind; int8_t d, q; uint32_t w; };   // kind 0 unknown, 1 ok, 2 halt, 3 loop, 4 gave up
struct GTr { int8_t kind; int8_t q; uint32_t w; ll e; };   // kind 1: sweeps, output w^e per copy; 2: does not sweep
struct Machine {
    int w6[12], d6[12], q6[12];
    int k; uint32_t nsym; uint32_t pw[13]; std::unordered_map<uint64_t, Tr> big_;
    vector<Tr> tab;
    typedef vector<std::pair<uint32_t, ll>> Word;          // base runs, left to right
    vector<Word> grp; vector<int> gdepth; std::map<Word, uint32_t> gidx; std::unordered_map<uint64_t, GTr> gtab;
    bool parse(const char* s) {
        for (int i = 0; i < 12; i++) {
            const char* p = s + 3 * i + (i >= 6);
            if (p[0] == '-') { q6[i] = -1; continue; }
            w6[i] = p[0] - '0'; d6[i] = p[1] == 'R'; q6[i] = p[2] - 'A';
            if (w6[i] < 0 || w6[i] > 5 || q6[i] < 0 || q6[i] > 1) return false;
        }
        return true;
    }
    void setk(int k_) {
        k = k_; pw[0] = 1; for (int i = 1; i <= k; i++) pw[i] = pw[i - 1] * 6;
        nsym = pw[k]; if (k <= 6) tab.assign((size_t)nsym * 4, Tr{0, 0, 0, 0}); else { tab.clear(); big_.clear(); }
        grp.clear(); gdepth.clear(); gidx.clear(); gtab.clear();
    }
    const Tr& get(int q, int d, uint32_t s) {
        Tr& t = k <= 6 ? tab[(size_t)s * 4 + q * 2 + d] : big_[(uint64_t)s * 4 + q * 2 + d];
        if (t.kind) return t;
        int cell[12]; uint32_t v = s; for (int i = 0; i < k; i++) { cell[i] = v % 6; v /= 6; }
        int p = d ? 0 : k - 1, st = q; ll lim = k <= 6 ? 4LL * k * nsym + 10 : 200000;
        for (ll n = 0;; n++) {
            if (n > lim) { t.kind = k <= 6 ? 3 : 4; return t; }
            int i = st * 6 + cell[p];
            if (q6[i] < 0) { t.kind = 2; return t; }
            cell[p] = w6[i]; p += d6[i] ? 1 : -1; st = q6[i];
            if (p < 0 || p >= k) break;
        }
        uint32_t w = 0; for (int i = 0; i < k; i++) w += cell[i] * pw[i];
        t.w = w; t.d = p >= k; t.q = st; t.kind = 1; return t;
    }
    uint32_t intern(const Word& w) {
        auto it = gidx.find(w); if (it != gidx.end()) return it->second;
        uint32_t id = GBASE + grp.size(); int dp = 1; for (auto& r : w) if (r.first >= GBASE) dp = std::max(dp, gdepth[r.first - GBASE] + 1);
        grp.push_back(w); gdepth.push_back(dp); gidx.emplace(w, id); return id;
    }
    // does one copy of group s, entered in state q facing d, get crossed (leave the far side in state q)?
    // append a run to a mini stack (a single copy of a group is written out as its runs)
    bool mput(Word& st, int y, uint32_t w, ll cnt) {
        if (w >= GBASE && cnt == 1) {
            const Word g = grp[w - GBASE]; int n = g.size();
            for (int i = 0; i < n; i++) { const auto& r = y == 0 ? g[i] : g[n - 1 - i]; if (!mput(st, y, r.first, r.second)) return false; }
            return true;
        }
        if (!st.empty() && st.back().first == w) st.back().second += cnt; else st.push_back({w, cnt});
        return st.back().second <= (1LL << 30) && st.size() <= 200;
    }
    GTr gget(int q, int d, uint32_t s) {
        uint64_t key = (uint64_t)s * 4 + q * 2 + d;
        auto it = gtab.find(key); if (it != gtab.end()) return it->second;
        GTr r{2, 0, 0, 0};
        const Word g = grp[s - GBASE];
        Word st[2];                                         // stacks, top = back
        if (d) for (int i = (int)g.size() - 1; i >= 0; i--) st[1].push_back(g[i]); else st[0] = g;
        int cq = q, cd = d;
        for (int n = 0; n < 3000; n++) {
            if (st[cd].empty()) {
                if (cd == d && cq == q) {
                    Word out; if (d) out = st[0]; else out.assign(st[1].rbegin(), st[1].rend());
                    if (out.size() == 1) { r = GTr{1, (int8_t)q, out[0].first, out[0].second}; }
                    else if (!out.empty() && out.size() <= 64) r = GTr{1, (int8_t)q, intern(out), 1};
                }
                break;
            }
            uint32_t sym = st[cd].back().first; int nq, nd; uint32_t w; ll we = 1; bool sweep;
            if (sym >= GBASE) {
                GTr in = gget(cq, cd, sym);
                if (in.kind != 1) {                          // take one copy of the inner group apart
                    if (--st[cd].back().second == 0) st[cd].pop_back();
                    const Word g2 = grp[sym - GBASE]; int m = g2.size(); bool ok = true;
                    for (int i = 0; i < m && ok; i++) { const auto& rr = cd == 0 ? g2[i] : g2[m - 1 - i]; ok = mput(st[cd], cd, rr.first, rr.second); }
                    if (!ok) break; else continue;
                }
                nq = cq; nd = cd; w = in.w; we = in.e; sweep = true;
            } else {
                const Tr tr = get(cq, cd, sym);
                if (tr.kind != 1) break;
                nq = tr.q; nd = tr.d; w = tr.w; sweep = nq == cq && nd == cd;
            }
            ll cnt = 1;
            if (sweep) { __int128 v = (__int128)st[cd].back().second * we; if (v > (1LL << 30)) break; cnt = (ll)v; st[cd].pop_back(); }
            else {
                if (--st[cd].back().second == 0) st[cd].pop_back();
                cq = nq; cd = nd;
            }
            if (!mput(st[1 - nd], 1 - nd, w, cnt)) break;
        }
        gtab[key] = r; return r;
    }
};

// ---------------- configurations -----------------
template <class E> struct Blk { uint32_t s; E e; };
template <class E> struct Cfg {
    int q = 0, d = 1;
    vector<Blk<E>> t[2];            // 0 = left, 1 = right; top = back
    vector<uint64_t> h[2];          // prefix hashes of symbols
    bool open[2] = {false, false};
    int low[2] = {1 << 30, 1 << 30};
    static uint64_t mix(uint64_t a, uint32_t s) { a ^= s + 0x9e3779b97f4a7c15ULL; a *= 0xbf58476d1ce4e5b9ULL; return a ^ (a >> 29); }
    void push_raw(int x, uint32_t s, const E& e) {
        h[x].push_back(mix(h[x].empty() ? 1469598103934665603ULL + x : h[x].back(), s));
        t[x].push_back({s, e});
    }
    void pop(int x) { t[x].pop_back(); h[x].pop_back(); if ((int)t[x].size() < low[x]) low[x] = t[x].size(); }
    void touch(int x) { int i = (int)t[x].size() - 1; if (i < low[x]) low[x] = i; }
    uint64_t shape() const {
        uint64_t a = h[0].empty() ? 11 : h[0].back(), b = h[1].empty() ? 13 : h[1].back();
        return (a * 0x94d049bb133111ebULL) ^ (b + q * 3 + d + (b << 17)) ^ ((uint64_t)(q * 2 + d) << 60);
    }
    int nb() const { return t[0].size() + t[1].size(); }
};

struct RB { uint32_t s; bool var; ll mn, dl, step, mult; };
struct Rule {
    int q, d; vector<RB> p[2]; bool closed[2];   // p[x][0] = top
    bool infinite, geo;
    vector<ll> ops;                             // proof trace
};

static const ll F_FOLD = 1LL << 40, F_UNFOLD = 1LL << 41;
struct Trace {
    vector<ll> v;
    void step() { if (!v.empty() && v.back() < 0) v.back()--; else v.push_back(-1); }
    void add(ll id) { v.push_back(id); }
};

enum { OK = 0, HALT, NONHALT, AMBIG, OPENREAD, FAIL };

static inline bool is_const(const Lin& l) { for (int i = 0; i < NV; i++) if (l.a[i]) return false; return true; }
static inline bool eq(const Lin& x, const Lin& y) { return !memcmp(&x, &y, sizeof x); }
static inline void addto(Num& x, const Num& y) { if (x.small() && y.small() && x.v < (1L << 60) && y.v < (1L << 60)) x.v += y.v; else x = nadd(x, y); }
static inline void addto(Lin& x, const Lin& y) { x.c += y.c; for (int i = 0; i < NV; i++) x.a[i] += y.a[i]; }
static inline bool big(const Num&) { return false; }
static inline bool big(const Lin& x) { if (x.c > CAP) return true; for (int i = 0; i < NV; i++) if (x.a[i] > CAP) return true; return false; }
static inline Num one(Num*) { return Num(1); }
static inline Lin one(Lin*) { return Lin::K(1); }
// e-1 : returns 0 if identically zero, 1 if positive everywhere, -1 ambiguous
static inline int dec(Num& e) { if (e.small()) { e.v--; return e.v ? 1 : 0; } e = nsub(e, Num(1)); return e.small() && e.v == 0 ? 0 : 1; }
static inline int dec(Lin& e) { e.c -= 1; if (e.c >= 1) return 1; if (e.c == 0 && is_const(e)) return 0; return -1; }
// constant small run length (for folding); -1 otherwise
static inline ll cst(const Num& e) { return e.small() ? e.v : -1; }
static inline ll cst(const Lin& e) { return is_const(e) ? e.c : -1; }
static inline Num fromll(ll v, Num*) { return Num(v); }
static inline Lin fromll(ll v, Lin*) { return Lin::K(v); }
static inline bool scale(Num& e, ll m) { e = nmuls(e, m); return true; }
static inline bool scale(Lin& e, ll m) { e.c *= m; for (int i = 0; i < NV; i++) e.a[i] *= m; return !big(e); }
static inline bool isone(const Num& e) { return e.small() && e.v == 1; }
static inline bool isone(const Lin& e) { return e.c == 1 && is_const(e); }

struct Ctx {
    Machine M;
    vector<Rule> rules;
    std::unordered_map<uint64_t, vector<int>> idx;
    ll work = 0;
    int divv = -1; ll divf = 1;
    std::chrono::steady_clock::time_point t0;
    bool over() const { return work > opt.work; }
    static uint64_t ikey(int q, int d, uint32_t s) { return ((uint64_t)s << 3) | (q << 1) | d; }
    bool subsumed(const Rule& r, const vector<int>& v) const {
        for (int id : v) { const Rule& o = rules[id]; bool all = true;
            for (int z = 0; z < 2 && all; z++) {
                if (o.p[z].size() > r.p[z].size() || (o.closed[z] && (!r.closed[z] || o.p[z].size() != r.p[z].size()))) { all = false; break; }
                for (size_t j = 0; j < r.p[z].size() && all; j++) {
                    const RB& b = r.p[z][j];
                    if (j >= o.p[z].size()) { if (b.dl || b.mult != 1) all = false; continue; }
                    const RB& a = o.p[z][j];
                    if (a.s != b.s || a.dl != b.dl || a.mult != b.mult) all = false;
                    else if (a.var) { ll bm = b.var ? b.step : 0; if (b.mn < a.mn || (b.mn - a.mn) % a.step || bm % a.step) all = false; }
                    else if (b.var || b.mn != a.mn) all = false;
                }
            }
            if (all) return true;
        }
        return false;
    }
    int dups = 0;
    bool add_rule(Rule&& r) {
        int x = r.d; uint32_t s = r.p[x].empty() ? 0xffffffffu : r.p[x][0].s;
        vector<int>& v = idx[ikey(r.q, r.d, s)];
        if (subsumed(r, v)) { dups++; return false; }
        v.push_back(rules.size()); rules.push_back(std::move(r)); return true;
    }
};

// push count copies of symbol w behind the head on side y
template <class E> static bool push(Cfg<E>& c, const Machine& M, int y, uint32_t w, const E& cnt) {
    if (w >= GBASE && isone(cnt)) {               // a single copy of a group is stored as its runs
        const Machine::Word& g = M.grp[w - GBASE];
        int n = g.size();
        for (int i = 0; i < n; i++) { const auto& r = y == 0 ? g[i] : g[n - 1 - i]; if (!push(c, M, y, r.first, fromll(r.second, (E*)0))) return false; }
        return true;
    }
    if (!c.t[y].empty() && c.t[y].back().s == w) { addto(c.t[y].back().e, cnt); c.touch(y); if (big(c.t[y].back().e)) return false; }
    else if (!c.t[y].empty() || w != 0 || c.open[y]) c.push_raw(y, w, cnt);
    return true;
}

// fold repeated groups at the top of side y
template <class E> static void fold(Machine& M, Cfg<E>& c, int y, Trace* tr) {
    for (;;) {
        vector<Blk<E>>& t = c.t[y]; int n = t.size(); if (n < 2) return;
        uint32_t top = t[n - 1].s; bool done = false;
        if (top >= GBASE && !opt.nest) return;
        // (a) the top p runs are one more copy of the group below them
        for (int p = 2; p <= opt.fold && p < n && !done; p++) {
            const Blk<E>& b = t[n - p - 1]; if (b.s < GBASE) continue;
            const Machine::Word& g = M.grp[b.s - GBASE]; if ((int)g.size() != p) break;
            bool same = true;
            for (int i = 0; i < p && same; i++) { const auto& r = y == 0 ? g[i] : g[p - 1 - i]; const Blk<E>& a = t[n - p + i]; same = a.s == r.first && cst(a.e) == r.second; }
            if (!same) break;
            uint32_t gid = b.s;
            for (int i = 0; i < p; i++) c.pop(y);
            addto(c.t[y].back().e, one((E*)0)); c.touch(y);
            if (tr) tr->add(F_FOLD + (ll)(gid - GBASE) * 4 + y * 2);
            done = true;
        }
        // (b) a new repetition: foldmin copies of p runs
        for (int p = 2; p <= opt.fold && opt.foldmin * p <= n && !done; p++) {
            if (t[n - 1 - p].s != top) continue;
            int depth = 0;
            bool same = true;
            for (int i = 0; i < p && same; i++) {
                const Blk<E>& a = t[n - 1 - i]; if (a.s >= GBASE) { if (!opt.nest) { same = false; break; } depth = std::max(depth, M.gdepth[a.s - GBASE]); }
                ll e = cst(a.e); if (e < 1 || e > (1 << 20)) { same = false; break; }
                for (int r = 1; r < opt.foldmin; r++) { const Blk<E>& o = t[n - 1 - i - r * p]; if (o.s != a.s || cst(o.e) != e) { same = false; break; } }
            }
            if (!same || depth > opt.nest) continue;
            Machine::Word g(p);
            for (int i = 0; i < p; i++) g[i] = y == 0 ? std::make_pair(t[n - p + i].s, cst(t[n - p + i].e)) : std::make_pair(t[n - 1 - i].s, cst(t[n - 1 - i].e));
            if (M.grp.size() >= 4000) return;
            uint32_t gid = M.intern(g);
            for (int i = 0; i < opt.foldmin * p; i++) c.pop(y);
            c.push_raw(y, gid, fromll(opt.foldmin, (E*)0));
            if (tr) tr->add(F_FOLD + (ll)(gid - GBASE) * 4 + y * 2 + 1);
            done = true;
        }
        if (!done) return;
    }
}

// one macro step (possibly an unfold). Records itself in tr.
template <class E> static int step(Ctx& C, Cfg<E>& c, int& badvar, Trace* tr) {
    int x = c.d; bool empty = c.t[x].empty();
    if (empty && c.open[x]) return OPENREAD | (x << 8);
    uint32_t s = empty ? 0 : c.t[x].back().s;
    int nq, nd; uint32_t w; ll we = 1; bool sweep;
    if (s >= GBASE) {
        GTr g = C.M.gget(c.q, c.d, s);
        if (g.kind == 1) { nq = c.q; nd = c.d; w = g.w; we = g.e; sweep = true; }
        else {                                     // take one copy apart
            E e = c.t[x].back().e; int r = dec(e);
            if (r < 0) { badvar = -1; if constexpr (sizeof(E) == sizeof(Lin)) { const Lin& l = *(const Lin*)&c.t[x].back().e; for (int i = 0; i < NV; i++) if (l.a[i]) { badvar = i; break; } } return AMBIG; }
            if (r == 0) c.pop(x); else { c.t[x].back().e = e; c.touch(x); }
            const Machine::Word g2 = C.M.grp[s - GBASE]; int n = g2.size();
            for (int i = 0; i < n; i++) { const auto& rr = x == 0 ? g2[i] : g2[n - 1 - i]; if (!push(c, C.M, x, rr.first, fromll(rr.second, (E*)0))) return FAIL; }
            if (tr) tr->add(F_UNFOLD + x);
            return OK;
        }
    } else {
        const Tr& t = C.M.get(c.q, c.d, s);
        if (t.kind == 2) return HALT;
        if (t.kind == 3) return NONHALT;
        if (t.kind == 4) return FAIL;
        nq = t.q; nd = t.d; w = t.w; sweep = nq == c.q && nd == c.d;
    }
    E cnt = one((E*)0);
    if (sweep) {
        if (empty) return NONHALT;
        cnt = c.t[x].back().e; c.pop(x);
        if (we != 1 && !scale(cnt, we)) return FAIL;
    } else {
        if (!empty) {
            E e = c.t[x].back().e; int r = dec(e);
            if (r < 0) { badvar = -1; if constexpr (sizeof(E) == sizeof(Lin)) { const Lin& l = *(const Lin*)&c.t[x].back().e; for (int i = 0; i < NV; i++) if (l.a[i]) { badvar = i; break; } } return AMBIG; }
            if (r == 0) c.pop(x); else { c.t[x].back().e = e; c.touch(x); }
        }
        c.q = nq; c.d = nd;
    }
    int y = 1 - nd;          // written cells go behind the head
    if (!push(c, C.M, y, w, cnt)) return FAIL;
    if (tr) tr->step();
    if (opt.fold) fold(C.M, c, y, tr);
    return OK;
}

// ---------------- rule application -----------------
// concrete: returns OK (applied), NONHALT (infinite rule), FAIL (none)
static int apply(Ctx& C, Cfg<Num>& c, int& used) {
    int x = c.d; if (c.t[x].empty()) return FAIL;
    auto it = C.idx.find(Ctx::ikey(c.q, c.d, c.t[x].back().s)); if (it == C.idx.end()) return FAIL;
    for (int id : it->second) {
        const Rule& r = C.rules[id]; bool ok = true, preserve = true, haveK = false; Num K;
        for (int z = 0; z < 2 && ok; z++) {
            int n = c.t[z].size(), m = r.p[z].size();
            if (n < m || (r.closed[z] && n != m)) { ok = false; break; }
            for (int j = 0; j < m; j++) {
                const RB& b = r.p[z][j]; const auto& a = c.t[z][n - 1 - j];
                if (a.s != b.s) { ok = false; break; }
                if (!b.var) { if (!(a.e.small() && a.e.v == b.mn)) { ok = false; break; } }
                else if (a.e.small()) { if (a.e.v < b.mn || (b.step > 1 && (a.e.v - b.mn) % b.step)) { ok = false; break; } }
                else { if (ncmp(a.e, Num(b.mn)) < 0 || (b.step > 1 && nmod(nsub(a.e, Num(b.mn)), b.step))) { ok = false; break; } }
                if (b.var && b.mult == 1 && b.dl % b.step) preserve = false;
            }
        }
        if (!ok) continue;
        used = id;
        if (r.infinite) return NONHALT;
        for (int z = 0; z < 2; z++) {
            int n = c.t[z].size(), m = r.p[z].size();
            for (int j = 0; j < m; j++) {
                const RB& b = r.p[z][j]; if (b.mult != 1 || b.dl >= 0) continue;
                const Num& e = c.t[z][n - 1 - j].e; ll g = -b.dl;
                Num k;
                if (e.small()) k = Num((e.v - b.mn) / g + 1);
                else { Num u = nsub(e, Num(b.mn)); k = nadd(ndivx(nsub(u, Num(nmod(u, g))), g), Num(1)); }
                if (!haveK || ncmp(k, K) < 0) { K = std::move(k); haveK = true; }
            }
        }
        if (!haveK || !preserve) K = Num(1);
        for (int z = 0; z < 2; z++) {
            int n = c.t[z].size(), m = r.p[z].size();
            for (int j = 0; j < m; j++) {
                const RB& b = r.p[z][j]; Num& e = c.t[z][n - 1 - j].e;
                if (b.mult != 1) {
                    Num p = npow(b.mult, K);
                    Num v = nmul(p, e);
                    if (b.dl) v = nadd(v, ndivx(nmuls(nsub(p, Num(1)), b.dl), b.mult - 1));
                    e = std::move(v);
                } else if (b.dl) {
                    if (K.small() && e.small()) { __int128 v = (__int128)e.v + (__int128)K.v * b.dl; if (v < (1L << 60) && v > -(1L << 60)) { e.v = (long)v; continue; } }
                    e = nadd(e, nmuls(K, b.dl));
                }
                if (!e.small()) C.work += e.form() ? 20 : e.b->size / 4;
            }
        }
        return OK;
    }
    return FAIL;
}
static int apply(Ctx& C, Cfg<Lin>& c, int& used) {
    int x = c.d; if (c.t[x].empty()) return FAIL;
    auto it = C.idx.find(Ctx::ikey(c.q, c.d, c.t[x].back().s)); if (it == C.idx.end()) return FAIL;
    for (int id : it->second) {
        const Rule& r = C.rules[id]; if (r.geo && !r.infinite) continue;
        bool ok = true, have = false, preserve = true; Lin K = Lin::K(0);
        Lin cand[16]; int nc = 0;
        for (int z = 0; z < 2 && ok; z++) {
            int n = c.t[z].size(), m = r.p[z].size();
            if (n < m || (c.open[z] && r.closed[z]) || (r.closed[z] && n != m)) { ok = false; break; }
            for (int j = 0; j < m; j++) {
                const RB& b = r.p[z][j]; const auto& a = c.t[z][n - 1 - j];
                if (a.s != b.s) { ok = false; break; }
                if (b.var) {
                    if (a.e.c < b.mn) { ok = false; break; }
                    if (b.step > 1) {
                        if ((a.e.c - b.mn) % b.step) { ok = false; break; }
                        for (int i = 0; i < NV; i++) if (a.e.a[i] % b.step) { ok = false; C.divv = i; C.divf = b.step / gcdl(a.e.a[i], b.step); break; }
                        if (!ok) break;
                    }
                    if (b.mult == 1 && b.dl % b.step) preserve = false;
                } else if (a.e.c != b.mn || !is_const(a.e)) { ok = false; break; }
                if (b.mult == 1 && b.dl < 0) {
                    ll g = -b.dl; Lin k = Lin::K((a.e.c - b.mn) / g + 1);
                    for (int i = 0; i < NV; i++) { if (a.e.a[i] % g) { ok = false; C.divv = i; C.divf = g / gcdl(a.e.a[i], g); break; } k.a[i] = a.e.a[i] / g; }
                    if (!ok) break;
                    if (nc < 16) cand[nc++] = k; else ok = false;
                }
            }
        }
        if (!ok) continue;
        used = id;
        if (r.infinite) return NONHALT;
        if (r.geo) continue;
        if (!preserve || !nc) { K = Lin::K(1); have = true; }
        for (int i = 0; i < nc && !have; i++) {      // componentwise minimum must exist
            bool le = true;
            for (int j = 0; j < nc && le; j++) { if (cand[i].c > cand[j].c) le = false; for (int v = 0; v < NV; v++) if (cand[i].a[v] > cand[j].a[v]) { le = false; break; } }
            if (le) { K = cand[i]; have = true; }
        }
        if (!have) continue;
        for (int z = 0; z < 2; z++) {
            int n = c.t[z].size(), m = r.p[z].size();
            for (int j = 0; j < m; j++) if (r.p[z][j].dl) {
                Lin& e = c.t[z][n - 1 - j].e; ll d = r.p[z][j].dl;
                __int128 v = (__int128)e.c + (__int128)K.c * d; if (v > CAP || v < 1) return AMBIG; e.c = (ll)v;
                for (int i = 0; i < NV; i++) { __int128 w = (__int128)e.a[i] + (__int128)K.a[i] * d; if (w > CAP || w < 0) return AMBIG; e.a[i] = (ll)w; }
            }
        }
        return OK;
    }
    return FAIL;
}

struct BlockUp { ll mult, dl; };          // proposed update of one block: e -> mult*e + dl

// Prove the local rule suggested by configuration `now` and the per-block updates `up` (flat order: left stack
// deepest first, then right stack) on the top D0 / D1 blocks.
static bool prove_rule(Ctx& C, const Cfg<Num>& now, const vector<BlockUp>& up, ll period, int D0, int D1) {
    int n0 = now.t[0].size(), n1 = now.t[1].size();
    int D[2] = {D0, D1};
    for (int gen = opt.gen; ; gen = 1 << 30) {
        vector<RB> p[2]; vector<int> var[2]; vector<Num> cur[2]; int nv = 0; bool toomany = false, geo = false;
        for (int x = 0; x < 2; x++) {
            int n = x ? n1 : n0, off = x ? n0 : 0;
            for (int j = 0; j < D[x]; j++) {
                const auto& b = now.t[x][n - 1 - j]; ll d = up[off + n - 1 - j].dl, mu = up[off + n - 1 - j].mult;
                RB r{b.s, false, 0, d, 1, mu};
                if (mu != 1) geo = true;
                int v = -1; bool big_ = !(b.e.small() && b.e.v < CAP);
                bool moves = d != 0 || mu != 1;
                if (moves || big_ || b.e.v >= gen) {
                    if (nv >= NV) { if (moves || big_) toomany = true; else r.mn = b.e.v; }
                    else { r.var = true; v = nv++; r.mn = mu == 1 ? std::max<ll>(1, 1 - d) : 1;
                           if (mu != 1) while (mu * r.mn + d < r.mn && r.mn < 1000000) r.mn++; }
                } else r.mn = b.e.v;
                p[x].push_back(r); var[x].push_back(v); cur[x].push_back(b.e);
            }
        }
        if (toomany) return false;
        bool closed[2] = {false, false};
        for (int attempt = 0; attempt < 16; attempt++) {
            Cfg<Lin> s; s.q = now.q; s.d = now.d;
            vector<Lin> goal[2]; bool bad = false;
            for (int x = 0; x < 2; x++) {
                s.open[x] = !closed[x];
                goal[x].resize(p[x].size());
                for (int j = (int)p[x].size() - 1; j >= 0; j--) {
                    const RB& r = p[x][j]; Lin e = Lin::K(r.mn); if (r.var) e.a[var[x][j]] = r.step;
                    s.push_raw(x, r.s, e);
                    Lin g = e; if (r.mult != 1) scale(g, r.mult); g.c += r.dl; if (g.c < 1) bad = true; goal[x][j] = g;
                }
            }
            if (bad) return false;
            s.low[0] = s.t[0].size(); s.low[1] = s.t[1].size();
            uint64_t target = s.shape();
            Trace tr; int badvar = -1, badkind = 0, side = 0; C.divv = -1; C.divf = 1;
            ll maxlen = 4 * period + 40; if (maxlen > 3000) maxlen = 3000;
            bool success = false;
            for (ll op = 0; op < maxlen; op++) {
                C.work++;
                int used = -1; int rc = apply(C, s, used);
                if (rc == OK) tr.add(used);
                else if (rc == NONHALT || rc == AMBIG) { badkind = FAIL; break; }
                else {
                    int st = step(C, s, badvar, &tr);
                    if ((st & 255) == OPENREAD) { badkind = OPENREAD; side = st >> 8; break; }
                    if (st != OK) { badkind = st; break; }
                    if ((int)s.t[0].size() > (int)p[0].size() + 40 || (int)s.t[1].size() > (int)p[1].size() + 40) { badkind = FAIL; break; }
                }
                if (s.q == now.q && s.d == now.d && s.shape() == target && s.t[0].size() == p[0].size() && s.t[1].size() == p[1].size()) {
                    bool same = true;
                    for (int x = 0; x < 2 && same; x++) for (size_t j = 0; j < p[x].size(); j++) {
                        const auto& a = s.t[x][s.t[x].size() - 1 - j];
                        if (a.s != p[x][j].s || !eq(a.e, goal[x][j])) { same = false; break; }
                    }
                    if (same) { success = true; break; }
                }
            }
            if (success) {
                Rule r; r.q = now.q; r.d = now.d; r.infinite = true; r.geo = geo;
                for (int x = 0; x < 2; x++) {
                    int total = p[x].size(), untouched = closed[x] ? 0 : std::max(0, std::min(s.low[x], total));
                    bool zero = true; for (int j = total - untouched; j < total; j++) if (p[x][j].dl || p[x][j].mult != 1) zero = false;
                    if (!zero) untouched = 0;
                    r.p[x].assign(p[x].begin(), p[x].end() - untouched); r.closed[x] = closed[x];
                    for (auto& b : r.p[x]) {
                        if (b.mult == 1 && b.dl < 0) r.infinite = false;
                        if (b.var && ((b.mult - 1) * b.mn + b.dl) % b.step) r.infinite = false;
                        if (b.var && b.mult * b.mn + b.dl < b.mn) r.infinite = false;
                    }
                }
                if (r.geo && !r.infinite) {
                    // closed-form iteration needs: a counter, and every geometric block stays in its class and never drops
                    bool counter = false, fine = true;
                    for (int x = 0; x < 2; x++) for (auto& b : r.p[x]) {
                        if (b.mult == 1 && b.dl < 0) counter = true;
                        if (b.var && (b.mult == 1 ? b.dl % b.step : ((b.mult - 1) * b.mn + b.dl) % b.step)) fine = false;
                        if (b.mult != 1 && b.mult * b.mn + b.dl < b.mn) fine = false;
                    }
                    if (!counter || !fine) return false;
                }
                r.ops = tr.v;
                return C.add_rule(std::move(r));
            }
            if (C.over()) return false;
            if (badkind == OPENREAD) {
                if (D[side] != (side ? n1 : n0) || closed[side]) return false;
                closed[side] = true; continue;
            }
            if (badkind == AMBIG && badvar >= 0) {
                bool done = false;
                for (int x = 0; x < 2; x++) for (size_t j = 0; j < p[x].size(); j++) if (var[x][j] == badvar) {
                    RB& r = p[x][j];
                    if (ncmp(Num(r.mn + r.step), cur[x][j]) <= 0) { r.mn += r.step; done = true; }
                }
                if (done) continue;
            }
            if (opt.res && C.divv >= 0 && C.divf > 1) {        // restrict a variable to the residue class of the current value
                bool done = false;
                for (int x = 0; x < 2; x++) for (size_t j = 0; j < p[x].size(); j++) if (var[x][j] == C.divv) {
                    RB& r = p[x][j]; ll ns = r.step * C.divf;
                    if (ns > opt.resmax) continue;
                    ll rem = nmod(cur[x][j], ns), mn = r.mn - (((r.mn - rem) % ns) + ns) % ns; if (mn < r.mn) mn += ns;
                    if (ncmp(Num(mn), cur[x][j]) > 0) continue;
                    r.mn = mn; r.step = ns; done = true;
                }
                if (done) continue;
            }
            break;
        }
        if (gen > (1 << 29)) break;
        bool any = false; for (int x = 0; x < 2; x++) for (auto& b : p[x]) if (b.var && b.dl == 0 && b.mult == 1) any = true;
        if (!any) break;
    }
    return false;
}

struct Closure { vector<ll> base, g; vector<int> var; int tied; vector<ll> ops; };

static void flat(const Cfg<Num>& c, vector<Num>& v) { v.clear(); v.reserve(c.nb()); for (int x = 0; x < 2; x++) for (auto& b : c.t[x]) v.push_back(b.e); }

// S(x): blocks with var[i]>=0 have exponent base[i] + g[i]*x_var, others fixed at base[i].
static const ll BIGBASE = 1 << 20;
static bool try_closure(Ctx& C, const Cfg<Num>& now, const vector<ll>& d, ll period, int mode, Closure& out) {
    vector<Num> cur; flat(now, cur); size_t n = cur.size();
    vector<ll> g(n, 0), base(n, 0); vector<int> var(n, -1); int nv = 0;
    if (mode == 3) { for (size_t i = 0; i < n; i++) if (d[i] > 0 || ncmp(cur[i], Num(opt.gen)) >= 0) { if (nv >= NV) return false; var[i] = nv++; g[i] = d[i] > 0 ? d[i] : 1; } }
    else for (size_t i = 0; i < n; i++) if (d[i] > 0) {
        if (mode == 0) { var[i] = 0; g[i] = d[i]; nv = 1; }                 // tied:  base + d*n
        else { if (nv >= NV) return false; var[i] = nv++; g[i] = mode == 1 ? d[i] : 1; }
    }
    bool huge = false;
    for (size_t i = 0; i < n; i++) { if (cur[i].small() && cur[i].v < (1LL << 40)) base[i] = (mode == 3 && var[i] >= 0 && d[i] == 0) ? std::max<ll>(1, std::min<ll>(cur[i].v, opt.gen)) : cur[i].v; else { huge = true; if (var[i] < 0) return false; } }
    if (huge) {          // the set may start anywhere below the current member of the same residue class
        if (mode == 0) return false;
        for (size_t i = 0; i < n; i++) if (var[i] >= 0 && !(cur[i].small() && cur[i].v < BIGBASE)) { ll r = nmod(nsub(cur[i], Num(BIGBASE)), g[i]); base[i] = BIGBASE + r; }
    }
    size_t n0 = now.t[0].size(), n1 = now.t[1].size();
    Cfg<Lin> s; s.q = now.q; s.d = now.d;
    { size_t i = 0; for (int x = 0; x < 2; x++) for (auto& b : now.t[x]) { Lin e = Lin::K(base[i]); if (var[i] >= 0) e.a[var[i]] = g[i]; s.push_raw(x, b.s, e); i++; } }
    uint64_t target = s.shape();
    Trace tr; int badvar = -1; C.divv = -1; C.divf = 1;
    ll maxlen = 6 * period + 60; if (maxlen > 6000) maxlen = 6000;
    int returns = 0;
    for (ll op = 0; op < maxlen; op++) {
        C.work++;
        int used = -1; int rc = apply(C, s, used);
        if (rc == OK) tr.add(used);
        else if (rc == NONHALT) { tr.add(used); out = Closure{base, g, var, mode == 0, tr.v}; return true; }
        else if (rc == AMBIG) return false;
        else {
            int st = step(C, s, badvar, &tr);
            if (st != OK) return false;
            if (s.nb() > (int)n + 60) return false;
        }
        if (s.shape() == target && s.q == now.q && s.d == now.d && s.t[0].size() == n0 && s.t[1].size() == n1) {
            bool ok = true; size_t i = 0; Lin f; bool fset = false;
            for (int x = 0; x < 2 && ok; x++) for (size_t j = 0; j < s.t[x].size(); j++, i++) {
                const auto& b = s.t[x][j];
                if (b.s != now.t[x][j].s) { ok = false; break; }
                if (var[i] < 0) { if (b.e.c != base[i] || !is_const(b.e)) ok = false; continue; }
                Lin y = b.e; y.c -= base[i];
                if (y.c < 0 || y.c % g[i]) { ok = false; continue; }
                y.c /= g[i]; bool dv = true;
                for (int v = 0; v < NV; v++) { if (y.a[v] % g[i]) { dv = false; break; } y.a[v] /= g[i]; }
                if (!dv) { ok = false; continue; }
                if (mode == 0) { if (!fset) { f = y; fset = true; } else if (!eq(f, y)) ok = false; }
            }
            if (ok) { out = Closure{base, g, var, mode == 0, tr.v}; return true; }
            if (++returns > 12) return false;
        }
        if (C.over()) return false;
    }
    return false;
}

// ---------------- closed set of parameterised configurations -----------------
// Members P_j(x) = a block list whose exponents are constants (g==0) or base + g*x_v (independent x_v >= 0).
// Claim proved: every member runs in >= 1 moves into some member (case splits x=0 | x=1+y and x=g*y+r).
struct Member { int q, d, nl; vector<uint32_t> sym; vector<ll> base, g; string proof; bool dirty = true; };
struct Cps {
    Ctx& C; vector<Member> mem; std::unordered_map<uint64_t, int> at; int nodes = 0; int self = -1; ll spent = 0;
    Cps(Ctx& c) : C(c) {}
    static bool anchor(const Cfg<Lin>& c) { return c.t[c.d].empty(); }
    static uint64_t key(const Cfg<Lin>& c) { return c.shape() ^ ((uint64_t)c.t[0].size() * 0x9e3779b97f4a7c15ULL); }
    bool same_shape(const Member& m, const Cfg<Lin>& c) const {
        if (m.q != c.q || m.d != c.d || m.nl != (int)c.t[0].size() || m.sym.size() != (size_t)c.nb()) return false;
        size_t i = 0; for (int x = 0; x < 2; x++) for (auto& b : c.t[x]) if (b.s != m.sym[i++]) return false;
        return true;
    }
    bool contains(const Member& m, const Cfg<Lin>& c) const {
        size_t i = 0;
        for (int x = 0; x < 2; x++) for (auto& b : c.t[x]) {
            const Lin& e = b.e; ll g = m.g[i], base = m.base[i]; i++;
            if (!g) { if (e.c != base || !is_const(e)) return false; continue; }
            if (e.c < base || (e.c - base) % g) return false;
            for (int v = 0; v < NV; v++) if (e.a[v] % g) return false;
        }
        return true;
    }
    bool join(Member& m, const Cfg<Lin>& c) {
        size_t i = 0; int nv = 0;
        for (int x = 0; x < 2; x++) for (auto& b : c.t[x]) {
            const Lin& e = b.e; ll g = m.g[i], base = m.base[i];
            ll nb = std::min(base, e.c), ng = gcdl(gcdl(g, base - nb), e.c - nb);
            for (int v = 0; v < NV; v++) ng = gcdl(ng, e.a[v]);
            if (ng) nv++;
            m.base[i] = nb; m.g[i] = ng; i++;
        }
        return nv <= NV;
    }
    int create(const Cfg<Lin>& c) {
        if ((int)mem.size() >= opt.cpsm) return -1;
        Member m; m.q = c.q; m.d = c.d; m.nl = c.t[0].size(); int nv = 0;
        for (int x = 0; x < 2; x++) for (auto& b : c.t[x]) {
            ll g = 0; for (int v = 0; v < NV; v++) g = gcdl(g, b.e.a[v]);
            if (g) nv++;
            m.sym.push_back(b.s); m.base.push_back(b.e.c); m.g.push_back(g);
        }
        if (nv > NV) return -1;
        mem.push_back(m); at[key(c)] = mem.size() - 1; return mem.size() - 1;
    }
    static bool subst(Cfg<Lin>& c, int v, ll mul, ll add) {         // x_v := mul*x_v + add
        for (int x = 0; x < 2; x++) for (auto& b : c.t[x]) {
            __int128 k = (__int128)b.e.c + (__int128)b.e.a[v] * add, a = (__int128)b.e.a[v] * mul;
            if (k > CAP || a > CAP) return false; b.e.c = (ll)k; b.e.a[v] = (ll)a;
        }
        return true;
    }
    static void ops_str(string& o, const vector<ll>& v) { o += "\"ops\":["; for (size_t i = 0; i < v.size(); i++) { if (i) o += ','; o += std::to_string(v[i]); } o += ']'; }
    // run one branch; appends its proof-tree node to o
    bool explore(Cfg<Lin> c, bool moved, int passed, int depth, int len, string& o) {
        if (++nodes > opt.cpsn) return false;
        Trace tr;
        for (; len < 1500; len++) {
            C.work++; if (C.over()) return false;
            if (moved && anchor(c)) {
                uint64_t k = key(c); auto it = at.find(k); int j = -1;
                if (it != at.end()) {
                    if (!same_shape(mem[it->second], c)) return false;
                    j = it->second;
                    if (!contains(mem[j], c)) { if (!join(mem[j], c)) return false; mem[j].dirty = true; }
                } else if (passed >= opt.cpsa) { j = create(c); if (j < 0) return false; }
                else passed++;
                if (j >= 0) { o += '{'; ops_str(o, tr.v); o += ",\"to\":" + std::to_string(j) + "}"; return true; }
                moved = false;           // count each arrival once
            }
            C.divv = -1; C.divf = 1;
            int used = -1; int rc = apply(C, c, used);
            if (rc == OK) { tr.add(used); moved = true; continue; }
            if (rc == NONHALT) { tr.add(used); o += '{'; ops_str(o, tr.v); o += ",\"to\":-1}"; return true; }
            if (rc == AMBIG) return false;
            if (C.divv >= 0 && C.divf > 1 && C.divf <= 6 && depth < 10) {          // residue split so that a rule can apply
                int v = C.divv; ll g = C.divf;
                o += '{'; ops_str(o, tr.v); o += ",\"s\":" + std::to_string(v) + ",\"g\":" + std::to_string(g) + ",\"c\":[";
                for (ll r = 0; r < g; r++) { Cfg<Lin> b = c; if (!subst(b, v, g, r)) return false; if (r) o += ','; if (!explore(b, moved, passed, depth + 1, len, o)) return false; }
                o += "]}"; return true;
            }
            Cfg<Lin> before = c; size_t mark = tr.v.size(); ll last = mark ? tr.v.back() : 0;
            int badvar = -1; int st = step(C, c, badvar, &tr);
            if (st == NONHALT) { return false; }
            if (st == AMBIG && badvar >= 0 && depth < 12) {                           // x = 0  |  x = 1 + y
                tr.v.resize(mark); if (mark) tr.v.back() = last;
                o += '{'; ops_str(o, tr.v); o += ",\"z\":" + std::to_string(badvar) + ",\"c\":[";
                Cfg<Lin> z = before, p = before; if (!subst(z, badvar, 0, 0) || !subst(p, badvar, 1, 1)) return false;
                if (!explore(z, moved, passed, depth + 1, len, o)) return false; o += ',';
                if (!explore(p, moved, passed, depth + 1, len, o)) return false;
                o += "]}"; return true;
            }
            if (st != OK) return false;
            if (tr.v.size() > mark || (mark && tr.v.back() != last)) moved = true;
            if (c.nb() > opt.maxblocks) return false;
        }
        return false;
    }
    bool run(const Cfg<Num>& now, const vector<ll>* seed = 0) {
        Cfg<Lin> s; s.q = now.q; s.d = now.d;
        size_t i = 0; int nv = 0;
        for (int x = 0; x < 2; x++) for (auto& b : now.t[x]) { if (!(b.e.small() && b.e.v < (1LL << 30))) return false; Lin e = Lin::K(b.e.v); if (seed && (*seed)[i] > 0) { if (nv >= NV) return false; e.a[nv++] = (*seed)[i]; } i++; s.push_raw(x, b.s, e); }
        if (!anchor(s) || create(s) < 0) return false;
        for (int it = 0; it < 6 * opt.cpsm; it++) {
            int j = -1; for (size_t i = 0; i < mem.size(); i++) if (mem[i].dirty) { j = i; break; }
            if (j < 0) return true;
            mem[j].dirty = false;
            const Member m = mem[j]; Cfg<Lin> c; c.q = m.q; c.d = m.d; int nv = 0;
            for (size_t i = 0; i < m.sym.size(); i++) { Lin e = Lin::K(m.base[i]); if (m.g[i]) e.a[nv++] = m.g[i]; c.push_raw((int)i < m.nl ? 0 : 1, m.sym[i], e); }
            string o; nodes = 0; self = j;
            bool ok = explore(c, false, 0, 0, 0, o);
            if (!ok) { if (mem[j].dirty) continue; return false; }
            mem[j].proof = o;
        }
        return false;
    }
    string json() const {
        string s = "{\"members\":[";
        for (size_t j = 0; j < mem.size(); j++) {
            const Member& m = mem[j]; if (j) s += ',';
            s += "{\"q\":" + std::to_string(m.q) + ",\"d\":" + std::to_string(m.d) + ",\"nl\":" + std::to_string(m.nl) + ",\"sym\":[";
            for (size_t i = 0; i < m.sym.size(); i++) { if (i) s += ','; s += std::to_string(m.sym[i]); }
            s += "],\"base\":["; for (size_t i = 0; i < m.base.size(); i++) { if (i) s += ','; s += std::to_string(m.base[i]); }
            s += "],\"g\":["; for (size_t i = 0; i < m.g.size(); i++) { if (i) s += ','; s += std::to_string(m.g[i]); }
            s += "],\"proof\":" + m.proof + "}";
        }
        return s + "]}";
    }
};

struct Result { int status; string reason; int k; Trace top; ll pre = 0; bool has_closure = false; Closure cl; ll ops = 0; string info; string cps; };

// micro-simulate until the head crosses a block boundary congruent to off (mod k); load the tape as blocks
static bool preload(Ctx& C, Cfg<Num>& c, int k, int off, ll& pre) {
    static const int N = 1 << 14; static char tape[N]; memset(tape, 0, sizeof tape);
    int p = N / 2, q = 0, lo = p, hi = p;
    for (ll n = 1; n < 6000; n++) {
        int i = q * 6 + tape[p]; if (C.M.q6[i] < 0) return false;
        int d = C.M.d6[i]; tape[p] = C.M.w6[i]; q = C.M.q6[i]; p += d ? 1 : -1; lo = std::min(lo, p); hi = std::max(hi, p);
        int edge = d ? p : p + 1;
        int m = ((edge - N / 2 - off) % k + k) % k;
        if (m == 0) {
            auto blk = [&](int a) { uint32_t v = 0; for (int j = 0; j < k; j++) v += (a + j >= 0 && a + j < N ? tape[a + j] : 0) * C.M.pw[j]; return v; };
            int nl = (edge - lo + k - 1) / k, nr = (hi - edge + 1 + k - 1) / k; if (nl < 0) nl = 0; if (nr < 0) nr = 0;
            for (int x = 0; x < 2; x++) {
                int cnt = x ? nr : nl;
                for (int b = cnt - 1; b >= 0; b--) {
                    uint32_t v = blk(x ? edge + b * k : edge - (b + 1) * k);
                    if (c.t[x].empty() && v == 0) continue;
                    if (!c.t[x].empty() && c.t[x].back().s == v) addto(c.t[x].back().e, Num(1)); else c.push_raw(x, v, Num(1));
                }
            }
            c.q = q; c.d = d; pre = n; return true;
        }
    }
    return false;
}

struct H1 { ll op; vector<Num> ex; };
struct Hist {
    vector<H1> v; int cap = 0, n = 0, head = 0;
    void reset(int c) { cap = c; n = 0; head = 0; if ((int)v.size() < c) v.resize(c); }
    int size() const { return n; }
    const H1& operator[](int i) const { int j = head + i; return v[j >= cap ? j - cap : j]; }
    const H1& back() const { return (*this)[n - 1]; }
    void push(ll op, const vector<Num>& ex) { int j = head + n; if (j >= cap) j -= cap; v[j].op = op; v[j].ex = ex; if (n < cap) n++; else if (++head == cap) head = 0; }
};
struct ShapeInfo { Hist hist; int ctries = 0; ll nextc = 0; int rtries = 0; ll nextr = 0; int gtries = 0; ll nextg = 0; };
struct ShapeTab {
    struct Slot { uint64_t key; uint32_t gen, idx; };
    vector<Slot> t; vector<ShapeInfo*> pool; uint32_t gen = 0, used = 0; int hcap = 4;
    void clear(int hc) { hcap = hc; used = 0; if (t.empty()) t.assign(1 << 12, Slot{0, 0, 0}); if (++gen == 0) { for (auto& s : t) s.gen = 0; gen = 1; } }
    static size_t h(uint64_t k) { return (size_t)((k * 0x9e3779b97f4a7c15ULL) >> 20); }
    ShapeInfo& get(uint64_t key) {
        size_t m = t.size() - 1, i = h(key) & m;
        for (;; i = (i + 1) & m) { if (t[i].gen != gen) break; if (t[i].key == key) return *pool[t[i].idx]; }
        if (used == pool.size()) pool.push_back(new ShapeInfo);
        ShapeInfo& S = *pool[used]; S.hist.reset(hcap); S.ctries = S.rtries = S.gtries = 0; S.nextc = S.nextr = S.nextg = 0;
        t[i] = Slot{key, gen, used++};
        if ((size_t)used * 2 > t.size()) {
            vector<Slot> o; o.swap(t); t.assign(o.size() * 2, Slot{0, 0, 0}); size_t mm = t.size() - 1;
            for (auto& s : o) if (s.gen == gen) { size_t j = h(s.key) & mm; while (t[j].gen == gen) j = (j + 1) & mm; t[j] = s; }
        }
        return S;
    }
};
static ShapeTab g_shapes;

static inline bool smalldiff(const Num& a, const Num& b, ll& d) {
    if (a.small() && b.small()) { d = a.v - b.v; return d > -(1LL << 40) && d < (1LL << 40); }
    Num u = nsub(a, b); if (!u.small() || u.v <= -(1LL << 40) || u.v >= (1LL << 40)) return false; d = u.v; return true;
}

static bool try_cps(Ctx& C, const Cfg<Num>& c, Result& R, const vector<ll>* seed = 0) {
    if (!c.t[c.d].empty()) return false;
    ll w0 = C.work, lim = opt.work; bool ok = false;
    opt.work = w0 + lim / 3;                         // an attempt gets at most a third of the per-k work budget
    { Cps P(C); ok = P.run(c, seed); if (ok) R.cps = P.json(); }
    opt.work = lim;
    return ok;
}

static void run_k(Ctx& C, int k, int off, Result& R) {
    R.status = 'U'; R.k = k; R.reason = "ops";
    C.M.setk(k); C.dups = 0; C.rules.clear(); C.idx.clear(); C.work = 0;
    Cfg<Num> c;
    if (off && !preload(C, c, k, off, R.pre)) { R.reason = "nopre"; return; }
    g_shapes.clear(std::max({3, opt.hist, 2 * opt.lags}));
    vector<Num> ex; vector<ll> d; int badvar;
    ll nextcps = opt.cps ? opt.cps : (1LL << 60);
    int seeded = 0;
    for (ll op = 0; op < opt.ops; op++) {
        C.work++;
        if (C.over()) { R.reason = "work"; break; }
        if ((op & 1023) == 1023 && std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - C.t0).count() > opt.tms) { R.reason = "time"; break; }
        R.ops = op;
        int used = -1; int rc = apply(C, c, used);
        if (rc == OK) R.top.add(used);
        else if (rc == NONHALT) { R.top.add(used); R.status = 'N'; R.reason = "infrule"; return; }
        else {
            int st = step(C, c, badvar, &R.top);
            if (st == HALT) { R.status = 'H'; R.reason = "halt"; return; }
            if (st == NONHALT) { R.status = 'N'; R.reason = "runaway"; return; }
            if (st != OK) { R.reason = "giveup"; break; }
        }
        if (c.nb() > opt.maxblocks) { R.reason = "blocks"; break; }
        if (op >= nextcps && c.t[c.d].empty()) {
            if (try_cps(C, c, R)) { R.status = 'N'; R.reason = "cps"; return; }
            nextcps = op * 4 + 1;
        }
        if ((int)g_shapes.used >= opt.maxshapes) g_shapes.clear(g_shapes.hcap);
        uint64_t sh = c.shape();
        ShapeInfo& S = g_shapes.get(sh);
        flat(c, ex);
        size_t n = ex.size();
        if (S.hist.size() && S.hist.back().ex.size() == n) {
            const H1& last = S.hist.back();
            d.resize(n); bool neg = false, small = true;
            for (size_t i = 0; i < n; i++) { if (!smalldiff(ex[i], last.ex[i], d[i])) { small = false; if (ncmp(ex[i], last.ex[i]) < 0) neg = true; d[i] = 0; } else if (d[i] < 0) neg = true; }
            // additive rule discovery: two consecutive equal deltas, visits lag apart
            if ((int)C.rules.size() < opt.maxrules && op >= S.nextr) {
                bool tried = false, proved = false; int nh = S.hist.size();
                for (int lag = 1; lag <= opt.lags && 2 * lag <= nh && !proved; lag++) {
                    const H1& A = S.hist[nh - lag]; const H1& B = S.hist[nh - 2 * lag];
                    if (A.ex.size() != n || B.ex.size() != n) continue;
                    bool same = true, ng = false; vector<BlockUp> up(n);
                    for (size_t i = 0; same && i < n; i++) { ll x1, x0; if (!smalldiff(ex[i], A.ex[i], x1) || !smalldiff(A.ex[i], B.ex[i], x0) || x0 != x1) same = false; else { up[i] = {1, x1}; if (x1 < 0) ng = true; } }
                    if (!same || !ng) continue;
                    tried = true; proved = prove_rule(C, c, up, op - A.op, c.t[0].size(), c.t[1].size());
                }
                if (tried && !proved) { S.rtries++; S.nextr = op + (ll)(8 << std::min(S.rtries, 16)); }
            }
            // geometric rule discovery: differences form a geometric sequence in some blocks
            if (opt.geo && (int)C.rules.size() < opt.maxrules && op >= S.nextg && S.hist.size() >= 2) {
                const H1& A = S.hist[S.hist.size() - 1]; const H1& B = S.hist[S.hist.size() - 2];
                if (A.ex.size() == n && B.ex.size() == n) {
                    bool fit = true, hasg = false, cnt = false; vector<BlockUp> up(n);
                    for (size_t i = 0; fit && i < n; i++) {
                        Num d2 = nsub(ex[i], A.ex[i]), d1 = nsub(A.ex[i], B.ex[i]);
                        if (neq_struct(d1, d2)) { if (!d1.small() || std::abs(d1.v) >= (1L << 40)) fit = false; else { up[i] = {1, d1.v}; if (d1.v < 0) cnt = true; } continue; }
                        if (nsign(d1) == 0) { fit = false; break; }
                        ll m = 0; for (ll t = 2; t <= 9; t++) if (neq_struct(nmuls(d1, t), d2)) { m = t; break; }
                        if (!m) { fit = false; break; }
                        Num b = nsub(A.ex[i], nmuls(B.ex[i], m));
                        if (!b.small() || std::abs(b.v) >= (1L << 30)) { fit = false; break; }
                        up[i] = {m, b.v}; hasg = true;
                    }
                    if (fit && hasg && cnt) {
                        bool proved = prove_rule(C, c, up, op - A.op, c.t[0].size(), c.t[1].size());
                        if (!proved) { S.gtries++; S.nextg = op + (ll)(16 << std::min(S.gtries, 16)); }
                    }
                }
            }
            // closure
            if (!neg && op >= S.nextc && (!opt.front || c.t[c.d].empty())) {
                bool got = false;
                int nh = S.hist.size();
                for (int b = 1; b <= std::min(nh, opt.hist) && !got; b++) {
                    const H1& P = S.hist[nh - b]; if (P.ex.size() != n) continue;
                    vector<ll> dd(n); bool ok = true, zero = true; for (size_t i = 0; i < n; i++) { if (!smalldiff(ex[i], P.ex[i], dd[i]) || dd[i] < 0) { ok = false; break; } if (dd[i]) zero = false; }
                    if (!ok) continue;
                    if (zero) {
                        bool sm = true; for (auto& e : ex) if (!(e.small() && e.v < (1LL << 40))) sm = false;
                        if (!sm) continue;
                        R.status = 'N'; R.reason = "cycle"; R.has_closure = true;
                        R.cl.base.clear(); for (auto& e : ex) R.cl.base.push_back(e.v);
                        R.cl.g.assign(n, 0); R.cl.var.assign(n, -1); R.cl.tied = 0;
                        // the closure trace is the last period of the top trace: count back to the earlier visit
                        ll need = op - P.op; const vector<ll>& v = R.top.v; vector<ll> rev;
                        for (ll j = (ll)v.size() - 1; j >= 0 && need > 0; j--) {
                            if (v[j] <= -1) { ll m = std::min<ll>(need, -v[j]); rev.push_back(-m); need -= m; }
                            else if (v[j] >= F_UNFOLD) { rev.push_back(v[j]); need--; }
                            else if (v[j] >= F_FOLD) rev.push_back(v[j]);
                            else { rev.push_back(v[j]); need--; }
                        }
                        // folds recorded after the final step belong to it; folds preceding the segment do not
                        std::reverse(rev.begin(), rev.end()); R.cl.ops = rev; return;
                    }
                    for (int mode = 0; mode < opt.modes && !got; mode++) got = try_closure(C, c, dd, op - P.op, mode, R.cl);
                }
                if (got) { R.status = 'N'; R.reason = "closure"; R.has_closure = true; return; }
                if (opt.cps && seeded < 12 && c.t[c.d].empty() && nh && S.hist.back().ex.size() == n) {        // closure with case splits
                    vector<ll> dd(n); bool ok = true, any = false; for (size_t i = 0; i < n; i++) { if (!smalldiff(ex[i], S.hist.back().ex[i], dd[i]) || dd[i] < 0) { ok = false; break; } if (dd[i]) any = true; }
                    if (ok && any) { seeded++; if (try_cps(C, c, R, &dd)) { R.status = 'N'; R.reason = "cps"; return; } }
                }
                S.ctries++; S.nextc = op + (ll)(4 << std::min(S.ctries, 20));
            }
        }
        S.hist.push(op, ex);
    }
}

// ---------------- output -----------------
static void jops(string& s, const vector<ll>& v) { s += '['; for (size_t i = 0; i < v.size(); i++) { if (i) s += ','; s += std::to_string(v[i]); } s += ']'; }

static string certificate(Ctx& C, Result& R, ll id, const string& code) {
    vector<char> need(C.rules.size(), 0);
    for (ll v : R.top.v) if (v >= 0 && v < F_FOLD) need[v] = 1;
    if (R.has_closure) for (ll v : R.cl.ops) if (v >= 0 && v < F_FOLD) need[v] = 1;
    bool all = !R.cps.empty();            // closed-set proof trees refer to rules by their number
    if (all) for (auto& v : need) v = 1;
    for (int i = (int)C.rules.size() - 1; i >= 0; i--) if (need[i]) for (ll v : C.rules[i].ops) if (v >= 0 && v < F_FOLD) need[v] = 1;
    vector<int> map(C.rules.size(), -1); int m = 0; for (size_t i = 0; i < need.size(); i++) if (need[i]) map[i] = m++;
    auto remap = [&](const vector<ll>& v) { vector<ll> w = v; for (ll& x : w) if (x >= 0 && x < F_FOLD) x = map[x]; return w; };
    string s = "{\"id\":" + std::to_string(id) + ",\"code\":\"" + code + "\",\"status\":\"" + (char)R.status + "\",\"k\":" + std::to_string(R.k) + ",\"reason\":\"" + R.reason + "\",\"pre\":" + std::to_string(R.pre) + ",\"foldmin\":" + std::to_string(opt.foldmin);
    s += ",\"groups\":[";
    for (size_t i = 0; i < C.M.grp.size(); i++) { if (i) s += ','; s += '['; for (size_t j = 0; j < C.M.grp[i].size(); j++) { if (j) s += ','; s += "[" + std::to_string(C.M.grp[i][j].first) + "," + std::to_string(C.M.grp[i][j].second) + "]"; } s += ']'; }
    s += "],\"sweeps\":[";
    { bool f1 = true; for (auto& kv : C.M.gtab) if (kv.second.kind == 1) { if (!f1) s += ','; f1 = false; uint64_t key = kv.first; s += "[" + std::to_string((key >> 1) & 1) + "," + std::to_string(key & 1) + "," + std::to_string(key / 4 - GBASE) + "," + std::to_string(kv.second.w) + "," + std::to_string(kv.second.e) + "]"; } }
    s += "],\"rules\":[";
    bool first = true;
    for (size_t i = 0; i < C.rules.size(); i++) if (need[i]) {
        const Rule& r = C.rules[i]; if (!first) s += ','; first = false;
        s += "{\"q\":" + std::to_string(r.q) + ",\"d\":" + std::to_string(r.d) + ",\"closed\":[" + std::to_string(r.closed[0]) + "," + std::to_string(r.closed[1]) + "]";
        for (int x = 0; x < 2; x++) {
            s += x ? ",\"R\":[" : ",\"L\":[";
            for (size_t j = 0; j < r.p[x].size(); j++) { const RB& b = r.p[x][j]; if (j) s += ','; s += "[" + std::to_string(b.s) + "," + std::to_string((int)b.var) + "," + std::to_string(b.mn) + "," + std::to_string(b.dl) + "," + std::to_string(b.step) + "," + std::to_string(b.mult) + "]"; }
            s += ']';
        }
        s += ",\"ops\":"; jops(s, remap(r.ops)); s += '}';
    }
    s += "],\"top\":"; jops(s, remap(R.top.v));
    if (R.has_closure) {
        s += ",\"closure\":{\"tied\":" + std::to_string(R.cl.tied) + ",\"var\":["; for (size_t i = 0; i < R.cl.var.size(); i++) { if (i) s += ','; s += std::to_string(R.cl.var[i]); }
        s += "],\"base\":["; for (size_t i = 0; i < R.cl.base.size(); i++) { if (i) s += ','; s += std::to_string(R.cl.base[i]); }
        s += "],\"g\":["; for (size_t i = 0; i < R.cl.g.size(); i++) { if (i) s += ','; s += std::to_string(R.cl.g[i]); }
        s += "],\"ops\":"; jops(s, remap(R.cl.ops)); s += '}';
    }
    if (!R.cps.empty()) s += ",\"cps\":" + R.cps;
    s += "}\n"; return s;
}

int main(int argc, char** argv) {
    string list = "/home/claude/data/2x6_holdouts_389503.txt", idsf, out, certf; int part = 0, nparts = 1;
    for (int i = 1; i < argc; i++) {
        string a = argv[i]; auto eqp = a.find('='); string k = a.substr(0, eqp), v = eqp == string::npos ? "" : a.substr(eqp + 1);
        if (k == "--list") list = v; else if (k == "--ids") idsf = v; else if (k == "--out") out = v; else if (k == "--cert") certf = v;
        else if (k == "--part") part = atoi(v.c_str()); else if (k == "--nparts") nparts = atoi(v.c_str());
        else if (k == "--ks") { opt.ks.clear(); for (const char* p = v.c_str(); *p; ) { int kk = atoi(p); const char* e = strchr(p, ','); const char* col = strchr(p, ':'); int o = col && (!e || col < e) ? atoi(col + 1) : 0; opt.ks.push_back({kk, o}); if (!e) break; p = e + 1; } }
        else if (k == "--front") opt.front = atoi(v.c_str());
        else if (k == "--ops") opt.ops = atoll(v.c_str()); else if (k == "--work") opt.work = atoll(v.c_str());
        else if (k == "--blocks") opt.maxblocks = atoi(v.c_str()); else if (k == "--gen") opt.gen = atoi(v.c_str());
        else if (k == "--hist") opt.hist = atoi(v.c_str()); else if (k == "--lags") opt.lags = atoi(v.c_str());
        else if (k == "--maxrules") opt.maxrules = atoi(v.c_str()); else if (k == "--tms") opt.tms = atof(v.c_str());
        else if (k == "--fold") opt.fold = atoi(v.c_str()); else if (k == "--foldmin") opt.foldmin = atoi(v.c_str());
        else if (k == "--geo") opt.geo = atoi(v.c_str()); else if (k == "--res") opt.res = atoi(v.c_str());
        else if (k == "--resmax") opt.resmax = atoi(v.c_str()); else if (k == "--maxbits") MAXBITS = atol(v.c_str());
        else if (k == "--maxshapes") opt.maxshapes = atoi(v.c_str());
        else if (k == "--nest") opt.nest = atoi(v.c_str());
        else if (k == "--modes") opt.modes = atoi(v.c_str());
        else if (k == "--cps") opt.cps = atoi(v.c_str()); else if (k == "--cpsm") opt.cpsm = atoi(v.c_str());
        else if (k == "--cpsn") opt.cpsn = atoi(v.c_str()); else if (k == "--cpsa") opt.cpsa = atoi(v.c_str());
        else { fprintf(stderr, "unknown option %s\n", a.c_str()); return 2; }
    }
    if (certf.empty()) certf = out + ".cert.jsonl";
    vector<string> M; { FILE* f = fopen(list.c_str(), "r"); if (!f) { perror("list"); return 1; } char b[256]; while (fgets(b, sizeof b, f)) { b[strcspn(b, "\r\n")] = 0; if (*b) M.push_back(b); } fclose(f); }
    vector<ll> ids; if (idsf.empty()) for (size_t i = 0; i < M.size(); i++) ids.push_back(i);
    else { FILE* f = fopen(idsf.c_str(), "r"); if (!f) { perror("ids"); return 1; } ll x; while (fscanf(f, "%lld", &x) == 1) ids.push_back(x); fclose(f); }
    std::unordered_map<ll, int> done; { FILE* f = fopen(out.c_str(), "r"); if (f) { static char b[4096]; while (fgets(b, sizeof b, f)) if (strstr(b, "\t$")) done[atoll(b)] = 1; fclose(f); } }
    FILE* fo = fopen(out.c_str(), "a"); FILE* fc = fopen(certf.c_str(), "a"); if (!fo || !fc) { perror("out"); return 1; }
    Ctx* Cp = new Ctx;
    for (size_t n = part; n < ids.size(); n += nparts) {
        ll id = ids[n]; if (done.count(id)) continue;
        Ctx& C = *Cp; if (!C.M.parse(M[id].c_str())) { fprintf(stderr, "bad machine %lld\n", id); continue; }
        C.t0 = std::chrono::steady_clock::now();
        Result R; R.status = 'U'; R.reason = "none"; ll work = 0; string why;
        for (auto& kk : opt.ks) {
            R = Result();
            try { run_k(C, kk.first, kk.second, R); }
            catch (NumFail& f) { R.status = 'U'; R.reason = string("num-") + f.why; }
            work += C.work;
            why += std::string(why.empty() ? "" : "/") + R.reason;
            if (R.status != 'U' || R.reason == "time") break;
        }
        double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - C.t0).count();
        if (R.status != 'U') {
            string s = certificate(C, R, id, M[id]); fwrite(s.data(), 1, s.size(), fc); fflush(fc);
            fprintf(fo, "%lld\t%c\t0\t%.2f\treason=%s k=%d ops=%lld work=%lld rules=%zu groups=%zu\t$\n", id, R.status, ms, R.reason.c_str(), R.k, R.ops, work, C.rules.size(), C.M.grp.size());
        } else fprintf(fo, "%lld\tU\t0\t%.2f\treason=%s work=%lld\t$\n", id, ms, why.c_str(), work);
        fflush(fo);
    }
    fclose(fo); fclose(fc); return 0;
}
