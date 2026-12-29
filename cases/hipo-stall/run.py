"""HiPO stops with 'no progress' and simplex redoes the whole solve. Exits 1 while that still happens."""

import sys
import time
from pathlib import Path

import highspy

MODEL = str(Path(__file__).parent / 'model.mps.gz')


def solve(solver, time_limit):
    h = highspy.Highs()
    h.setOptionValue('output_flag', False)
    h.setOptionValue('time_limit', time_limit)
    if h.setOptionValue('solver', solver) != highspy.HighsStatus.kOk:
        sys.exit(f'{solver} is not in this build: pip install "highspy[extras]"')
    assert h.readModel(MODEL) == highspy.HighsStatus.kOk
    start = time.time()
    h.run()
    info = h.getInfo()
    status = h.modelStatusToString(h.getModelStatus())
    print(
        f'{solver}: {status}, {info.ipm_iteration_count} interior point iterations, '
        f'{info.simplex_iteration_count} simplex iterations, {time.time() - start:.1f} s',
        flush=True,
    )
    return status, info.simplex_iteration_count


status, simplex_iterations = solve('hipo', 40.0)
solve('ipx', 60.0)
sys.exit(0 if status == 'Optimal' and simplex_iterations == 0 else 1)
