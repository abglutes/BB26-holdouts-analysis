"""Stage symlife: lifetime of cells holding the halt symbol (local vs long-lived halt symbol)."""
import os, subprocess
from bb.core import *

NAME = 'symlife'; COST = 2
HELP = 'bb stage symlife N [SYMBOL] [STEPS]  - writes/erases/max live/max lifetime of a symbol (default: the halt symbol, 2e9 steps)'

def run(argv):
    n = int(argv[0]); M = machine_for(n); hc = halt_cells(M)[0]
    sym = argv[1] if len(argv) > 1 else hc[1]; steps = argv[2] if len(argv) > 2 else '2e9'
    src = os.path.join(ROOT, 'tools', 'symlife.c'); exe = os.path.join(ROOT, 'tools', 'symlife')
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src): subprocess.check_call(['gcc', '-O2', '-o', exe, src])
    print(subprocess.run([exe, M, sym, steps], capture_output=True, text=True).stdout)
    return 0
