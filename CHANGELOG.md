# Changelog

What changed in the case and why, newest first. Figures quoted are the ones the pipeline produced at the time.

## [Unreleased]

### Changed

- **Files are read by the same code in every HR tool** ([design/](https://github.com/D0M3N1C0X/d0m3n1c0x.github.io/tree/main/design)): figures, dates, women and men, countries. CI
  checks that the copy here is the original.

### Fixed

- The range builder did not start on 28 December 2026, from 14:00 UTC: the page still asked for a function that had moved to
  the shared code. The page now has browser tests, which it lacked.
- `0.8` in a file with decimal commas was read as 8, `1539.70` as 153,970, and `45000,50` in a file with points as 4,500,050.
- In Spanish files `M` (mujer) and `H` (hombre) were both read as men.

## [1.2.0] - 2026-12-24

### Corrected: the market's base pay in Italy and Spain
Eurostat counts thirteenth and fourteenth-month payments as annual bonuses, and the model took all bonuses out of
earnings to reach base pay. Italian and Spanish salaries include those payments, so the market looked lower than it is.
Italy's thirteenth month and Spain's two extra payments are now base pay. Poland and Germany do not change.

| | Before | Now |
|---|---:|---:|
| Payroll against market, Italy | −7.0% | −14.1% |
| Payroll against market, Spain | −1.0% | −11.5% |
| Cost to the new minimum, a year | €3.02M for 824 people | €4.85M for 1,154 people |
| Above the new maximum | 739 people, €3.48M | 631 people, €2.87M |
| Two pay reviews | €13.3M, €3.52M catch-up | €15.3M, €5.50M catch-up |
| Grades at 5% or more: today, at the minimum, after two reviews | 11, 8, 3 | 11, 6, 3 |
| Italian roles that start below the CCNL, now and in 2027 | 5 and 7 | 2 and 2 |

### Added
- **One staff list for every HR tool**: the range builder opens the list a company has already loaded for the budget, the
  workforce plan or the pay gap, and can keep the payroll loaded here for them. It stays on the device, locked with a
  password. Full-time pay is turned into what part-timers are paid, and Polish pay in euro into zloty, with the rate shown.
- **Total pay** (report section 7, sheets *Total pay* and *Package*): bonus, commission, allowances and an illustrative
  benefits plan on top of base pay. The gap of each grade splits into what each part adds: 11 grades at 5% or more in
  base pay, 8 in total pay. Sales is tested with and without the target commission.
- **Italy's executives** (section 8, sheet *Executives*): the CCNL Dirigenti Terziario, its minimum to 2028, and what
  its rises on actual pay cost against the merit budget.
- **Spain's contact center agreement** (section 8, sheet *Legal floors*): every role at a level, checked against the
  2026 table.
- **Adverts** carry the target bonus and commission, the car allowance and, in Italy and Spain, the agreement and level.
- **Range builder**: optional columns for the parts of pay and the agreement level or minimum. It shows the gap in total
  pay by grade and who is below the agreement; `web/payroll.js` is now the one place that reads a payroll table.

### Fixed
- **Which way the gaps go.** "Grades with a women's gap of 5% or more: 11" counted gaps in both directions, as the 5%
  threshold does: 9 are against women and 2 against men today, 2 and 1 after two reviews. The report, the brief, the
  README and figure 5 now say so. No figure changes.
- **Pay above the maximum in Poland**: about 1.3 years is when the ranges have caught up with half of the people above
  them, not with everyone.
- **The range builder reads files as Excel saves them**: a CSV in Excel's own encoding kept its accents broken, and a
  tab-separated file or a title above the columns was not understood. `tests/js/check_table.mjs` checks each in CI.

## [1.1.0] - 2026-12-21

Gathers the two December sections below.

- **Broken links on the site**: the report linked `robustness.csv`, which was never published with it. `tools/check_site.py` now stops a
  publication with a link that leads nowhere.
- **On a phone**: the report and the tool were wider than the screen and scrolled sideways; now only its tables and charts do.
- **For contributors and first-time readers**: a status line in the README that says how far the project has been
  tested, [CONTRIBUTING.md](CONTRIBUTING.md), issue forms and a pull request template.
- **Lint in CI**, with the rules the rest of the portfolio uses.

## December 2026: depth for professionals

- **The women's pay gap in each grade** (report section 6, sheet *Equal value*): each grade is a category of workers
  of equal value under Article 9. Grades with a women's gap of 5% or more in base pay: 11 today, 8 once everyone is
  at the new minimum. The gap after the lift is split into role mix and pay within the role, which sum to it.
- **Legal floors** (section 7, sheet *Legal floors*): every range is checked against the statutory minimum in
  Poland, Germany and Spain, and in Italy against the CCNL Terziario minimum of the role's level, copied with its
  checksum from controlli-cedolini. Five Italian roles have a range that starts below the agreement today, seven by
  February 2027: their advertised range now starts at the CCNL minimum. 120 Italian salaries sit below it.
- **Implementation over two pay reviews** (section 8, sheet *Implementation*): a merit matrix by rating and
  position in the range, country merit budgets and on-costs from workforce-cost-model, catch-up for pay below the
  minimum in two steps. Two reviews cost €13.3M in pay (€16.9M with on-costs), €3.52M of it catch-up; flagged
  grades fall to 3.
- **Robustness** (section 9, `src/robustness.py`): eight drivers moved low and high one at a time. The
  large-employer premium moves the cost to the minimum most, from €1.3M without it to €7.9M at the highest
  published ratio.
- **Adverts in the local language**: each range is also written the way its market writes it, in Italian, Polish,
  German and Spanish (`RAL 27.500 – 36.000 € lordi annui, tempo pieno`), in the finder, the range builder and the
  workbook.
- **One-page brief** (`deliverables/brief.pdf`): the decision for the head of reward, built from the report's own
  figures.
- **Method, verification, playbook and templates**: method sections 8 to 12, verification entries P20 to P31, a
  90-day playbook and five templates (data request, decision record, range policy, letter for pay above the
  maximum, advert wording).
- **Repository**: security policy, CodeQL on the Python, the JavaScript and the workflows, Dependabot for actions
  and security fixes, a read-only token in CI. Workbook tests evaluate the formulas once and compile single
  formulas instead of recalculating the workbook.
- Reconciliation grows from 1,315 to 2,117 checks, all matching.

## 9 December 2026

- README: part of one system, the block generated from the portfolio map (9 December).
- Range builder: pay ranges of equal value on any employer's payroll, in the browser, its JavaScript checked
  against `src/own_ranges.py` (9 December).

## October 2026

- Accessibility fixes to WCAG 2.2 AA found by axe (24 October).
- Editorial pass: cover, a README that leads with why it matters, pages and charts in the portfolio identity;
  Article 5 stated as written (23 October).
- Reconciliation, LibreOffice recalculation and byte-stable files through excel-twin; reconciliation values stored
  with 12 significant digits (8 October).

## September 2026

- First version: the shared organisation and the kit's job evaluation, Eurostat snapshots, market pricing, one
  range per grade and country, the Excel model reconciled with pandas, the report with four figures, the pay range
  finder and Tableau extracts, the method, CI and the Pages site (30 September).
