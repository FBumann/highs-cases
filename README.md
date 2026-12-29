# highs-cases

Small, repeatable cases where the [HiGHS](https://github.com/ERGO-Code/HiGHS) solver does worse than it could, found on energy system models.

## Run them

```bash
pip install -r requirements.txt
python run_all.py
```

This takes about three minutes. It prints the HiGHS version and says for each case whether the problem is still there. To check a new release, upgrade `highspy` and run it again.

## The cases

| Case | What goes wrong | HiGHS 1.16.1 | `latest`, 28 December 2026 | Issue |
|---|---|---|---|---|
| [line-switching](cases/line-switching/issue.md) | no solution found, though "every line on" is optimal | still there | still there | not filed |
| [lp-called-unbounded](cases/lp-called-unbounded/issue.md) | a bounded LP is reported as unbounded | still there | still there | not filed |
| [hipo-stall](cases/hipo-stall/README.md) | HiPO gives up and simplex starts over | still there | fixed | none needed |

## What a case holds

- `model.mps` or `model.mps.gz`: the model.
- `run.py`: shows the problem. It needs only `highspy`, and exits with 1 while the problem is there and 0 once it is gone.
- `issue.md`: the report to file, where one is needed. Attach the model and `run.py`.
- `generate/`: where there is one, the [specsolve](https://github.com/fluxopt/specsolve) model and data that made it, for trying variations. HiGHS developers do not need it.

## Filing an issue

HiGHS has [rules for issues found with AI](https://github.com/ERGO-Code/HiGHS/blob/latest/CONTRIBUTING.md#ai-generated-contributions): a few at a time, the most important first, checked against open and closed issues, and saying that AI was used. Pull requests to the solvers are not normally accepted.
