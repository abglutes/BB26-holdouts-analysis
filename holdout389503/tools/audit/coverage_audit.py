import gzip,json,glob,os,time,re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
N=389503
ids=lambda f:set(map(int,gzip.open(f,'rt').read().split()))
rows=[]
for d in glob.glob('sweeps/history/*/summary.json'):
    s=json.load(open(d)); name=s['name']
    cf=s.get('config'); created=cf.get('created') if isinstance(cf,dict) else None
    rows.append((time.strptime(created) if created else None,name,s))
rows.sort(key=lambda r:(r[0] or time.gmtime(2e9),r[1]))
dec={}
# run on the ledger as it was before the 2026-12-26 restatement
import subprocess
for l in subprocess.run(['git','show','d6ac9f5:holdout389503/lists/decided_cumulative.tsv'],capture_output=True,text=True,check=True).stdout.splitlines():
    p=l.split('\t')
    if p[0]!='id': dec[int(p[0])]=p[6]
cur=set(range(N))-set(dec)
done=set(); cov={}
print('%-16s %-24s %8s %9s %9s %9s %7s'%('sweep','created','covered','undecided','missing','redundant','dec'))
for t,name,s in rows:
    if name=='D5_direct_2p2e9': break
    c=ids('sweeps/history/%s/ids_covered.txt.gz'%name); cov[name]=c
    und=set(range(N))-done
    mine={i for i,v in dec.items() if v==name}
    print('%-16s %-24s %8d %9d %9d %9d %7d %s'%(name,time.strftime('%d %b %H:%M',t or time.gmtime(0)),len(c),len(und),len(und-c),len(c&done),len(mine),'' if mine<=c else 'DECIDED NOT COVERED %d'%len(mine-c)))
    if name!='S0_direct': done|=mine
extra={i for i,v in dec.items() if v=='TUNE_deep'}
print('TUNE_deep',extra, 'decided total by macro',len(done|extra))
print()
groups={'k3 2e7it 400ms':['S1_macro3','F1_k3_400'],'k4 3e7it 300ms':['S2_bandA_k4','S3_bandC_k4','F2_k4_300','F2b_k4_300','S3b_bandC_k4'],
 'k4 180ms':['S4_ext1131_k4'],'k6 2e8it 600ms':['S5_deepA_k6','F5_k6_600'],'k6 2e10it 1000ms':['G2_k6_1000'],'k6 2e10it 2500ms':['G1_k6_2500']}
for g,m in groups.items():
    u=set().union(*[cov[x] for x in m])
    print('%-18s union %7d  never-run(list) %7d  never-run among current leftovers %7d'%(g,len(u),N-len(u),len(cur-u)))
u=cov['S4_ext1131_k4']|set().union(*[cov[x] for x in groups['k4 3e7it 300ms']])
print('k4 any >=180ms: current leftovers never run', len(cur-u))
u=cov['G1_k6_2500']|cov['G2_k6_1000']; print('k6 >=1000ms never', len(cur-u))
print('current',len(cur))
