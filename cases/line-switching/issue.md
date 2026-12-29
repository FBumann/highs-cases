# MIP: trivial heuristics are skipped for any model with continuous columns, and line-switching models get no feasible solution

> AI was used to find this and to write it up. The runs below are real and can be repeated with the attached files.

**Version:** 1.16.1 (`ae2dc9e`, from PyPI). Also on `latest` at `2d018bd` (28 December 2026): no solution in 60 s.

## What happens

On transmission-switching models (DC power flow, one binary per line), HiGHS reaches the optimal bound at the root and then finds no feasible solution. Leaving every line on, so every binary at its upper bound, is optimal and takes one short LP.

Attached model, 1,894 binaries, default options, 4 cores, 60 s limit:

| Run | Status | Objective | Bound | Time |
|---|---|---|---|---|
| Binaries fixed at upper bound (LP) | Optimal | 1437656.5746 | | 0.28 s |
| MIP given that point with `setSolution` | Optimal | 1437656.5746 | 1437656.5746 | 1.53 s |
| MIP at defaults | Time limit | inf | 1437656.5746 | 60 s |

To repeat: put both attached files in one folder and run `python run.py`.

Three other random grids of this size behave the same way (45 s, one thread). In one further run, with the attached model passed in memory instead of read from the file, HiGHS did find a point, 1.4% above the optimum, and was still there at 60 s.

It also happens on three public models from the Open Energy Benchmark. In each, the all-on LP matches the optimum published there for Gurobi:

| Model | All-on LP | HiGHS 1.16.1, one thread |
|---|---|---|
| [case1951_rte](https://raw.githubusercontent.com/jump-dev/open-energy-modeling-benchmarks/main/instances/PowerModelsOTS_pglib_opf_case1951_rte.m-96db1a2bb31ca33d4fe3ccb1fa30358f157cd3493cff87ae8f16fa8a6a3b1e48.mps.gz) | 0.24 s | no solution in 300 s |
| [case2848_rte](https://raw.githubusercontent.com/jump-dev/open-energy-modeling-benchmarks/main/instances/PowerModelsOTS_pglib_opf_case2848_rte.m-8546f681e53f8663080268242343f948670d9ddcd40ed4b2da6ab94ec1e0fc05.mps.gz) | 0.43 s | no solution in 60 s |
| [case2868_rte](https://raw.githubusercontent.com/jump-dev/open-energy-modeling-benchmarks/main/instances/PowerModelsOTS_pglib_opf_case2868_rte.m-bf313f2631231ef9a5301580b317b461c49901a503fd898ee35cf791f1d8bea6.mps.gz) | 0.48 s | no solution in 60 s |

## Likely cause

`HighsMipSolverData::trivialHeuristics()` tries all-upper, but [returns at once if there is any continuous column](https://github.com/ERGO-Code/HiGHS/blob/ae2dc9ee986af5687dc9c0bf2759f3d5e8b558da/highs/mip/HighsMipSolverData.cpp#L272):

```cpp
if (continuous_cols.size() > 0) return HighsModelStatus::kNotset;
```

## Suggestion

With continuous columns present, fix the integer columns at each trivial point and solve the remaining LP, perhaps under an iteration limit.

This has not been tried inside HiGHS. The `setSolution` row above imitates it from outside.

It would mostly help models like these. On nine other energy MILPs, the all-upper LP gave a feasible point for three, 2.5% to 14% above the bound.

## Ruled out

- **Presolve:** the attached model also gets no solution in 60 s with `presolve=off`.
- **Big-M size:** grids with a big-M of 5 and of 1000 radians both fail.
- **ZI round and shifting:** turning both on did not help case1951_rte (60 s).

## Attached

`model.mps.gz`, `run.py`
