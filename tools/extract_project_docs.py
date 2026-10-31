#!/usr/bin/env python3
"""Put Projects-tool docs on disk without retyping them.
project_read returns text inline only; the session transcript (~/.claude/projects/*/*.jsonl) keeps every result verbatim.
Usage: python3 extract_project_docs.py OUTDIR [path-substring ...]
  1. project_read each needed doc in the session (machines.json, html_template.json, md_static.json, catalogue.py, ...)
  2. run this: files are written under OUTDIR/<project path>; the newest read of a path wins.
Then: cp attached xlsx data/template.xlsx; python3 catalogue.py add meta/NNNNNN.json --out DIR; push results with project_write local_path.
"""
import json, glob, os, sys
out = sys.argv[1]; subs = sys.argv[2:]
got = {}
def chk(s):
    if isinstance(s, str) and s.startswith('{"method":"project_read"'):
        try: d = json.loads(s); got[d['path']] = d['content']
        except Exception: pass
def walk(o):
    if isinstance(o, dict): [walk(v) for v in o.values()]
    elif isinstance(o, list): [walk(v) for v in o]
    else: chk(o)
for f in sorted(glob.glob(os.path.expanduser('~/.claude/projects/*/*.jsonl')), key=os.path.getmtime):
    for l in open(f):
        try: walk(json.loads(l))
        except Exception: pass
for p, c in got.items():
    if subs and not any(s in p for s in subs): continue
    q = os.path.join(out, p); os.makedirs(os.path.dirname(q) or '.', exist_ok=True); open(q, 'w', encoding='utf-8').write(c); print('wrote', q, len(c))
