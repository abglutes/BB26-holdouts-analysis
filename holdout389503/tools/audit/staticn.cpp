// staticn: can `bbx macro --k=K --off=0` EVER output N for a machine, at any iteration cap?
// Its only N exits are (a) a block-table entry that loops inside the block, (b) runaway: a chain step on an
// empty (all-blank) side, i.e. entry (state s, side, blank block) leaving in the same direction and state s.
// If the table has neither, N is impossible. Output: id  flags  (bit0: some blank-forward entry, bit1: some loop entry)
#include "common.h"
#include "macro.h"
int main(int argc, char** argv) {
  Args A; A.parse(argc, argv, 1); int K = A.i("k", 6); u32 NB = 1; for (int i = 0; i < K; i++) NB *= 6;
  vector<string> L; { ifstream f(A.s("list")); string l; while (getline(f, l)) if (!l.empty()) L.push_back(l); }
  ifstream f(A.s("ids")); u32 id; u64 icap = min<u64>(2ULL * K * NB + 2, 20000000ULL);
  while (f >> id) {
    TM m; parseTM(L[id], m); MacroSim S(m, K, icap, 2000000, true); int fl = 0;
    for (int s = 0; s < 2; s++) for (int side = 0; side < 2; side++) {
      BlkRes r = S.run(s, side ? K - 1 : 0, 0);
      if (!r.halt && !r.loop && (r.dir > 0 ? 1 : 0) == (side ^ 1) && r.ns == s) fl |= 1;
    }
    for (u32 v = 0; v < NB && !(fl & 2); v++) for (int s = 0; s < 2 && !(fl & 2); s++) for (int side = 0; side < 2; side++)
      if (S.run(s, side ? K - 1 : 0, v).loop) { fl |= 2; break; }
    printf("%u %d\n", id, fl);
  }
}
