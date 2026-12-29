"""A line-switching MIP gets no optimal answer, though 'every line on' is one. Exits 1 while that still happens."""

import sys
import time
from pathlib import Path

import highspy

MODEL = str(Path(__file__).parent / 'model.mps.gz')


def load():
    h = highspy.Highs()
    h.setOptionValue('output_flag', False)
    h.setOptionValue('time_limit', 60.0)
    assert h.readModel(MODEL) == highspy.HighsStatus.kOk
    return h


def solve(label, h):
    start = time.time()
    h.run()
    status = h.modelStatusToString(h.getModelStatus())
    print(f'{label}: {status}, objective {h.getInfo().objective_function_value:.4f}, {time.time() - start:.2f} s', flush=True)
    return status


fixed = load()
for j, kind in enumerate(fixed.getLp().integrality_):
    if kind == highspy.HighsVarType.kInteger:
        fixed.changeColBounds(j, 1.0, 1.0)
        fixed.changeColIntegrality(j, highspy.HighsVarType.kContinuous)
solve('Binaries fixed at upper bound (LP)', fixed)

started = load()
started.setSolution(fixed.getSolution())
solve('MIP given that point', started)

sys.exit(0 if solve('MIP at defaults', load()) == 'Optimal' else 1)
