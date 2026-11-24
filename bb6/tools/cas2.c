// cas.c -- exact "Cascade" simulator: fixed-size windows around the head, memoised  (window contents,state) -> (window after, exit side, steps).
// Parameters:  --k 6 | --kl 4 --kr 8 | --levels 3,6,9 (several window sizes: biggest tried first; misses are computed at the smallest,
//              hot small entries are promoted to bigger windows after --promote hits)  --cap steps-per-window  --maxent entries  --t secs -n steps
// Window w=kl+kr+1 cells; bits/cell b=ceil(log2 nY); needs w*b+stateBits <= 64.  A window that never exits within --cap steps is tested for a
// cycle (Brent): a cycle inside a window is a rigorous non-halting proof (status nonhalt_window_cycle).
// Build: gcc -O3 -march=native -o cas cas.c
#include "tmcommon.h"
typedef struct { u128 key, cells; u32 steps; u8 ns, ex, flag, used; u32 hits; } Ent; // flag: 0 normal,1 halts inside,2 too long
typedef struct { int kl,kr,w; Ent* T; u64 mask, cnt, maxent; u64 hit, miss, skipped_hi; u128 steps; } Lvl;
static TM M; static int NS,NY,B,SB; static unsigned char *tape; static long TL; static long off; // index = pos+off
static void ensure(long pos,long margin){
  while(pos+off-margin<0 || pos+off+margin>=TL){
    long nl=TL*2; unsigned char* nt=calloc(nl,1); long sh=(nl-TL)/2; memcpy(nt+sh,tape,TL); free(tape); tape=nt; off+=sh; TL=nl; }
}
static inline u64 hh(u64 x){ x^=x>>31; x*=0x9E3779B97F4A7C15ULL; x^=x>>29; x*=0xBF58476D1CE4E5B9ULL; x^=x>>32; return x; }
static void lv_init(Lvl* l,int kl,int kr,u64 maxent){ l->kl=kl; l->kr=kr; l->w=kl+kr+1; l->mask=(1<<20)-1; l->T=calloc(l->mask+1,sizeof(Ent)); l->cnt=0; l->maxent=maxent; }
static inline u64 hk(u128 k){ return hh((u64)k ^ hh((u64)(k>>128)+0x1234567ULL)); }
static Ent* lv_find(Lvl* l,u128 key){ u64 h=hk(key)&l->mask; while(l->T[h].used){ if(l->T[h].key==key) return &l->T[h]; h=(h+1)&l->mask; } return NULL; }
static Ent* lv_ins(Lvl* l,Ent e){
  if(l->cnt>=l->maxent) return NULL;
  if((l->cnt+1)*2>l->mask){ u64 os=l->mask+1; Ent* o=l->T; l->mask=os*2-1; l->T=calloc(os*2,sizeof(Ent)); for(u64 i=0;i<os;i++) if(o[i].used){ u64 h=hk(o[i].key)&l->mask; while(l->T[h].used) h=(h+1)&l->mask; l->T[h]=o[i]; } free(o); }
  u64 h=hk(e.key)&l->mask; while(l->T[h].used) h=(h+1)&l->mask; e.used=1; l->T[h]=e; l->cnt++; return &l->T[h];
}
static inline u128 pack(const unsigned char* c,int w,int st){ u128 k=st; for(int i=0;i<w;i++) k|=(u128)c[i]<<(SB+i*B); return k; }
static inline void unpack(u128 cells,unsigned char* c,int w){ u64 m=(1u<<B)-1; for(int i=0;i<w;i++) c[i]=(u64)(cells>>(i*B))&m; }
static u64 CAP=1000000; static int cyc_found=0;
// simulate inside window from centre (index kl) ; returns entry
static Ent compute(const Lvl* l,u128 key){
  int w=l->w; unsigned char c[160]; int st=(int)(key&((1<<SB)-1)); u128 cells=key>>SB; unpack(cells,c,w);
  int pos=l->kl; u64 steps=0; Ent e; memset(&e,0,sizeof e); e.key=key;
  for(;;){
    const Tr* t=&M.t[st][c[pos]];
    if(t->ns<0){ e.flag=1; break; }
    c[pos]=t->w; pos+=t->d?1:-1; st=t->ns; steps++;
    if(pos<0){ e.ex=0; break; } if(pos>=w){ e.ex=1; break; }
    if(steps>=CAP){ e.flag=2; break; }
  }
  u128 nc=0; for(int i=0;i<w;i++) nc|=(u128)c[i]<<(i*B);
  e.cells=nc; e.steps=(u32)steps; e.ns=st; return e;
}
static double DL=1e18;
static int brent_cycle(const Lvl* l,u128 key){ // is the window config periodic forever? (bounded by 50*CAP)
  int w=l->w; unsigned char c[160]; unpack(key>>SB,c,w); int st=(int)(key&((1<<SB)-1)); int pos=l->kl;
  unsigned char s0[160]; int sst=st, spos=pos; memcpy(s0,c,w); u64 power=1, lam=1; u64 tot=0;
  for(;;){ const Tr* t=&M.t[st][c[pos]]; if(t->ns<0) return 0; c[pos]=t->w; pos+=t->d?1:-1; st=t->ns; tot++; if(pos<0||pos>=w) return 0;
    if(st==sst&&pos==spos&&!memcmp(c,s0,w)) return 1;
    if(lam==power){ memcpy(s0,c,w); sst=st; spos=pos; power*=2; lam=0; } lam++; if(tot>CAP*50) return 0; if((tot&0x3FFFF)==0 && now_s()>DL) return 0; }
}
int main(int argc,char**argv){
  double budget=1e9,tmax=60; const char* ms=NULL; int json=0; int nl=0; int ks[8][2]; u64 maxent=1ULL<<26; int promote=4;
  int kl=6,kr=6;
  for(int i=1;i<argc;i++){
    if(!strcmp(argv[i],"-n")) budget=atof(argv[++i]); else if(!strcmp(argv[i],"-t")) tmax=atof(argv[++i]);
    else if(!strcmp(argv[i],"--k")){ kl=kr=atoi(argv[++i]); } else if(!strcmp(argv[i],"--kl")) kl=atoi(argv[++i]); else if(!strcmp(argv[i],"--kr")) kr=atoi(argv[++i]);
    else if(!strcmp(argv[i],"--levels")){ char* s=argv[++i]; char* t=strtok(s,","); while(t&&nl<8){ int k=atoi(t); ks[nl][0]=ks[nl][1]=k; nl++; t=strtok(NULL,","); } }
    else if(!strcmp(argv[i],"--cap")) CAP=(u64)atof(argv[++i]); else if(!strcmp(argv[i],"--maxent")) maxent=(u64)atof(argv[++i]);
    else if(!strcmp(argv[i],"--promote")) promote=atoi(argv[++i]); else if(!strcmp(argv[i],"--json")) json=1; else ms=argv[i];
  }
  if(!ms||parse_tm(ms,&M)){ fprintf(stderr,"usage: cas [--k K|--kl a --kr b|--levels 3,6,9] [--cap N] [--maxent N] [--promote H] [-n steps] [-t secs] MACHINE\n"); return 1; }
  NS=M.nS; NY=M.nY; B=1; while((1<<B)<NY) B++; SB=1; while((1<<SB)<NS) SB++;
  if(!nl){ ks[0][0]=kl; ks[0][1]=kr; nl=1; }
  // sort descending by width
  for(int i=0;i<nl;i++) for(int j=i+1;j<nl;j++) if(ks[j][0]+ks[j][1]>ks[i][0]+ks[i][1]){ int a=ks[i][0],b=ks[i][1]; ks[i][0]=ks[j][0]; ks[i][1]=ks[j][1]; ks[j][0]=a; ks[j][1]=b; }
  Lvl L[8]; for(int i=0;i<nl;i++){ lv_init(&L[i],ks[i][0],ks[i][1],maxent); if((L[i].w*B+SB)>128){ fprintf(stderr,"window too wide for 128-bit key (w=%d,b=%d)\n",L[i].w,B); return 1; } }
  TL=1<<16; tape=calloc(TL,1); off=TL/2; long pos=0; int st=0; u128 tot=0; int status=0; u64 apps=0, direct=0; double t0=now_s(); DL=t0+tmax;
  int smallest=nl-1; u64 iter=0;
  while(tot<(u128)budget){
    if(((++iter)&0xFFFF)==0 && now_s()-t0>tmax){ status=2; break; }
    ensure(pos,L[0].w+2);
    int done=0;
    for(int j=0;j<nl && !done;j++){
      Lvl* l=&L[j]; int w=l->w; unsigned char* base=tape+off+pos-l->kl;
      u128 key=pack(base,w,st); Ent* e=lv_find(l,key);
      if(!e && j==smallest){ // miss at smallest: compute & insert
        l->miss++; Ent c=compute(l,key); e=lv_ins(l,c);
        if(!e){ // table full: apply directly without caching
          static Ent tmp; tmp=c; e=&tmp; }
      }
      if(!e) continue;
      if(e->flag==1){ // halting inside the window: re-run it exactly on the real tape
        unsigned char c[160]; memcpy(c,base,w); int p=l->kl,s=st; u64 steps=0;
        for(;;){ const Tr* t=&M.t[s][c[p]]; if(t->ns<0) break; c[p]=t->w; p+=t->d?1:-1; s=t->ns; steps++; }
        memcpy(base,c,w); st=s; pos+=p-l->kl; tot+=steps; status=1; done=1; break; }
      if(e->flag==2){ // too long inside window: cycle test, else run directly for CAP steps
        if(brent_cycle(l,key)){ status=3; done=1; cyc_found=1; break; }
        direct++; u64 steps=0; // direct stepping on the real tape until the head leaves this window (bounded by cap*50)
        long lo=pos-l->kl, hi=pos+l->kr; unsigned char* T=tape+off;
        while(pos>=lo&&pos<=hi&&steps<CAP*50){ if((steps&0x3FFFF)==0 && now_s()>DL){ status=2; break; } const Tr* t=&M.t[st][T[pos]]; if(t->ns<0){ status=1; break; } T[pos]=t->w; pos+=t->d?1:-1; st=t->ns; steps++; }
        tot+=steps; done=1; if(steps>=CAP*50){ status=2; } break; }
      // normal hit
      e->hits++; l->hit++;
      if(j>0 && e->hits==(u32)promote){ // hot small entry: also compute + store the bigger windows at this spot (adaptive expansion)
        for(int i=0;i<j;i++){ Lvl* bl=&L[i]; u128 k2=pack(tape+off+pos-bl->kl,bl->w,st); if(!lv_find(bl,k2)){ bl->miss++; Ent c2=compute(bl,k2); lv_ins(bl,c2); } } }
      unsigned char c[160]; unpack(e->cells,c,w); memcpy(base,c,w); st=e->ns; pos+= e->ex? (l->kr+1) : -(l->kl+1);
      tot+=e->steps; l->steps+=e->steps; apps++; done=1;
      // promotion: hot entry at a smaller level -> also compute the bigger window at this spot
    }
    if(status) break;
    if(!done) break;
    // promotion pass: for larger levels, on miss we compute entry from the current (pre-move) position lazily at next visit
    (void)0;
  }
  // adaptive promotion handled by 'promote' via level order: computed on miss at the *largest* level whose smaller level entry is hot (see below)
  double el=now_s()-t0; char b[64]; u64 hits=0,miss=0,ent=0; for(int i=0;i<nl;i++){ hits+=L[i].hit; miss+=L[i].miss; ent+=L[i].cnt; }
  const char* sn=status==1?"halt":status==3?"nonhalt_window_cycle":status==2?"timeout":"budget";
  if(json) printf("{\"tool\":\"cas2\",\"machine\":\"%s\",\"status\":\"%s\",\"steps\":\"%s\",\"secs\":%.3f,\"apps\":%llu,\"entries\":%llu,\"avg_steps_per_app\":%.3f,\"steps_per_s\":%.4g,\"levels\":%d,\"w0\":%d}\n",ms,sn,u128s(tot,b),el,(unsigned long long)apps,(unsigned long long)ent,apps?u128d(tot)/apps:0.0,u128d(tot)/(el>1e-9?el:1e-9),nl,L[0].w);
  else printf("%s steps=%s state=%c secs=%.3f apps=%llu entries=%llu avg_steps/app=%.2f eff=%.3g steps/s\n",sn,u128s(tot,b),'A'+st,el,(unsigned long long)apps,(unsigned long long)ent,apps?u128d(tot)/apps:0.0,u128d(tot)/(el>1e-9?el:1e-9));
  // verify against naive for small runs
  if(getenv("CAS_CHECK") && tot<(u128)2e9){ Naive nv; naive_init(&nv,(long)(tot<2000?2000:tot+100)); naive_run(&M,&nv,tot); int ok=(nv.st==st&&nv.pos==pos); long a=pos; (void)a;
    for(long i=nv.mn-2;i<=nv.mx+2&&ok;i++){ if(nv.tape[nv.W+i]!=tape[off+i]) ok=0; }
    printf("CHECK %s (naive state=%c pos=%ld; cascade pos=%ld)\n",ok?"OK":"MISMATCH",'A'+nv.st,nv.pos,pos); if(!ok) return 2; }
  return 0;
}
