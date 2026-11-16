// msim.c -- exact NON-inductive macro simulator (Ligocki-style "fixed-block Macro Machine + tape compression + shift (chain) rules").
// Tape = two stacks of runs (block symbol, count); block = k cells (alignment offset --off picks which cell of a block the origin is).
// Macro transition (state, block, entry side) -> (block', state', exit side, steps) is simulated once and memoised.
// Chain step: a run of n blocks passed in an unchanged state costs O(1) (steps = n*steps_per_block). Chain over the infinite blank
// = rigorous 'nonhalt_translated_cycler'. A block that never exits is Brent-tested (cycle => rigorous nonhalt).
// Options: --k K --off O | --auto KMAX  --no-chain  -n steps -t secs --check --probe ITERS --json
// Build: gcc -O3 -march=native -o msim msim.c
#include "tmcommon.h"
typedef struct { u64 key; u32 nb; u32 steps; u8 ns, ex, halt, used, stuck; } ME;
typedef struct { u32 b; u64 n; } Run;
typedef struct { Run* a; long len, cap; } Stk;
static TM M; static int NS,NY,K,OFF; static u32 BMAX; static ME* HT; static u64 hmask, hcnt; static u32 PW[16];
static inline u64 hh(u64 x){ x^=x>>31; x*=0x9E3779B97F4A7C15ULL; x^=x>>29; x*=0xBF58476D1CE4E5B9ULL; x^=x>>32; return x; }
static void ht_init(u64 sz){ HT=calloc(sz,sizeof(ME)); hmask=sz-1; hcnt=0; }
static void spush(Stk* s,u32 b,u64 n){ if(s->len&&s->a[s->len-1].b==b){ s->a[s->len-1].n+=n; return; } if(s->len==s->cap){ s->cap=s->cap?s->cap*2:64; s->a=realloc(s->a,s->cap*sizeof(Run)); } s->a[s->len].b=b; s->a[s->len].n=n; s->len++; }
static u64 CAP=2000000;
static void dec(u32 v,unsigned char*c){ for(int i=0;i<K;i++){ c[i]=v%NY; v/=NY; } }
static u32 enc(const unsigned char*c){ u32 v=0; for(int i=K-1;i>=0;i--) v=v*NY+c[i]; return v; }
static int brent(unsigned char* c,int pos,int st){ unsigned char s0[32]; memcpy(s0,c,K); int sp=pos,ss=st; u64 pw=1,lam=1,tot=0;
  for(;;){ const Tr* t=&M.t[st][c[pos]]; if(t->ns<0) return 0; c[pos]=t->w; pos+=t->d?1:-1; st=t->ns; tot++; if(pos<0||pos>=K) return 0;
    if(pos==sp&&st==ss&&!memcmp(c,s0,K)) return 1; if(lam==pw){ memcpy(s0,c,K); sp=pos; ss=st; pw*=2; lam=0; } lam++; if(tot>CAP*50) return 0; } }
// entry e: 0 -> pos 0 (from left), 1 -> pos K-1 (from right), 2+j -> start at j (one-off, uncached)
static ME msim_block(u32 v,int s,int e,int cache){
  u64 key=((u64)v*NS+s)*18+e+1; ME* r=NULL; u64 h=hh(key)&hmask;
  if(cache){ while(HT[h].used){ if(HT[h].key==key) return HT[h]; h=(h+1)&hmask; } }
  unsigned char c[32]; dec(v,c); int pos= e==0?0: e==1?K-1: e-2; ME m; memset(&m,0,sizeof m); m.key=key; u64 steps=0; int st=s;
  unsigned char c0[32]; memcpy(c0,c,K); int p0=pos;
  for(;;){ const Tr* t=&M.t[st][c[pos]]; if(t->ns<0){ m.halt=1; break; } c[pos]=t->w; pos+=t->d?1:-1; st=t->ns; steps++;
    if(pos<0){ m.ex=0; break; } if(pos>=K){ m.ex=1; break; } if(steps>=CAP){ m.stuck=1; break; } }
  if(m.stuck){ memcpy(c,c0,K); m.stuck= brent(c,p0,s)?2:1; }   // 2 = proven cycle in block, 1 = unknown
  m.nb=enc(c); m.steps=(u32)steps; m.ns=st; (void)r;
  if(cache){ if((hcnt+1)*2>hmask){ u64 os=hmask+1; ME* o=HT; ht_init(os*2); for(u64 i=0;i<os;i++) if(o[i].used){ u64 g=hh(o[i].key)&hmask; while(HT[g].used) g=(g+1)&hmask; HT[g]=o[i]; hcnt++; } free(o); h=hh(key)&hmask; while(HT[h].used) h=(h+1)&hmask; }
    m.used=1; HT[h]=m; hcnt++; }
  return m;
}
typedef struct { const char* status; u128 steps; u64 iters, chains, chain_blocks; double secs; long runs; int state; long long bi; int e; Stk L,R; } Out;
// run: returns Out; maxit limits macro iterations (probe), tmax secs
static Out run(int chain,double budget,u64 maxit,double tmax){
  Out o; memset(&o,0,sizeof o); Stk L={0},R={0}; u128 tot=0; int s=0; long long bi=0; double t0=now_s(); u64 it=0,ch=0,chb=0; const char* st="budget";
  // initial: head at cell 0 = position OFF inside block 0
  ME m=msim_block(0,s,2+OFF,0);
  int x; u32 v;
  if(m.stuck){ st= m.stuck==2?"nonhalt_window_cycle":"stuck"; goto fin; }
  tot+=m.steps; s=m.ns; v=m.nb; if(m.halt){ st="halt"; spush(&L,v,1); bi=0; x=0; goto fin; }
  x=m.ex;
  for(;;){
    // place v on the side we left, advance bi
    if(x==1){ spush(&L,v,1); bi++; } else { spush(&R,v,1); bi--; }
    Stk* src= x==1?&R:&L; Stk* dst= x==1?&L:&R; int e= x==1?0:1;
    // chain steps over runs
    for(;;){
      if(src->len==0){ // infinite blank
        ME f=msim_block(0,s,e,1); if(f.stuck){ st= f.stuck==2?"nonhalt_window_cycle":"stuck"; goto fin; }
        if(chain && !f.halt && f.ex==x && f.ns==s){ st="nonhalt_translated_cycler"; goto fin; }
        break; }
      Run* top=&src->a[src->len-1];
      if(!chain || top->n<2) break;
      ME f=msim_block(top->b,s,e,1); if(f.stuck) break;
      if(f.halt||f.ex!=x||f.ns!=s) break;
      u64 n=top->n; u128 add=(u128)n*f.steps;
      if(tot+add>=(u128)budget){ u64 k=(u64)(((u128)budget-tot)/f.steps); if(k>0){ if(k>=n) k=n-1; top->n-=k; spush(dst,f.nb,k); tot+=(u128)k*f.steps; bi+= x==1?(long long)k:-(long long)k; ch++; chb+=k; } break; }
      u32 b=f.nb; src->len--; spush(dst,b,n); tot+=add; bi+= x==1?(long long)n:-(long long)n; ch++; chb+=n;
    }
    // fetch one block
    u32 b=0; if(src->len){ Run* top=&src->a[src->len-1]; b=top->b; if(--top->n==0) src->len--; }
    if(tot>=(u128)budget || it>=maxit){ if(src->len||b){} // put back and stop at this boundary
      spush(src,b,1); // restore the block (undo) -- state kept
      // undo: the block we popped is returned; head stands before it
      o.e=e; goto fin_boundary; }
    if(((++it)&0x3FFF)==0 && now_s()-t0>tmax){ spush(src,b,1); st="timeout"; o.e=e; goto fin_boundary; }
    ME f=msim_block(b,s,e,1);
    if(f.stuck){ spush(src,b,1); st= f.stuck==2?"nonhalt_window_cycle":"stuck"; o.e=e; goto fin_boundary; }
    tot+=f.steps; s=f.ns; v=f.nb;
    if(f.halt){ st="halt"; if(f.ex==0){} // place block back with the halting content, on the side we came from
      // block stays under the head: represent by pushing onto dst? keep simple: push to src as current content
      spush(src,v,1); o.e=e; goto fin_boundary; }
    x=f.ex;
  }
fin_boundary:
  o.status=st; o.steps=tot; o.iters=it; o.chains=ch; o.chain_blocks=chb; o.secs=now_s()-t0; o.state=s; o.bi=bi; o.L=L; o.R=R; o.runs=L.len+R.len; return o;
fin:
  o.status=st; o.steps=tot; o.iters=it; o.chains=ch; o.chain_blocks=chb; o.secs=now_s()-t0; o.state=s; o.bi=bi; o.L=L; o.R=R; o.runs=L.len+R.len; o.e=-1; return o;
}
static void setk(int k,int off){ K=k; OFF=off; PW[0]=1; for(int i=1;i<=k;i++) PW[i]=PW[i-1]*NY; BMAX=PW[k]; if(HT) free(HT); ht_init(1<<16); }
int main(int argc,char**argv){
  double budget=1e9,tmax=60; int k=1,off=0,auto_k=0,chain=1,check=0,json=0,rle=0; u64 probe=300000; const char* ms=NULL;
  for(int i=1;i<argc;i++){
    if(!strcmp(argv[i],"-n")) budget=atof(argv[++i]); else if(!strcmp(argv[i],"-t")) tmax=atof(argv[++i]); else if(!strcmp(argv[i],"--k")) k=atoi(argv[++i]);
    else if(!strcmp(argv[i],"--off")) off=atoi(argv[++i]); else if(!strcmp(argv[i],"--auto")) auto_k=atoi(argv[++i]); else if(!strcmp(argv[i],"--no-chain")) chain=0;
    else if(!strcmp(argv[i],"--check")) check=1; else if(!strcmp(argv[i],"--rle")) rle=1; else if(!strcmp(argv[i],"--json")) json=1; else if(!strcmp(argv[i],"--probe")) probe=(u64)atof(argv[++i]); else if(!strcmp(argv[i],"--cap")) CAP=(u64)atof(argv[++i]); else ms=argv[i]; }
  if(!ms||parse_tm(ms,&M)){ fprintf(stderr,"usage: msim [--k K --off O | --auto KMAX] [--no-chain] [-n steps] [-t secs] [--check] MACHINE\n"); return 1; }
  NS=M.nS; NY=M.nY;
  if(auto_k){ // choose (k,off) maximising steps per macro iteration in a probe run (iteration-limited, 2 s each)
    double best=-1; int bk=1,bo=0; 
    for(int kk=1;kk<=auto_k;kk++){ double lim=1; u64 pw=1; for(int i=0;i<kk;i++) pw*=NY; if(pw>4000000) break; (void)lim;
      for(int oo=0;oo<kk;oo++){ setk(kk,oo); Out o=run(chain,1e15,probe,0.25); double sc=u128d(o.steps)/(o.secs+1e-3);
        if(!strcmp(o.status,"halt")||!strncmp(o.status,"nonhalt",7)){ sc=1e30; }
        if(getenv("MSIM_VERBOSE")) fprintf(stderr,"  probe k=%d off=%d: steps=%.3g iters=%llu secs=%.3f score=%.3g %s\n",kk,oo,u128d(o.steps),(unsigned long long)o.iters,o.secs,sc,o.status);
        if(sc>best){ best=sc; bk=kk; bo=oo; } } }
    k=bk; off=bo; }
  setk(k,off); Out o=run(chain,budget,~0ULL,tmax); char b[64];
  if(json) printf("{\"tool\":\"msim\",\"machine\":\"%s\",\"status\":\"%s\",\"steps\":\"%s\",\"secs\":%.3f,\"k\":%d,\"off\":%d,\"chain\":%d,\"iters\":%llu,\"chain_jumps\":%llu,\"runs\":%ld,\"steps_per_s\":%.4g}\n",ms,o.status,u128s(o.steps,b),o.secs,k,off,chain,(unsigned long long)o.iters,(unsigned long long)o.chains,o.runs,u128d(o.steps)/(o.secs+1e-9));
  else printf("%s steps=%s secs=%.3f k=%d off=%d chain=%d iters=%llu chain_jumps=%llu runs=%ld eff=%.3g steps/s\n",o.status,u128s(o.steps,b),o.secs,k,off,chain,(unsigned long long)o.iters,(unsigned long long)o.chains,o.runs,u128d(o.steps)/(o.secs+1e-9));
  if(rle && o.e>=0){
    long long hp=(o.e==0)? o.bi*K-OFF : o.bi*K-OFF+K-1; int over=0;
    printf("RLEBEGIN state=%c pos=%lld steps=%s\n",'A'+o.state,hp,u128s(o.steps,b));
    long long cs_=-1,cc=0; unsigned char c[32]; long long outn=0;
    #define PUSHC(sy,n) do{ if((sy)==cs_) cc+=(n); else { if(cs_>=0){ printf("%lld:%lld ",cs_,cc); outn++; } cs_=(sy); cc=(n);} }while(0)
    for(int side=0;side<2;side++){ Stk* S= side==0?&o.L:&o.R; 
      for(long ii=0;ii<S->len;ii++){ long i= side==0? ii : S->len-1-ii; dec(S->a[i].b,c); int uni=1; for(int t=1;t<K;t++) if(c[t]!=c[0]) uni=0;
        if(uni){ PUSHC(c[0],(long long)S->a[i].n*K); }
        else { if(S->a[i].n*K>3000000ULL){ over=1; continue; } for(u64 q=0;q<S->a[i].n;q++) for(int t=0;t<K;t++) PUSHC(c[t],1); }
        if(outn>3000000){ over=1; break; } } }
    if(cs_>=0) printf("%lld:%lld ",cs_,cc);
    printf("\nRLEEND over=%d\n",over); }
  if(check && o.steps<(u128)3e9 && o.e>=0 && strcmp(o.status,"halt")){
    // linearise tape: cell index of block j = j*K-OFF ; left stack holds blocks bi-1,bi-2,... (top=nearest); right stack holds blocks bi, bi+1... (top nearest)
    // head about to enter block `bi_next` : positions: after exit x, bi already updated to the block being entered
    Naive nv; long W=(long)(o.steps+4*K+64); if(W<4096) W=4096; naive_init(&nv,W); naive_run(&M,&nv,o.steps); int ok=1;
    // rebuild: blocks left of head: L stack from top down => indices bi-1, bi-2 ... ; for entry from left (e==0): head block bi is in R? we restored popped block into src
    long long idx; unsigned char c[32];
    // R stack: top is block bi (e==0, entered from left: src=R) or block bi+1.. ; just rebuild both stacks relative to bi
    long long jL=o.bi-1; // block index of top of L
    // when e==1 (entered from left side L's top is block bi), shift
    if(o.e==1) jL=o.bi;     // head enters block bi from the right: block bi is the top of L? (src=L)
    long long jR= (o.e==1)? o.bi+1 : o.bi;
    for(long i=o.L.len-1;i>=0;i--){ for(u64 q=0;q<o.L.a[i].n&&ok;q++,jL--){ dec(o.L.a[i].b,c); for(int t=0;t<K;t++){ long cell=jL*K-OFF+t; if(cell<-W+2||cell>W-2){ok=0;break;} if(nv.tape[nv.W+cell]!=c[t]) ok=0; } if(q>5000000) break; } }
    for(long i=o.R.len-1;i>=0;i--){ for(u64 q=0;q<o.R.a[i].n&&ok;q++,jR++){ dec(o.R.a[i].b,c); for(int t=0;t<K;t++){ long cell=jR*K-OFF+t; if(cell<-W+2||cell>W-2){ok=0;break;} if(nv.tape[nv.W+cell]!=c[t]) ok=0; } if(q>5000000) break; } }
    long long hp= (o.e==0)? o.bi*K-OFF : o.bi*K-OFF+K-1; if(o.e==1) hp=o.bi*K-OFF+K-1;
    if(nv.pos!=hp||nv.st!=o.state) ok=0;
    printf("CHECK %s (naive pos=%ld state=%c; macro head cell=%lld state=%c)\n",ok?"OK":"MISMATCH",nv.pos,'A'+nv.st,hp,'A'+o.state); if(!ok) return 2; (void)idx; }
  return 0;
}
