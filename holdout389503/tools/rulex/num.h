// num.h -- exact integers for exponent counts: int64 fast path -> GMP -> formula form (session 15).
//  Formula form ("exp-sum"):  value = (c0 + SUM_i c_i * m_i^{E_i}) / den,   E_i itself a Num (towers nest).
//  Used only when a value would exceed MAXBITS bits. Every operation is exact; anything that cannot be
//  decided exactly (order of two incomparable towers, products of different bases) throws NumFail,
//  which makes the prover give up on that attempt -- never guess.
#pragma once
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <string>
#include <vector>
#include <memory>
#include <utility>
#include <algorithm>

// ---- GMP (no headers on the build host: declare the stable mpz ABI by hand, link libgmp.so.10)
struct Mpz { int alloc; int size; unsigned long* d; };
extern "C" {
void __gmpz_init(Mpz*); void __gmpz_clear(Mpz*); void __gmpz_set(Mpz*, const Mpz*); void __gmpz_set_si(Mpz*, long);
void __gmpz_add(Mpz*, const Mpz*, const Mpz*); void __gmpz_sub(Mpz*, const Mpz*, const Mpz*); void __gmpz_mul(Mpz*, const Mpz*, const Mpz*);
void __gmpz_mul_si(Mpz*, const Mpz*, long); unsigned long __gmpz_fdiv_q_ui(Mpz*, const Mpz*, unsigned long);
unsigned long __gmpz_fdiv_ui(const Mpz*, unsigned long); int __gmpz_cmp(const Mpz*, const Mpz*); int __gmpz_cmp_si(const Mpz*, long);
size_t __gmpz_sizeinbase(const Mpz*, int); long __gmpz_get_si(const Mpz*); void __gmpz_ui_pow_ui(Mpz*, unsigned long, unsigned long);
char* __gmpz_get_str(char*, int, const Mpz*); double __gmpz_get_d_2exp(long*, const Mpz*);
}

struct NumFail { const char* why; };
static long MAXBITS = 1 << 16;          // above this a value is kept as a formula
static const int FORM_TERMS = 24;       // formula size limit
static const int FORM_DEPTH = 6;        // tower height limit

struct Form;
struct Num {
    long v = 0;                          // used when !b && !f
    Mpz* b = nullptr;
    std::shared_ptr<const Form> f;
    Num() {}
    Num(long x) : v(x) {}
    Num(const Num& o) : v(o.v), f(o.f) { if (o.b) { b = new Mpz; __gmpz_init(b); __gmpz_set(b, o.b); } }
    Num(Num&& o) noexcept : v(o.v), b(o.b), f(std::move(o.f)) { o.b = nullptr; o.v = 0; }
    Num& operator=(const Num& o) {
        if (this == &o) return *this;
        v = o.v; f = o.f;
        if (o.b) { if (!b) { b = new Mpz; __gmpz_init(b); } __gmpz_set(b, o.b); } else drop();
        return *this;
    }
    Num& operator=(Num&& o) noexcept { if (this != &o) { drop(); v = o.v; b = o.b; f = std::move(o.f); o.b = nullptr; o.v = 0; } return *this; }
    ~Num() { drop(); }
    void drop() { if (b) { __gmpz_clear(b); delete b; b = nullptr; } }
    bool small() const { return !b && !f; }
    bool form() const { return (bool)f; }
};

struct Term { Num c; long m; Num e; };
struct Form { Num c0; std::vector<Term> t; long den = 1; int depth = 1; };

// RAII temporary
struct Tmp { Mpz z; Tmp() { __gmpz_init(&z); } ~Tmp() { __gmpz_clear(&z); } };
static inline const Mpz* asz(const Num& x, Tmp& t) { if (x.b) return x.b; __gmpz_set_si(&t.z, x.v); return &t.z; }
static inline Num fromz(const Mpz* z) {
    size_t bits = __gmpz_sizeinbase(z, 2);
    if (bits < 62) return Num(__gmpz_get_si(z));
    Num r; r.b = new Mpz; __gmpz_init(r.b); __gmpz_set(r.b, z); return r;
}
static inline int zsign(const Mpz* z) { return z->size > 0 ? 1 : z->size < 0 ? -1 : 0; }

static Num nadd(const Num& x, const Num& y);
static Num nmuls(const Num& x, long k);
static Num nsub(const Num& x, const Num& y);
static Num nmul(const Num& x, const Num& y);
static int nsign(const Num& x);
static int ncmp(const Num& x, const Num& y);
static long nmod(const Num& x, long M);
static bool neq_struct(const Num& x, const Num& y);
static double nlog2(const Num& x);
static long nbits(const Num& x);
static int ncmp(const Num& x, const Num& y);

static inline bool neq_struct(const Num& x, const Num& y) {
    if (x.f || y.f) {
        if (!x.f || !y.f) return false;
        if (x.f == y.f) return true;
        if (x.f->den != y.f->den || x.f->t.size() != y.f->t.size() || !neq_struct(x.f->c0, y.f->c0)) return false;
        for (auto& a : x.f->t) { bool hit = false; for (auto& b : y.f->t) if (a.m == b.m && neq_struct(a.e, b.e) && neq_struct(a.c, b.c)) { hit = true; break; } if (!hit) return false; }
        return true;
    }
    if (x.small() && y.small()) return x.v == y.v;
    Tmp a, b; return __gmpz_cmp(asz(x, a), asz(y, b)) == 0;
}

static long gcdl(long a, long b) { while (b) { long t = a % b; a = b; b = t; } return a < 0 ? -a : a; }

static Num mkform(Form&& F) {
    // drop zero terms, merge, normalise
    std::vector<Term> u;
    for (auto& t : F.t) {
        bool hit = false;
        for (auto& s : u) if (s.m == t.m && neq_struct(s.e, t.e)) { s.c = nadd(s.c, t.c); hit = true; break; }
        if (!hit) u.push_back(t);
    }
    F.t.clear();
    for (auto& t : u) if (nsign(t.c) != 0) F.t.push_back(t);
    if ((int)F.t.size() > FORM_TERMS) throw NumFail{"terms"};
    if (F.t.empty()) {
        if (F.den == 1) return F.c0;
        if (F.c0.form()) throw NumFail{"nested-const"};
        Tmp a; Tmp q; if (__gmpz_fdiv_q_ui(&q.z, asz(F.c0, a), F.den) != 0) throw NumFail{"inexact"};
        return fromz(&q.z);
    }
    F.depth = 1;
    for (auto& t : F.t) if (t.e.form() && t.e.f->depth + 1 > F.depth) F.depth = t.e.f->depth + 1;
    if (F.depth > FORM_DEPTH) throw NumFail{"depth"};
    Num r; r.f = std::make_shared<const Form>(std::move(F)); return r;
}

static inline Form asform(const Num& x) { if (x.f) return *x.f; Form F; F.c0 = x; F.den = 1; return F; }

static inline Num nadd(const Num& x, const Num& y) {
    if (x.small() && y.small()) { long r; if (!__builtin_add_overflow(x.v, y.v, &r) && r > -(1L << 61) && r < (1L << 61)) return Num(r); }
    if (!x.f && !y.f) { Tmp a, b, r; __gmpz_add(&r.z, asz(x, a), asz(y, b)); return fromz(&r.z); }
    Form X = asform(x), Y = asform(y);
    long g = gcdl(X.den, Y.den), mx = Y.den / g, my = X.den / g;
    __int128 nd = (__int128)X.den * mx; if (nd > (1L << 40)) throw NumFail{"den"};
    Form F; F.den = (long)nd;
    F.c0 = nadd(nmuls(X.c0, mx), nmuls(Y.c0, my));
    for (auto& t : X.t) F.t.push_back(Term{nmuls(t.c, mx), t.m, t.e});
    for (auto& t : Y.t) F.t.push_back(Term{nmuls(t.c, my), t.m, t.e});
    return mkform(std::move(F));
}
static inline Num nmuls(const Num& x, long k) {
    if (k == 1) return x;
    if (k == 0) return Num(0);
    if (x.small()) { long r; if (!__builtin_mul_overflow(x.v, k, &r) && r > -(1L << 61) && r < (1L << 61)) return Num(r); }
    if (!x.f) { Tmp a, r; __gmpz_mul_si(&r.z, asz(x, a), k); return fromz(&r.z); }
    Form F = *x.f; F.c0 = nmuls(F.c0, k); for (auto& t : F.t) t.c = nmuls(t.c, k);
    return mkform(std::move(F));
}
static inline Num nsub(const Num& x, const Num& y) { return nadd(x, nmuls(y, -1)); }

// exact division by a small positive d (caller guarantees divisibility via nmod)
static Num ndivx(const Num& x, long d) {
    if (d == 1) return x;
    if (x.small()) { if (x.v % d) throw NumFail{"inexact"}; return Num(x.v / d); }
    if (!x.f) { Tmp a, q; if (__gmpz_fdiv_q_ui(&q.z, asz(x, a), d) != 0) throw NumFail{"inexact"}; return fromz(&q.z); }
    Form F = *x.f;
    __int128 nd = (__int128)F.den * d; if (nd > (1L << 40)) throw NumFail{"den"};
    F.den = (long)nd;
    Num r; r.f = std::make_shared<const Form>(std::move(F)); return r;
}

// base^E mod M for E >= 64 possibly a formula: the sequence is eventually periodic (preperiod <= log2 M)
static long powmod_num(long base, const Num& E, long M) {
    if (M == 1) return 0;
    if (!E.f) {
        // square and multiply over the bits of E
        Tmp a; const Mpz* z = asz(E, a);
        if (zsign(z) < 0) throw NumFail{"negexp"};
        long nl = z->size; unsigned __int128 r = 1, bm = ((base % M) + M) % M;
        for (long i = nl - 1; i >= 0; i--) for (int bit = 63; bit >= 0; bit--) { r = r * r % M; if ((z->d[i] >> bit) & 1) r = r * bm % M; }
        return (long)r;
    }
    if (M > (1L << 22)) throw NumFail{"modulus"};
    if (ncmp(E, Num(64)) < 0) throw NumFail{"small-form-exponent"};
    std::vector<long> seen(M, -1), seq; long cur = 1 % M, i = 0;
    long bm = ((base % M) + M) % M;
    while (seen[cur] < 0) { seen[cur] = i++; seq.push_back(cur); cur = (long)((__int128)cur * bm % M); }
    long pre = seen[cur], per = i - pre;
    long idx = pre + ((nmod(E, per) - pre) % per + per) % per;     // E is astronomically larger than pre
    return seq[idx];
}
static inline long nmod(const Num& x, long M) {
    if (M <= 0) throw NumFail{"badmod"};
    if (M == 1) return 0;
    if (x.small()) { long r = x.v % M; return r < 0 ? r + M : r; }
    if (!x.f) return (long)__gmpz_fdiv_ui(x.b, M);
    const Form& F = *x.f;
    __int128 MM = (__int128)M * F.den; if (MM > (1L << 40)) throw NumFail{"modulus"};
    long mm = (long)MM; __int128 s = nmod(F.c0, mm);
    for (auto& t : F.t) s = (s + (__int128)nmod(t.c, mm) * powmod_num(t.m, t.e, mm)) % mm;
    if (s % F.den) throw NumFail{"inexact"};
    return (long)(s / F.den);
}

// log2 of |x| as a double; +inf when not representable
static inline double nlog2(const Num& x) {
    if (x.small()) return x.v ? log2((double)labs(x.v)) : -1e300;
    if (!x.f) { long e; double d = __gmpz_get_d_2exp(&e, x.b); return (double)e + log2(fabs(d)); }
    double best = -1e300;
    for (auto& t : x.f->t) {
        double le = nlog2(t.e);
        double v = le > 1000 ? INFINITY : (t.e.f ? INFINITY : exp2(le) * log2((double)t.m)) + nlog2(t.c);
        if (v > best) best = v;
    }
    return best;
}

// upper bound on the bit length of a non-formula value
static inline long nbits(const Num& x) {
    if (x.f) throw NumFail{"coef-form"};
    if (x.small()) { long a = labs(x.v); return a ? 64 - __builtin_clzl(a) : 0; }
    return (long)__gmpz_sizeinbase(x.b, 2);
}
// sign of a formula: find one term that provably exceeds everything else together.
//   m_a^{E_a} >= m_b^{E_b} * 2^B  holds if  E_a >= r*E_b + B  where r is the least integer with m_a^r >= m_b.
static inline int nsign(const Num& x) {
    if (x.small()) return (x.v > 0) - (x.v < 0);
    if (!x.f) return zsign(x.b);
    const Form& F = *x.f;
    long B = 8 + 6;                          // margin: at most 2^5 summands
    long cb = nbits(F.c0);
    for (auto& t : F.t) cb = std::max(cb, nbits(t.c));
    B += cb;
    for (auto& a : F.t) {
        if (ncmp(a.e, Num(B)) < 0) continue;
        bool all = true;
        for (auto& o : F.t) {
            if (&o == &a) continue;
            long r = 1; { long p = a.m; while (p < o.m) { p *= a.m; r++; } }
            if (ncmp(a.e, nadd(nmuls(o.e, r), Num(B))) < 0) { all = false; break; }
        }
        if (all) return nsign(a.c);
    }
    throw NumFail{"order"};
}
static inline int ncmp(const Num& x, const Num& y) {
    if (x.small() && y.small()) return (x.v > y.v) - (x.v < y.v);
    if (!x.f && !y.f) { Tmp a, b; int c = __gmpz_cmp(asz(x, a), asz(y, b)); return (c > 0) - (c < 0); }
    return nsign(nsub(x, y));
}

// product; formulas only multiply when every cross term has a single base
static inline Num nmul(const Num& x, const Num& y) {
    if (x.small()) return nmuls(y, x.v);
    if (y.small()) return nmuls(x, y.v);
    if (!x.f && !y.f) { if (__gmpz_sizeinbase(x.b, 2) + __gmpz_sizeinbase(y.b, 2) > (size_t)(4 * MAXBITS)) throw NumFail{"big-product"}; Tmp r; __gmpz_mul(&r.z, x.b, y.b); return fromz(&r.z); }
    Form X = asform(x), Y = asform(y);
    __int128 nd = (__int128)X.den * Y.den; if (nd > (1L << 40)) throw NumFail{"den"};
    Form F; F.den = (long)nd; F.c0 = nmul(X.c0, Y.c0);
    for (auto& t : X.t) F.t.push_back(Term{nmul(t.c, Y.c0), t.m, t.e});
    for (auto& t : Y.t) F.t.push_back(Term{nmul(t.c, X.c0), t.m, t.e});
    for (auto& a : X.t) for (auto& b : Y.t) {
        if (a.m != b.m) throw NumFail{"mixed-bases"};
        F.t.push_back(Term{nmul(a.c, b.c), a.m, nadd(a.e, b.e)});
    }
    return mkform(std::move(F));
}

// m^K (K >= 0, may be huge)
static Num npow(long m, const Num& K) {
    if (m == 1) return Num(1);
    double lm = log2((double)m);
    if (K.small() && (double)K.v * lm <= (double)MAXBITS) { Tmp r; __gmpz_ui_pow_ui(&r.z, m, K.v); return fromz(&r.z); }
    // pull common prime-power bases down to their root so that 4^K and 2^J can merge
    long base = m; int pw = 1;
    for (long p = 2; p * p <= m; p++) { long t = m; int c = 0; while (t % p == 0) { t /= p; c++; } if (c > 1 && t == 1) { base = p; pw = c; break; } }
    Form F; F.c0 = Num(0); F.den = 1; F.t.push_back(Term{Num(1), base, nmuls(K, pw)});
    return mkform(std::move(F));
}

static std::string nstr(const Num& x) {
    if (x.small()) return std::to_string(x.v);
    if (!x.f) { std::string s(__gmpz_sizeinbase(x.b, 10) + 3, 0); __gmpz_get_str(&s[0], 10, x.b); s.resize(strlen(s.c_str())); return s; }
    std::string s = "(" + nstr(x.f->c0);
    for (auto& t : x.f->t) s += "+" + nstr(t.c) + "*" + std::to_string(t.m) + "^" + nstr(t.e);
    s += ")/" + std::to_string(x.f->den);
    return s;
}
