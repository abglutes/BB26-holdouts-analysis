import os
import sys,subprocess,re,json
sys.argv=[sys.argv[0]]+sys.argv[1:]
import importlib.util
src=open('indcheck.py').read().replace('\nmain()\n','\n')
exec(src)
lines=[int(x) for x in sys.argv[1].split(',')]; B=sys.argv[2]; args=sys.argv[3].split()
L=[l.split()[1] for l in open(H+'/../BB6_holdouts_608.txt')]
ok=bad=skip=0
for ln in lines:
    m=L[ln-1]; o=subprocess.run([H+'/'+os.environ.get('INDBIN','ind')]+args+['-n',B,'-t','60','--rle',m],capture_output=True,text=True).stdout
    js=json.loads(o.splitlines()[0]); x=rle(o)
    if not x: print(ln,'norle',js['status']); skip+=1; continue
    s,pos,T,runs=x
    q=subprocess.run([H+'/fastsim','-n',str(T),'-t','120','--dense',m],capture_output=True,text=True).stdout
    sm=re.search(r'steps=(\d+)',q)
    if not sm or int(sm.group(1))!=T: print(ln,'fastsim short',sm and sm.group(1),T); skip+=1; continue
    d=[l for l in q.splitlines() if l.startswith('dense ')]
    fr=[]
    for ch in d[0].split()[3]:
        if fr and fr[-1][0]==int(ch): fr[-1][1]+=1
        else: fr.append([int(ch),1])
    fr=trim(fr); good= fr==runs and re.search(r'state=(\w)',q).group(1)==s and int(re.search(r' pos=(-?\d+)',q).group(1))==pos
    print(ln,'T=%.4g'%T,'OK' if good else 'MISMATCH','jumps',js.get('jumps', js.get('bulk_passes')),flush=True); ok+=good; bad+=(not good)
print('ok',ok,'bad',bad,'skip',skip)
