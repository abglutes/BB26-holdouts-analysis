import random, sys
seed=int(sys.argv[1]); n=int(sys.argv[2]); pund=float(sys.argv[3])
random.seed(seed)
out=[]
for _ in range(n):
    rows=[]
    for s in range(2):
        cells=[]
        for a in range(6):
            if random.random()<pund: cells.append('---')
            else: cells.append(str(random.randrange(6))+random.choice('LR')+random.choice('AB'))
        rows.append(''.join(cells))
    out.append('_'.join(rows))
print('\n'.join(out))
