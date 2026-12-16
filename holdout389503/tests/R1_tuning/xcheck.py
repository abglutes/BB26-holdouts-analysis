import collections,subprocess
L=open('rand.txt').read().split()
R=[r.split('\t') for i in (0,1) for r in open(f'p/rand.{i}.tsv')]
print('verdicts',collections.Counter(r[1] for r in R))
inp=''.join(f'{r[0]} {L[int(r[0])]}\n' for r in R if r[1]!='U')
o=subprocess.run(['./sim','300000'],input=inp,capture_output=True,text=True).stdout.split('\n')
res={int(l.split()[0]):l.split()[1] for l in o if l}
print('(claimed, simulated 3e5 steps)',collections.Counter((r[1],res[int(r[0])]) for r in R if r[1]!='U'))
