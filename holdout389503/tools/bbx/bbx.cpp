// bbx -- accelerator suite driver. Usage: bbx <engine> --list=F [--ids=F] --out=F [--part=p --nparts=n] [engine params]
// Output lines (TSV): idx status steps ms info     status: H halt / N proved non-halting / U undecided
// Restartable: indices already present in --out are skipped; each result is flushed on write.
#include "common.h"
#include "direct.h"
#ifdef HAVE_MACRO
#include "macro.h"
#endif
#ifdef HAVE_HASH
#include "hashlife.h"
#endif

int main(int argc, char** argv) {
  if (argc < 2) { fprintf(stderr, "usage: bbx engine --list=.. --out=..\n"); return 2; }
  string eng = argv[1]; Args A; A.parse(argc, argv, 2);
  Engine E = nullptr;
  if (eng == "direct") E = eng_direct;
#ifdef HAVE_MACRO
  if (eng == "macro") E = eng_macro;
#endif
#ifdef HAVE_HASH
  if (eng == "hash") E = eng_hash;
#endif
  if (!E) { fprintf(stderr, "unknown engine %s\n", eng.c_str()); return 2; }
  signal(SIGINT, onsig); signal(SIGTERM, onsig);
  vector<string> lines; { ifstream f(A.s("list")); string l; while (getline(f, l)) { if (!l.empty() && l.back() == '\r') l.pop_back(); if (!l.empty()) lines.push_back(l); } }
  vector<u32> ids;
  if (A.s("ids") != "") { ifstream f(A.s("ids")); u64 x; while (f >> x) ids.push_back(x); }
  else for (u32 i = 0; i < lines.size(); i++) ids.push_back(i);
  int part = A.i("part", 0), nparts = A.i("nparts", 1);
  string out = A.s("out"); unordered_set<u32> done;
  { ifstream f(out); string l; while (getline(f, l)) { if (l.empty() || l.back() != '$') continue; done.insert((u32)atoll(l.c_str())); } }
  FILE* fo = fopen(out.c_str(), "a"); if (!fo) { perror("out"); return 1; }
  u64 cnt = 0, nh = 0, nn = 0, nu = 0; double tot = 0; u64 limit = A.u("limit", ~0ULL);
  for (size_t k = 0; k < ids.size() && !g_stop; k++) {
    if ((int)(k % nparts) != part) continue;
    u32 id = ids[k]; if (done.count(id)) continue;
    if (cnt >= limit) break;
    TM m; if (!parseTM(lines[id], m)) { fprintf(stderr, "bad line %u\n", id); continue; }
    double t0 = cpuMs(); g_t0 = t0; Res r = E(m, A); double ms = cpuMs() - t0; tot += ms; cnt++;
    string st = r.ovf ? string(">=2^") + to_string((int)r.lg) : u128s(r.steps);
    fprintf(fo, "%u\t%c\t%s\t%.2f\t%s\t$\n", id, r.st, st.c_str(), ms, r.info.c_str()); fflush(fo);
    (r.st == 'H' ? nh : r.st == 'N' ? nn : nu)++;
  }
  fclose(fo);
  fprintf(stderr, "[%s part %d/%d] ran=%llu H=%llu N=%llu U=%llu cpu=%.1fs%s\n", eng.c_str(), part, nparts, (unsigned long long)cnt, (unsigned long long)nh, (unsigned long long)nn, (unsigned long long)nu, tot / 1e3, g_stop ? " (interrupted; restartable)" : "");
  return 0;
}
