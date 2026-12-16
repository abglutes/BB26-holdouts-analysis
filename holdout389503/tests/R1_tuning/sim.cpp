#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <string>
#include <vector>
// usage: sim STEPS < "id code" lines ; prints id H steps | id R
int main(int c,char**v){ long long S=atoll(v[1]); long long id; char m[64]; static char t[1<<23];
 while(scanf("%lld %63s",&id,m)==2){ int w[12],d[12],q2[12]; for(int i=0;i<12;i++){char*p=m+3*i+(i>=6); w[i]=p[0]-'0'; d[i]=p[1]=='R'?1:-1; q2[i]=p[0]=='-'?-1:p[2]-'A';}
  int p=1<<22,q=0,lo=p,hi=p; long long n=0; const char*r="R";
  for(;n<S;n++){int k=q*6+t[p]; if(q2[k]<0){r="H";break;} t[p]=w[k]; p+=d[k]; q=q2[k]; if(p<lo)lo=p; if(p>hi)hi=p; if(p<8||p>(1<<23)-8){r="E";break;}}
  printf("%lld %s %lld\n",id,r,n); memset(t+lo-1,0,hi-lo+3); } }
