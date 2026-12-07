// d2 -- multi-lane direct simulator driver.  Usage:
//   d2 --list=F [--ids=F] --out=F [--part=p --nparts=n] [--steps=S] [--lanes=K] [--batch=B] [--tcyc=1] [--bcyc=1]
//      [--tape=BYTES] [--ms=CPUMS] [--snap0=STEPS] [--limit=N]
// Output (TSV, same as bbx): id status steps cpu_ms info $   (H halt, N proved non-halting, U undecided; steps = exact steps executed)
// Restartable: ids already present in --out are skipped; every result is flushed when written.
#include "common.h"
#include "direct2.h"

int main(int argc, char** argv) {
  Args A; A.parse(argc, argv, 1);
  D2Cfg C; C.maxsteps = A.u("steps", 1000000000ULL); C.K = A.i("lanes", 4); C.B = A.i("batch", 1024);
  C.tcyc = A.i("tcyc", 1); C.bcyc = A.i("bcyc", 1); C.maxtape = A.u("tape", 1ULL << 28); C.maxms = A.dbl("ms", 0); C.snap0 = A.u("snap0", 8192);
  if (C.K < 1 || C.K > 8) { fprintf(stderr, "lanes 1..8\n"); return 2; }
  signal(SIGINT, onsig); signal(SIGTERM, onsig);
  vector<string> lines; { ifstream f(A.s("list")); string l; while (getline(f, l)) { if (!l.empty() && l.back() == '\r') l.pop_back(); if (!l.empty()) lines.push_back(l); } }
  vector<u32> ids;
  if (A.s("ids") != "") { ifstream f(A.s("ids")); u64 x; while (f >> x) ids.push_back(x); } else for (u32 i = 0; i < lines.size(); i++) ids.push_back(i);
  int part = A.i("part", 0), nparts = A.i("nparts", 1);
  string out = A.s("out"); unordered_set<u32> done;
  { ifstream f(out); string l; while (getline(f, l)) { if (l.empty() || l.back() != '$') continue; done.insert((u32)atoll(l.c_str())); } }
  vector<u32> todo; for (size_t k = 0; k < ids.size(); k++) { if ((int)(k % nparts) != part) continue; if (!done.count(ids[k])) todo.push_back(ids[k]); }
  if (A.s("limit") != "" && todo.size() > A.u("limit", 0)) todo.resize(A.u("limit", 0));
  FILE* fo = fopen(out.c_str(), "a"); if (!fo) { perror("out"); return 1; }
  int K = C.K; vector<Lane*> lane(K); for (int k = 0; k < K; k++) lane[k] = new Lane();
  Lane dummy; { TM m; parseTM("1RB1RB1RB1RB1RB1RB_1RB1RB1RB1RB1RB1RB", m); d2_setup(dummy, m); dummy.size = 4096; dummy.tape = (u8*)calloc(4096, 1); dummy.pos = 2048; dummy.idx = 12; dummy.active = false; }
  size_t next = 0; u64 nh = 0, nn = 0, nu = 0, nrun = 0; double totcpu = 0;
  double tlast = cpuMs(), tstart = tlast;
  auto fill = [&](Lane& L) -> bool {
    while (next < todo.size()) {
      u32 id = todo[next++]; TM m; if (!parseTM(lines[id], m)) { fprintf(stderr, "bad line %u\n", id); continue; }
      d2_start(L, id, m, C); if (!d2_room(L, C)) { L.active = false; continue; } return true;
    }
    L.active = false; return false;
  };
  for (int k = 0; k < K; k++) fill(*lane[k]);
  Lane* run[8];
  while (!g_stop) {
    int nact = 0; for (int k = 0; k < K; k++) { run[k] = lane[k]->active ? lane[k] : &dummy; nact += lane[k]->active; }
    if (!nact) break;
    d2_run(run, K, C.B);
    double tnow = cpuMs(); double dt = tnow - tlast; tlast = tnow;   // amortised accounting: every active lane carries 1/nact of the round
    for (int k = 0; k < K; k++) {
      Lane& L = *lane[k]; if (!L.active) continue;
      L.cpu += dt / nact;
      Out O; if (d2_boundary(L, C, O)) {
        fprintf(fo, "%u\t%c\t%llu\t%.2f\t%s\t$\n", O.id, O.st, (unsigned long long)O.steps, O.cpu, O.info.c_str()); fflush(fo);
        (O.st == 'H' ? nh : O.st == 'N' ? nn : nu)++; nrun++; totcpu += O.cpu;
        L.active = false; fill(L);
      }
    }
  }
  fclose(fo);
  fprintf(stderr, "[d2 part %d/%d] ran=%llu H=%llu N=%llu U=%llu cpu=%.1fs (thread %.1fs) fullcmp=%llu%s\n", part, nparts, (unsigned long long)nrun, (unsigned long long)nh,
          (unsigned long long)nn, (unsigned long long)nu, totcpu / 1e3, (cpuMs() - tstart) / 1e3, (unsigned long long)g_d2_ncmp, g_stop ? " (interrupted; restartable)" : "");
  return 0;
}
