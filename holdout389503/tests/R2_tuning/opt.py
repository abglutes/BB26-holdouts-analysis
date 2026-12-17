import re
s=open('rulep.cpp').read()
def sub(a,b,c=1):
    global s
    assert s.count(a)==c,(a,s.count(a)); s=s.replace(a,b)
# flat open-addressing shape table with pooled histories
sub("struct H1 { ll op; vector<ll> ex; };\nstruct ShapeInfo { vector<H1> hist; int ctries = 0; ll nextc = 0; int rtries = 0; ll nextr = 0; ll count = 0; };\n",
"""struct H1 { ll op; vector<ll> ex; };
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
""")
sub("int sub = 0;           //","int lags = 1;          // rule discovery compares visits b apart, b = 1..lags\n    int sub = 0;           //")
sub("std::unordered_map<uint64_t, ShapeInfo> shapes; shapes.reserve(1024);","g_shapes.clear(std::max({2, opt.hist, 2 * opt.lags}));\n    vector<ll> ex, d;")
sub("std::unordered_map<uint64_t, ShapeInfo> locals;\n","")
a=s.index("        uint64_t sh = c.shape();\n        ShapeInfo& S"); b=s.index("            // closure\n", a)
s=s[:a]+"""        uint64_t sh = c.shape();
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
"""+s[b:]
sub("const H1& P = S.hist[nh - b]; if (P.ex.size() != n) continue;","const H1& P = S.hist[nh - b]; if (P.ex.size() != n) continue;")
a=s.index("        S.hist.push_back({op, ex});"); b=s.index("    return R;\n}\n\n// ---------------- output")
s=s[:a]+"        S.hist.push(op, ex);\n    }\n"+s[b:]
sub('static void flat(const Cfg<ll>& c, vector<ll>& v) { v.clear();','static void flat(const Cfg<ll>& c, vector<ll>& v) { v.clear(); v.reserve(c.nb());')
sub('else if (k == "--maxrules")','else if (k == "--lags") opt.lags = atoi(v.c_str());\n        else if (k == "--maxrules")')
open('rulep2.cpp','w').write(s)
