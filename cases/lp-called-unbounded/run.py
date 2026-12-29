"""A bounded LP is reported as unbounded. Exits 1 while that still happens."""

import sys
from pathlib import Path

import highspy

MODEL = str(Path(__file__).parent / 'model.mps')


def solve(presolve):
    h = highspy.Highs()
    h.setOptionValue('output_flag', False)
    h.setOptionValue('presolve', presolve)
    assert h.readModel(MODEL) == highspy.HighsStatus.kOk
    h.run()
    status = h.modelStatusToString(h.getModelStatus())
    print(f'presolve={presolve}: {status}, objective {h.getInfo().objective_function_value:.6f}', flush=True)
    return status


h = highspy.Highs()
h.setOptionValue('output_flag', False)
h.readModel(MODEL)
lp = h.getLp()
costs = [(cost, lower) for cost, lower in zip(lp.col_cost_, lp.col_lower_) if cost]
assert all(cost > 0 and lower == 0 for cost, lower in costs), 'every cost is positive on a column that is at least 0'
print('Every cost is positive, on a column that is at least 0, so the objective cannot go below 0.')

solve('off')
sys.exit(0 if solve('choose') == 'Optimal' else 1)
