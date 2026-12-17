// rulep.cpp -- recursive inductive rule prover for 2-state 6-symbol holdouts (session 8).
// C++ generalisation of the attached inductive_all.py cascade (affine / frontier / nested / growth / box / block-k):
//   * k-block macro machine, head between run-length blocks
//   * LOCAL rules "top blocks of each side: exponent e_i -> e_i + d_i", proved by symbolic execution that may
//     itself apply earlier rules (arbitrary nesting)
//   * non-halting: a rule with no decreasing exponent applies, or an orthant closure S(x) ->+ S(f(x)), f(x) >= 0
// Every N / H carries a certificate (rules + op trace) re-checked by verify_rulep.py.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <string>
#include <vector>
#include <unordered_map>
#include <unordered_set>
#include <algorithm>
#include <chrono>
using std::vector; using std::string;
typedef long long ll;

static const int NV = 10;
struct Lin {
    ll c; ll a[NV];
    static Lin K(ll v) { Lin l; l.c = v; memset(l.a, 0, sizeof l.a); return l; }
};
static const ll CAP = 1LL << 50;

struct Opt {
    vector<std::pair<int,int>> ks = {{1,0}, {2,0}, {3,0}};   // (block size, alignment offset)
    int front = 0;         // closure only when the head is at a tape end
    ll ops = 20000;        // top-level operations per block size
    ll work = 400000;      // total symbolic+concrete operations per block size
    int maxblocks = 120;
    int gen = 3;           // exponents >= gen with zero delta are generalised to variables
    int refine = 0;        // closure repair iterations
    int depth = 0;         // also search rules on truncated shapes (local recurrences)
    int closure = 1;       // closure attempts enabled
    int lags = 1;          // rule discovery compares visits b apart, b = 1..lags
    int sub = 0;           // 0 none, 1 always discover sub-rules in symbolic runs, 2 only on closure retry
    int hist = 4;          // history depth per shape for closure
    int maxrules = 200;
    double tms = 10000;    // wall guard (ms) per machine
} opt;

// ---------------- machine -----------------
struct Tr { int8_t kind; int8_t d, q; uint32_t w; };   // kind 0 unknown, 1 ok, 2 halt, 3 loop
struct Machine {
    int w6[12], d6[12], q6[12];
    int k; uint32_t nsym; uint32_t pw[13]; std::unordered_map<uint64_t, Tr> big_;
    vector<Tr> tab;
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
    }
    // state q, facing d (1 = entering block from its left), block s
    const Tr& get(int q, int d, uint32_t s) {
        Tr& t = k <= 6 ? tab[(size_t)s * 4 + q * 2 + d] : big_[(uint64_t)s * 4 + q * 2 + d];
        if (t.kind) return t;
        int cell[12]; uint32_t v = s; for (int i = 0; i < k; i++) { cell[i] = v % 6; v /= 6; }
        int p = d ? 0 : k - 1, st = q; ll lim = k <= 6 ? 4LL * k * nsym + 10 : 200000;
        for (ll n = 0;; n++) {
            if (n > lim) { t.kind = k <= 6 ? 3 : 2; return t; }   // k>6: give up (treated as halt => undecided)
            int i = st * 6 + cell[p];
            if (q6[i] < 0) { t.kind = 2; return t; }
            cell[p] = w6[i]; p += d6[i] ? 1 : -1; st = q6[i];
            if (p < 0 || p >= k) break;
        }
        uint32_t w = 0; for (int i = 0; i < k; i++) w += cell[i] * pw[i];
        t.w = w; t.d = p >= k; t.q = st; t.kind = 1; return t;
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

struct RB { uint32_t s; bool var; ll mn, dl; };
struct Rule {
    int q, d; vector<RB> p[2]; bool closed[2];   // p[x][0] = top
    bool infinite;                               // no decreasing exponent
    vector<int> ops;                             // proof trace: -n = n macro steps, id>=0 = apply rule id
};

struct Trace {
    vector<int> v;
    void step() { if (!v.empty() && v.back() < 0) v.back()--; else v.push_back(-1); }
    void rule(int id) { v.push_back(id); }
};

enum { OK = 0, HALT, NONHALT, AMBIG, OPENREAD, FAIL };

static inline bool pos_int(ll v) { return v >= 1; }
static inline bool is_const(const Lin& l) { for (int i = 0; i < NV; i++) if (l.a[i]) return false; return true; }
static inline bool eq(const Lin& x, const Lin& y) { return !memcmp(&x, &y, sizeof x); }
static inline bool eq(ll x, ll y) { return x == y; }
static inline void addto(ll& x, const ll& y) { x += y; }
static inline void addto(Lin& x, const Lin& y) { x.c += y.c; for (int i = 0; i < NV; i++) x.a[i] += y.a[i]; }
static inline bool big(ll x) { return x > CAP; }
static inline bool big(const Lin& x) { if (x.c > CAP) return true; for (int i = 0; i < NV; i++) if (x.a[i] > CAP) return true; return false; }
static inline ll one(ll*) { return 1; }
static inline Lin one(Lin*) { return Lin::K(1); }
// e-1 : returns 0 if identically zero, 1 if positive everywhere, -1 ambiguous
static inline int dec(ll& e) { e -= 1; return e == 0 ? 0 : 1; }
static inline int dec(Lin& e) { e.c -= 1; if (e.c >= 1) return 1; if (e.c == 0 && is_const(e)) return 0; return -1; }

struct Ctx {
    Machine M;
    vector<Rule> rules;
    std::unordered_map<uint64_t, vector<int>> idx;
    std::unordered_map<uint64_t, int> tried;   // rule-attempt keys
    ll work = 0;
    int divv = -1; ll divf = 1; bool subnow = false;   // closure repair hints
    std::chrono::steady_clock::time_point t0;
    bool over() const { return work > opt.work; }
    static uint64_t ikey(int q, int d, uint32_t s) { return ((uint64_t)s << 3) | (q << 1) | d; }
    // true if an existing rule with the same symbols and deltas has minima no larger (new one adds nothing)
    bool subsumed(const Rule& r, const vector<int>& v) const {
        for (int id : v) { const Rule& o = rules[id]; bool all = true;
            for (int z = 0; z < 2 && all; z++) {
                if (o.p[z].size() > r.p[z].size() || (o.closed[z] && (!r.closed[z] || o.p[z].size() != r.p[z].size()))) { all = false; break; }
                for (size_t j = 0; j < r.p[z].size() && all; j++) {
                    const RB& b = r.p[z][j];
                    if (j >= o.p[z].size()) { if (b.dl) all = false; continue; }
                    const RB& a = o.p[z][j];
                    if (a.s != b.s || a.dl != b.dl) all = false;
                    else if (a.var ? b.mn < a.mn : (b.var || b.mn != a.mn)) all = false;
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

// one macro step
template <class E> static int step(Ctx& C, Cfg<E>& c, int& badvar) {
    int x = c.d; bool empty = c.t[x].empty();
    if (empty && c.open[x]) return OPENREAD | (x << 8);
    uint32_t s = empty ? 0 : c.t[x].back().s;
    const Tr& tr = C.M.get(c.q, c.d, s);
    if (tr.kind == 2) return HALT;
    if (tr.kind == 3) return NONHALT;
    E cnt = one((E*)0);
    if (tr.q == c.q && tr.d == c.d) {
        if (empty) return NONHALT;
        cnt = c.t[x].back().e; c.pop(x);
    } else {
        if (!empty) {
            E e = c.t[x].back().e; int r = dec(e);
            if (r < 0) { badvar = -1; if constexpr (sizeof(E) == sizeof(Lin)) { const Lin& l = *(const Lin*)&c.t[x].back().e; for (int i = 0; i < NV; i++) if (l.a[i]) { badvar = i; break; } } return AMBIG; }
            if (r == 0) c.pop(x); else { c.t[x].back().e = e; c.touch(x); }
        }
        c.q = tr.q; c.d = tr.d;
    }
    int y = 1 - tr.d;          // written cell goes behind the head
    if (!c.t[y].empty() && c.t[y].back().s == tr.w) { addto(c.t[y].back().e, cnt); c.touch(y); if (big(c.t[y].back().e)) return FAIL; }
    else if (!c.t[y].empty() || tr.w != 0 || c.open[y]) c.push_raw(y, tr.w, cnt);
    return OK;
}

// apply the first matching rule. returns OK (applied), NONHALT (infinite rule), FAIL (none)
static int apply(Ctx& C, Cfg<ll>& c, int& used) {
    int x = c.d; if (c.t[x].empty()) return FAIL;
    auto it = C.idx.find(Ctx::ikey(c.q, c.d, c.t[x].back().s)); if (it == C.idx.end()) return FAIL;
    for (int id : it->second) {
        const Rule& r = C.rules[id]; bool ok = true; ll K = -1;
        for (int z = 0; z < 2 && ok; z++) {
            int n = c.t[z].size(), m = r.p[z].size();
            if (n < m || (r.closed[z] && n != m)) { ok = false; break; }
            for (int j = 0; j < m; j++) {
                const RB& b = r.p[z][j]; const auto& a = c.t[z][n - 1 - j];
                if (a.s != b.s || (b.var ? a.e < b.mn : a.e != b.mn)) { ok = false; break; }
                if (b.dl < 0) { ll kk = (a.e - b.mn) / (-b.dl) + 1; if (K < 0 || kk < K) K = kk; }
            }
        }
        if (!ok) continue;
        used = id;
        if (r.infinite) return NONHALT;
        if (K < 1) continue;
        for (int z = 0; z < 2; z++) {
            int n = c.t[z].size(), m = r.p[z].size();
            for (int j = 0; j < m; j++) if (r.p[z][j].dl) {
                __int128 v = (__int128)c.t[z][n - 1 - j].e + (__int128)K * r.p[z][j].dl;
                if (v > CAP || v < 1) return AMBIG;
                c.t[z][n - 1 - j].e = (ll)v;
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
        const Rule& r = C.rules[id]; bool ok = true; bool have = false; Lin K = Lin::K(0);
        Lin cand[16]; int nc = 0;
        for (int z = 0; z < 2 && ok; z++) {
            int n = c.t[z].size(), m = r.p[z].size();
            if (n < m || (c.open[z] && r.closed[z]) || (r.closed[z] && n != m)) { ok = false; break; }
            for (int j = 0; j < m; j++) {
                const RB& b = r.p[z][j]; const auto& a = c.t[z][n - 1 - j];
                if (a.s != b.s) { ok = false; break; }
                if (b.var) { if (a.e.c < b.mn) { ok = false; break; } }        // coefficients are >= 0 by construction
                else if (a.e.c != b.mn || !is_const(a.e)) { ok = false; break; }
                if (b.dl < 0) {
                    ll g = -b.dl; Lin k = Lin::K((a.e.c - b.mn) / g + 1);
                    for (int i = 0; i < NV; i++) { if (a.e.a[i] % g) { ok = false; ll x = a.e.a[i], y = g; while (y) { ll t = x % y; x = y; y = t; } C.divv = i; C.divf = g / x; break; } k.a[i] = a.e.a[i] / g; }
                    if (!ok) break;
                    if (nc < 16) cand[nc++] = k; else ok = false;
                }
            }
        }
        if (!ok) continue;
        used = id;
        if (r.infinite) return NONHALT;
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

// history entry of a symbolic run, for sub-rule discovery
struct HE { ll op; vector<ll> ex; ll gap; vector<ll> dl; };

static bool prove_rule(Ctx& C, const Cfg<ll>& now, const vector<ll>& dl, ll period, int D0, int D1, int level);

static void flat(const Cfg<ll>& c, vector<ll>& v) { v.clear(); v.reserve(c.nb()); for (int x = 0; x < 2; x++) for (auto& b : c.t[x]) v.push_back(b.e); }
static void flatc(const Cfg<Lin>& c, vector<ll>& v) { v.clear(); for (int x = 0; x < 2; x++) for (auto& b : c.t[x]) v.push_back(b.e.c); }

// sub-rule discovery inside a symbolic run: instantiate constants and prove
struct Sub {
    std::unordered_map<uint64_t, HE> h; int fails = 0;
    bool observe(Ctx& C, const Cfg<Lin>& c, ll op, int level) {
        if (!(opt.sub == 1 || C.subnow) || level >= 3 || fails > 6) return false;
        uint64_t sh = c.shape(); vector<ll> ex; flatc(c, ex);
        auto it = h.find(sh);
        if (it == h.end()) { h.emplace(sh, HE{op, ex, 0, {}}); return false; }
        HE& e = it->second; bool fire = false; vector<ll> d;
        if (e.ex.size() == ex.size()) {
            d.resize(ex.size()); bool neg = false;
            for (size_t i = 0; i < ex.size(); i++) { d[i] = ex[i] - e.ex[i]; if (d[i] < 0) neg = true; }
            fire = neg && d == e.dl;
        }
        ll gap = op - e.op; e.op = op; e.ex = ex; e.dl = d; e.gap = gap;
        if (!fire || (int)C.rules.size() >= opt.maxrules) return false;
        Cfg<ll> n; n.q = c.q; n.d = c.d;
        for (int x = 0; x < 2; x++) { n.open[x] = false; for (auto& b : c.t[x]) n.push_raw(x, b.s, b.e.c); }
        bool ok = prove_rule(C, n, d, gap, n.t[0].size(), n.t[1].size(), level + 1);
        if (!ok) fails++;
        return ok;
    }
};

// Try to prove the local rule suggested by configuration `now` and exponent deltas `dl`
// on the top D0 / D1 blocks.
static bool prove_rule(Ctx& C, const Cfg<ll>& now, const vector<ll>& dl, ll period, int D0, int D1, int level) {
    int n0 = now.t[0].size(), n1 = now.t[1].size();
    int D[2] = {D0, D1};
    for (int gen = opt.gen; ; gen = 1 << 30) {
        // block list top-first
        vector<RB> p[2]; vector<int> var[2]; int nv = 0; bool toomany = false;
        for (int x = 0; x < 2; x++) {
            int n = x ? n1 : n0, off = x ? n0 : 0;
            for (int j = 0; j < D[x]; j++) {
                const auto& b = now.t[x][n - 1 - j]; ll d = dl[off + n - 1 - j];
                RB r{b.s, false, b.e, d};
                int v = -1;
                if (d != 0 || b.e >= gen) {
                    if (nv >= NV) { if (d != 0) toomany = true; }
                    else { r.var = true; v = nv++; r.mn = std::max<ll>(std::max<ll>(1, 1 - d), std::min<ll>(b.e, 1)); if (d == 0) r.mn = 1; }
                }
                p[x].push_back(r); var[x].push_back(v);
            }
        }
        if (toomany) return false;
        bool closed[2] = {false, false};
        for (int attempt = 0; attempt < 12; attempt++) {
            Cfg<Lin> s; s.q = now.q; s.d = now.d;
            Lin goal[2][128];
            bool bad = false;
            for (int x = 0; x < 2; x++) {
                if ((int)p[x].size() > 128) return false;
                s.open[x] = !closed[x];
                for (int j = (int)p[x].size() - 1; j >= 0; j--) {
                    const RB& r = p[x][j]; Lin e = Lin::K(r.mn); if (r.var) e.a[var[x][j]] = 1;
                    s.push_raw(x, r.s, e);
                    Lin g = e; g.c += r.dl; if (g.c < 1) bad = true; goal[x][j] = g;
                }
            }
            if (bad) return false;
            s.low[0] = s.t[0].size(); s.low[1] = s.t[1].size();
            uint64_t target = s.shape();
            Trace tr; Sub sub; int badvar = -1, badkind = 0, side = 0;
            ll maxlen = 4 * period + 40; if (maxlen > 3000) maxlen = 3000;
            bool success = false;
            for (ll op = 0; op < maxlen; op++) {
                C.work++;
                int used = -1; int rc = apply(C, s, used);
                if (rc == OK) tr.rule(used);
                else if (rc == NONHALT) { badkind = FAIL; break; }
                else if (rc == AMBIG) { badkind = FAIL; break; }
                else {
                    if (sub.observe(C, s, op, level)) sub.h.clear();
                    int st = step(C, s, badvar);
                    if ((st & 255) == OPENREAD) { badkind = OPENREAD; side = st >> 8; break; }
                    if (st != OK) { badkind = st; break; }
                    tr.step();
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
                Rule r; r.q = now.q; r.d = now.d; r.infinite = true;
                for (int x = 0; x < 2; x++) {
                    // trim untouched deepest blocks (only for open sides)
                    int total = p[x].size(), untouched = closed[x] ? 0 : std::max(0, std::min(s.low[x], total));
                    bool zero = true; for (int j = total - untouched; j < total; j++) if (p[x][j].dl) zero = false;
                    if (!zero) untouched = 0;
                    r.p[x].assign(p[x].begin(), p[x].end() - untouched); r.closed[x] = closed[x];
                    for (auto& b : r.p[x]) if (b.dl < 0) r.infinite = false;
                }
                r.ops = tr.v;
                return C.add_rule(std::move(r));
            }
            if (C.over()) return false;
            if (badkind == OPENREAD) {
                // the proof needs blank tape beyond the pattern: only possible if the pattern is the whole side
                if (D[side] != (side ? n1 : n0) || closed[side]) return false;
                closed[side] = true; continue;
            }
            if (badkind == AMBIG && badvar >= 0) {
                bool done = false;
                for (int x = 0; x < 2; x++) for (size_t j = 0; j < p[x].size(); j++) if (var[x][j] == badvar) {
                    int n = x ? n1 : n0;
                    if (p[x][j].mn < now.t[x][n - 1 - (int)j].e) { p[x][j].mn++; done = true; }
                }
                if (done) continue;
            }
            break;
        }
        if (gen > (1 << 29)) break;
        bool any = false; for (int x = 0; x < 2; x++) for (auto& b : p[x]) if (b.var && b.dl == 0) any = true;
        if (!any) break;
    }
    return false;
}

struct Closure { vector<ll> base, g; vector<int> var; int tied; vector<int> ops; };

// S(x): blocks with var[i]>=0 have exponent base[i] + g[i]*x_var, others fixed at base[i].
// On failure the set is repaired (lower base, coarser step, extra variable, sub-rules) and re-tried.
static bool try_closure(Ctx& C, const Cfg<ll>& now, const vector<ll>& d, ll period, int mode, Closure& out) {
    vector<ll> base; flat(now, base); size_t n = base.size();
    vector<ll> g(n, 0); vector<int> var(n, -1); int nv = 0;
    for (size_t i = 0; i < n; i++) if (d[i] > 0) {
        if (mode == 0) { var[i] = 0; g[i] = d[i]; nv = 1; }                 // tied:  base + d*n
        else { if (nv >= NV) return false; var[i] = nv++; g[i] = mode == 1 ? d[i] : 1; }
    }
    size_t n0 = now.t[0].size(), n1 = now.t[1].size();
    const vector<ll> cur = base;          // invariant: cur[i] = base[i] + m_i*g[i] (tied: one m)
    ll m0 = 0; C.subnow = false;
    for (int it = 0; it <= opt.refine; it++) {
        Cfg<Lin> s; s.q = now.q; s.d = now.d;
        { size_t i = 0; for (int x = 0; x < 2; x++) for (auto& b : now.t[x]) { Lin e = Lin::K(base[i]); if (var[i] >= 0) e.a[var[i]] = g[i]; s.push_raw(x, b.s, e); i++; } }
        uint64_t target = s.shape();
        Trace tr; Sub sub; int badvar = -1; C.divv = -1; C.divf = 1;
        ll maxlen = 6 * period + 60; if (maxlen > 6000) maxlen = 6000;
        int returns = 0; bool ambig = false; bool repaired = false;
        for (ll op = 0; op < maxlen; op++) {
            C.work++;
            int used = -1; int rc = apply(C, s, used);
            if (rc == OK) tr.rule(used);
            else if (rc == NONHALT) { tr.rule(used); out = Closure{base, g, var, mode == 0, tr.v}; C.subnow = false; return true; }
            else if (rc == AMBIG) { ambig = true; break; }
            else {
                if (sub.observe(C, s, op, 0)) sub.h.clear();
                int st = step(C, s, badvar);
                if (st != OK) { ambig = (st & 255) == AMBIG; break; }
                tr.step();
                if (s.nb() > (int)n + 60) break;
            }
            if (s.shape() == target && s.q == now.q && s.d == now.d && s.t[0].size() == n0 && s.t[1].size() == n1) {
                bool ok = true; size_t i = 0; Lin f; bool fset = false;
                int lowi = -1, grow = -1; ll lowby = 0, growg = 1, growlow = 0;
                for (int x = 0; x < 2 && ok; x++) for (size_t j = 0; j < s.t[x].size(); j++, i++) {
                    const auto& b = s.t[x][j];
                    if (b.s != now.t[x][j].s) { ok = false; break; }
                    if (var[i] < 0) {
                        if (b.e.c != base[i] || !is_const(b.e)) { ok = false; grow = i; ll dd = b.e.c - base[i]; growg = dd > 0 && is_const(b.e) ? dd : 1; growlow = dd < 0 ? -dd : 0; }
                        continue;
                    }
                    Lin y = b.e; y.c -= base[i];
                    if (y.c < 0) { ok = false; lowi = i; lowby = -y.c; continue; }
                    if (y.c % g[i]) { ok = false; C.divv = var[i]; C.divf = 0; continue; }
                    y.c /= g[i]; bool dv = true;
                    for (int v = 0; v < NV; v++) { if (y.a[v] % g[i]) { dv = false; break; } y.a[v] /= g[i]; }
                    if (!dv) { ok = false; continue; }
                    if (mode == 0) { if (!fset) { f = y; fset = true; } else if (!eq(f, y)) { ok = false; } }
                }
                if (ok) { out = Closure{base, g, var, mode == 0, tr.v}; C.subnow = false; return true; }
                if (it < opt.refine && (lowi >= 0 || grow >= 0)) {
                    if (lowi >= 0) {            // lower the base: the current configuration stays in the set
                        ll m = (lowby + g[lowi] - 1) / g[lowi];
                        if (mode == 0) {
                            bool can = true; for (size_t q = 0; q < n; q++) if (var[q] >= 0 && base[q] - m * g[q] < 1) can = false;
                            if (can) { for (size_t q = 0; q < n; q++) if (var[q] >= 0) base[q] -= m * g[q]; m0 += m; repaired = true; }
                        } else if (base[lowi] - m * g[lowi] >= 1) { base[lowi] -= m * g[lowi]; repaired = true; }
                    } else if (var[grow] < 0) {  // a fixed block is not invariant: make it a variable
                        ll gg = mode == 2 ? 1 : growg;
                        if (mode == 0) {
                            ll nb = cur[grow] - m0 * gg;
                            if (nb >= 1) { var[grow] = 0; g[grow] = gg; base[grow] = nb; repaired = true; }
                        } else if (nv < NV) {
                            ll nb = growlow ? cur[grow] - (growlow + gg - 1) / gg * gg : cur[grow];
                            if (nb >= 1) { var[grow] = nv++; g[grow] = gg; base[grow] = nb; repaired = true; }
                        }
                    }
                    if (repaired) break;
                }
                if (++returns > 12) break;
            }
            if (C.over()) { C.subnow = false; return false; }
        }
        if (repaired) continue;
        if (it >= opt.refine) break;
        if (C.divv >= 0 && C.divf > 1) {        // coarsen the step of one variable (residue class of the current config)
            bool can = false, small = true; ll f = C.divf;
            for (size_t i = 0; i < n; i++) if (var[i] == C.divv) { can = true; if (g[i] * f > 64) small = false; }
            if (can && small) {
                ll m1 = m0 / f;
                for (size_t i = 0; i < n; i++) if (var[i] == C.divv) {
                    ll m = mode == 0 ? m1 : (cur[i] - base[i]) / g[i] / f;
                    g[i] *= f; base[i] = cur[i] - m * g[i];
                }
                if (mode == 0) m0 = m1;
                continue;
            }
        }
        if (ambig && opt.sub == 2 && !C.subnow) { C.subnow = true; continue; }
        break;
    }
    C.subnow = false;
    return false;
}

struct Result { int status; const char* reason; int k; Trace top; ll pre = 0; bool has_closure = false; Closure cl; ll ops = 0; };

// micro-simulate until the head crosses a block boundary congruent to off (mod k); load the tape as blocks
static bool preload(Ctx& C, Cfg<ll>& c, int k, int off, ll& pre) {
    static const int N = 1 << 14; static char tape[N]; memset(tape, 0, sizeof tape);
    int p = N / 2, q = 0, lo = p, hi = p;
    for (ll n = 1; n < 6000; n++) {
        int i = q * 6 + tape[p]; if (C.M.q6[i] < 0) return false;
        int d = C.M.d6[i]; tape[p] = C.M.w6[i]; q = C.M.q6[i]; p += d ? 1 : -1; lo = std::min(lo, p); hi = std::max(hi, p);
        int edge = d ? p : p + 1;               // boundary just crossed: between edge-1 and edge
        int m = ((edge - N / 2 - off) % k + k) % k;
        if (n >= 1 && m == 0) {
            auto blk = [&](int a) { uint32_t v = 0; for (int j = 0; j < k; j++) v += (a + j >= 0 && a + j < N ? tape[a + j] : 0) * C.M.pw[j]; return v; };
            int nl = (edge - lo + k - 1) / k, nr = (hi - edge + 1 + k - 1) / k; if (nl < 0) nl = 0; if (nr < 0) nr = 0;
            for (int x = 0; x < 2; x++) {
                int cnt = x ? nr : nl;
                for (int b = cnt - 1; b >= 0; b--) {     // deepest first
                    uint32_t v = blk(x ? edge + b * k : edge - (b + 1) * k);
                    if (c.t[x].empty() && v == 0) continue;
                    if (!c.t[x].empty() && c.t[x].back().s == v) c.t[x].back().e++; else c.push_raw(x, v, 1);
                }
            }
            c.q = q; c.d = d; pre = n; return true;
        }
    }
    return false;
}

struct H1 { ll op; vector<ll> ex; };
struct Hist {       // ring of the last cap visits; vector storage is reused between machines
    vector<H1> v; int cap = 0, n = 0, head = 0;
    void reset(int c) { cap = c; n = 0; head = 0; if ((int)v.size() < c) v.resize(c); }
    int size() const { return n; }
    const H1& operator[](int i) const { int j = head + i; return v[j >= cap ? j - cap : j]; }
    const H1& back() const { return (*this)[n - 1]; }
    void push(ll op, const vector<ll>& ex) { int j = head + n; if (j >= cap) j -= cap; v[j].op = op; v[j].ex = ex; if (n < cap) n++; else if (++head == cap) head = 0; }
};
struct ShapeInfo { Hist hist; int ctries = 0; ll nextc = 0; int rtries = 0; ll nextr = 0; };
struct ShapeTab {
    struct Slot { uint64_t key; uint32_t gen, idx; };
    vector<Slot> t; vector<ShapeInfo*> pool; uint32_t gen = 0, used = 0; int hcap = 4;
    void clear(int hc) { hcap = hc; used = 0; if (t.empty()) t.assign(1 << 12, Slot{0, 0, 0}); if (++gen == 0) { for (auto& s : t) s.gen = 0; gen = 1; } }
    static size_t h(uint64_t k) { return (size_t)((k * 0x9e3779b97f4a7c15ULL) >> 20); }
    ShapeInfo& get(uint64_t key) {
        size_t m = t.size() - 1, i = h(key) & m;
        for (;; i = (i + 1) & m) { if (t[i].gen != gen) break; if (t[i].key == key) return *pool[t[i].idx]; }
        if (used == pool.size()) pool.push_back(new ShapeInfo);
        ShapeInfo& S = *pool[used]; S.hist.reset(hcap); S.ctries = S.rtries = 0; S.nextc = S.nextr = 0;
        t[i] = Slot{key, gen, used++};
        if ((size_t)used * 2 > t.size()) {
            vector<Slot> o; o.swap(t); t.assign(o.size() * 2, Slot{0, 0, 0}); size_t mm = t.size() - 1;
            for (auto& s : o) if (s.gen == gen) { size_t j = h(s.key) & mm; while (t[j].gen == gen) j = (j + 1) & mm; t[j] = s; }
        }
        return S;
    }
};
static ShapeTab g_shapes;

static Result run_k(Ctx& C, int k, int off) {
    Result R; R.status = 'U'; R.k = k; R.reason = "ops";
    C.M.setk(k); C.subnow = false; C.dups = 0; C.rules.clear(); C.idx.clear(); C.work = 0;
    Cfg<ll> c;
    if (off && !preload(C, c, k, off, R.pre)) { R.reason = "nopre"; return R; }
    g_shapes.clear(std::max({2, opt.hist, 2 * opt.lags}));
    vector<ll> ex, d;
        int badvar;
    for (ll op = 0; op < opt.ops; op++) {
        C.work++;
        if (C.over()) { R.reason = "work"; break; }
        if ((op & 1023) == 1023 && std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - C.t0).count() > opt.tms) { R.reason = "time"; break; }
        R.ops = op;
        int used = -1; int rc = apply(C, c, used);
        if (rc == OK) R.top.rule(used);
        else if (rc == NONHALT) { R.top.rule(used); R.status = 'N'; R.reason = "infrule"; return R; }
        else if (rc == AMBIG) { R.reason = "overflow"; break; }
        else {
            int st = step(C, c, badvar);
            if (st == HALT) { if (k > 6) { R.reason = "bighalt"; return R; } R.status = 'H'; R.reason = "halt"; return R; }
            if (st == NONHALT) { R.status = 'N'; R.reason = "runaway"; return R; }
            if (st != OK) { R.reason = "overflow"; break; }
            R.top.step();
        }
        if (c.nb() > opt.maxblocks) { R.reason = "blocks"; break; }
        // ---- full-shape recurrence
        uint64_t sh = c.shape();
        ShapeInfo& S = g_shapes.get(sh);
        flat(c, ex);
        if (S.hist.size() && S.hist.back().ex.size() == ex.size()) {
            const H1& last = S.hist.back();
            size_t n = ex.size(); d.resize(n); bool neg = false, ppos = false;
            for (size_t i = 0; i < n; i++) { d[i] = ex[i] - last.ex[i]; if (d[i] < 0) neg = true; if (d[i] > 0) ppos = true; }
            // rule discovery: two consecutive equal deltas, visits lag apart
            if ((int)C.rules.size() < opt.maxrules && op >= S.nextr) {
                bool tried = false, proved = false; int nh = S.hist.size();
                for (int lag = 1; lag <= opt.lags && 2 * lag <= nh && !proved; lag++) {
                    const H1& A = S.hist[nh - lag]; const H1& B = S.hist[nh - 2 * lag];
                    if (A.ex.size() != n || B.ex.size() != n) continue;
                    bool same = true, ng = false; vector<ll> dl(n);
                    for (size_t i = 0; same && i < n; i++) { dl[i] = ex[i] - A.ex[i]; if (A.ex[i] - B.ex[i] != dl[i]) same = false; if (dl[i] < 0) ng = true; }
                    if (!same || !ng) continue;
                    tried = true; proved = prove_rule(C, c, dl, op - A.op, c.t[0].size(), c.t[1].size(), 0);
                }
                if (tried && !proved) { S.rtries++; S.nextr = op + (ll)(8 << std::min(S.rtries, 16)); }
            }
            // closure
            if (opt.closure && !neg && op >= S.nextc && S.hist.size() >= 1 && (!opt.front || c.t[c.d].empty())) {
                bool got = false;
                int nh = S.hist.size();
                for (int b = 1; b <= std::min(nh, opt.hist) && !got; b++) {
                    const H1& P = S.hist[nh - b]; if (P.ex.size() != n) continue;
                    vector<ll> dd(n); bool ok = true, zero = true; for (size_t i = 0; i < n; i++) { dd[i] = ex[i] - P.ex[i]; if (dd[i] < 0) ok = false; if (dd[i]) zero = false; }
                    if (!ok) continue;
                    if (zero) { // exact repetition of the configuration
                        R.status = 'N'; R.reason = "cycle"; R.has_closure = true;
                        R.cl.base = ex; R.cl.g.assign(n, 0); R.cl.var.assign(n, -1); R.cl.tied = 0;
                        // replay the last period as the closure trace
                        Trace tr; ll need = op - P.op; const vector<int>& v = R.top.v; vector<int> rev;
                        for (int j = (int)v.size() - 1; j >= 0 && need > 0; j--) {
                            if (v[j] < 0) { ll m = std::min<ll>(need, -v[j]); rev.push_back(-(int)m); need -= m; }
                            else { rev.push_back(v[j]); need--; }
                        }
                        std::reverse(rev.begin(), rev.end()); R.cl.ops = rev; return R;
                    }
                    for (int mode = 0; mode < 3 && !got; mode++) got = try_closure(C, c, dd, op - P.op, mode, R.cl);
                }
                if (got) { R.status = 'N'; R.reason = "closure"; R.has_closure = true; return R; }
                S.ctries++; S.nextc = op + (ll)(4 << std::min(S.ctries, 20));
            }
        }
        S.hist.push(op, ex);
    }
    return R;
}

// ---------------- output -----------------
static void jops(string& s, const vector<int>& v) { s += '['; for (size_t i = 0; i < v.size(); i++) { if (i) s += ','; s += std::to_string(v[i]); } s += ']'; }

static string certificate(Ctx& C, Result& R, ll id, const string& code) {
    // keep only rules reachable from the top trace / closure trace
    vector<char> need(C.rules.size(), 0);
    for (int v : R.top.v) if (v >= 0) need[v] = 1;
    if (R.has_closure) for (int v : R.cl.ops) if (v >= 0) need[v] = 1;
    // a rule's proof may only use earlier rules
    for (int i = (int)C.rules.size() - 1; i >= 0; i--) if (need[i]) for (int v : C.rules[i].ops) if (v >= 0) need[v] = 1;
    vector<int> map(C.rules.size(), -1); int m = 0; for (size_t i = 0; i < need.size(); i++) if (need[i]) map[i] = m++;
    auto remap = [&](const vector<int>& v) { vector<int> w = v; for (int& x : w) if (x >= 0) x = map[x]; return w; };
    string s = "{\"id\":" + std::to_string(id) + ",\"code\":\"" + code + "\",\"status\":\"" + (char)R.status + "\",\"k\":" + std::to_string(R.k) + ",\"reason\":\"" + R.reason + "\",\"pre\":" + std::to_string(R.pre) + ",\"rules\":[";
    bool first = true;
    for (size_t i = 0; i < C.rules.size(); i++) if (need[i]) {
        const Rule& r = C.rules[i]; if (!first) s += ','; first = false;
        s += "{\"q\":" + std::to_string(r.q) + ",\"d\":" + std::to_string(r.d) + ",\"closed\":[" + std::to_string(r.closed[0]) + "," + std::to_string(r.closed[1]) + "]";
        for (int x = 0; x < 2; x++) {
            s += x ? ",\"R\":[" : ",\"L\":[";
            for (size_t j = 0; j < r.p[x].size(); j++) { const RB& b = r.p[x][j]; if (j) s += ','; s += "[" + std::to_string(b.s) + "," + std::to_string((int)b.var) + "," + std::to_string(b.mn) + "," + std::to_string(b.dl) + "]"; }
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
        else if (k == "--depth") opt.depth = atoi(v.c_str()); else if (k == "--closure") opt.closure = atoi(v.c_str());
        else if (k == "--sub") opt.sub = atoi(v.c_str()); else if (k == "--refine") opt.refine = atoi(v.c_str()); else if (k == "--hist") opt.hist = atoi(v.c_str());
        else if (k == "--lags") opt.lags = atoi(v.c_str());
        else if (k == "--maxrules") opt.maxrules = atoi(v.c_str()); else if (k == "--tms") opt.tms = atof(v.c_str());
        else { fprintf(stderr, "unknown option %s\n", a.c_str()); return 2; }
    }
    if (certf.empty()) certf = out + ".cert.jsonl";
    vector<string> M; { FILE* f = fopen(list.c_str(), "r"); if (!f) { perror("list"); return 1; } char b[256]; while (fgets(b, sizeof b, f)) { b[strcspn(b, "\r\n")] = 0; if (*b) M.push_back(b); } fclose(f); }
    vector<ll> ids; if (idsf.empty()) for (size_t i = 0; i < M.size(); i++) ids.push_back(i);
    else { FILE* f = fopen(idsf.c_str(), "r"); if (!f) { perror("ids"); return 1; } ll x; while (fscanf(f, "%lld", &x) == 1) ids.push_back(x); fclose(f); }
    std::unordered_set<ll> done; { FILE* f = fopen(out.c_str(), "r"); if (f) { static char b[4096]; while (fgets(b, sizeof b, f)) if (strstr(b, "\t$")) done.insert(atoll(b)); fclose(f); } }
    FILE* fo = fopen(out.c_str(), "a"); FILE* fc = fopen(certf.c_str(), "a"); if (!fo || !fc) { perror("out"); return 1; }
    for (size_t n = part; n < ids.size(); n += nparts) {
        ll id = ids[n]; if (done.count(id)) continue;
        Ctx C; if (!C.M.parse(M[id].c_str())) { fprintf(stderr, "bad machine %lld\n", id); continue; }
        C.t0 = std::chrono::steady_clock::now();
        Result R; R.status = 'U'; R.reason = "none"; ll work = 0; string why;
        for (auto& kk : opt.ks) {
            R = run_k(C, kk.first, kk.second); work += C.work;
            why += std::string(why.empty() ? "" : "/") + R.reason;
            if (R.status != 'U' || !strcmp(R.reason, "time")) break;
        }
        double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - C.t0).count();
        if (R.status != 'U') {
            string s = certificate(C, R, id, M[id]); fwrite(s.data(), 1, s.size(), fc); fflush(fc);
            fprintf(fo, "%lld\t%c\t0\t%.2f\treason=%s k=%d ops=%lld work=%lld rules=%zu\t$\n", id, R.status, ms, R.reason, R.k, R.ops, work, C.rules.size());
        } else fprintf(fo, "%lld\tU\t0\t%.2f\treason=%s work=%lld rules=%zu dups=%d\t$\n", id, ms, why.c_str(), work, C.rules.size(), C.dups);
        fflush(fo);
    }
    fclose(fo); fclose(fc); return 0;
}
