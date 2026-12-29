"""Run every case on the installed HiGHS and say which problems are still there."""

import subprocess
import sys
from pathlib import Path

import highspy

print(f'HiGHS {highspy.Highs().version()}\n')
summary = []
for script in sorted(Path(__file__).parent.glob('cases/*/run.py')):
    name = script.parent.name
    print(f'== {name}', flush=True)
    code = subprocess.run([sys.executable, script]).returncode
    summary.append((name, {0: 'fixed', 1: 'still there'}.get(code, f'could not run (exit {code})')))
    print()
for name, state in summary:
    print(f'{name:24} {state}')
