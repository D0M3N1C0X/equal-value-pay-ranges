# From family bands to equal-value pay ranges

**Scope:** IT · Milan, PL · Kraków, DE · Munich and ES · Barcelona; 3,443 employees on the payroll at 30 June 2026, 36 roles in six families
**Market:** Eurostat Structure of Earnings Survey 2022 by occupation, aged to mid-2026 with the labour cost index, plus a 8.1% large-employer premium
**Data:** employees and current bands synthetic, from [hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics); job evaluation from [pay-transparency-readiness-kit](https://github.com/D0M3N1C0X/pay-transparency-readiness-kit); market figures real, with their sources in [docs/verification.md](../docs/verification.md)

> The Pay Transparency Directive asks for pay structures that compare work of equal value on objective, gender-neutral criteria (Article 4), the starting pay or its range for applicants before the interview, for example in the vacancy notice (Article 5) and accessible criteria for pay and progression (Article 6). This review tests the company's bands against all three. Not legal advice.

## The answer

- **The current bands pay the family, not the job.** At the same level, Tech's midpoint is 39% above Customer Service's. Inside grade B, Tech L2 (185 points) has a midpoint 74% above Customer Service L1 (175 points). The evaluation gives no reason for the difference; if the company keeps it, it needs a documented one.
- **One pay scale, four markets.** Against large employers for the same occupations, payroll is +13.6% in Poland, −9.7% in Germany, −11.5% in Spain and −14.1% in Italy. The bands put Poland at 81% of Italy; the market puts it at 61%.
- **Bringing everyone to the new minimum costs €4.85M a year for 1,154 people, 58% of it for women.** In Italy 59% of women fall below the minimum against 47% of men. The families the bands pay least employ more women: Customer Service is 55% women and HR 58%, Tech 41%.
- **631 people are paid above their new maximum, €2.87M a year, 79% of it in Poland.** Their pay is protected, not cut; at Polish wage growth the ranges reach half of the people above them in Poland within 1.3 years.
- **Every role now has a range to advertise.** Customer Service L1: EUR 29,500 – 39,000 gross per year in Italy, PLN 6,400 – 8,500 gross per month in Poland. All 144 are in [the workbook](../deliverables/equal_value_pay_ranges.xlsx) and the [range finder](../site/ads.html), also as each job market writes it: *RAL 29.500 – 39.000 € lordi annui, tempo pieno*.
- **The new minimum alone does not close the gender gap; two reviews nearly do.** Grades with a gender gap of 5% or more in base pay, in either direction: 11 today (9 against women), 6 once everyone is at the minimum, 3 after two reviews in which merit favours pay low in the range (2 against women). What is left needs a joint pay assessment or an objective reason.
- **Total pay is 14% more than base pay, and it moves the gaps.** Bonus, commission, allowances and benefits come to €19.4M a year on top of €141.8M. The grades at 5% or more go from 11 in base pay to 8 in total pay, but Milan grade G widens from 6.4% to 9.0% and Barcelona grade D widens from 5.2% to 6.5%.
- **Decide what the Sales minimum is tested on.** On base pay 87 of 434 salespeople are below it; with the 15% target commission counted in, 13. The two readings cost €217k and €18k a year.
- **In Italy the collective agreement sets a floor the grades do not see.** 2 roles have a range that starts below the CCNL Terziario minimum of their level (2 by February 2027): their advertised range starts at the CCNL minimum. With the classification used here, 120 of today's salaries sit below it. Italy's 27 executives have an agreement of their own, whose rises cost more than their merit budget (€98k against €68k in 2027). In Spain the contact center agreement leaves every range at least 15% of room.
- **Two reviews cost €15.3M in pay, €19.6M with employer on-costs**: €9.8M is the merit budget the company would spend anyway, €5.50M the catch-up to the minimum. The number to check first is the large-employer premium: with none, the cost of the new minimum falls to €2.2M; at the highest published, it rises to €11.3M.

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

Each role is matched to an ISCO major group (a contact centre agent to clerical support workers, a Tech L3 to professionals) and priced on Eurostat's mean base pay for that group: earnings minus annual bonuses, with Italy's thirteenth month and Spain's two extra payments kept in, aged from 2022 with the labour cost index for wages and salaries, and raised by 8.1%, what enterprises of 1,000+ pay over enterprises of 10+ in Germany, Spain and Poland (Italy's figure is confidential).

![Payroll against market](figures/01_market_position.svg)

| Entity | Payroll against market | Current bands vs Italy | Market vs Italy | Labour cost growth, 2025 |
|---|---:|---:|---:|---:|
| IT · Milan | −14.1% | 100% | 100% | 3.0% |
| PL · Kraków | +13.6% | 81% | 61% | 8.9% |
| DE · Munich | −9.7% | 146% | 139% | 3.9% |
| ES · Barcelona | −11.5% | 96% | 93% | 3.0% |

*Grades A–E only: ISCO group 1 averages every manager, from a shop manager to an Italian dirigente, so it is not a fair yardstick for grades F and G.*

## 3. The new structure

One range per grade and country. The **midpoint** is the country's market level times a grade index: the progression between grades in today's bands, with the family premiums averaged out and each grade at least 8% above the one below. The **range** runs from 30% wide at grade A to 60% at grade G.

| Grade | Index | IT · Milan | PL · Kraków | DE · Munich | ES · Barcelona |
|---|---:|---:|---:|---:|---:|
| A | 0.66 | 27,725 – 36,043 | 72,081 – 93,706 | 38,675 – 50,278 | 25,854 – 33,611 |
| B | 0.71 | 29,943 – 38,926 | 77,848 – 101,202 | 41,770 – 54,300 | 27,923 – 36,300 |
| C | 0.77 | 32,339 – 42,040 | 84,076 – 109,298 | 45,111 – 58,644 | 30,157 – 39,204 |
| D | 1.00 | 40,186 – 56,261 | 104,479 – 146,270 | 56,058 – 78,482 | 37,475 – 52,465 |
| E | 1.31 | 52,743 – 73,840 | 137,124 – 191,974 | 73,574 – 103,004 | 49,184 – 68,858 |
| F | 1.81 | 69,924 – 104,885 | 181,792 – 272,688 | 97,541 – 146,311 | 65,206 – 97,809 |
| G | 2.51 | 93,229 – 149,167 | 242,383 – 387,813 | 130,052 – 208,082 | 86,939 – 139,102 |

*Full-time annual base pay: euro, Poland in zloty. The grade index is 1 at grade D.*

## 4. Who moves

![Positions against the new ranges](figures/04_positions.svg)

| Entity | Below minimum | Above maximum | Cost to minimum | of which women | Pay above maximum | Years to absorb |
|---|---:|---:|---:|---:|---:|---:|
| IT · Milan | 556 | 65 | €2.40M | 60% | €0.20M | 1.9 |
| PL · Kraków | 75 | 473 | €0.10M | 54% | €2.28M | 1.3 |
| DE · Munich | 293 | 62 | €1.57M | 54% | €0.29M | 1.3 |
| ES · Barcelona | 230 | 31 | €0.79M | 60% | €0.11M | 2.4 |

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
| Customer Service L1 | B | EUR 29,500 – 39,000 per year | PLN 6,400 – 8,500 per month | EUR 41,500 – 54,500 per year | EUR 27,500 – 36,500 per year |
| Operations L2 | C | EUR 32,000 – 42,500 per year | PLN 7,000 – 9,200 per month | EUR 45,000 – 59,000 per year | EUR 30,000 – 39,500 per year |
| Tech L3 | D | EUR 40,000 – 56,500 per year | PLN 8,700 – 12,200 per month | EUR 56,000 – 78,500 per year | EUR 37,000 – 52,500 per year |
| Finance L4 | E | EUR 52,500 – 74,000 per year | PLN 11,400 – 16,000 per month | EUR 73,500 – 103,500 per year | EUR 49,000 – 69,000 per year |
| Sales L5 | F | EUR 69,500 – 105,000 per year | PLN 15,100 – 22,800 per month | EUR 97,500 – 146,500 per year | EUR 65,000 – 98,000 per year |

Rounded outwards to €500 or PLN 1,000 a year (PLN 100 a month), so the published range always contains the real one. Poland advertises monthly gross pay, as its job market does; the others annual. In Italy a range never starts below the CCNL minimum of the role's level, in Spain below the contact center agreement's (section 8). The advert carries the range as the local job market writes it, then the variable pay at target and the collective agreement, which Italy and Spain ask for:

| Entity | Sales L5, in the local language | After the range |
|---|---|---|
| IT · Milan | RAL 69.500 – 105.000 € lordi annui, tempo pieno | premio obiettivo 12%; provvigioni a obiettivo 15%; indennità auto 6.000 € l'anno; CCNL Terziario Confcommercio, livello Quadri |
| PL · Kraków | 15 100 – 22 800 zł brutto miesięcznie, pełny etat | premia docelowa 12%; prowizja docelowa 15%; dodatek samochodowy 1 490 zł miesięcznie |
| DE · Munich | 97.500 – 146.500 € brutto pro Jahr, Vollzeit | Zielbonus 12 %; Zielprovision 15 %; Kfz-Zulage 7.200 € im Jahr |
| ES · Barcelona | 65.000 – 98.000 € brutos anuales, jornada completa | bonus objetivo 12 %; comisión objetivo 15 %; complemento de coche 5.400 € al año; Convenio estatal de contact center, nivel 2 |

Article 6 then asks for the criteria that move someone through the range: performance against the role's objectives and position in the range, set out in the merit matrix of section 9.

## 6. Does the structure close the gender gap?

Each grade is a category of workers of equal value, the unit of Article 9. In base pay, 11 of the 26 grades large enough to report have a gender gap of 5% or more today: 9 against women, 2 against men, and the threshold counts both. Bringing everyone to the new minimum leaves 6: most of the gap is **role mix**, women in the roles of a grade that today's bands pay least, now inside the range but low in it, and the minimum does nothing for them. Two reviews that give more merit to pay low in the range leave 3, 2 of them against women.

![Gap by grade](figures/05_gap_steps.svg)

| Entity | Grade | Women | Men | Today | At the minimum | of which role mix | of which within role | After two reviews |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| IT · Milan | A | 72 | 55 | +6.1% | +3.2% | +2.7% | +0.5% | +3.1% |
| IT · Milan | B | 147 | 106 | +7.9% | +4.4% | +3.6% | +0.9% | +3.9% |
| IT · Milan | G | 7 | 20 | +6.4% | +3.0% | +0.7% | +2.2% | +3.3% |
| PL · Kraków | D | 125 | 133 | +6.3% | +6.3% | +5.1% | +1.3% | +4.0% |
| PL · Kraków | E | 49 | 87 | +7.4% | +7.4% | +5.4% | +2.0% | +4.4% |
| PL · Kraków | F | 37 | 56 | +7.6% | +7.6% | +4.8% | +2.7% | +5.6% |
| PL · Kraków | G | 9 | 14 | −5.9% | −5.9% | +0.4% | −6.4% | −3.3% |
| DE · Munich | E | 47 | 65 | +6.5% | +5.7% | +3.2% | +2.5% | +5.1% |
| ES · Barcelona | B | 64 | 48 | +5.2% | +4.6% | +2.1% | +2.5% | +3.5% |
| ES · Barcelona | D | 56 | 52 | +5.2% | +4.1% | +4.4% | −0.3% | +3.8% |
| ES · Barcelona | F | 5 | 24 | −6.9% | −6.5% | −7.1% | +0.6% | −5.2% |

*Base pay, full time; above zero favours men. Grades with fewer than 5 women or men are not reported. The next section adds the rest of pay; [the kit](https://github.com/D0M3N1C0X/pay-transparency-readiness-kit) measures the Directive's hourly gap on the same people.*

## 7. Total pay: what the ranges leave out

Pay in the Directive is base pay and everything else, in cash or in kind (Article 3). The variable pay below is what the payroll shows, from [the kit's extract](https://github.com/D0M3N1C0X/pay-transparency-readiness-kit); the benefits are an illustrative plan, set at legal or agreement amounts where there is one, because the payroll holds none.

| Entity | Base pay | Bonus | Commission | Shift | Car | Benefits | On top of base | Total cash against market |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| IT · Milan | €42.6M | €2.35M | €0.68M | €0.17M | €0.65M | €3.55M | 17% | −15.1% |
| PL · Kraków | €37.3M | €1.96M | €0.65M | €0.12M | €0.49M | €0.88M | 11% | +12.3% |
| DE · Munich | €42.9M | €2.18M | €0.71M | €0.15M | €0.42M | €1.30M | 11% | −13.3% |
| ES · Barcelona | €19.0M | €0.96M | €0.43M | €0.07M | €0.23M | €1.42M | 16% | −6.5% |

*A year, full-time pay times FTE. Total cash against market: grades A–E, bonuses included on both sides, so the question of which extra monthly payments are base pay does not arise.*

![Italy: on top of base pay](figures/07_package.svg)

The target bonus goes by level, and levels L3 to L6 are grades D to G in every family, so it already follows equal value. The sales commission does not: it is a family premium, paid on top of a range the other families share, and it needs the same documented reason as any other.

![Gap in base and in total pay](figures/08_total_gap.svg)

| Entity | Grade | Gap, base pay | Gap, total pay | from base pay | from bonus | from commission | from shift allowance | from car allowance | from benefits | Total, after two reviews |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| IT · Milan | A | +6.1% | +3.8% | +5.5% | +0.0% | −1.8% | +0.0% | +0.0% | +0.1% | +0.9% |
| IT · Milan | B | +7.9% | +6.9% | +7.2% | +0.0% | +0.0% | −0.4% | +0.0% | +0.1% | +3.3% |
| IT · Milan | G | +6.4% | +9.0% | +4.4% | +3.9% | +0.8% | +0.0% | +0.0% | +0.0% | +6.9% |
| PL · Kraków | D | +6.3% | +5.7% | +5.8% | +0.1% | +0.1% | −0.4% | +0.0% | +0.1% | +3.4% |
| PL · Kraków | E | +7.4% | +7.8% | +6.6% | +0.1% | +1.0% | +0.0% | +0.0% | +0.1% | +4.9% |
| PL · Kraków | F | +7.6% | +7.9% | +6.2% | +0.8% | +0.7% | +0.0% | +0.1% | +0.1% | +6.1% |
| PL · Kraków | G | −5.9% | −1.6% | −4.5% | −0.5% | +3.5% | +0.0% | −0.1% | −0.1% | +0.9% |
| DE · Munich | E | +6.5% | +6.0% | +5.8% | +0.7% | −0.6% | +0.0% | +0.0% | +0.1% | +4.7% |
| ES · Barcelona | B | +5.2% | +4.8% | +4.7% | +0.0% | +0.0% | +0.1% | +0.0% | +0.0% | +3.3% |
| ES · Barcelona | D | +5.2% | +6.5% | +4.5% | +0.3% | +1.7% | +0.0% | +0.0% | +0.0% | +5.2% |
| ES · Barcelona | F | −6.9% | −5.0% | −5.5% | −0.7% | +1.1% | +0.0% | +0.1% | +0.0% | −3.7% |

*The parts add up to the gap in total pay: each is the difference between the men's and the women's average for that part, over the men's average total pay. After two reviews, bonus and commission move with base pay.*

After two reviews 3 grades stay at 5% or more in total pay. The shift allowance deserves a look of its own: it pays for working conditions that the job evaluation already scores, so the same burden can be paid twice.

The minimum can be tested on base pay alone or on base pay plus the commission at target, and in Sales the choice decides who moves:

| Sales | People | Below, base only | Below, with commission | Cost, base only | Cost, with commission | Above, base only | Above, with commission |
|---|---:|---:|---:|---:|---:|---:|---:|
| IT · Milan | 125 | 47 | 11 | €124k | €15k | 0 | 9 |
| PL · Kraków | 146 | 2 | 0 | €3k | €0k | 91 | 138 |
| DE · Munich | 92 | 18 | 0 | €49k | €0k | 1 | 24 |
| ES · Barcelona | 71 | 20 | 2 | €41k | €2k | 1 | 13 |

This model tests base pay, the stricter reading: a commission is not certain, and a range that counts it in should say so in the advert.

## 8. Legal floors and collective agreements

No range may start below what the law or the collective agreement requires. Against the 2026 statutory minimum wage, the lowest range minimum has room to spare: +25% in Poland, +34% in Germany and +51% in Spain.

Italy has no statutory minimum: the floor is the sector agreement, by level. Each role is classified at a CCNL Terziario level ([data/ccnl_map.csv](../data/ccnl_map.csv), a judgement with one reason per role) and its range minimum compared with that level's minimum over 14 payments, from [controlli-cedolini](https://github.com/D0M3N1C0X/controlli-cedolini):

| Role | Grade | CCNL level | Range minimum | CCNL minimum, a year | Headroom | From February 2027 |
|---|---|---|---:|---:|---:|---:|
| Tech L1 | A | 3 | €28k | €28k | −0.1% | −4.3% |
| Sales L1 | A | 3 | €28k | €28k | −0.1% | −4.3% |

Grades of equal value cut across the agreement's levels: a Tech L1 and a Finance L1 share grade A by the job evaluation, but the CCNL classifies the first a level higher. The grade's range stays; the role's pay and advertised range start at the CCNL minimum. The floor adds €1k a year to the cost of the new minimum. With this classification 120 Italian salaries sit below the agreement today: on a real payroll that is a payroll error to fix before any range work; here it shows that the synthetic salaries were generated without the agreement.

**Executives.** Italy's 27 country heads are *dirigenti*, outside the CCNL Terziario: their agreement, the CCNL Dirigenti Terziario (Confcommercio-Manageritalia), sets one minimum and no levels. The lowest of them earns €69k, so nobody is below it, and grade G starts 43% above it. What binds is the renewal of November 2025: its rises go on actual pay, and an individual premium above the minimum cannot absorb them.

| From | Minimum a year | Below it, today's pay | Rise, each | Cost of the rises | Merit budget of the same people |
|---|---:|---:|---:|---:|---:|
| 2026-01 | €65,240 | 0 | in pay already | - | €68k |
| 2027-01 | €68,880 | 0 | €3,640 | €98k | €68k |
| 2028-01 | €71,960 | 1 | €3,080 | €83k | €68k |

The rises take more than the whole merit budget of the grade in both years, and the plan in section 9 does not net one against the other. The agreement's own funds (pension, insurance, health, training, welfare) cost the employer €18k a year for each executive on top.

**Spain.** Each role is placed at a level of the Convenio estatal de contact center ([data/convenio_map.csv](../data/convenio_map.csv), a judgement) and its range compared with the 2026 table. The agreement does not bind: the tightest role, Tech L2, has 15% of room. 2 of today's salaries sit below their level's minimum. An advert in Spain has to name the agreement as well as the pay.

## 9. Implementation over two pay reviews

The ranges move with each country's labour cost growth at every review. Merit follows a matrix: higher performance and lower position in the range get more, scaled so that the spend is exactly the country's budget (2.5% in Italy, 5.0% in Poland, 3.0% in Germany and 3.0% in Spain, the January 2027 budget in [workforce-cost-model](https://github.com/D0M3N1C0X/workforce-cost-model)). Pay that would pass the moved maximum takes its merit as a lump sum. Anyone still below the minimum is lifted by 50% of the gap at the first review and the rest at the second.

| Entity | Review | Merit in base pay | Lump sums | Catch-up | Total | Share of payroll | With on-costs | Below after | Above after |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| IT · Milan | Jan 2027 | €1.03M | €0.03M | €1.26M | €2.33M | 5.5% | €3.19M | 562 | 43 |
| IT · Milan | Jan 2028 | €1.10M | €0.02M | €1.37M | €2.49M | 5.6% | €3.42M | 0 | 32 |
| PL · Kraków | Jan 2027 | €1.38M | €0.48M | €0.07M | €1.94M | 5.2% | €2.35M | 94 | 277 |
| PL · Kraków | Jan 2028 | €1.67M | €0.27M | €0.15M | €2.09M | 5.4% | €2.53M | 0 | 153 |
| DE · Munich | Jan 2027 | €1.22M | €0.06M | €0.86M | €2.15M | 5.0% | €2.64M | 307 | 37 |
| DE · Munich | Jan 2028 | €1.32M | €0.03M | €1.01M | €2.36M | 5.2% | €2.90M | 0 | 23 |
| ES · Barcelona | Jan 2027 | €0.55M | €0.02M | €0.39M | €0.96M | 5.1% | €1.27M | 224 | 26 |
| ES · Barcelona | Jan 2028 | €0.58M | €0.02M | €0.39M | €0.98M | 4.9% | €1.30M | 0 | 19 |

*A year of each review's increases, full-time pay times FTE. On-costs are workforce-cost-model's employer rates below the contribution ceilings, an upper bound. After the second review nobody is below the minimum and 227 people are still above the maximum, on lump sums.*

| Performance | Low in the range | Middle | High |
|---|---:|---:|---:|
| 5 | 1.8× | 1.4× | 1.0× |
| 4 | 1.4× | 1.1× | 0.8× |
| 3 | 1.1× | 0.9× | 0.6× |
| 2 | 0.5× | 0.3× | 0.0× |
| 1 | 0.0× | 0.0× | 0.0× |

*Multiples of the country's merit budget, before the scale. Low: compa-ratio under 0.90; high: over 1.10. Illustrative: the client sets the matrix, and publishes it (Article 6).*

## 10. How sure is the answer?

Each assumption moved low and high in turn, the rest as set, and the whole model run again ([reports/robustness.csv](robustness.csv)):

![Robustness](figures/06_robustness.svg)

| Assumption | Setting | Cost to minimum | People below | Pay above maximum | Catch-up, two reviews | Grades at 5%+ after |
|---|---|---:|---:|---:|---:|---:|
| As set |  | €4.85M | 1,154 | €2.87M | €5.50M | 3 |
| Range spread | 10 points narrower | €7.07M | 1,411 | €3.74M | €7.96M | 2 |
| Range spread | 10 points wider | €3.25M | 907 | €2.24M | €3.69M | 3 |
| Positioning or market level | 95% of market | €2.95M | 846 | €4.31M | €3.27M | 3 |
| Positioning or market level | 105% of market | €7.39M | 1,447 | €1.89M | €8.44M | 2 |
| Large-employer premium | none | €2.23M | 710 | €5.23M | €2.44M | 3 |
| Large-employer premium | highest published, 20% | €11.30M | 1,771 | €1.14M | €12.94M | 1 |
| Progression between grades | 5% | €4.80M | 1,139 | €2.81M | €5.45M | 3 |
| Progression between grades | 11% | €5.09M | 1,161 | €3.01M | €5.73M | 3 |
| Update to mid-2026 | none | €4.14M | 1,053 | €3.74M | €4.63M | 3 |
| Update to mid-2026 | a full year | €5.67M | 1,267 | €2.16M | €6.49M | 2 |
| Euro against zloty | 5% weaker zloty | €4.80M | 1,124 | €3.70M | €5.38M | 3 |
| Euro against zloty | 5% stronger zloty | €4.95M | 1,198 | €2.18M | €5.69M | 3 |
| Merit budget | half | €4.85M | 1,154 | €2.87M | €7.03M | 4 |
| Merit budget | one and a half times | €4.85M | 1,154 | €2.87M | €4.31M | 1 |
| Catch-up at the first review | a quarter of the gap | €4.85M | 1,154 | €2.87M | €5.53M | 3 |
| Catch-up at the first review | all of it | €4.85M | 1,154 | €2.87M | €5.53M | 3 |

The large-employer premium moves the cost most, because it sets every country's market level: it is the first number a salary survey should replace. The merit budget and the catch-up pace change the path, not the destination; a smaller budget leaves more of the gender gap in place.

## 11. Recommendations

1. **Adopt one structure by grade.** Keep a family premium only where the company can document an objective, gender-neutral market reason, review it every year, and have counsel test it against national law.
2. **Close the gaps to the minimum over two pay reviews**, half at the first: €5.50M of catch-up on top of the merit budget. Publish the merit matrix: it is what closes the gender gap the minimum leaves, and Article 6 asks for it.
3. **Protect pay above the maximum, don't cut it.** Hold increases to lump sums until the range catches up, and say so in writing to the people affected.
4. **Decide Poland's positioning deliberately.** Paying above the local market can be a sound retention choice in Kraków; it should be a decision with a number, not the side-effect of a single scale.
5. **Publish ranges in every vacancy** in the countries that have transposed Article 5, and remove pay-history questions from applications and interviews.
6. **Price the jobs on a salary survey before implementing.** Eurostat gives reliable country levels by occupation, not level-by-level market rates, and the large-employer premium moves the cost more than any other assumption.
7. **Settle the commission and the executives' rises on purpose.** Document why Sales alone earns a premium, write down whether the minimum counts it, and set aside €98k in 2027 and €83k in 2028 for the executives' agreement.
8. **In Italy, start every role at the CCNL minimum of its level**, and fix the 120 salaries below it first. Run a joint pay assessment for the 3 grades still at 5% or more after two reviews, unless an objective reason explains them.

## 12. Method and limits

- **Two engines, one answer.** Every figure is computed in pandas and again by live formulas in [the workbook](../deliverables/equal_value_pay_ranges.xlsx); its Reconciliation sheet checks each pair, and CI recalculates the workbook with LibreOffice.
- **Occupations, not jobs.** ISCO major groups are broad and earnings are means, which sit above medians. The market sets each country's level; it cannot price the step from team lead to manager.
- **Synthetic company.** Employees, salaries and current bands come from a synthetic organisation, whose country pay levels were set without reference to the market; the gap to the market is part of the case.
- **Collective agreements.** Italy is checked against the CCNL Terziario and the executives' agreement, Spain against the contact center agreement, on classifications that a labour lawyer should confirm. The adverts are wording to adapt. Full method in [docs/method.md](../docs/method.md).
- **Ranges are base pay.** Total pay is measured on top of them: the variable pay is the synthetic payroll's, the benefits are illustrative. Merit is driven by the HRIS performance rating, which carries whatever bias the ratings carry.
- **Extra monthly payments.** Eurostat counts them as bonuses. Italy's thirteenth and Spain's two are put back in base pay; Italy's fourteenth and Germany's customary thirteenth are not, so those two market levels lean low.

