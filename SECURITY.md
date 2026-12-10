# Security

**equal-value-pay-ranges** is a portfolio project: pay ranges of equal value for a **synthetic** employer, priced on
Eurostat data, with a report, a workbook, a range finder for job adverts and a range builder that runs in the
browser. It holds no real personal data and runs no service.

## Reporting a problem

Please report it privately, not as a public issue:
**[Report a vulnerability](https://github.com/D0M3N1C0X/equal-value-pay-ranges/security/advisories/new)** (the
*Security* tab). Say what you ran and what happened. It is maintained by one person: expect an answer within a week.

## What it is built to withstand

- **The range builder keeps your payroll on your computer.** It runs in the page: the files you load are read by the
  browser and sent nowhere, and the page downloads only its own files, from the same site. The Excel file it offers
  is written in the browser too.
- **The pipeline reads only its own files**: the employee file and the job evaluation, pinned by checksum, and the
  Eurostat snapshots in `data/raw/eurostat/`, each with its address and retrieval date. It makes no network requests;
  `src/fetch_eurostat.py` refreshes the snapshots only when run by hand.
- **Dependencies are pinned** and every output is rebuilt and compared in CI, so a changed package shows up as a
  changed file. CodeQL scans the Python, the JavaScript and the workflows on every change; Dependabot raises
  security fixes.

## What it does not try to do

- It is not a product to run on a real payroll without your own review: the point is the method.
- It is not legal, pay or tax advice. Minimum wages and collective agreements change; check the current figures
  before relying on a range.
