# HiPO stalls, and simplex redoes the solve

**Do not file this.** It is fixed on `latest` at `2d018bd` (28 December 2026). The case stays here to confirm the fix in the next release.

| HiGHS | `solver=hipo` |
|---|---|
| 1.16.1 | HiPO makes 31 iterations and IPX 5 more, both stop with "no progress", then simplex solves from the start: 99 s in all |
| `latest` | HiPO solves it in 51 iterations: 3.7 s |

It matters for `mip_lp_solver=hipo`, because a MIP log does not show that HiPO gave up. The full MIP with that option takes 82 s on 1.16.1 and 4.8 s on `latest`. [#3424](https://github.com/ERGO-Code/HiGHS/issues/3424) reported a similar stall.

The times come from the same 4-core machine, but the 1.16.1 run used one thread with other runs beside it, so compare them roughly.

## The model

The LP that HiGHS solves inside the MIP `pypsa-power+ely-ucgas` (1-1h) after presolve. The original is by Daniele Lerede, Open Energy Transition, from the [Open Energy Benchmark](https://zenodo.org/records/20429905), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changed here: presolved with HiGHS 1.16.1, names removed.
