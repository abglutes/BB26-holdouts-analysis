"""TEMPLATE for a new pipeline stage (an analysis step that gathers evidence but does not decide).  Copy to bb/stages/<name>.py; discovered automatically.
Run with:  python3 -m bb stage <name> N [args]"""
from bb.core import *

NAME = 'template'
COST = 2
HELP = 'one line: what this stage measures and what it writes (put outputs in work/NNNNNN/)'

def run(argv):
    """argv = remaining command-line words; return an exit code (0 = ok)."""
    return 0
