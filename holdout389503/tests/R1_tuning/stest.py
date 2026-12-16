import json,subprocess,steps_rulep as S
L=open('rand.txt').read().split()
H=[json.loads(l) for l in open('p/rand.cert.jsonl') if '"status":"H"' in l]
o=subprocess.run(['./sim','3000000'],input=''.join(f"{c['id']} {L[c['id']]}\n" for c in H),capture_output=True,text=True).stdout.split('\n')
res={int(l.split()[0]):int(l.split()[2]) for l in o if l}
bad=sum(1 for c in H if S.steps(c)!=res[c['id']])
print('halts',len(H),'mismatches',bad,'with rules',sum(1 for c in H if c['rules']),'max steps',max(res.values()))
