# Method

How every number is produced. The same rules are written twice, in pandas
([`src/model.py`](../src/model.py)) and as live formulas in the workbook
([`src/build_workbook.py`](../src/build_workbook.py)), and the Reconciliation sheet checks that
the two agree. Sources and their status are in [verification.md](verification.md).

## Population

| Choice | This model | Why |
|---|---|---|
| Employers | The four entities of the organisation in hr-people-analytics: Milan, Kraków, Munich, Barcelona | The same organisation as pay-transparency-readiness-kit and workforce-cost-model. |
| Who counts | Everyone on the payroll on 30 June 2026 | The snapshot the kit uses. |
| Pay | Full-time annual base pay, in euro; part-timers are compared on their full-time salary and costed at their FTE | Ranges are set for full-time jobs, as they are advertised. |
| Current bands | The midpoint recorded against each employee in the HRIS (`salary_band_mid_eur`): one per country, family and level | It is the structure the company runs today. |

## 1. Grades: work of equal value

Each of the 36 roles (six families × six levels) is scored 1–5 on skills, effort, responsibility and
working conditions, the criteria in Article 4(4), with weights 35/15/35/15 so a role scores 100–500
points. Seven point bands, the kit's categories of workers, become the grades A–G. The scores and
their rationale are the kit's (`data/source/job_evaluation.csv`, pinned by checksum); this model does
not re-score them.

Grades cut across levels: a Customer Service L1 (175 points) and a Tech L2 (185) share grade B.

## 2. The market

For each role an **ISCO-08 major group** stands in for the market (`data/isco_map.csv`, with a
rationale per role): contact centre agents are clerical support workers (OC4), Tech L3 is
professionals (OC2), managers are OC1, and so on. For each group and country:

| Step | Rule | Source |
|---|---|---|
| Earnings | Mean annual gross earnings, enterprises with 10+ employees, NACE B–S excluding O, 2022, national currency | earn_ses22_28 |
| Base pay | Earnings minus annual bonuses (indicator BNS), with the extra monthly payments every salary includes put back: *base* = *earnings* − max(*bonuses* − *k*/12 × (*earnings* − *bonuses*), 0), *k* = 1 in Italy (thirteenth month), 2 in Spain (two *pagas extraordinarias*), 0 in Poland and Germany | earn_ses22_28 |
| Total earnings | Earnings as published, bonuses included, for the comparison with total cash (section 13) | earn_ses22_28 |
| To mid-2026 | × labour cost index 2025 / 2022 × (2025 / 2024)<sup>½</sup>: wages and salaries, NACE B–S | lc_lci_r2_a |
| Large employers | × 1 + premium, where the premium is the median ratio of earnings in enterprises of 1,000+ to 10+ over OC1–OC4 in Germany, Spain and Poland | earn_ses22_32 |
| Euro | Polish zloty ÷ 4.2568 | ECB, June 2026 average |

Italy's 1,000+ earnings are confidential, so one premium applies to all four countries.

Eurostat counts "13th or 14th-month payments" among annual bonuses. A salary in Italy or Spain is quoted for the year
with them inside, as this company's are, so taking them all out would compare twelve months of market pay with
thirteen or fourteen of salary. Italy's fourteenth month and Germany's customary thirteenth depend on the agreement or
the employer: they stay out, so those two market levels lean low.

## 3. The grade index: the shape of the structure

Eurostat publishes occupations, not levels, so it cannot say how much a grade E job earns over a
grade D job. The shape comes from the company's own bands, with the family premiums removed:

1. For each country and grade, the geometric mean of the band midpoints of the roles in the grade
   (every family counts once, whatever its headcount).
2. Divided by the same figure for grade D; the ratios averaged across countries, geometrically.
3. Each grade then kept at least 8% above the one below: because grades cut across levels, grade B
   (with Tech and Finance L2) sits almost level with grade C in the current bands.

## 4. The country level and the ranges

- **Level.** For each country, level = positioning × Σ market pay ÷ Σ grade index, over the employees
  in grades A–E. The new midpoints of today's non-managerial workforce then add up to what large
  employers pay for the same occupations. Grades F and G are left out of the fit because ISCO group 1
  averages every manager, from a shop manager to an Italian *dirigente*.
- **Midpoint** = level × grade index.
- **Range.** Spread s by grade (30% for A–C, 40% for D–E, 50% for F, 60% for G): minimum = midpoint ×
  2 / (2 + s), maximum = minimum × (1 + s), so the midpoint sits halfway.
- **Positioning** is 100% for every country: a policy the client sets, and the lever the report tests
  for Poland.

## 5. Positions and costs

| Measure | Rule |
|---|---|
| Compa-ratio, current | salary ÷ current band midpoint |
| Compa-ratio, new | salary ÷ new midpoint |
| Status | Below if salary < minimum; Above if salary > maximum; otherwise Within |
| Cost to minimum | (minimum − salary) × FTE, for those below; annual base pay, before employer contributions |
| Pay above maximum | (salary − maximum) × FTE, for those above |
| Years to absorb | ln(salary ÷ maximum) ÷ ln(1 + the country's 2025 labour cost growth): how long a frozen salary takes to re-enter a range that moves with the market |
| Payroll against market | Σ salary ÷ Σ market pay, grades A–E |

## 6. Job advertisements

The range for a role in a country is its grade's range in local currency, rounded outwards (to €500 or
PLN 1,000 a year, PLN 100 a month) so the published range always contains the real one. Poland shows
monthly gross pay, the convention of its job market; the others annual. The text follows one pattern:
"EUR 29,500 – 39,000 gross per year, full time".

After the range comes the package line (`model.package_text`): the target bonus and commission, the car allowance, and
in Italy and Spain the collective agreement with the role's level, which their laws ask a job offer to name.

## 7. On another employer's payroll: the range builder

The browser tool in `web/` applies the same steps to any payroll, the reference being `src/own_ranges.py`:

- **Grade**: points on the four criteria with the weights above, from a role grid (the one the kit's tool lets you
  download), or a category column already in the payroll (`Cat C`, `C`).
- **Midpoint, own pay**: the geometric mean of full-time base pay in the grade, per country (pay divided by the
  full-time share, or weekly hours over full-time hours), then at least 8% above the grade below. A grade with no one
  in it gets no range. This is the structure the payroll already implies with the family premiums averaged out, not a
  market price: it shows the cost of making it consistent, not of paying the market.
- **Midpoint, market**: the midpoints of section 4 for Italy, Poland, Germany and Spain; other countries fall back on
  own pay. On the sample employer the ranges equal section 4's, a test checks it.
- **Spread, positions, costs and adverts** as in sections 4 to 6: costs are scaled back by the full-time share; pay
  above the maximum is counted, not cut.

- **Total pay**, when the payroll has bonus, commission, allowances or benefits: the gaps and their parts as in
  section 13, by grade and country.
- **Collective agreement**, when the payroll has a minimum or a level. A minimum in the file wins; a level is looked up,
  only if the user says so, in the CCNL Terziario, the CCNL Dirigenti Terziario and Spain's contact center agreement.
  It gives who is paid below the minimum and what reaching it costs, and the advertised range starts no lower than the
  highest minimum found in the role.

`tests/js/check_engine.mjs` reruns six cases, the sample on both anchors and random variants with part-timers, a
country outside the four and a category column, through `web/engine.js` and fails at the first difference.

## 8. Job advertisements in the local language

The same range, as each job market writes it (`config.AD_LOCAL`): Italy quotes the RAL with a point between thousands
("RAL 29.500 – 39.000 € lordi annui, tempo pieno"), Poland monthly gross in zloty with a space ("6 400 – 8 500 zł
brutto miesięcznie, pełny etat"), Germany and Spain annual gross with a point. One rule, applied by
`own_ranges.local_text`, by the range builder's JavaScript (checked against it in CI), by a formula in the Job ads
sheet and by the range finder, which also offers a sentence on how the range is set, in the same language.

## 9. The gender gap by grade

Each grade is a category of workers of equal value, the unit of Article 9. For each country and grade:

| Measure | Rule |
|---|---|
| Gap | 1 − women's mean ÷ men's mean, full-time base pay; above zero favours men |
| Today | on current salaries |
| At the minimum | on max(salary, new minimum) |
| Role mix | 1 − (each woman priced at the men's mean in her own role and country, at the minimum) ÷ men's mean |
| Within role | the rest: (that price − women's mean) ÷ men's mean. Role mix + within role = the gap at the minimum |
| After two reviews | on pay after the second review (section 11) |
| Reported | only where the grade has at least five women and five men; flagged at 5% or more either way (Article 10(1)) |

Base pay is the part of pay the ranges govern. Section 13 adds the rest; the Directive's gap is on total hourly pay,
which the kit measures on the same people.

## 10. Legal floors

- **Statutory minimum wages, 2026**, as a full-time year: Poland 4,806 PLN × 12; Germany €13.90 × 40 hours × 52 weeks;
  Spain €1,221 × 14 payments. Each against the lowest range minimum (grade A).
- **Italy** has no statutory minimum. Each of the 36 roles is classified at a CCNL Terziario (Confcommercio) level in
  `data/ccnl_map.csv`, a judgement with one reason per role; the level's monthly minimum (base pay, contingenza, EDR
  and other elements) × 14 is the floor, at the tranche in force on 30 June 2026 (November 2025) and at the latest in
  the table (February 2027). The table is controlli-cedolini's, copied at a pinned commit and checksum.
- **Italy's executives** (L6, the country heads) are classified under the CCNL Dirigenti Terziario: one monthly minimum
  × 14, €4,660 from January 2026, €4,920 from 2027, €5,140 from 2028. Its rises (€260 a month in 2027, €220 in 2028) go
  on actual pay and an individual premium cannot absorb them, so each costs the rise × 14 for every executive.
- **Spain**: each role is classified at a level of the national contact center agreement in `data/convenio_map.csv`,
  again a judgement with a reason per role, and compared with the annual amounts of its 2026 table. Senior management
  contracts (*alta dirección*) are outside the agreement; the country heads are placed at its top level as a check only.
- Where the floor is above the grade's minimum, the role's **advertised range starts at the floor**, rounded down to
  the step; the grade's range is not changed. The workbook counts the Italian salaries below their role's floor and
  what lifting them past the new minimum to the floor adds.

## 11. Implementation over two pay reviews

| Step, at each review k = 1, 2 | Rule |
|---|---|
| Ranges | minimum, midpoint and maximum × (1 + the country's 2025 labour cost growth)<sup>k</sup> |
| Zone | compa-ratio of pay against the moved midpoint: low under 0.90, high over 1.10, middle otherwise |
| Merit | pay × country budget × matrix multiplier (performance rating × zone) × country scale; the scale makes Σ merit × FTE equal the budget × Σ pay × FTE, so the matrix decides who gets more and the budget how much |
| Lump sum | the part of merit that would take pay past the moved maximum, paid once and not consolidated |
| Catch-up | after merit, the gap to the moved minimum × the review's share (50%, then 100%) |
| Cost | merit in base pay, lump sums and catch-up, × FTE; with employer on-costs at workforce-cost-model's rates below the contribution ceilings, an upper bound |

Merit budgets (2.5% Italy, 5.0% Poland, 3.0% Germany and Spain) are the January 2027 pay review in
workforce-cost-model. The matrix, the zones and the catch-up pace are illustrative policy for the client to set.

## 12. Robustness

`src/robustness.py` moves eight assumptions low and high one at a time, the rest as set, and runs the whole model
again: range spread ±10 points, positioning 95% or 105% of market (which also stands for an error in the market
level), the large-employer premium from none to the highest ratio Eurostat publishes, minimum progression 5% or 11%,
the update to mid-2026 from none to a full year, the zloty ±5%, the merit budget halved or 1.5×, and the first
catch-up at a quarter or all of the gap. It reports the cost to the minimum, the people below it, the pay above the
maximum, the catch-up over two reviews and the grades still flagged after them (`reports/robustness.csv`).

## 13. Total pay

Pay in Article 3(1)(a) is base pay and every other consideration, in cash or in kind.

| Part | Where it comes from |
|---|---|
| Bonus, commission, shift and car allowance | the kit's payroll extract for the same 3,443 people, copied at a pinned commit and checksum; as paid, divided by FTE to compare people |
| Benefits | an illustrative plan by country (`config.BENEFITS`), because the payroll holds none: meals, health cover, pension. In Italy they follow the agreement: Fondo EST and Fon.Te, QuAS for Quadri, the executives' funds |
| Target package by grade | base range × (1 + target bonus) + car allowance; benefits at the midpoint. Bonus targets are the kit's, by level; L3 to L6 are grades D to G in every family, so by grade it is the same rule |

- **Gap in total pay**: 1 − women's mean ÷ men's mean, as in section 9. It splits exactly into the parts:
  (men's mean of the part − women's mean of the part) ÷ men's mean total pay.
- **After two reviews**: bonus and commission move with base pay; allowances and flat benefits do not.
- **Total cash against the market**: base, bonus, commission and allowances over Eurostat's total earnings, grades A–E.
- **Sales**: people below the minimum, and the cost of lifting them, with the range tested on base pay and on base pay
  plus the 15% commission at target. The model uses the first; the second is a policy the client can choose.

## Two engines, one answer

- The workbook holds no pasted results except the Python column of the Reconciliation sheet: 2,935
  checks, from the Eurostat inputs to every advertised range and its text, the gender gaps by grade, the legal floors
  and the two reviews. A value matches within 1
  part in 10⁹.
- CI recalculates the full workbook with LibreOffice and fails on any mismatch or formula error. The
  test suite calculates a sample workbook (two employees per country, family and level) with the
  pure-Python `formulas` package, and checks that a changed value is caught.

## Limits

- **Occupations, not jobs.** ISCO major groups are broad and SES earnings are means, which sit above
  medians. The market sets each country's level for the company's mix of occupations; it cannot price
  a specific job or the step from team lead to manager. A real engagement matches jobs and levels to a
  salary survey.
- **Sector.** Earnings cover NACE B–S excluding O, all industries together.
- **Synthetic company.** Employees, salaries and current bands are synthetic. Their country pay
  levels were set without reference to the market, which is part of the case the report makes.
- **Collective agreements.** Italy is checked against the CCNL Terziario and the CCNL Dirigenti Terziario, Spain against the
  contact center agreement, on classifications that a labour lawyer should confirm. Another employer applies its own
  agreements. The implementation plan does not net the executives' contractual rises against merit.
- **Performance ratings** drive merit; they carry whatever bias the ratings carry. A real review tests the ratings
  by gender before using them.
- **Ranges are base pay.** Total pay is measured on top of them, on synthetic variable pay and illustrative benefits.
