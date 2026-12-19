| id | setting | sample | machines | N | ms/machine |
|---|---|---|---|---|---|
| P1 | levels 16:6,28:12,48:18 | PA 1500 | 1500 | 0 | 65 |
| P2 | levels 48:6,48:12,48:18,64:9 | PA 1500 | 1500 | 0 | 111 |
| P3 | 48:18,32:8 + fill sink,self,zero | PA 1500 | 1500 | 0 | 61 |
| P4 | period 2,3,4 (48:18) fill sink,self | PA 1500 | 1500 | 0 | 106 |
| P5 | levels 24:8,24:12,36:12,36:18,48:24 | PA 1500 | 1500 | 0 | 95 |
| P6 | 48:18 + conflict-driven completion (100 passes,K=3) | PA 400 | 400 | 0 | 67 |
| P7 | 48:18 + similarity fills s0,s1,s2 | PA 400 | 400 | 0 | 77 |
| P8 | 64:24,96:36,128:48 + completion (100,K=6), nmax 400 | PA 1500 | 1500 | 0 | 375 |
| P9 | window DFAs m<=4 (started bit), no learning | PB 12000 | 12000 | 0 | 2 |
| P10 | CR-FAR context refinement (300 it, 250 states), no learning | PA 1500 | 1500 | 0 | 5 |
| P11 (best, validation) | levels 24:8,36:12,48:18 + fill sink,s0 + completion (150,K=8) | PC 26000 | 26000 | 0 | 185 |
