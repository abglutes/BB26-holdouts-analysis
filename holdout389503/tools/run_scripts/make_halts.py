#!/usr/bin/env python3
"""make_halts.py RUN_DIR -- write RUN_DIR/halts.tsv (id, steps, cell, nu) for every H certificate in
RUN_DIR/chunks/*.cert.jsonl, using steps_rulep.py (exact symbolic step count, independent of rulep2.cpp)."""
import sys, glob, json, importlib.util
sys.path.insert(0, sys.argv[1] + '/frozen')
RUN = sys.argv[1]
spec = importlib.util.spec_from_file_location('steps_rulep', f'{RUN}/frozen/steps_rulep.py')
SR = importlib.util.module_from_spec(spec); spec.loader.exec_module(SR)
with open(f'{RUN}/halts.tsv', 'w') as out:
    for p in sorted(glob.glob(f'{RUN}/chunks/???.cert.jsonl')):
        for l in open(p):
            c = json.loads(l)
            if c['status'] != 'H': continue
            n = SR.steps(c)
            txt = c['code'].replace('_', ''); cells = [i for i in range(12) if txt[3*i:3*i+3] == '---']
            nu = len(cells)
            # with a single undefined transition the halting cell is determined by the machine itself;
            # with several it is left blank (not enumerated here)
            cell = 'AB'[cells[0] // 6] + str(cells[0] % 6) if nu == 1 else ''
            out.write(f"{c['id']}\t{n}\t{cell}\t{nu}\n")
print('wrote', f'{RUN}/halts.tsv')
