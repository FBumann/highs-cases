"""Solve a line-switching grid twice with HiGHS: from nothing, and started from every line on.

python reproduce.py 1200

Needs a specsolve newer than 0.13.0.
"""
import sys
import time

import polars as pl
import specsolve as sps
from grid import grid

n_bus = int(sys.argv[1])
sources, best, lines = grid(n_bus, big_m=5, seed=1)
sps.write('line_switching.yaml', sources, f'switching_{n_bus}.mps')
print(f'{n_bus} buses, {len(lines)} lines; optimum by construction {best:.6f}')

every_line_on = {'primal': {'on': pl.DataFrame({'line': lines, 'value': 1.0})}}
for label, start in (('started from every line on', every_line_on), ('from nothing', None)):
    with sps.build('line_switching.yaml', sources) as model:
        t = time.time()
        result = model.solve(solver_options={'time_limit': 60.0}, start=start)
        spent = time.time() - t
        found = f'objective {result.objective:.6f}' if result.has_primal else 'no solution'
        print(f'{label}: {result.termination_condition}, {found}, {spent:.1f} s', flush=True)
