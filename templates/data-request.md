# Data request: equal-value pay ranges

**From:** reward team · **To:** HRIS, payroll, legal · **Needed by:** day 20 · **Reference date:** ______

Each item says what it is for, so the owner can tell what matters if the request cannot be met in full.

## 1. Payroll and HRIS extract, one row per employee on the reference date

| Field | Why |
|---|---|
| Employee ID (pseudonymised) | Join, never names |
| Country and legal entity | Ranges are set per country |
| Job title and job code, family, level | Maps the person to a role and its grade |
| Gender as recorded in the HRIS | The gap by grade (Article 9). Report cells under five people are suppressed |
| Annual base pay, full-time equivalent, currency | What the ranges govern |
| FTE or contractual weekly hours | Costs are scaled to the FTE |
| Performance rating, last cycle | Drives the merit matrix; also tested by gender before use |
| Current band or grade, if any | To show what changes |
| Collective agreement and level (Italy, Spain) | Legal floors |

## 2. Job evaluation

Scores for every role on skills, effort, responsibility and working conditions, the scoring guide, and who scored.
If there is none, the kit's tool produces the role grid.

## 3. Market data

The salary survey the company subscribes to, by job and level and country, with its effective date and the
population it covers (company size, sector). If none: say so, and the model runs on Eurostat with the premium flagged.

## 4. Legal

- Italy: the CCNL each entity applies and, for each role, the level a labour lawyer would classify it at.
- Spain: the convenio colectivo and its minimum by professional group.
- Germany: whether a works council exists and its rights on pay structures (§ 87 BetrVG).
- Every country: the status of transposition of Directive (EU) 2023/970 on the reference date.

**Owner of the request:** ______ · **Date sent:** ______
