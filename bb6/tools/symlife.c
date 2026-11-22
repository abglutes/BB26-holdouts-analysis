// symlife.c - naive simulator that tracks how long each cell holding one symbol keeps it (2026-10-28, project tool).
// Build: gcc -O2 -o symlife symlife.c   Run: ./symlife MACHINE SYMBOL STEPS   (prints HALT line instead if the machine halts first)
// symlife: naive simulator that tracks lifetime of cells holding a given symbol.
// usage: symlife MACHINE SYMBOL STEPS
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef unsigned long long u64; typedef long long i64;
int main(int argc,char**argv){
  const char*M=argv[1]; int sym=argv[2][0]-'0'; u64 N=(u64)strtod(argv[3],0);
  int S=0,K; int def[8][16],w[8][16],d[8][16],ns[8][16];
  char buf[512]; strcpy(buf,M); char*parts[8]; parts[S++]=buf; for(char*p=buf;*p;p++) if(*p=='_'){*p=0;parts[S++]=p+1;}
  K=strlen(parts[0])/3;
  for(int s=0;s<S;s++)for(int c=0;c<K;c++){char*e=parts[s]+3*c; if(e[0]=='-'){def[s][c]=0;continue;} def[s][c]=1;w[s][c]=e[0]-'0';d[s][c]=e[1]=='R';ns[s][c]=e[2]-'A';}
  size_t cap=1<<28; // cells
  uint8_t*T=calloc(cap,1); u64*B=calloc(cap,8); i64 org=cap/2, pos=0; int st=0; u64 t=0;
  u64 writes=0,erased=0,maxlife=0,live=0,maxlive=0; u64 hist[64]={0};
  u64 ev_over[4]={0}; // lifetimes >10, >1000, >1e6, >1e9
  i64 lo=0,hi=0;
  while(t<N){
    int c=T[org+pos]; if(!def[st][c]){printf("HALT at %llu state %c read %d\n",t,'A'+st,c);return 0;}
    int nw=w[st][c];
    if(c==sym&&nw!=sym){ u64 life=t-B[org+pos]; erased++; live--; if(life>maxlife)maxlife=life; int b=0; while((1ULL<<(b+1))<=life+1)b++; hist[b]++; if(life>10)ev_over[0]++; if(life>1000)ev_over[1]++; if(life>1000000)ev_over[2]++; if(life>1000000000ULL)ev_over[3]++; }
    if(c!=sym&&nw==sym){ writes++; live++; if(live>maxlive)maxlive=live; B[org+pos]=t; }
    T[org+pos]=nw; t++;
    pos+= d[st][c]?1:-1; st=ns[st][c];
    if(pos<lo)lo=pos; if(pos>hi)hi=pos;
    if(org+pos<64||org+pos>(i64)cap-64){fprintf(stderr,"tape overflow\n");break;}
  }
  printf("steps=%llu width=%lld writes(sym %d)=%llu erased=%llu live_now=%llu maxlive=%llu maxlife=%llu\n",t,hi-lo+1,sym,writes,erased,live,maxlive,maxlife);
  printf("lifetime log2 hist:"); for(int b=0;b<64;b++) if(hist[b]) printf(" 2^%d:%llu",b,hist[b]); printf("\n");
  printf("lifetimes >10: %llu  >1e3: %llu  >1e6: %llu  >1e9: %llu\n",ev_over[0],ev_over[1],ev_over[2],ev_over[3]);
  return 0;}
