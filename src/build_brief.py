"""
The one-page brief for the head of reward: deliverables/brief.html.

One decision on the table: adopt one pay structure by grade and country, and implement it over two pay reviews. The
page gives what is wrong with today's bands, what the new structure costs and for whom, what it does to the gender
gap, the legal floors it has to clear, and what the data cannot answer. Built for A4 and one page:
tools/render_brief.py renders the PDF and refuses to write it if it runs longer.

Every figure comes from the report's own facts (build_report.facts, plan_facts) and the robustness runs, so the brief
cannot disagree with the report. run_all.py writes it after the report.
"""
from __future__ import annotations

import html

import pandas as pd

import config as C
from build_report import COUNTRY, k, m, pct, plan_facts, signed, total_facts

OUT = C.DELIVERABLES / "brief.html"
SITE_URL = "https://d0m3n1c0x.github.io/equal-value-pay-ranges/"


def build(o: dict, f: dict, rob: pd.DataFrame) -> str:
    q, z = plan_facts(o), total_facts(o)
    s, ps = f["s"], q["ps"]
    names = C.ENTITIES
    base = rob.iloc[0]
    prem = rob[rob["driver"] == "Large-employer premium"].set_index("setting")["to_min"]
    fp = f["fp"]
    cost_rows = []
    for c in names:
        g = ps[ps["country"] == c]
        cost_rows.append(
            f"<tr><td>{html.escape(names[c])}</td><td>{int(s.loc[c, 'below']):,}</td>"
            f"<td>{int(s.loc[c, 'above']):,}</td><td>{m(g['catch_up'].sum(), 2)}</td>"
            f"<td>{m((g['merit'] + g['lump_sums']).sum(), 2)}</td><td>{m(g['total_loaded'].sum(), 2)}</td></tr>")
    g = q["g"]
    gap_rows = []
    for t in g[g["flag_before"] | g["flag_plan"]].itertuples():
        gap_rows.append(f"<tr><td>{html.escape(names[t.country].split(' · ')[1])} · {t.grade}</td>"
                        f"<td>{signed(t.gap_before)}</td><td>{signed(t.gap_after)}</td>"
                        f"<td>{'<b>' if t.flag_plan else ''}{signed(t.gap_plan)}{'</b>' if t.flag_plan else ''}</td></tr>")
    short = q["ccnl_short_latest"]
    low = s["ratio"].idxmin()
    tight = q["statutory"]["headroom"].min()
    ads = o["ads"].set_index(["role", "country"])

    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Equal-value pay ranges: one-page brief</title>
<style>
@page {{ size: A4; margin: 10mm 12mm; }}
:root {{ --ink:#1d1d1f; --soft:#424245; --muted:#6e6e73; --line:#d2d2d7; --wash:#f5f5f7; --accent:#0066cc;
  --flag:#c4000f; --flagwash:#fdeceb; }}
* {{ box-sizing: border-box; }}
html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ margin: 0 auto; max-width: 186mm; color: var(--ink); background: #fff;
  font: 8.8pt/1.34 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; }}
header {{ display: flex; justify-content: space-between; align-items: baseline; border-bottom: 2px solid var(--ink);
  padding-bottom: 2mm; margin-bottom: 3mm; }}
h1 {{ font-size: 15.5pt; margin: 0; letter-spacing: -.01em; }}
.meta {{ color: var(--muted); font-size: 8pt; text-align: right; }}
.kpis {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 2mm; margin-bottom: 2.4mm; }}
.kpi {{ background: var(--wash); border-radius: 2mm; padding: 2mm 2.5mm; }}
.kpi b {{ display: block; font-size: 13pt; letter-spacing: -.01em; }}
.kpi span {{ color: var(--soft); font-size: 7.6pt; }}
h2 {{ font-size: 10.5pt; margin: 2.4mm 0 1mm; display: flex; gap: 2mm; align-items: baseline; }}
h2 .no {{ background: var(--ink); color: #fff; border-radius: 50%; width: 5mm; height: 5mm; font-size: 8pt;
  display: inline-flex; align-items: center; justify-content: center; flex: none; }}
p {{ margin: 0 0 1.4mm; }}
.do {{ border-left: 3px solid var(--accent); padding-left: 2.5mm; margin-top: 2mm; }}
.do ol {{ margin: .6mm 0 0; padding-left: 4.5mm; }}
.flag {{ background: var(--flagwash); border-left: 3px solid var(--flag); padding: 1.6mm 2.5mm; border-radius: 0 2mm 2mm 0; margin-top: 2mm; }}
.cols {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; }}
table {{ border-collapse: collapse; width: 100%; font-size: 8pt; margin: .8mm 0 1.4mm; }}
th, td {{ padding: .45mm 1.2mm; border-bottom: 1px solid var(--line); text-align: right; white-space: nowrap; }}
th:first-child, td:first-child {{ text-align: left; }}
th {{ color: var(--muted); font-weight: 600; font-size: 7.3pt; white-space: normal; vertical-align: bottom; }}
.cant {{ background: var(--wash); border-radius: 2mm; padding: 1.6mm 3mm; margin-top: 2mm; }}
.cant ul {{ margin: .6mm 0 0; padding-left: 4mm; }}
footer {{ margin-top: 2.6mm; padding-top: 1.6mm; border-top: 1px solid var(--line); color: var(--muted); font-size: 7.2pt; }}
a {{ color: var(--accent); text-decoration: none; }}
i {{ font-style: normal; color: var(--soft); }}
</style>
</head>
<body>
<main>
<header>
  <h1>Pay the job, not the family</h1>
  <div class="meta">{f["headcount"]:,} employees in {len(names)} countries · 30 June 2026<br>For the head of reward</div>
</header>

<div class="kpis">
  <div class="kpi"><b>{pct(fp.max() - 1)}</b><span>widest gap between band midpoints inside one grade of equal value</span></div>
  <div class="kpi"><b>{m(f["to_min"], 2)}</b><span>a year to bring {f["below"]:,} people to the new minimum, {pct(f["to_min_women"] / f["to_min"])} for women</span></div>
  <div class="kpi"><b>{q["flag_before"]} → {q["flag_plan"]}</b><span>grades with a gender gap of {pct(C.JPA_THRESHOLD)}+ either way, today and after two reviews</span></div>
  <div class="kpi"><b>{m(q["catch_up"], 2)}</b><span>catch-up over two reviews, on top of the merit budget</span></div>
  <div class="kpi"><b>{len(q["ccnl_short"])}</b><span>Italian roles whose range starts below the CCNL minimum ({len(short)} in 2027)</span></div>
</div>

<div class="cols">
<section>
  <h2><span class="no">1</span>Today the bands pay the family</h2>
  <p>At the same level Tech's midpoint is {pct(fp["D"] - 1)} above Customer Service's, and the families paid least
  employ the most women. One scale is stretched over four markets: payroll runs
  {signed(s.loc["PL", "ratio"] - 1)} against large employers in Poland and {signed(s.loc[low, "ratio"] - 1)} in
  {COUNTRY[low]}.</p>
  <h2><span class="no">2</span>The proposal</h2>
  <p>Seven grades from the job evaluation (skills, effort, responsibility, working conditions), one range per grade
  and country, the midpoint priced on Eurostat earnings for the same occupations. Every role gets a range to
  advertise, in the local form: <i>{html.escape(ads.loc[("Customer Service L1", "IT"), "text_local"])}</i>;
  <i>{html.escape(ads.loc[("Customer Service L1", "PL"), "text_local"])}</i>.</p>
  <table>
  <thead><tr><th>Two reviews, Jan 2027 and 2028</th><th>Below min. today</th><th>Above max. today</th><th>Catch-up</th><th>Merit budget</th><th>All, with on-costs</th></tr></thead>
  <tbody>
{chr(10).join(cost_rows)}
  </tbody>
  </table>
  <p>Merit follows a published matrix (performance × position in the range), within each country's budget; pay
  above the maximum is protected and takes merit as a lump sum. By the second review nobody is below the minimum.</p>
  <h2><span class="no">3</span>Total pay</h2>
  <p>Bonus, commission, allowances and benefits add {pct(z["on_top"])} to base pay. In total pay {z["flag_total"]} grades
  are at {pct(C.JPA_THRESHOLD)} or more, against {z["flag_base"]} in base pay. In Sales {z["below_base"]} people are below
  the minimum on base pay and {z["below_with"]} once the target commission counts.</p>
</section>
<section>
  <h2><span class="no">4</span>The gender gap: the minimum is not enough</h2>
  <p>Most of the gap inside a grade is role mix: women in the roles today's bands pay least, now in the range but
  low in it. Lifting everyone to the minimum leaves {q["flag_after"]} grades at {pct(C.JPA_THRESHOLD)} or more;
  merit that favours pay low in the range leaves {q["flag_plan"]}.</p>
  <table>
  <thead><tr><th>Grade</th><th>Today</th><th>At the minimum</th><th>After two reviews</th></tr></thead>
  <tbody>
{chr(10).join(gap_rows)}
  </tbody>
  </table>
  <h2><span class="no">5</span>Legal floors</h2>
  <p>Every range clears the 2026 minimum wage by {pct(tight)} or more, and Spain's contact center agreement by
  {pct(z["es_low"]["headroom"])}. In Italy the floor is the CCNL Terziario: {", ".join(html.escape(r) for r in short["role"])} start below their level's minimum by
  February 2027, so their pay and advertised range start at the CCNL. {q["ccnl_below"]} salaries are below it today. The {z["ex_n"]}
  executives' own agreement raises pay by {k(z["ex"].iloc[1]["cost"])} in 2027, more than their merit budget.</p>
</section>
</div>

<div class="do"><b>Decide:</b>
<ol>
<li>Adopt one structure by grade; keep a family premium only with a documented, gender-neutral market reason.</li>
<li>Close the gap to the minimum over two reviews, half at the first; publish the merit matrix (Article 6).</li>
<li>Set Poland's positioning on purpose, start every Italian role at its CCNL minimum, and write down whether the Sales minimum counts commission.</li>
<li>Run a joint pay assessment for the {q["flag_plan"]} grades still at {pct(C.JPA_THRESHOLD)}+, unless an objective reason explains them.</li>
</ol></div>

<div class="flag"><b>The number to check first.</b> The large-employer premium sets every country's market level:
with none, the new minimum costs {m(prem["low"], 1)} a year; at the highest Eurostat publishes, {m(prem["high"], 1)}
(as set: {m(base["to_min"], 2)}). Replace it with a salary survey before anyone's pay changes.</div>

<div class="cant"><b>What the data cannot say</b>
<ul>
<li>Market rates by job and level: Eurostat prices occupations, and means sit above medians.</li>
<li>What the benefits are worth: the payroll holds none, so total pay uses an illustrative plan.</li>
<li>Whether each role's level in the Italian and Spanish agreements holds: a labour lawyer should confirm it.</li>
</ul></div>

<footer>Synthetic employees, real Eurostat market data; not legal or pay advice. Report, workbook, range builder and
range finder: <a href="{SITE_URL}">{SITE_URL.removeprefix("https://")}</a> · github.com/D0M3N1C0X/equal-value-pay-ranges</footer>
</main>
</body>
</html>
"""
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(page, encoding="utf-8")
    return page
