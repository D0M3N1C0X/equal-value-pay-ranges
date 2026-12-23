# From family bands to equal-value pay ranges

**Scope:** IT · Milan, PL · Kraków, DE · Munich and ES · Barcelona; 3,443 employees on the payroll at 30 June 2026, 36 roles in six families
**Market:** Eurostat Structure of Earnings Survey 2022 by occupation, aged to mid-2026 with the labour cost index, plus a 8.1% large-employer premium
**Data:** employees and current bands synthetic, from [hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics); job evaluation from [pay-transparency-readiness-kit](https://github.com/D0M3N1C0X/pay-transparency-readiness-kit); market figures real, with their sources in [docs/verification.md](../docs/verification.md)

> The Pay Transparency Directive asks for pay structures that compare work of equal value on objective, gender-neutral criteria (Article 4), the starting pay or its range for applicants before the interview, for example in the vacancy notice (Article 5) and accessible criteria for pay and progression (Article 6). This review tests the company's bands against all three. Not legal advice.

## The answer

- **The current bands pay the family, not the job.** At the same level, Tech's midpoint is 39% above Customer Service's. Inside grade B, Tech L2 (185 points) has a midpoint 74% above Customer Service L1 (175 points). The evaluation gives no reason for the difference; if the company keeps it, it needs a documented one.
- **One pay scale, four markets.** Against large employers for the same occupations, payroll is +13.6% in Poland, −1.0% in Spain, −7.0% in Italy and −9.7% in Germany. The bands put Poland at 81% of Italy; the market puts it at 66%.
- **Bringing everyone to the new minimum costs €3.02M a year for 824 people, 58% of it for women.** In Italy 42% of women fall below the minimum against 26% of men. The families the bands pay least employ more women: Customer Service is 55% women and HR 58%, Tech 41%.
- **739 people are paid above their new maximum, €3.48M a year, 66% of it in Poland.** Their pay is protected, not cut; at Polish wage growth the ranges reach half of the people above them in Poland within 1.3 years.
- **Every role now has a range to advertise.** Customer Service L1: EUR 27,500 – 36,000 gross per year in Italy, PLN 6,400 – 8,500 gross per month in Poland. All 144 are in [the workbook](../deliverables/equal_value_pay_ranges.xlsx) and the [range finder](../site/ads.html), also as each job market writes it: *RAL 27.500 – 36.000 € lordi annui, tempo pieno*.
- **The new minimum alone does not close the gender gap; two reviews nearly do.** Grades with a gender gap of 5% or more in base pay, in either direction: 11 today (9 against women), 8 once everyone is at the minimum, 3 after two reviews in which merit favours pay low in the range (2 against women). What is left needs a joint pay assessment or an objective reason.
- **In Italy the collective agreement sets a floor the grades do not see.** 5 roles have a range that starts below the CCNL Terziario minimum of their level (7 by February 2027): their advertised range starts at the CCNL minimum. With the classification used here, 120 of today's salaries sit below it.
- **Two reviews cost €13.3M in pay, €16.9M with employer on-costs**: €9.8M is the merit budget the company would spend anyway, €3.52M the catch-up to the minimum. The number to check first is the large-employer premium: with none, the cost of the new minimum falls to €1.3M; at the highest published, it rises to €7.9M.

## 1. How the current bands are built

Each band midpoint is a country factor times a family premium times a level step. At every level the premium is the same:

| Family | Italy L3 midpoint | vs Customer Service | Share of staff | Women |
|---|---:|---:|---:|---:|
| Customer Service | €37k | +0% | 29% | 55% |
| Operations | €40k | +6% | 25% | 48% |
| Tech | €52k | +39% | 16% | 41% |
| Sales | €44k | +17% | 13% | 51% |
| Finance | €46k | +22% | 10% | 47% |
| HR | €42k | +11% | 8% | 58% |

The job evaluation scores the four Article 4(4) criteria (skills, effort, responsibility, working conditions) and groups roles into seven grades of equal value. Customer Service and Operations score high on effort and working conditions, which the family premiums ignore.

![Italy: current midpoints and new ranges](figures/03_ranges_italy.svg)

## 2. The market, country by country

Each role is matched to an ISCO major group (a contact centre agent to clerical support workers, a Tech L3 to professionals) and priced on Eurostat's mean base pay for that group: earnings minus annual bonuses, aged from 2022 with the labour cost index for wages and salaries, and raised by 8.1%, what enterprises of 1,000+ pay over enterprises of 10+ in Germany, Spain and Poland (Italy's figure is confidential).

![Payroll against market](figures/01_market_position.svg)

| Entity | Payroll against market | Current bands vs Italy | Market vs Italy | Labour cost growth, 2025 |
|---|---:|---:|---:|---:|
| IT · Milan | −7.0% | 100% | 100% | 3.0% |
| PL · Kraków | +13.6% | 81% | 66% | 8.9% |
| DE · Munich | −9.7% | 146% | 151% | 3.9% |
| ES · Barcelona | −1.0% | 96% | 90% | 3.0% |

*Grades A–E only: ISCO group 1 averages every manager, from a shop manager to an Italian dirigente, so it is not a fair yardstick for grades F and G.*

## 3. The new structure

One range per grade and country. The **midpoint** is the country's market level times a grade index: the progression between grades in today's bands, with the family premiums averaged out and each grade at least 8% above the one below. The **range** runs from 30% wide at grade A to 60% at grade G.

| Grade | Index | IT · Milan | PL · Kraków | DE · Munich | ES · Barcelona |
|---|---:|---:|---:|---:|---:|
| A | 0.66 | 25,592 – 33,270 | 72,081 – 93,706 | 38,675 – 50,278 | 23,112 – 30,046 |
| B | 0.71 | 27,640 – 35,932 | 77,848 – 101,202 | 41,770 – 54,300 | 24,961 – 32,449 |
| C | 0.77 | 29,851 – 38,806 | 84,076 – 109,298 | 45,111 – 58,644 | 26,958 – 35,045 |
| D | 1.00 | 37,095 – 51,933 | 104,479 – 146,270 | 56,058 – 78,482 | 33,500 – 46,900 |
| E | 1.31 | 48,686 – 68,160 | 137,124 – 191,974 | 73,574 – 103,004 | 43,967 – 61,554 |
| F | 1.81 | 64,545 – 96,817 | 181,792 – 272,688 | 97,541 – 146,311 | 58,289 – 87,434 |
| G | 2.51 | 86,058 – 137,692 | 242,383 – 387,813 | 130,052 – 208,082 | 77,717 – 124,348 |

*Full-time annual base pay: euro, Poland in zloty. The grade index is 1 at grade D.*

## 4. Who moves

![Positions against the new ranges](figures/04_positions.svg)

| Entity | Below minimum | Above maximum | Cost to minimum | of which women | Pay above maximum | Years to absorb |
|---|---:|---:|---:|---:|---:|---:|
| IT · Milan | 357 | 123 | €1.14M | 63% | €0.52M | 3.0 |
| PL · Kraków | 75 | 473 | €0.10M | 54% | €2.28M | 1.3 |
| DE · Munich | 293 | 62 | €1.57M | 54% | €0.29M | 1.3 |
| ES · Barcelona | 99 | 81 | €0.22M | 63% | €0.38M | 3.2 |

*Costs are annual full-time-equivalent base pay, before employer contributions. Years to absorb: the median time for the maximum to reach a frozen salary at the country's 2025 labour cost growth.*

![Compa-ratio by family](figures/02_family_compa.svg)

Poland's position is a policy choice the company never made explicitly. Setting its midpoints above the local market changes the picture:

| Poland positioned at | Below minimum | Above maximum | Pay above maximum | Cost to minimum |
|---|---:|---:|---:|---:|
| 100% | 6% | 41% | €2.28M | €0.10M |
| 110% | 14% | 22% | €1.13M | €0.33M |
| 120% | 29% | 12% | €0.50M | €0.83M |

*The wider the positioning, the more staff fall below the minimum instead: Polish pay is dispersed more widely than a single range can hold.*

## 5. Job advertisements and progression

Article 5 gives applicants the right to the starting pay or its range before the interview, based on objective, gender-neutral criteria, and bars employers from asking about pay history. The range for each role follows from its grade:

| Role | Grade | IT · Milan | PL · Kraków | DE · Munich | ES · Barcelona |
|---|---|---|---|---|---|
| Customer Service L1 | B | EUR 27,500 – 36,000 per year | PLN 6,400 – 8,500 per month | EUR 41,500 – 54,500 per year | EUR 24,500 – 32,500 per year |
| Operations L2 | C | EUR 29,500 – 39,000 per year | PLN 7,000 – 9,200 per month | EUR 45,000 – 59,000 per year | EUR 26,500 – 35,500 per year |
| Tech L3 | D | EUR 37,000 – 52,000 per year | PLN 8,700 – 12,200 per month | EUR 56,000 – 78,500 per year | EUR 33,000 – 47,000 per year |
| Finance L4 | E | EUR 48,500 – 68,500 per year | PLN 11,400 – 16,000 per month | EUR 73,500 – 103,500 per year | EUR 43,500 – 62,000 per year |
| Sales L5 | F | EUR 64,500 – 97,000 per year | PLN 15,100 – 22,800 per month | EUR 97,500 – 146,500 per year | EUR 58,000 – 87,500 per year |

Rounded outwards to €500 or PLN 1,000 a year (PLN 100 a month), so the published range always contains the real one. Poland advertises monthly gross pay, as its job market does; the others annual. In Italy a range never starts below the CCNL minimum of the role's level (section 7). The advert carries the range as the local job market writes it:

| Entity | Customer Service L1, in the local language |
|---|---|
| IT · Milan | RAL 27.500 – 36.000 € lordi annui, tempo pieno |
| PL · Kraków | 6 400 – 8 500 zł brutto miesięcznie, pełny etat |
| DE · Munich | 41.500 – 54.500 € brutto pro Jahr, Vollzeit |
| ES · Barcelona | 24.500 – 32.500 € brutos anuales, jornada completa |

Article 6 then asks for the criteria that move someone through the range: performance against the role's objectives and position in the range, set out in the merit matrix of section 8.

## 6. Does the structure close the gender gap?

Each grade is a category of workers of equal value, the unit of Article 9. In base pay, 11 of the 26 grades large enough to report have a gender gap of 5% or more today: 9 against women, 2 against men, and the threshold counts both. Bringing everyone to the new minimum leaves 8: most of the gap is **role mix**, women in the roles of a grade that today's bands pay least, now inside the range but low in it, and the minimum does nothing for them. Two reviews that give more merit to pay low in the range leave 3, 2 of them against women.

![Gap by grade](figures/05_gap_steps.svg)

| Entity | Grade | Women | Men | Today | At the minimum | of which role mix | of which within role | After two reviews |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| IT · Milan | A | 72 | 55 | +6.1% | +4.5% | +3.0% | +1.5% | +4.3% |
| IT · Milan | B | 147 | 106 | +7.9% | +5.5% | +4.5% | +1.0% | +4.9% |
| IT · Milan | G | 7 | 20 | +6.4% | +4.0% | +1.1% | +2.9% | +4.7% |
| PL · Kraków | D | 125 | 133 | +6.3% | +6.3% | +5.1% | +1.3% | +4.0% |
| PL · Kraków | E | 49 | 87 | +7.4% | +7.4% | +5.4% | +2.0% | +4.4% |
| PL · Kraków | F | 37 | 56 | +7.6% | +7.6% | +4.8% | +2.7% | +5.6% |
| PL · Kraków | G | 9 | 14 | −5.9% | −5.9% | +0.4% | −6.4% | −3.3% |
| DE · Munich | E | 47 | 65 | +6.5% | +5.7% | +3.2% | +2.5% | +5.1% |
| ES · Barcelona | B | 64 | 48 | +5.2% | +5.4% | +2.1% | +3.3% | +4.1% |
| ES · Barcelona | D | 56 | 52 | +5.2% | +5.0% | +5.5% | −0.5% | +4.2% |
| ES · Barcelona | F | 5 | 24 | −6.9% | −6.8% | −7.6% | +0.7% | −5.3% |

*Base pay, full time; above zero favours men. Grades with fewer than 5 women or men are not reported. The Directive measures total hourly pay: [the kit](https://github.com/D0M3N1C0X/pay-transparency-readiness-kit) does that on the same people.*

## 7. Legal floors

No range may start below what the law or the collective agreement requires. Against the 2026 statutory minimum wage, the lowest range minimum has room to spare: +25% in Poland, +34% in Germany and +35% in Spain.

Italy has no statutory minimum: the floor is the sector agreement, by level. Each role is classified at a CCNL Terziario level ([data/ccnl_map.csv](../data/ccnl_map.csv), a judgement with one reason per role) and its range minimum compared with that level's minimum over 14 payments, from [controlli-cedolini](https://github.com/D0M3N1C0X/controlli-cedolini):

| Role | Grade | CCNL level | Range minimum | CCNL minimum, a year | Headroom | From February 2027 |
|---|---|---|---:|---:|---:|---:|
| Tech L1 | A | 3 | €26k | €28k | −7.8% | −11.6% |
| Tech L2 | B | 3 | €28k | €28k | −0.4% | −4.6% |
| Sales L1 | A | 3 | €26k | €28k | −7.8% | −11.6% |
| Finance L1 | A | 4 | €26k | €25k | +2.6% | −1.5% |
| Finance L2 | B | 3 | €28k | €28k | −0.4% | −4.6% |
| HR L1 | A | 4 | €26k | €25k | +2.6% | −1.5% |
| HR L2 | B | 3 | €28k | €28k | −0.4% | −4.6% |

Grades of equal value cut across the agreement's levels: a Tech L1 and a Finance L1 share grade A by the job evaluation, but the CCNL classifies the first a level higher. The grade's range stays; the role's pay and advertised range start at the CCNL minimum. The floor adds €42k a year to the cost of the new minimum. With this classification 120 Italian salaries sit below the agreement today: on a real payroll that is a payroll error to fix before any range work; here it shows that the synthetic salaries were generated without the agreement.

## 8. Implementation over two pay reviews

The ranges move with each country's labour cost growth at every review. Merit follows a matrix: higher performance and lower position in the range get more, scaled so that the spend is exactly the country's budget (2.5% in Italy, 5.0% in Poland, 3.0% in Germany and 3.0% in Spain, the January 2027 budget in [workforce-cost-model](https://github.com/D0M3N1C0X/workforce-cost-model)). Pay that would pass the moved maximum takes its merit as a lump sum. Anyone still below the minimum is lifted by 50% of the gap at the first review and the rest at the second.

| Entity | Review | Merit in base pay | Lump sums | Catch-up | Total | Share of payroll | With on-costs | Below after | Above after |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| IT · Milan | Jan 2027 | €0.99M | €0.08M | €0.60M | €1.66M | 3.9% | €2.28M | 360 | 96 |
| IT · Milan | Jan 2028 | €1.05M | €0.06M | €0.65M | €1.75M | 4.0% | €2.40M | 0 | 74 |
| PL · Kraków | Jan 2027 | €1.38M | €0.48M | €0.07M | €1.94M | 5.2% | €2.35M | 94 | 277 |
| PL · Kraków | Jan 2028 | €1.67M | €0.27M | €0.15M | €2.09M | 5.4% | €2.53M | 0 | 153 |
| DE · Munich | Jan 2027 | €1.22M | €0.06M | €0.86M | €2.15M | 5.0% | €2.64M | 307 | 37 |
| DE · Munich | Jan 2028 | €1.32M | €0.03M | €1.01M | €2.36M | 5.2% | €2.90M | 0 | 23 |
| ES · Barcelona | Jan 2027 | €0.50M | €0.07M | €0.10M | €0.67M | 3.5% | €0.89M | 93 | 68 |
| ES · Barcelona | Jan 2028 | €0.53M | €0.06M | €0.09M | €0.68M | 3.5% | €0.90M | 0 | 51 |

*A year of each review's increases, full-time pay times FTE. On-costs are workforce-cost-model's employer rates below the contribution ceilings, an upper bound. After the second review nobody is below the minimum and 301 people are still above the maximum, on lump sums.*

| Performance | Low in the range | Middle | High |
|---|---:|---:|---:|
| 5 | 1.8× | 1.4× | 1.0× |
| 4 | 1.4× | 1.1× | 0.8× |
| 3 | 1.1× | 0.9× | 0.6× |
| 2 | 0.5× | 0.3× | 0.0× |
| 1 | 0.0× | 0.0× | 0.0× |

*Multiples of the country's merit budget, before the scale. Low: compa-ratio under 0.90; high: over 1.10. Illustrative: the client sets the matrix, and publishes it (Article 6).*

## 9. How sure is the answer?

Each assumption moved low and high in turn, the rest as set, and the whole model run again ([reports/robustness.csv](robustness.csv)):

![Robustness](figures/06_robustness.svg)

| Assumption | Setting | Cost to minimum | People below | Pay above maximum | Catch-up, two reviews | Grades at 5%+ after |
|---|---|---:|---:|---:|---:|---:|
| As set |  | €3.02M | 824 | €3.48M | €3.52M | 3 |
| Range spread | 10 points narrower | €4.62M | 1,097 | €4.51M | €5.32M | 2 |
| Range spread | 10 points wider | €1.95M | 617 | €2.72M | €2.28M | 6 |
| Positioning or market level | 95% of market | €1.76M | 569 | €5.19M | €2.00M | 5 |
| Positioning or market level | 105% of market | €4.85M | 1,133 | €2.28M | €5.69M | 2 |
| Large-employer premium | none | €1.29M | 452 | €6.28M | €1.44M | 5 |
| Large-employer premium | highest published, 20% | €7.92M | 1,507 | €1.34M | €9.27M | 2 |
| Progression between grades | 5% | €2.99M | 803 | €3.39M | €3.49M | 3 |
| Progression between grades | 11% | €3.28M | 866 | €3.66M | €3.78M | 3 |
| Update to mid-2026 | none | €2.52M | 729 | €4.42M | €2.88M | 4 |
| Update to mid-2026 | a full year | €3.63M | 943 | €2.69M | €4.29M | 2 |
| Euro against zloty | 5% weaker zloty | €2.97M | 794 | €4.31M | €3.41M | 3 |
| Euro against zloty | 5% stronger zloty | €3.12M | 868 | €2.79M | €3.72M | 3 |
| Merit budget | half | €3.02M | 824 | €3.48M | €4.68M | 4 |
| Merit budget | one and a half times | €3.02M | 824 | €3.48M | €2.68M | 2 |
| Catch-up at the first review | a quarter of the gap | €3.02M | 824 | €3.48M | €3.55M | 3 |
| Catch-up at the first review | all of it | €3.02M | 824 | €3.48M | €3.54M | 3 |

The large-employer premium moves the cost most, because it sets every country's market level: it is the first number a salary survey should replace. The merit budget and the catch-up pace change the path, not the destination; a smaller budget leaves more of the gender gap in place.

## 10. Recommendations

1. **Adopt one structure by grade.** Keep a family premium only where the company can document an objective, gender-neutral market reason, review it every year, and have counsel test it against national law.
2. **Close the gaps to the minimum over two pay reviews**, half at the first: €3.52M of catch-up on top of the merit budget. Publish the merit matrix: it is what closes the gender gap the minimum leaves, and Article 6 asks for it.
3. **Protect pay above the maximum, don't cut it.** Hold increases to lump sums until the range catches up, and say so in writing to the people affected.
4. **Decide Poland's positioning deliberately.** Paying above the local market can be a sound retention choice in Kraków; it should be a decision with a number, not the side-effect of a single scale.
5. **Publish ranges in every vacancy** in the countries that have transposed Article 5, and remove pay-history questions from applications and interviews.
6. **Price the jobs on a salary survey before implementing.** Eurostat gives reliable country levels by occupation, not level-by-level market rates, and the large-employer premium moves the cost more than any other assumption.
7. **In Italy, start every role at the CCNL minimum of its level**, and fix the 120 salaries below it first. Run a joint pay assessment for the 3 grades still at 5% or more after two reviews, unless an objective reason explains them.

## 11. Method and limits

- **Two engines, one answer.** Every figure is computed in pandas and again by live formulas in [the workbook](../deliverables/equal_value_pay_ranges.xlsx); its Reconciliation sheet checks each pair, and CI recalculates the workbook with LibreOffice.
- **Occupations, not jobs.** ISCO major groups are broad and earnings are means, which sit above medians. The market sets each country's level; it cannot price the step from team lead to manager.
- **Synthetic company.** Employees, salaries and current bands come from a synthetic organisation, whose country pay levels were set without reference to the market; the gap to the market is part of the case.
- **Collective agreements.** Italy is checked against the CCNL Terziario, on a classification of each role that a labour lawyer should confirm; Spain's sector agreements are not modelled. Full method in [docs/method.md](../docs/method.md).
- **Base pay only.** The gender gaps here are in base pay, the part the ranges govern; bonuses and allowances are in the kit. Merit is driven by the HRIS performance rating, which carries whatever bias the ratings carry.

