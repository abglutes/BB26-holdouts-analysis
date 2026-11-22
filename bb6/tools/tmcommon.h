// tmcommon.h -- shared parsing / printing / naive reference for the accel/ toolkit.
// Machine format = project format: 1RB3RB0LB4RA3LA4LA_2LA---4RB3RB5LB5RA ('---' = halt).
#ifndef TMCOMMON_H
#define TMCOMMON_H
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
typedef unsigned __int128 u128;
typedef unsigned long long u64; typedef unsigned int u32; typedef unsigned char u8;
typedef struct { int w, d, ns; } Tr;      // write, dir (0=L,1=R), next state (-1 = halt)
typedef struct { int nS, nY; Tr t[16][16]; char str[256]; } TM;
static double now_s(void){ struct timespec ts; clock_gettime(CLOCK_MONOTONIC,&ts); return ts.tv_sec+ts.tv_nsec*1e-9; }
static char* u128s(u128 v, char* b){ char t[64]; int n=0; if(!v) t[n++]='0'; while(v){ t[n++]='0'+(int)(v%10); v/=10; } int i=0; while(n) b[i++]=t[--n]; b[i]=0; return b; }
static double u128d(u128 v){ return (double)v; }
static int parse_tm(const char* s, TM* m){
  memset(m,0,sizeof *m); strncpy(m->str,s,255);
  int st=0, col=0; const char* p=s; int nY=0;
  // count symbols of the first row
  const char* q=s; while(*q && *q!='_'){ nY++; q+=3; }
  if(nY<1||nY>16) return -1; m->nY=nY;
  while(*p){
    if(*p=='_'){ st++; col=0; p++; continue; }
    if(col>=nY||st>=16) return -1;
    if(p[0]=='-'){ m->t[st][col].ns=-1; m->t[st][col].w=0; m->t[st][col].d=1; }
    else { m->t[st][col].w=p[0]-'0'; m->t[st][col].d=(p[1]=='R'); m->t[st][col].ns=p[2]-'A'; }
    col++; p+=3;
  }
  m->nS=st+1; return 0;
}
// naive reference: runs `steps` steps (or until halt). tape window [-W,W]. Returns 1 if halted.
typedef struct { unsigned char* tape; long W; long pos; int st; u128 steps; int halted; long mn, mx; } Naive;
static void naive_init(Naive* n, long W){ n->W=W; n->tape=calloc(2*W+1,1); n->pos=0; n->st=0; n->steps=0; n->halted=0; n->mn=n->mx=0; }
static int naive_run(const TM* m, Naive* n, u128 steps){
  unsigned char* t=n->tape+n->W; long pos=n->pos; int st=n->st; u128 c=0; long mn=n->mn, mx=n->mx;
  while(c<steps){
    const Tr* r=&m->t[st][t[pos]];
    if(r->ns<0){ n->halted=1; break; }
    t[pos]=r->w; pos+= r->d?1:-1; st=r->ns; c++;
    if(pos<mn) mn=pos; if(pos>mx) mx=pos;
    if(pos<=-n->W+1||pos>=n->W-1){ fprintf(stderr,"naive: tape window exceeded\n"); exit(3);}
  }
  n->pos=pos; n->st=st; n->steps+=c; n->mn=mn; n->mx=mx; return n->halted;
}
#endif
