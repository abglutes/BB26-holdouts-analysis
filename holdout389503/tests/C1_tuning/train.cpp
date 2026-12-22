// train: for each target id (index into LIST) find ALL (pool DFA, frame) transfers. usage: train LIST TARGETS POOL OUT part nparts
#include "/home/claude/bb26-holdouts-analysis/holdout389503/tools/bbx/farcore.h"
int main(int argc, char** argv) {
  vector<string> lines; { ifstream f(argv[1]); string l; while (getline(f, l)) if (!l.empty()) lines.push_back(l); }
  vector<u32> ids; { ifstream f(argv[2]); u64 x; while (f >> x) ids.push_back(x); }
  struct P { int n; vector<int> d; };
  vector<P> pool; { ifstream f(argv[3]); string l; while (getline(f, l)) { stringstream ss(l); string a, b; getline(ss, a, '\t'); getline(ss, b, '\t'); P p; p.n = atoi(a.c_str());
      stringstream rs(b); string row; while (getline(rs, row, '|')) { stringstream cs(row); string v; while (getline(cs, v, '.')) p.d.push_back(atoi(v.c_str())); } pool.push_back(p); } }
  int part = atoi(argv[5]), np = atoi(argv[6]); map<u32,int> self; if (argc > 7) { ifstream f(argv[7]); u64 a, b; while (f >> a >> b) self[a] = b; } FILE* fo = fopen(argv[4], "w");
  for (size_t i = part; i < ids.size(); i += np) {
    TM m; parseTM(lines[ids[i]], m); TM mm = m; for (int k = 0; k < 12; k++) mm.d[k] = -m.d[k];
    double t0 = cpuMs(); string hits;
    for (size_t pi = 0; pi < pool.size(); pi++) for (int mir = 0; mir < 2; mir++) if ((!self.count(ids[i]) || self[ids[i]] != (int)pi) && verify(mir ? mm : m, pool[pi].d.data(), pool[pi].n)) hits += to_string(pi) + ":" + to_string(mir) + ":" + to_string(pool[pi].n) + " ";
    fprintf(fo, "%u\t%.1f\t%s\n", ids[i], cpuMs() - t0, hits.c_str()); fflush(fo);
  }
}
