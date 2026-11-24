// hl.c -- exact 1-D HashLife for Turing machines ("hierarchical cached macro machine").
// Tape = canonical binary tree of 2^k-cell nodes (hash-consed). res(node, entry side, state) = run the machine from an
// edge cell of the node until the head leaves the node (or halts); memoised, so repeated sub-tapes cost O(1).
// Build: gcc -O3 -march=native -o hl hl.c
// Use:   ./hl [opts] MACHINE   opts: -n STEPS -t SECS --leaf L --maxnodes N --maxlevel K --gc-keep --check M --dump --json
#include "tmcommon.h"
typedef struct { int newn; int es; int ex; u128 steps; } Res;   // ex: 0 left,1 right,2 halt
static TM M; static int NS, NY;
// node store
static int *NL,*NR; static unsigned char *LV; static int nn, capn, base; static int *HT; static u64 htmask;
// memo
typedef struct { u64 key; Res r; } MEnt; static MEnt* MT; static u64 mmask, mcount;
static int *blank; static int LEAF=3; static int MAXLEVEL=58; static u64 MAXNODES=12000000; static int memo_min=0;
static u64 st_hit, st_miss, st_leafsim, st_gc;
static inline u64 h2(u64 a,u64 b){ u64 x=a*0x9E3779B97F4A7C15ULL ^ (b+0x7F4A7C15ULL)*0xC2B2AE3D27D4EB4FULL; x^=x>>29; x*=0xBF58476D1CE4E5B9ULL; x^=x>>32; return x; }
static void ht_init(u64 sz){ HT=malloc(sz*sizeof(int)); htmask=sz-1; for(u64 i=0;i<sz;i++) HT[i]=-1; }
static int mk(int l,int r){
  u64 h=h2(l,r)&htmask;
  while(HT[h]>=0){ int id=HT[h]; if(NL[id]==l&&NR[id]==r) return id; h=(h+1)&htmask; }
  if(nn>=capn){ capn*=2; NL=realloc(NL,capn*sizeof(int)); NR=realloc(NR,capn*sizeof(int)); LV=realloc(LV,capn); }
  int id=nn++; NL[id]=l; NR[id]=r; LV[id]=(l<base?0:LV[l])+1; HT[h]=id;
  if((u64)nn*2>htmask){ // rehash
    u64 ns=(htmask+1)*2; free(HT); ht_init(ns);
    for(int i=base;i<nn;i++){ u64 g=h2(NL[i],NR[i])&htmask; while(HT[g]>=0) g=(g+1)&htmask; HT[g]=i; }
  }
  return id;
}
static inline int lev(int id){ return id<base?0:LV[id]; }
static void memo_init(u64 sz){ MT=calloc(sz,sizeof(MEnt)); mmask=sz-1; mcount=0; }
static inline u64 mkey(int n,int side,int s){ return (((u64)n*2+side)*NS+s)+1; }
static Res* memo_get(u64 k){ u64 h=h2(k,0x1234567)&mmask; while(MT[h].key){ if(MT[h].key==k) return &MT[h].r; h=(h+1)&mmask; } return NULL; }
static void memo_put(u64 k,Res r){
  if((mcount+1)*2>mmask){ u64 os=mmask+1; MEnt* o=MT; memo_init(os*2); for(u64 i=0;i<os;i++) if(o[i].key){ u64 h=h2(o[i].key,0x1234567)&mmask; while(MT[h].key) h=(h+1)&mmask; MT[h]=o[i]; mcount++; } free(o); }
  u64 h=h2(k,0x1234567)&mmask; while(MT[h].key) h=(h+1)&mmask; MT[h].key=k; MT[h].r=r; mcount++;
}
static int build(const unsigned char* c,int n){ if(n==1) return c[0]; int h=n/2; return mk(build(c,h),build(c+h,h)); }
static void decode(int id,unsigned char* c,int n){ if(n==1){ c[0]=id; return; } decode(NL[id],c,n/2); decode(NR[id],c+n/2,n/2); }
static long long RLEN=0; static long long rl_s=-1, rl_c=0; static int rl_over=0;
static void rl_push(int sym,long long cnt){ if(sym==rl_s){ rl_c+=cnt; return; } if(rl_s>=0 && !(rl_s==0&&0)){ if(RLEN<2000000) printf("%lld:%lld ",rl_s,rl_c); else rl_over=1; RLEN++; } rl_s=sym; rl_c=cnt; }
static void emit(int id,int lv){ if(id<base){ rl_push(id,1); return; } if(id==blank[lv]){ rl_push(0,1LL<<lv); return; } emit(NL[id],lv-1); emit(NR[id],lv-1); }
static u64 gst=0, nextchk=0; static int leaf_loop=0, abortf=0, memabort=0; static double DEADLINE=1e18;
static Res res(int n,int side,int s){
  int L=lev(n);
  u64 k=mkey(n,side,s); Res* g=memo_get(k); if(g){ st_hit++; return *g; }
  st_miss++;
  Res r;
  if(abortf){ r.newn=n; r.es=s; r.ex=3; r.steps=0; return r; }
  if((u64)nn>MAXNODES){ abortf=1; memabort=1; r.newn=n; r.es=s; r.ex=3; r.steps=0; return r; }
  if((st_miss&0xFFFFF)==0 && now_s()>DEADLINE){ abortf=1; r.newn=n; r.es=s; r.ex=3; r.steps=0; return r; }
  if(L<=LEAF){
    st_leafsim++;
    unsigned char c[1024]; int w=1<<L; decode(n,c,w);
    int pos=side?w-1:0; u128 steps=0; int ex=-1;
    for(;;){
      const Tr* t=&M.t[s][c[pos]];
      if(t->ns<0){ ex=2; break; }
      c[pos]=t->w; pos+=t->d?1:-1; s=t->ns; steps++;
      if(pos<0){ ex=0; break; } if(pos>=w){ ex=1; break; }
      if(steps>50000000ULL){ leaf_loop=1; ex=2; break; }
      if((steps&0xFFFFF)==0 && now_s()>DEADLINE){ abortf=1; ex=3; break; }
    }
    gst+=(u64)steps; if(gst>=nextchk){ nextchk=gst+3000000; if(now_s()>DEADLINE){ abortf=1; ex=3; } }
    if(ex==3){ r.newn=n; r.es=s; r.ex=3; r.steps=0; return r; }
    r.newn=build(c,w); r.es=s; r.ex=ex; r.steps=steps;
  } else {
    int a=NL[n], b=NR[n]; int cur=side?1:0; int cs=side?1:0; u128 tot=0; int ex;
    for(;;){
      Res q=res(cur?b:a, cs, s);
      if(cur) b=q.newn; else a=q.newn; tot+=q.steps; s=q.es;
      if(q.ex>=2){ ex=q.ex; break; }
      if(cur==0){ if(q.ex==0){ ex=0; break; } cur=1; cs=0; }
      else { if(q.ex==1){ ex=1; break; } cur=0; cs=1; }
    }
    if(ex==3){ r.newn=n; r.es=s; r.ex=3; r.steps=0; return r; }
    r.newn=mk(a,b); r.es=s; r.ex=ex; r.steps=tot;
  }
  memo_put(k,r); return r;
}
// ---- GC: copy live nodes reachable from roots into fresh tables
static int *remap;
static int gc_copy(int id,int *oNL,int *oNR,unsigned char* oLV){
  if(id<base) return id; if(remap[id]>=0) return remap[id];
  int l=gc_copy(oNL[id],oNL,oNR,oLV), r=gc_copy(oNR[id],oNL,oNR,oLV);
  int nid=mk(l,r); remap[id]=nid; return nid;
}
static void do_gc(int *Xp,int *Yp){
  st_gc++; int oc=nn; int *oNL=NL,*oNR=NR; unsigned char* oLV=LV;
  NL=malloc(capn*sizeof(int)); NR=malloc(capn*sizeof(int)); LV=malloc(capn); nn=base; free(HT); ht_init(1<<21); free(MT); memo_init(1<<20);
  remap=malloc(oc*sizeof(int)); for(int i=0;i<oc;i++) remap[i]=-1;
  for(int i=1;i<70;i++) blank[i]=mk(blank[i-1],blank[i-1]);
  *Xp=gc_copy(*Xp,oNL,oNR,oLV); *Yp=gc_copy(*Yp,oNL,oNR,oLV); free(remap); free(oNL); free(oNR); free(oLV);
}
int main(int argc,char**argv){
  double budget=1e9, tmax=60; int rle=0, dump=0, json=0, check=0; const char* ms=NULL; int showlv=0;
  for(int i=1;i<argc;i++){
    if(!strcmp(argv[i],"-n")) budget=atof(argv[++i]); else if(!strcmp(argv[i],"-t")) tmax=atof(argv[++i]);
    else if(!strcmp(argv[i],"--leaf")) LEAF=atoi(argv[++i]); else if(!strcmp(argv[i],"--maxnodes")) MAXNODES=(u64)atof(argv[++i]);
    else if(!strcmp(argv[i],"--maxlevel")) MAXLEVEL=atoi(argv[++i]); else if(!strcmp(argv[i],"--dump")) dump=1;
    else if(!strcmp(argv[i],"--json")) json=1; else if(!strcmp(argv[i],"--rle")) rle=1; else if(!strcmp(argv[i],"--check")) check=1; else if(!strcmp(argv[i],"--levels")) showlv=1;
    else ms=argv[i];
  }
  if(!ms||parse_tm(ms,&M)){ fprintf(stderr,"usage: hl [-n steps] [-t secs] [--leaf L<=9] [--maxnodes N] [--check] [--dump] MACHINE\n"); return 1; }
  NS=M.nS; NY=M.nY; base=NY; if(LEAF>9) LEAF=9;
  capn=1<<20; NL=malloc(capn*sizeof(int)); NR=malloc(capn*sizeof(int)); LV=malloc(capn); nn=base; ht_init(1<<21); memo_init(1<<20);
  blank=malloc(80*sizeof(int)); blank[0]=0; for(int i=1;i<70;i++) blank[i]=mk(blank[i-1],blank[i-1]);
  // pair (X,Y) of level L; head at left edge of Y, entering from the left
  int L=LEAF>1?LEAF:1; int X=blank[L], Y=blank[L]; long long origin=-(1LL<<L); int s=0; int cur=1, cs=0;
  u128 tot=0; int status=0; /*0 budget 1 halt 2 timeout 3 maxlevel 4 leafloop*/
  int retry=0; double t0=now_s(); u64 loops=0; DEADLINE=t0+tmax;
  for(;;){
    int ex;
    for(;;){
      Res q=res(cur?Y:X, cs, s);
      if(q.ex==3){ ex=3; break; }
      if(cur) Y=q.newn; else X=q.newn; tot+=q.steps; s=q.es;
      if(q.ex==2){ ex=2; break; }
      if(cur==0){ if(q.ex==0){ ex=0; break; } cur=1; cs=0; } else { if(q.ex==1){ ex=1; break; } cur=0; cs=1; }
    }
    loops++;
    if(ex==3){ if(memabort){ memabort=0; abortf=0; do_gc(&X,&Y); if(++retry>3){ status=5; break; } continue; } status=2; break; }
    retry=0;
    if(ex==2){ status=leaf_loop?4:1; break; }
    if(u128d(tot)>=budget){ status=0; break; }
    if(now_s()-t0>tmax){ status=2; break; }
    int P=mk(X,Y); int LL=lev(P);
    if(LL>=MAXLEVEL){ status=3; break; }
    if(ex==0){ X=blank[LL]; Y=P; origin-=(1LL<<LL); cur=0; cs=1; }
    else { X=P; Y=blank[LL]; cur=1; cs=0; }
    if((u64)nn>MAXNODES) do_gc(&X,&Y);
  }
  double el=now_s()-t0; char b[64];
  int Lr=lev(X)>lev(Y)?lev(X):lev(Y); long long width=(1LL<<(Lr+1));
  if(json){
    printf("{\"tool\":\"hl2\",\"machine\":\"%s\",\"status\":\"%s\",\"steps\":\"%s\",\"state\":\"%c\",\"secs\":%.3f,\"nodes\":%d,\"memo\":%llu,\"hit\":%llu,\"miss\":%llu,\"gc\":%llu,\"level\":%d,\"leaf\":%d,\"root_width\":%lld,\"steps_per_s\":%.4g}\n",
      ms,status==1?"halt":status==0?"budget":status==2?"timeout":status==3?"maxlevel":status==5?"memcap":"leafcap",u128s(tot,b),'A'+s,el,nn,(unsigned long long)mcount,(unsigned long long)st_hit,(unsigned long long)st_miss,(unsigned long long)st_gc,Lr+1,LEAF,width,u128d(tot)/(el>1e-9?el:1e-9));
  } else {
    printf("%s steps=%s state=%c secs=%.3f nodes=%d memo=%llu hit/miss=%llu/%llu level=%d eff=%.3g steps/s\n", status==1?"HALT":status==0?"budget":status==2?"timeout":status==3?"maxlevel":status==5?"memcap":"leafcap", u128s(tot,b),'A'+s,el,nn,(unsigned long long)mcount,(unsigned long long)st_hit,(unsigned long long)st_miss,Lr+1,u128d(tot)/(el>1e-9?el:1e-9));
  }
  if(rle){ long long hp = (status==0) ? (cur==0? origin-1 : origin+(1LL<<(lev(X)+1))) : -999999;
    // cur/cs describe where the head currently stands relative to the pair; after a root exit the head is just outside
    printf("RLEBEGIN state=%c pos=%lld steps=%s\n",'A'+s,hp,u128s(tot,b)); rl_s=-1; rl_c=0; RLEN=0; emit(X,lev(X)); emit(Y,lev(Y)); rl_push(-2,0); printf("\nRLEEND over=%d origin=%lld\n",rl_over,origin); }
  if(check||dump){
    // compare against naive run of exactly `tot` steps (only for small tot)
    int w=1<<(Lr+1); unsigned char* c=malloc(2*w); decode(X,c,w/2); decode(Y,c+w/2,w/2);  // pair covers [origin, origin+w)
    if(dump){ long lo=0,hi=w-1; while(lo<hi&&!c[lo]) lo++; while(hi>lo&&!c[hi]) hi--; printf("origin=%lld nonblank=[%ld,%ld] tape:",origin,lo+origin,hi+origin); for(long i=lo;i<=hi&&i<lo+200;i++) printf("%d",c[i]); printf("\n"); }
    if(check){
      if(tot>(u128)4e9){ printf("CHECK skipped (too many steps)\n"); }
      else { Naive nv; long W=(long)(tot/1+64); if(W>400000000L) W=400000000L; naive_init(&nv,W<1000?1000:W); naive_run(&M,&nv,tot);
        int ok=(nv.st==s); // compare nonblank content
        long a=-nv.W+1,z=nv.W-1; while(a<z&&!nv.tape[a+nv.W]) a++; while(z>a&&!nv.tape[z+nv.W]) z--;
        long lo=0,hi=w-1; while(lo<hi&&!c[lo]) lo++; while(hi>lo&&!c[hi]) hi--;
        if(!(c[lo]==0&&lo==hi)||(nv.tape[a+nv.W]!=0)){ if(a+0!=lo+origin||z!=hi+origin) ok=0; }
        if(ok) for(long i=lo;i<=hi;i++) if(nv.tape[i+origin+nv.W]!=c[i]) { ok=0; break; }
        printf("CHECK %s (naive state=%c pos=%ld nonblank=[%ld,%ld])\n",ok?"OK":"MISMATCH",'A'+nv.st,nv.pos,a,z);
        if(!ok) return 2; }
    }
  }
  return 0;
}
