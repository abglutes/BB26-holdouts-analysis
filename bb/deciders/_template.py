"""TEMPLATE for a new decider.  Copy to bb/deciders/<name>.py (no leading underscore) and fill in; it is discovered automatically.

A decider looks at ONE machine string and returns a Result.
  verdict  'halts' | 'nonhalting' | 'unknown'
  level    'proven'       complete rigorous certificate (an exact halt, a closed abstraction that never reaches a halt cell, ...)
           'proof-draft'  script-checked paper proof
           'evidence'     anything else; never changes a status
Rules: never claim 'proven' unless the output is a complete certificate that can be re-checked; put the certificate (or its path) in Result.data;
a decider that cannot decide returns Result('unknown', ...) quickly - deciders are run cheapest-first and the first rigorous verdict wins.
"""
from bb.core import *

NAME = 'template'          # unique, used with `python3 -m bb decide N --only template`
COST = 2                   # 1 = seconds, 2 = minutes, 3 = long/expensive
DOC = 'one line: what this decider proves and when it applies'

def applies(M):
    """cheap precondition check on the machine string (return False to skip)"""
    return True

def run(M, ctx):
    """ctx: dict with n (list line or None), budget (steps), secs, workdir.  Return a Result."""
    return Result('unknown', 'evidence', 'not implemented')
