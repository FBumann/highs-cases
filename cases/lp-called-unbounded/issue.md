# LP: a bounded LP is reported as Unbounded after postsolve

> AI was used to find this and to write it up. The run below is real and can be repeated with the attached files.

**Version:** 1.16.1 (`ae2dc9e`, from PyPI). Also on `latest` at `2d018bd` (28 December 2026).

## What happens

The attached LP has 136 rows and 148 columns. Every cost is positive and sits on a column with a lower bound of 0, so the objective cannot go below 0.

| Options | Status | Objective |
|---|---|---|
| defaults | **Unbounded** | 139822.332385 |
| `presolve=off` | Optimal | 139822.332385 |

`solver=ipx` and primal simplex also give Unbounded with presolve on.

To repeat: put both attached files in one folder and run `python run.py`.

## Where it goes wrong

The presolved LP solves fine. After postsolve, one dual infeasibility of 2.5e-6 is left, and the primal simplex clean-up turns that into Unbounded:

```
Solving the original LP from the solution after postsolve
Using primal simplex solver
  Iteration        Objective     Infeasibilities num(sum)
         10     1.3982233238e+05 Pr: 0(0); Du: 1(2.53245e-06) 0.0s
         10     1.3982233238e+05 Pr: 0(0); Du: 1(2.53245e-06) 0.0s
Model name          : unb
Model status        : Unbounded
```

The LP is a power flow model without a reference bus, so all voltage angles can move together at no cost. That gives the clean-up a direction in which no bound stops it.

Turning off presolve rule 8 (free column substitution) or rule 12 (aggregator) avoids it.

It is not a one-off: 6 of 400 random 150-bus grids of this kind were reported as Unbounded. The attached LP is one of them, cut down.

#3626 looks related but different: there, simplex finds the LP optimal and HiGHS returns an error.

## Attached

`model.mps`, `run.py`
