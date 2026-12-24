# Verification register

Every external fact the model relies on, where it comes from and how far it has been checked.
Checked on **30 September 2026**; entries P20 to P31 on **10 December 2026**; P12 and P32
to P48 on **24 December 2026**. Not legal or pay advice.

**Status key**

- **Primary** - read in the official text or retrieved from the issuing body.
- **Sources agree** - two or more independent secondary sources say the same.
- **Background** - general knowledge of a standard classification, not re-checked in this session.
- **Secondary** - one secondary source, not confirmed elsewhere.
- **Judgement** - a choice made for the model, with its reason.
- **Illustrative** - a stated policy assumption. Replace it with the client's own.

## Directive (EU) 2023/970

Statements checked against the Official Journal text in the
[pay-transparency-readiness-kit register](https://github.com/D0M3N1C0X/pay-transparency-readiness-kit/blob/main/docs/verification.md).

| # | Statement used here | Where | Status |
|---|---|---|---|
| P01 | Pay structures compare work of equal value on objective, gender-neutral criteria including skills, effort, responsibility and working conditions | Art. 4(4); kit register V03 | Primary |
| P02 | Applicants get information on the initial pay or its range before the interview; employers may not ask about pay history | Art. 5(1)-(2); kit register V04 | Primary |
| P03 | Criteria for pay, pay levels and progression are made easily accessible to workers | Art. 6; kit register V05 | Primary |
| P04 | Member States transpose by 7 June 2026 | Art. 34(1); kit register V01 | Primary |

## Market data

| # | Figure | Source | Status |
|---|---|---|---|
| P05 | Mean annual gross earnings and annual bonuses by ISCO-08 major group, enterprises with 10+ employees, NACE B–S excluding O, 2022, national currency | Eurostat, [earn_ses22_28](https://ec.europa.eu/eurostat/databrowser/view/earn_ses22_28/default/table); snapshot in `data/raw/eurostat/` | Primary |
| P06 | The same for enterprises of 1,000+ employees (Italy confidential) | Eurostat, [earn_ses22_32](https://ec.europa.eu/eurostat/databrowser/view/earn_ses22_32/default/table) | Primary |
| P07 | Labour cost index, wages and salaries (D11), NACE B–S, 2020 = 100, 2022–2025 | Eurostat, [lc_lci_r2_a](https://ec.europa.eu/eurostat/databrowser/view/lc_lci_r2_a/default/table) | Primary |
| P08 | Euro reference rate, June 2026 monthly average: 4.2568 PLN | ECB Data Portal, series EXR.M.PLN.EUR.SP00.A (see [workforce-cost-model](https://github.com/D0M3N1C0X/workforce-cost-model/blob/main/docs/verification.md), W12) | Primary |
| P09 | Polish minimum wage 2026: 4,806 PLN a month; every Polish range minimum is above it | workforce-cost-model register, W11 | Sources agree |
| P20 | German statutory minimum wage from 1 January 2026: €13.90 an hour | Fünfte Mindestlohnanpassungsverordnung ([gesetze-im-internet.de/milov5](https://www.gesetze-im-internet.de/milov5/BJNR10C0A0025.html)); [Bundesregierung](https://www.bundesregierung.de/breg-de/aktuelles/mindestlohn-steigt-2391010) | Sources agree |
| P21 | Spanish salario mínimo interprofesional 2026: €1,221 a month over 14 payments (€17,094 a year), from 1 January 2026 | Real Decreto 126/2026, de 18 de febrero, BOE; reported by [Fieldfisher](https://www.fieldfisher.com/es-es/locations/espana/actualidad/salario-minimo-interprofesional-2026) and [PIMEC](https://pimec.org/es/actualidad/noticia/n/real-decreto-126-2026-de-18-de-febrero-por-el-que-se-fija-el-salario-minimo-interprofesional-para-2026) | Sources agree |
| P22 | A full-time German year for the conversion: 40 hours × 52 weeks | Judgement: many contracts set 38 to 40 hours; fewer hours give a lower floor | Judgement |
| P23 | CCNL Terziario (Confcommercio) monthly minimum by level, tranches of November 2025 and February 2027, over 14 payments | controlli-cedolini register F01 and F02 (the signatories' circular of 29 March 2024), `data/source/ccnl_terziario.csv` pinned at commit 93d3b00 by checksum | Primary, via controlli-cedolini |

| P32 | Annual bonuses in the survey are "non-standard payments", including "13th or 14th-month payments, holiday bonuses, quarterly or annual company bonuses, and annual payments in kind" | Eurostat, [reference metadata, SES 2022](https://ec.europa.eu/eurostat/cache/metadata/en/earn_ses2022_esms.htm) | Primary |
| P33 | Extra monthly payments put back into base pay: Italy 1, Spain 2, Poland and Germany 0 | Thirteenth month in every Italian national agreement; two *gratificaciones extraordinarias* a year in Spain (Estatuto de los Trabajadores, art. 31). Italy's fourteenth and Germany's thirteenth left out: they depend on the agreement or the employer | Judgement |

The address and retrieval date of each snapshot are in `data/raw/eurostat/SOURCES.tsv`.

## Classification and mapping

| # | Statement | Source | Status |
|---|---|---|---|
| P10 | ISCO-08 major groups and the sub-major groups named in `data/isco_map.csv` (42 customer services clerks, 25 ICT professionals, 332 sales and purchasing agents, 2423 personnel and careers professionals, and so on) | ILO, International Standard Classification of Occupations 2008 | Background |
| P11 | Which major group stands in for each of the 36 roles | `data/isco_map.csv`, one rationale per role | Judgement |
| P12 | In Italy and Spain, collective agreements set minimum pay by level | The agreements read for P23, P35 and P38 | Primary |
| P24 | The CCNL Terziario level each role would be classified at | `data/ccnl_map.csv`, one rationale per role; to be confirmed by a labour lawyer | Judgement |
| P25 | Local forms of an advertised range: RAL in Italy, monthly gross with "zł brutto" in Poland, "brutto pro Jahr" in Germany, "brutos anuales" in Spain, and their thousands separators | Conventions of job adverts in each market | Background |

| P34 | The contact center level each Spanish role would be classified at | `data/convenio_map.csv`, one rationale per role; to be confirmed by a labour lawyer | Judgement |

## Collective agreements and transposition, December 2026

| # | Statement | Source | Status |
|---|---|---|---|
| P35 | Spain's national contact center agreement, 2026 salary table: level 1 €41,801.45 a year to level 10 €17,139.58 (`data/source/convenio_contact_center.csv`) | Resolución de 23 de febrero de 2026, BOE of 6 March 2026, BOE-A-2026-5300 | Primary |
| P36 | Job titles by level, and the annual amounts paid in 14 payments | Several summaries of the III Convenio; the agreement's own text (BOE-A-2023-13741) could not be opened | Sources agree |
| P37 | Senior management contracts (Real Decreto 1382/1985) are outside the contact center agreement | One summary of the III Convenio; the same clause read in the II Convenio | Secondary |
| P38 | CCNL Dirigenti Terziario, renewal of 5 November 2025: minimum €4,660 a month from January 2026, €4,920 from 2027, €5,140 from 2028; rises of €320, €260 and €220 on actual pay, not absorbable from an existing individual premium | Manageritalia, text of the renewal (a draft agreement at signature) | Primary |
| P39 | The executives' agreement pays 14 times a year | leggeinchiaro.it | Secondary |
| P40 | Employer payments for each executive: Mario Negri 12.86% + 2.52% of €59,224.54; Antonio Pastore €4,856.45; Fasdac 5.29% of €45,940; CFMT €308; welfare credit of at least €1,500 a year for 2026 to 2028 | The renewal text and Manageritalia's contribution tables; Fasdac's share for retired executives left out, a cost but not the executive's benefit | Sources agree |
| P41 | Fondo EST €13 a month, QuAS €390 a year for Quadri, Fon.Te 1.55% of pay, employer share | leggeinchiaro.it | Secondary |
| P42 | Italy's transposition, D.Lgs. 96/2026: executives are covered (art. 2); pay includes variable pay and benefits in kind (art. 3); a job offer gives the initial pay or range and the relevant provisions of the collective agreement applied (art. 5) | Text of the decree as published on pay-transparency.it, not the Gazzetta Ufficiale | Secondary |
| P43 | Spain's transposition, Real Decreto-ley 39/2026: job offers state the initial pay and the collective agreement (Ley 3/2023, art. 5 g). Whether a range is enough is read differently | Summaries by Cuatrecasas, ECIJA and Miñana; the BOE text could not be opened | Sources agree |

## Policy assumptions

| # | Assumption | Value | Status |
|---|---|---|---|
| P13 | Positioning of the midpoint against the large-employer market | 100% in every country | Illustrative |
| P14 | Range spread by grade | 30% (A–C), 40% (D–E), 50% (F), 60% (G) | Illustrative |
| P15 | Minimum progression between midpoints | 8% | Illustrative |
| P16 | Grades used to set the country level | A–E | Judgement |
| P17 | Update from 2025 to mid-2026 | half a year at the 2025 labour cost growth | Illustrative |
| P18 | Rounding of advertised ranges; Poland advertises monthly pay | €500 / PLN 1,000 a year, PLN 100 a month | Illustrative |
| P19 | Employees, salaries, current bands and job evaluation scores | synthetic, from hr-people-analytics and the kit | Illustrative |
| P26 | Merit budget for the January 2027 review | 2.5% Italy, 5.0% Poland, 3.0% Germany and Spain, as in workforce-cost-model (config.py at 31bfcd6) | Illustrative |
| P27 | Employer on-costs per euro of pay, below the contribution ceilings | workforce-cost-model's loaded factor and its register; an upper bound above the ceilings | As there: statutory rates sourced, company-specific ones (Italy's other INPS and INAIL, accident insurance, U2) illustrative |
| P28 | Merit matrix by performance rating and position in the range; zones at compa-ratio 0.90 and 1.10 | `config.MERIT_MATRIX` | Illustrative |
| P29 | Catch-up to the minimum: half the gap at the first review, the rest at the second | `config.CATCH_UP` | Illustrative |
| P30 | A gap of 5% or more in a category triggers a joint pay assessment unless justified; categories with fewer than five women or men are not reported | Art. 9(1)(g), 10(1); the kit's register and its suppression rule | Primary, via the kit |
| P31 | Robustness ranges: spread ±10 points, positioning ±5%, premium from none to the highest published ratio, progression 5% or 11%, update none to one year, zloty ±5%, merit budget ×0.5 or ×1.5, first catch-up 25% or 100% | `src/robustness.py` | Illustrative |
| P44 | Target bonus 5%, 8%, 12% and 20% at grades D to G; commission 15% of base at target, Sales only; car allowance €4,200 to €7,200 at grades F and G | the kit's rules for the same people, `config.BONUS_TARGET` and following | Illustrative |
| P45 | Bonus, commission and allowances of each employee | the kit's payroll extract at commit 3e37237, synthetic, pinned by checksum | Illustrative |
| P46 | Meals: €10 a day in Italy and €11 in Spain, the amounts exempt from tax for electronic vouchers, over 220 days; €50 a month in Germany, the exempt limit for benefits in kind | Several summaries for Italy, one for Spain, general knowledge for Germany; that the company pays them is assumed | Illustrative |
| P47 | Health cover €500 a year in Spain and PLN 1,200 in Poland; pension 1.5% in Poland (PPK) and 2% in Germany | `config.BENEFITS` | Illustrative |
| P48 | The minimum of a range is tested on base pay, not on base pay plus commission | report, section 7, gives both | Judgement |
