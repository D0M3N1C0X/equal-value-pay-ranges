# Playbook: from this model to new ranges in about 90 days

For the reward team of an employer with operations in more than one EU country, at the point where the Pay
Transparency Directive turns family-based bands into a liability. The model here runs on a synthetic company and
public market data; this is how to replace each of its judgements with your own, decide, and tell people. Forms for
each step are in [templates/](../templates/).

## Who

| Role | Owns |
|---|---|
| Head of reward | The decision; signs the range policy and the decision record |
| Reward or people analyst | Data pull, the model run, the reconciliation, the gaps by grade |
| HR business partners | The conversations with managers and with people above the maximum |
| Labour lawyer, per country | The classification under each collective agreement in Italy and Spain, works council rights in Germany |
| Finance partner | Merit budget, catch-up pace, employer cost |
| Works council or employee representatives | Information and consultation where national law requires it; Article 9 says they take part in the joint pay assessment |

## Days 1–20: replace the assumptions with your own data

1. **Job evaluation.** Score every role on skills, effort, responsibility and working conditions (Article 4(4)),
   with the criteria written down before scoring and a second scorer for a sample. The kit's tool exports the role
   grid this model reads.
2. **Market data.** Match your jobs to a salary survey by job and level. Eurostat sets a country's level by
   occupation; the large-employer premium moves the cost more than any other assumption (report, section 10), so it
   is the first number to replace.
3. **Payroll extract.** Base pay, FTE, role, gender, performance rating, country, on one date. Add bonus,
   commission, allowances and benefits for the year and the agreement level: the total pay gap needs them. The range builder
   reads it in the browser; nothing leaves the computer.
4. **Legal floors.** Have the labour lawyer confirm the CCNL level of each Italian role (`data/ccnl_map.csv` is a
   starting point, not an opinion) and Spanish role (`data/convenio_map.csv`), replace the agreement if yours is
   another, and check the executives' own agreement for contractual rises.

Send the [data request](../templates/data-request.md) on day 1: it lists all four.

## Days 21–45: model, test, decide

- Run the model on your data. Check the Reconciliation sheet reads "All checks match" before anyone reads a number.
- Read four things, in this order: who is below the minimum and what it costs; who is above the maximum; the women's
  gap by grade today, at the minimum and after two reviews; the roles whose range starts below a legal floor.
- Move the yellow cells in the workbook (spread, positioning, merit budget, catch-up pace) until the plan fits the
  budget. Keep the scenarios you rejected: the decision record asks for them.
- Decide whether the minimum counts the target commission, and whether the commission itself has a documented reason.
- Decide Poland's positioning (or any country's) on purpose, with the cost of each option side by side.
- Fill in the [decision record](../templates/decision-record.md) and have it signed.

## Days 46–75: write it down and tell people

- Publish the [range policy](../templates/range-policy.md): grades, ranges, how a range moves, how pay moves in it,
  the merit matrix. Article 6 asks for the criteria for pay and progression to be easily accessible to workers.
- Write to everyone above the new maximum with the [letter](../templates/letter-above-maximum.md): their pay is
  protected, what changes for their increases, and when the range is expected to catch up.
- Brief managers before the letters land. The most common question is "why does my team's range look lower than
  the family band": the answer is the grade, and the evaluation behind it.
- Inform or consult employee representatives where national law requires it, before publishing.

## Days 76–90: adverts and the first review

- Switch every vacancy to the [advert wording](../templates/advert-wording.md), in the local language, with the
  range from the Job ads sheet. Remove pay-history questions from forms and interview guides (Article 5(2)).
- Run the first review on the matrix; lift everyone below the minimum by the agreed share of the gap.
- Re-run the model after the review on the new payroll: below the minimum should fall to the plan's figure, and the
  gaps by grade should move the way the plan says. If they do not, find out why before the second review.

## What to watch after go-live

| Signal | Where | Act when |
|---|---|---|
| People below the minimum | Summary, Implementation | any after the second review |
| Women's gap by grade | Equal value | 5% or more, either way: joint pay assessment unless an objective reason explains it |
| Range starts below a legal floor | Legal floors | any role, at every CCNL tranche or minimum-wage change |
| Merit spend against budget | Implementation | the scale moves far from 1: the matrix no longer fits the population |
| Offers outside the advertised range | your ATS | any: either the range or the offer is wrong |
