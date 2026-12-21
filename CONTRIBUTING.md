# Contributing

Corrections are welcome, above all from people who do this work: a wrong figure, a rule read wrongly, a step that
would not survive a real HR team. One person maintains this repository, so expect an answer within a week.

## The quickest ways to help

- **Something looks wrong:** [open an issue](https://github.com/D0M3N1C0X/equal-value-pay-ranges/issues/new/choose) with the
  page or file, what you expected and where that comes from.
- **You would do it differently:** open an issue too. A disagreement about method is worth more than a typo.
- **A security problem:** report it privately, as [SECURITY.md](SECURITY.md) explains.

## Set up

You need Python 3.12 or later and Node 20 or later.

```bash
git clone https://github.com/D0M3N1C0X/equal-value-pay-ranges.git
cd equal-value-pay-ranges
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python src/run_all.py           # rebuild every output from the source files
python src/deterministic.py --check deliverables/equal_value_pay_ranges.xlsx
pytest -q                       # the test suite
node tests/js/check_engine.mjs
ruff check .                    # style
```

These are the commands CI runs. If they pass and `git status` shows only the files you meant to change, CI will
pass too.

## What a change has to respect

- **Market levels come from public sources**, with the dataset and the date. No paid survey data.
- **Never attach a real payroll.** Rebuild the case with invented data.
- **Outputs are generated.** Change the code or the data, rebuild, and commit the result in the same pull request.
- **A figure quoted in prose must be the one the code gives.** When a published number moves, say so in
  [CHANGELOG.md](CHANGELOG.md).
- **No real personal data**, in files, issues or screenshots.

## Pull requests

Keep each one to a single change and say what you checked. For anything larger than a fix, open an issue first, so
you do not spend an evening on something that will not be merged.

By contributing you agree that your work is published under this repository's [licence](LICENSE).
