#!/usr/bin/env python3
"""upload_list.py - print the repo files that belong in the Claude Project docs (text, small) one per line; pipe to a loop of project_write local_path calls.
Excludes generated output, work scratch, binaries, the zip, large bundle-only files."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIR = {'generated', 'work', '__pycache__', '.git'}
SKIP_FILE = {'CHANGELOG_ARCHIVE.md', 'PIPELINE_LESSONS_ARCHIVE.md', 'AUDIT_2026-10-13.md', 'CROSSCHECK_CHATGPT_2026-10-11.md', 'zoo_regularity_3e9.json', 'bb26_bundle.zip', 'fastsim', 'template.xlsx', '2x6_holdouts_excerpt_1-5000_and_77045.txt', 'zoo_features_3e9.json'}
for d, ds, fs in os.walk(ROOT):
    ds[:] = sorted(x for x in ds if x not in SKIP_DIR)
    for f in sorted(fs):
        if f in SKIP_FILE or f.endswith(('.pyc', '.xlsx', '.zip')): continue
        print(os.path.relpath(os.path.join(d, f), ROOT))
