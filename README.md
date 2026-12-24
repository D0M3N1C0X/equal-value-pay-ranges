<a href="https://d0m3n1c0x.github.io/equal-value-pay-ranges/tool/"><img src="site-assets/cover.svg" alt="One pay range for work of equal value. Seven grades in Italy, priced on Eurostat data, with every person placed." width="100%"></a>

<p align="center">
  <a href="https://d0m3n1c0x.github.io/equal-value-pay-ranges/tool/"><b>Build ranges on your own payroll</b></a> ·
  <a href="https://d0m3n1c0x.github.io/equal-value-pay-ranges/ads.html">Find the range for a vacancy</a> ·
  <a href="https://d0m3n1c0x.github.io/equal-value-pay-ranges/">Read the report</a> ·
  <a href="https://github.com/D0M3N1C0X/equal-value-pay-ranges/raw/main/deliverables/equal_value_pay_ranges.xlsx">Excel model</a> ·
  <a href="https://github.com/D0M3N1C0X/equal-value-pay-ranges/raw/main/deliverables/brief.pdf">One-page brief</a>
</p>

<p align="center">
  <a href="https://github.com/D0M3N1C0X/equal-value-pay-ranges/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/D0M3N1C0X/equal-value-pay-ranges/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Python 3.12+" src="https://img.shields.io/badge/python-3.12%2B-0071e3">
  <img alt="Market data: Eurostat" src="https://img.shields.io/badge/market%20data-Eurostat-5e5ce6">
  <a href="https://github.com/D0M3N1C0X/equal-value-pay-ranges/actions/workflows/codeql.yml"><img alt="CodeQL" src="https://github.com/D0M3N1C0X/equal-value-pay-ranges/actions/workflows/codeql.yml/badge.svg"></a>
  <img alt="MIT licence" src="https://img.shields.io/badge/licence-MIT-6e6e73">
</p>

<p align="center"><sub>Runs on <b>Velatura</b>, the fictional company this portfolio's HR projects share: 4,000 people in Milan, Kraków, Munich and Barcelona, one employee file, one org chart (<a href="https://github.com/D0M3N1C0X/hr-people-analytics/tree/main/data#org---the-organisation-the-portfolio-shares">the register</a>). <a href="https://d0m3n1c0x.github.io/cases/one-organisation.html">Read them as one story</a>.</sub></p>

<p align="center"><sub><b>Step 3 of 4</b> in <a href="https://d0m3n1c0x.github.io/pay-transparency-readiness-kit/path/">pay transparency, from the data to the report</a>: <a href="https://d0m3n1c0x.github.io/where-pay-transparency-bites/dashboard/">what to expect</a> → <a href="https://d0m3n1c0x.github.io/pay-transparency-readiness-kit/tool/">measure your gap</a> → <b>set fair ranges</b> → <a href="https://d0m3n1c0x.github.io/pay-transparency-readiness-kit/path/#report">report and explain</a>.</sub></p>

<!-- portfolio-status:start · generated from d0m3n1c0x.github.io/map/portfolio.json by tools/map.py; edit there, not here -->
> **Status: prototype.** The workbook matches Python and the tool accepts your own payroll. The market levels are public averages, and no real employer has used the ranges. Last checked: 21 December 2026.
<!-- portfolio-status:end -->

## Why this matters

Most multinationals pay through bands built family by family: at the same level, Tech earns more than Customer
Service, and each country gets a fixed share of the head-office scale. The EU Pay Transparency Directive asks for
the opposite: pay structures that compare **work of equal value** (Article 4), the starting pay or its range for
applicants **before the interview**, typically in the job advertisement (Article 5), and **open criteria for
progression** (Article 6).

This repository redesigns the structure **as a reward team would**: one range per grade and country, priced on real
Eurostat market data, every employee placed against it, what the move costs and for whom, and the range to publish
for every role.

> **Synthetic employees, real market.** The workforce and its current bands are the organisation analysed in
> [hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics); the job evaluation is the one in
> [pay-transparency-readiness-kit](https://github.com/D0M3N1C0X/pay-transparency-readiness-kit). Market figures are
> Eurostat's, with every source in the [verification register](docs/verification.md). Not legal or pay advice.

## The answer, for the head of reward

| | |
|---|---|
| **The bands pay the family, not the job.** At the same level Tech's midpoint is 39% above Customer Service's; inside one grade of equal value, midpoints differ by up to 74%. | **One scale, four markets.** Against large employers for the same occupations, payroll is +13.6% in Poland, −9.7% in Germany, −11.5% in Spain and −14.1% in Italy. The bands put Poland at 81% of Italy; the market at 61%. |
| **Bringing everyone to the new minimum costs €4.85M a year for 1,154 people, 58% of it for women.** In Italy 59% of women fall below the minimum against 47% of men. | **631 people sit above their new maximum, €2.87M a year, 79% of it in Poland**: pay protected, not cut, while the ranges catch up. |
| **The minimum alone does not close the gender gap; two reviews nearly do.** Grades with a gender gap of 5% or more, either way: 11 today, 6 at the new minimum, 3 after two reviews in which merit favours pay low in the range. | **Two reviews cost €15.3M in pay, €5.50M of it catch-up** on top of the merit budget. In Italy 2 roles start below the CCNL Terziario minimum (2 by 2027): their range starts at the agreement. |
| **Total pay is 14% more than base pay, and moves the gaps.** Grades at 5% or more go from 11 in base pay to 8 in total pay, but some widen: Milan's executives from 6.4% to 9.0%. | **In Sales, what the minimum counts decides who moves**: 87 people are below it on base pay, 13 once the target commission is counted in. |

<img alt="One pay scale, four markets" src="reports/figures/01_market_position.svg" width="100%">

<img alt="Grades with a gender gap of 5% or more: 11 today, 3 after two reviews" src="reports/figures/05_gap_steps.svg" width="100%">

<img alt="Grades with a gender gap of 5% or more: 11 in base pay, 8 in total pay" src="reports/figures/08_total_gap.svg" width="100%">

## The range for any vacancy

Recruiters pick an entity, a family and a level and get the range to publish and a sentence to paste into the job
advertisement, in English and as the country's job market writes it: *RAL 29.500 – 39.000 € lordi annui, tempo
pieno* in Milan, *6 400 – 8 500 zł brutto miesięcznie, pełny etat* in Kraków. The local version adds the target bonus and, in Italy and
Spain, the collective agreement and level.

<p align="center"><a href="https://d0m3n1c0x.github.io/equal-value-pay-ranges/ads.html"><img alt="The pay range finder: entity, family and level in, the range to publish and the sentence for the advert out." src="site-assets/tool.webp" width="100%"></a></p>

## On your own payroll

The [range builder](https://d0m3n1c0x.github.io/equal-value-pay-ranges/tool/) runs the same method on any
employer, in the browser: load the payroll export and the role grid from the
[pay gap assessment](https://d0m3n1c0x.github.io/pay-transparency-readiness-kit/tool/) (or a payroll with a category
column), choose whether the midpoints come from your own pay or from the Eurostat market of the worked example, and
get one range per grade and country, who sits below the minimum and what lifting them costs, women and men apart,
the advert sentence for every role, and an Excel file. If the payroll also has bonus, commission, allowances, benefits
or the agreement level, it shows what total pay adds to the gap in each grade and who is paid below the agreement. Nothing is uploaded. A company that has loaded its [staff list](https://d0m3n1c0x.github.io/staff/)
once for the other HR tools opens it here with its password. The calculations are those of
[`src/own_ranges.py`](src/own_ranges.py), checked case by case against the page's JavaScript in CI.

## What you get

| Deliverable | For | What is in it |
|---|---|---|
| [`brief.pdf`](deliverables/brief.pdf) | the head of reward | One page: what is wrong today, the cost over two reviews, the gender gap, the legal floors, the decisions to take and the number to check first. |
| [`equal_value_pay_ranges.xlsx`](deliverables/equal_value_pay_ranges.xlsx) | the reward team | Sixteen sheets: summary, the women's gap by grade, the two reviews employee by employee, total pay, the package behind each grade, Italy's executives, the 28 ranges with a chart per country, the range to advertise for all 144 role-country pairs in English and the local language, the legal floors, every employee against the new range, the roles, the current bands, the Eurostat inputs and a reconciliation sheet. **Every figure is a live formula**: change a spread, a positioning, a merit budget or a factor weight and everything recalculates. |
| [Report](reports/report.md) | the HR director | Answer first: how the bands are built, the market by country, the new structure, who moves and what it costs, advertised ranges, the gender gap by grade, total pay, legal floors and collective agreements, implementation over two reviews, how sure the answer is, recommendations, method and limits. |
| [Playbook](docs/playbook.md) and [templates](templates/) | the team that implements it | From data to the first review in 90 days: data request, decision record, range policy for Article 6, the letter to people above the maximum, advert wording in four languages. |
| [Range builder](web/) | the reward team, on its own payroll | The structure, the positions, the costs and the advert ranges on any payroll and role grid, in the browser, with an Excel download. English and Italian. |
| [Pay range finder](site/ads.html) | recruiters | One HTML page: pick an entity, a family and a level, get the range to publish and a sentence to paste into the advertisement. |
| [`tableau/`](tableau/) | a live dashboard | Tidy extracts and a build sheet for Tableau Public. |
| [`docs/`](docs/) | reviewers | The method step by step, and the source and status of every external fact. |

## The judgement calls

- **Grades come from the job evaluation**, not from levels: a Customer Service L1 and a Tech L2 share a grade, because
  they score the same on skills, effort, responsibility and working conditions.
- **The market sets the level, the company sets the shape.** Eurostat publishes occupations, not levels, so the
  progression between grades comes from today's bands with the family premiums averaged out, and at least 8% per grade.
- **Market pricing on public data**: each role matched to an ISCO-08 occupation with a rationale, Eurostat earnings aged
  with the labour cost index, and the large-employer premium derived rather than assumed. Compa-ratio and range
  penetration for 3,443 employees, costed by country, gender and family.
- **The country level is fitted on grades A–E**, because ISCO group 1 puts every manager in one average.
- **Pay above the new maximum is protected, not cut**: red circles wait for the ranges to catch up.
- **Poland advertises monthly pay**, the others annual, as their job markets do, each in its own language and form.
- **The CCNL is a floor inside the grade.** In Italy a role whose agreement minimum sits above its grade's minimum
  keeps the grade's range but starts at the CCNL: equal value does not override a collective agreement.
- **Extra monthly payments are base pay in Italy and Spain.** Eurostat files them under bonuses; Italy's thirteenth month
  and Spain's two extra payments go back into the market's base pay, or twelve months would be compared with fourteen.
- **The sales commission is a family premium.** The bonus follows the grade; the commission does not, so it needs the
  same documented reason as any other premium.
- **Merit closes what the minimum cannot.** The gap left at the minimum is mostly role mix, women low in the range;
  a matrix that gives more to pay low in the range, within the same budget, is what moves it.

Full reasoning in [docs/method.md](docs/method.md).

## Built to be checked

| | |
|---|---|
| **Two engines, one answer** | pandas and the Excel model's live formulas, reconciled on 2,935 checks and recalculated in CI by LibreOffice |
| **Tested against its own assumptions** | eight assumptions moved low and high, the whole model run again; the large-employer premium moves the cost most, so it is the first number to replace |
| **Every external fact sourced** | Eurostat API snapshots kept with their address and retrieval date; a [verification register](docs/verification.md) for the rest |
| **A client-ready workbook** | inputs in blue, formulas in black, assumptions in one Settings sheet, a chart per country, no dynamic arrays |
| **Reproducible** | one command rebuilds every output; CI fails if a rebuilt file differs from the committed one |

<details>
<summary><b>For engineers: how it fits together, how to run it</b></summary>

```mermaid
flowchart LR
    A[hr-people-analytics<br/>employees + current bands] --> E[model.py<br/>positions]
    K[pay-transparency-readiness-kit<br/>job evaluation] --> R[roles + grades]
    S[Eurostat SES 2022<br/>+ labour cost index] --> M[market by occupation]
    R --> M
    R & M & A --> ST[structure<br/>grade index x country level]
    ST --> E
    E & ST --> X[Excel model<br/>live formulas]
    E & ST --> P[report + figures]
    ST --> F[pay range finder]
    X --> C{check_workbook.py<br/>formulas = pandas?}
```

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python src/run_all.py        # about twenty seconds
pip install -r requirements-dev.txt
pytest                       # includes a sample workbook calculated in pure Python
```

The reconciliation check, the LibreOffice recalculation and the byte-stable workbook come from
[excel-twin](https://github.com/D0M3N1C0X/excel-twin), a small library shared by the portfolio.

```
├── data/
│   ├── source/            employees (hr-people-analytics), job evaluation and variable pay (kit), CCNL minimums
│   │                      (controlli-cedolini), checksums pinned; the two agreements read by hand
│   ├── isco_map.csv       the occupation that stands in for each role, with a rationale
│   ├── ccnl_map.csv       the Italian agreement level of each role, with a rationale
│   ├── convenio_map.csv   the same for Spain's contact center agreement
│   └── raw/eurostat/      API snapshots with address and retrieval date
├── src/
│   ├── config.py          every assumption in one place
│   ├── model.py           roles, market, grade index, structure, positions, advertised ranges
│   ├── total_pay.py       bonus, commission, allowances, benefits, executives
│   ├── build_workbook.py  the Excel model and its reconciliation sheet
│   ├── check_workbook.py  proves the formulas reproduce pandas
│   ├── robustness.py      eight assumptions moved low and high, the model run again
│   ├── build_report.py    the report and its figures
│   ├── build_brief.py     the one-page brief (tools/render_brief.py makes the PDF)
│   ├── build_site.py      the pay range finder and the Tableau extracts
│   ├── fetch_eurostat.py  refreshes the snapshots (optional)
│   └── run_all.py         the whole pipeline
├── deliverables/          the workbook and the brief
├── reports/               the report, its HTML page and figures
├── site/                  the pay range finder
├── tableau/               extracts and the build sheet
├── docs/                  method, verification register and playbook
├── templates/             the forms the playbook uses
└── tests/
```

</details>

<!-- portfolio-map:start · generated from d0m3n1c0x.github.io/map/portfolio.json by tools/map.py; edit there, not here -->
## Part of one system

<a href="https://d0m3n1c0x.github.io/map/#map-equal-value-pay-ranges"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://d0m3n1c0x.github.io/map/img/equal-value-pay-ranges-dark.svg">
  <img alt="Map of the portfolio with equal-value-pay-ranges highlighted: takes from hr-people-analytics, pay-transparency-readiness-kit, controlli-cedolini, workforce-cost-model, excel-twin; gives to nothing, it is where the chain ends." src="https://d0m3n1c0x.github.io/map/img/equal-value-pay-ranges-light.svg" width="100%">
</picture></a>

**On its own:** Pay ranges of equal value by grade and country, priced on Eurostat data, with a range finder for job ads.
**In the system:** It turns the kit's job evaluation into the ranges the Directive asks employers to publish.

| | |
|---|---|
| **Takes from** | [hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics) (employee file) · [pay-transparency-readiness-kit](https://github.com/D0M3N1C0X/pay-transparency-readiness-kit) (job evaluation) · [controlli-cedolini](https://github.com/D0M3N1C0X/controlli-cedolini) (CCNL minimums by level) · [workforce-cost-model](https://github.com/D0M3N1C0X/workforce-cost-model) (merit budgets and on-costs) · [excel-twin](https://github.com/D0M3N1C0X/excel-twin) (the check that every Excel figure matches Python) |
| **Gives to** | the reader: it is where the chain ends |

[See the whole map →](https://d0m3n1c0x.github.io/map/) · every arrow checked against the code
<!-- portfolio-map:end -->

## About

Built by **Domenico Perroni**: HR advisory for the Italian market, people analytics and reward, based in Kraków.
[GitHub](https://github.com/D0M3N1C0X) · [LinkedIn](https://www.linkedin.com/in/domenico-perroni) · [Portfolio](https://d0m3n1c0x.github.io/)

MIT licensed. Reuse anything here.
