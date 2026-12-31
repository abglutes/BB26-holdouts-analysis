// randomised test of formula arithmetic: prints an expression in prefix form and what num.h says about it
#include <cstdio>
#include <random>
#include "num.h"
std::mt19937_64 rng(1);
static long R(long a, long b) { return a + (long)(rng() % (b - a + 1)); }
int main() {
    MAXBITS = 64;
    for (int it = 0; it < 200000; it++) {
        std::string e; Num x;
        try {
            long m = R(2, 9), K = R(40, 3000), a = R(1, 500), b = R(-1000, 1000);
            Num p = npow(m, Num(K)); x = nadd(nmuls(p, a), Num(b)); e = "+ * " + std::to_string(a) + " ^ " + std::to_string(m) + " " + std::to_string(K) + " " + std::to_string(b);
            int steps = R(1, 5);
            for (int s = 0; s < steps; s++) {
                int op = R(0, 4);
                if (op == 0) { long c = R(-50, 50); x = nmuls(x, c); e = "* " + std::to_string(c) + " " + e; }
                else if (op == 1) { long c = R(-100000, 100000); x = nadd(x, Num(c)); e = "+ " + std::to_string(c) + " " + e; }
                else if (op == 2) { long g = R(2, 30), r = nmod(x, g); x = ndivx(nsub(x, Num(r)), g); e = "/ " + e + " " + std::to_string(g); }
                else if (op == 3) { long mm = R(2, 9), KK = R(40, 3000), c = R(-20, 20); x = nadd(x, nmuls(npow(mm, Num(KK)), c)); e = "+ " + e + " * " + std::to_string(c) + " ^ " + std::to_string(mm) + " " + std::to_string(KK); }
                else { long mm = R(2, 4), KK = R(40, 500); x = nmul(x, npow(mm, Num(KK))); e = "* " + e + " ^ " + std::to_string(mm) + " " + std::to_string(KK); }
            }
            long M = R(2, 100000);
            long md = nmod(x, M); printf("M %ld %ld %s\n", M, md, e.c_str());
            int s; try { s = nsign(x); printf("S %d %s\n", s, e.c_str()); } catch (NumFail&) {}
            // tower: m^x
            if (R(0, 9) == 0 && nsign(x) > 0 && K < 400 && x.form()) { }
        } catch (NumFail&) {}
    }
    // towers m^(m2^K + c) mod M
    for (int it = 0; it < 20000; it++) {
        long m = R(2, 9), m2 = R(2, 9), K = R(70, 90), c = R(-100, 100), M = R(2, 5000);
        try { Num E = nadd(npow(m2, Num(K)), Num(c)); Num x = npow(m, E);
              printf("T %ld %ld %ld %ld %ld %ld\n", M, nmod(x, M), m, m2, K, c); } catch (NumFail& f) {}
    }
}
