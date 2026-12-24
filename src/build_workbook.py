"""
Builds deliverables/equal_value_pay_ranges.xlsx: the pay-range model a reward team would use.

Every number is a live formula over the input sheets: change a factor weight, a spread, a
positioning or an Eurostat figure and the grades, the ranges, every employee's position and the
job-advertisement ranges recalculate. The Reconciliation sheet holds the pandas results and checks
each one against its formula.

Conventions as in pay-transparency-readiness-kit: blue text = input, black = formula, green =
link to another sheet, yellow fill = key assumption, Arial throughout, no dynamic arrays.
"""
import math
from datetime import datetime
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter as col
from openpyxl.worksheet.hyperlink import Hyperlink

import config as C
import model
from deterministic import normalise

OUTPUT = C.DELIVERABLES / "equal_value_pay_ranges.xlsx"
REPO = "https://github.com/D0M3N1C0X/equal-value-pay-ranges"

FONT = "Arial"
BLUE, GREEN, INK, MUTED, WHITE = "0000FF", "008000", "1B2430", "5F6B7A", "FFFFFF"
HEADER_FILL = PatternFill("solid", fgColor="1F3A5F")
YELLOW = PatternFill("solid", fgColor="FFFF00")
PCT, PCT1, COUNT, RATIO, NUM = "0.00%", "0.0%", "#,##0", "0.000", "0.0000"
EUR = '"€"#,##0;-"€"#,##0;"-"'
LOCAL = '#,##0;-#,##0;"-"'


def font(color=INK, bold=False, italic=False, size=10):
    return Font(name=FONT, color=color, bold=bold, italic=italic, size=size)


def put(ws, ref, value, *, color=INK, bold=False, italic=False, size=10, fmt=None, fill=None, wrap=False):
    cell = ws[ref]
    cell.value = value
    cell.font = font(color, bold, italic, size)
    if fmt:
        cell.number_format = fmt
    if fill:
        cell.fill = fill
    if wrap:
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    return cell


def header(ws, row, labels, start=1, height=30):
    for i, label in enumerate(labels):
        c = ws.cell(row=row, column=start + i, value=label)
        c.font = font(WHITE, bold=True)
        c.fill = HEADER_FILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = height


def title(ws, text, subtitle=None):
    put(ws, "A1", text, bold=True, size=14)
    if subtitle:
        put(ws, "A2", subtitle, color=MUTED, italic=True)


def widths(ws, spec):
    for k, v in spec.items():
        ws.column_dimensions[k].width = v


def plain(x):
    if x is None:
        return None
    if hasattr(x, "item"):
        x = x.item()
    if isinstance(x, float) and math.isnan(x):
        return None
    return x


def rng(sheet, letter, first, last):
    return f"'{sheet}'!${letter}${first}:${letter}${last}"


class Model:
    def __init__(self, out: dict):
        self.o = out
        self.wb = Workbook()
        self.refs = {}
        self.checks = []
        self.countries = list(C.ENTITIES)
        self.grades = [g for _, g in C.GRADES]

    def check(self, area, item, value, ref):
        self.checks.append((area, item, plain(value), ref))

    def build(self, path: Path):
        wb = self.wb
        names = ["Cover", "Summary", "Equal value", "Implementation", "Total pay", "Package",
                 "Executives", "Structure", "Job ads", "Legal floors", "Employees", "Roles", "Current bands", "Market", "Settings",
                 "Reconciliation"]
        wb.active.title = names[0]
        for n in names[1:]:
            wb.create_sheet(n)
        self.settings(wb["Settings"])
        self.market(wb["Market"])
        self.roles(wb["Roles"])
        self.current_bands(wb["Current bands"])
        self.structure_index(wb["Structure"])
        self.floors_tables(wb["Legal floors"])
        self.employees(wb["Employees"])
        self.floors_people(wb["Legal floors"])
        self.implementation(wb["Implementation"])
        self.equal_value(wb["Equal value"])
        self.structure_ranges(wb["Structure"])
        self.total_pay(wb["Total pay"])
        self.package(wb["Package"])
        self.executives(wb["Executives"])
        self.summary(wb["Summary"])
        self.job_ads(wb["Job ads"])
        self.reconciliation(wb["Reconciliation"])
        self.cover(wb["Cover"], names)
        for ws in wb.worksheets:
            ws.sheet_view.showGridLines = False
            ws.page_setup.orientation = "landscape"
            ws.page_setup.fitToWidth = 1
            ws.page_setup.fitToHeight = 0
            ws.sheet_properties.pageSetUpPr.fitToPage = True
        wb.calculation.fullCalcOnLoad = True
        stamp = datetime(2026, 1, 1)
        wb.properties.creator = "Domenico Perroni"
        wb.properties.title = "Equal-Value Pay Ranges"
        wb.properties.created = wb.properties.modified = stamp
        path.parent.mkdir(parents=True, exist_ok=True)
        wb.save(path)
        normalise(path)

    # ---- Settings ------------------------------------------------------------------------------
    def settings(self, ws):
        title(ws, "Settings", "Every assumption. Blue cells are inputs; yellow ones move the results most.")
        widths(ws, {"A": 3, "B": 34, "C": 14, "D": 14, "E": 14, "F": 14, "G": 14, "H": 14, "I": 70})
        R = self.refs
        put(ws, "B4", "Job evaluation: factor weights (Article 4(4) criteria)", bold=True, size=11)
        header(ws, 5, ["Factor", "Weight"], start=2, height=18)
        for i, f in enumerate(C.FACTORS, start=6):
            put(ws, f"B{i}", f.replace("_", " ").capitalize())
            put(ws, f"C{i}", C.FACTOR_WEIGHTS[f], color=BLUE)
            R[f"w_{f}"] = f"Settings!$C${i}"
        put(ws, "I6", "From pay-transparency-readiness-kit: whole-number weights summing to 100, so points are exact.",
            color=MUTED, italic=True)

        put(ws, "B11", "Grades: categories of equal value, and the range policy", bold=True, size=11)
        header(ws, 12, ["Grade", "Lowest points", "Range spread", "Sets the country level (1 = yes)"], start=2, height=30)
        first = 13
        for i, (floor, g) in enumerate(C.GRADES, start=first):
            put(ws, f"B{i}", g, color=BLUE)
            put(ws, f"C{i}", floor, color=BLUE)
            put(ws, f"D{i}", C.SPREAD[g], color=BLUE, fmt=PCT1, fill=YELLOW)
            put(ws, f"E{i}", int(g in C.LEVEL_GRADES), color=BLUE)
        last = first + len(C.GRADES) - 1
        R["grades"], R["floors"] = f"Settings!$B${first}:$B${last}", f"Settings!$C${first}:$C${last}"
        R["spreads"], R["level_flags"] = f"Settings!$D${first}:$D${last}", f"Settings!$E${first}:$E${last}"
        put(ws, f"I{first}", "Spread = maximum / minimum - 1. Grades A-E set the country level: ISCO group 1 "
                              "averages every manager, so it is a poor yardstick for F and G.", color=MUTED, italic=True)
        r = last + 2
        put(ws, f"B{r}", "Reference grade (index = 1)")
        put(ws, f"C{r}", C.REFERENCE_GRADE, color=BLUE)
        R["ref_grade"] = f"Settings!$C${r}"
        r += 1
        put(ws, f"B{r}", "Minimum progression between midpoints")
        put(ws, f"C{r}", C.MIN_PROGRESSION, color=BLUE, fmt=PCT1, fill=YELLOW)
        put(ws, f"I{r}", "Grades cut across job levels, so the current bands can leave two adjacent grades almost "
                         "level; each midpoint is kept at least this far above the one below.", color=MUTED, italic=True)
        R["min_prog"] = f"Settings!$C${r}"

        r += 2
        put(ws, f"B{r}", "Market and currency", bold=True, size=11)
        r += 1
        put(ws, f"B{r}", "EUR/PLN")
        put(ws, f"C{r}", C.EUR_PLN, color=BLUE, fmt="0.0000")
        put(ws, f"I{r}", "ECB euro reference rate, monthly average June 2026.", color=MUTED, italic=True)
        R["eur_pln"] = f"Settings!$C${r}"
        r += 1
        put(ws, f"B{r}", "Update from 2025 to mid-2026, years")
        put(ws, f"C{r}", C.UPDATE_YEARS, color=BLUE, fmt="0.0", fill=YELLOW)
        put(ws, f"I{r}", "Half a year at each country's 2024-2025 labour cost growth. Illustrative.", color=MUTED,
            italic=True)
        R["update"] = f"Settings!$C${r}"
        r += 1
        put(ws, f"B{r}", "Gap that triggers a joint pay assessment")
        put(ws, f"C{r}", C.JPA_THRESHOLD, color=BLUE, fmt=PCT1)
        put(ws, f"I{r}", "Article 10(1): a gap of 5% or more in a category of workers, not justified on objective, "
                         "gender-neutral criteria.", color=MUTED, italic=True)
        R["jpa"] = f"Settings!$C${r}"
        r += 1
        put(ws, f"B{r}", "Fewest women or men to report a category")
        put(ws, f"C{r}", C.MIN_CELL, color=BLUE, fmt=COUNT)
        put(ws, f"I{r}", "Smaller categories are not reported, so no one's pay can be inferred.", color=MUTED, italic=True)
        R["min_cell"] = f"Settings!$C${r}"
        r += 1
        put(ws, f"B{r}", "Monthly ad rounding step")
        put(ws, f"C{r}", C.AD_MONTHLY_STEP, color=BLUE, fmt=COUNT)
        R["month_step"] = f"Settings!$C${r}"

        r += 2
        put(ws, f"B{r}", "Countries: pay policy and job advertisements", bold=True, size=11)
        r += 1
        header(ws, r, ["Country", "Entity", "Currency", "Currency per euro", "Positioning vs market",
                       "Ad shows pay per", "Annual ad rounding"], start=2, height=30)
        r += 1
        first = r
        for c in self.countries:
            cur = C.CURRENCY[c]
            put(ws, f"B{r}", c, color=BLUE)
            put(ws, f"C{r}", C.ENTITIES[c], color=BLUE)
            put(ws, f"D{r}", cur, color=BLUE)
            put(ws, f"E{r}", f"={R['eur_pln'].split('!')[1]}" if cur == "PLN" else 1, color=INK if cur == "PLN" else BLUE,
                fmt="0.0000")
            put(ws, f"F{r}", C.POSITIONING[c], color=BLUE, fmt=PCT1, fill=YELLOW)
            put(ws, f"G{r}", C.AD_PERIOD[c], color=BLUE)
            put(ws, f"H{r}", C.AD_STEP[cur], color=BLUE, fmt=COUNT)
            r += 1
        last = r - 1
        for key, letter in (("c_codes", "B"), ("c_cur", "D"), ("c_fx", "E"), ("c_pos", "F"), ("c_period", "G"),
                            ("c_step", "H")):
            R[key] = f"Settings!${letter}${first}:${letter}${last}"
        put(ws, f"I{first}", "Positioning 100% = the midpoint pays what large employers pay on average for the same "
                              "occupations. Poland advertises monthly gross pay, the others annual.", color=MUTED,
            italic=True)

        r += 1
        put(ws, f"B{r}", "Job advertisements in the local language", bold=True, size=11)
        r += 1
        header(ws, r, ["Country", "Language", "Before the range", "Thousands separator", "After the range"], start=2,
               height=30)
        r += 1
        first = r
        for c in self.countries:
            rule = C.AD_LOCAL[c]
            put(ws, f"B{r}", c, color=BLUE)
            put(ws, f"C{r}", rule["lang"], color=BLUE)
            put(ws, f"D{r}", rule["prefix"], color=BLUE)
            put(ws, f"E{r}", rule["sep"], color=BLUE)
            put(ws, f"F{r}", rule["suffix"], color=BLUE)
            r += 1
        last = r - 1
        for key, letter in (("l_codes", "B"), ("l_pre", "D"), ("l_sep", "E"), ("l_suf", "F")):
            R[key] = f"Settings!${letter}${first}:${letter}${last}"
        put(ws, f"I{first}", "The range as each job market writes it: Italy quotes the RAL, Poland monthly gross with a "
                              "space between thousands. The wording names the period: change it with the period above.",
            color=MUTED, italic=True)

        r += 1
        put(ws, f"B{r}", "Implementation: two pay reviews", bold=True, size=11)
        r += 1
        header(ws, r, ["Country", "Merit budget, share of payroll", "Employer on-costs per euro"], start=2, height=30)
        r += 1
        first = r
        for c in self.countries:
            put(ws, f"B{r}", c, color=BLUE)
            put(ws, f"C{r}", C.MERIT_BUDGET[c], color=BLUE, fmt=PCT1, fill=YELLOW)
            put(ws, f"D{r}", C.ON_COST[c], color=BLUE, fmt=PCT1)
            r += 1
        last = r - 1
        R["i_codes"], R["i_budget"], R["i_oncost"] = (f"Settings!$B${first}:$B${last}", f"Settings!$C${first}:$C${last}",
                                                      f"Settings!$D${first}:$D${last}")
        put(ws, f"I{first}", f"Merit budgets as workforce-cost-model plans January 2027 (config.py at {C.WCM_COMMIT}); "
                              "on-costs are its loaded factor below the contribution ceilings, an upper bound.",
            color=MUTED, italic=True)
        r += 1
        header(ws, r, ["Review", "Share of the gap to the minimum closed"], start=2, height=30)
        r += 1
        R["i_share"] = []
        for review, share in zip(C.REVIEWS, C.CATCH_UP):
            put(ws, f"B{r}", review, color=BLUE)
            put(ws, f"C{r}", share, color=BLUE, fmt=PCT1, fill=YELLOW)
            R["i_share"].append(f"Settings!$C${r}")
            r += 1
        put(ws, f"B{r}", "Compa-ratio below which a salary is low in the range")
        put(ws, f"C{r}", C.ZONE_LOW, color=BLUE, fmt="0.00")
        R["i_low"] = f"Settings!$C${r}"
        r += 1
        put(ws, f"B{r}", "Compa-ratio above which it is high")
        put(ws, f"C{r}", C.ZONE_HIGH, color=BLUE, fmt="0.00")
        R["i_high"] = f"Settings!$C${r}"
        r += 2
        header(ws, r, ["Performance rating", "Low in the range", "Middle", "High"], start=2, height=30)
        r += 1
        first = r
        for rating in sorted(C.MERIT_MATRIX, reverse=True):
            put(ws, f"B{r}", rating, color=BLUE)
            for j, v in enumerate(C.MERIT_MATRIX[rating]):
                put(ws, f"{col(3 + j)}{r}", v, color=BLUE, fmt="0.0")
            r += 1
        last = r - 1
        R["i_ratings"], R["i_matrix"] = f"Settings!$B${first}:$B${last}", f"Settings!$C${first}:$E${last}"
        put(ws, f"I{first}", "Merit multiplier: the matrix decides who gets more of the budget; a country scale makes "
                              "the spend equal the budget exactly.", color=MUTED, italic=True)
        self.settings_total_pay(ws, last + 2)

    def settings_total_pay(self, ws, r):
        """The company's bonus, commission and car rules, the illustrative benefits, the adverts' wording for them."""
        R = self.refs
        put(ws, f"B{r}", "Total pay: what sits on top of the ranges", bold=True, size=11)
        header(ws, r + 1, ["Grade", "Target bonus", "Car allowance (1 = yes)"], start=2, height=30)
        r += 2
        first = r
        for g in self.grades:
            put(ws, f"B{r}", g, color=BLUE)
            put(ws, f"C{r}", C.BONUS_TARGET[g], color=BLUE, fmt=PCT1, fill=YELLOW)
            put(ws, f"D{r}", int(g in C.CAR_GRADES), color=BLUE)
            r += 1
        R["t_grades"], R["t_bonus"], R["t_car"] = (f"Settings!${x}${first}:${x}${r - 1}" for x in "BCD")
        put(ws, f"I{first}", "The kit's rules for the same people: the target bonus goes by level, and L3 to L6 are grades "
                             "D to G in every family.", color=MUTED, italic=True)
        put(ws, f"B{r}", f"{C.COMMISSION_FAMILY} commission at target, share of base")
        put(ws, f"C{r}", C.COMMISSION_TARGET, color=BLUE, fmt=PCT1, fill=YELLOW)
        R["t_commission"] = f"Settings!$C${r}"
        r += 2
        header(ws, r, ["Country", "Extra monthly payments that are base pay", "Car allowance", "Meals", "Health",
                       "Pension, share of base"], start=2, height=44)
        r += 1
        first = r
        for c in self.countries:
            b = C.BENEFITS[c]
            put(ws, f"B{r}", c, color=BLUE)
            put(ws, f"C{r}", C.EXTRA_PAYMENTS[c], color=BLUE, fmt="0")
            put(ws, f"D{r}", C.CAR_ALLOWANCE[c], color=BLUE, fmt=EUR)
            put(ws, f"E{r}", b["meals"], color=BLUE, fmt=EUR, fill=YELLOW)
            put(ws, f"F{r}", b["health"], color=BLUE, fmt=EUR, fill=YELLOW)
            put(ws, f"G{r}", b["pension"], color=BLUE, fmt=PCT, fill=YELLOW)
            r += 1
        for key, x in (("b_codes", "B"), ("b_extra", "C"), ("b_car", "D"), ("b_meals", "E"), ("b_health", "F"),
                       ("b_pension", "G")):
            R[key] = f"Settings!${x}${first}:${x}${r - 1}"
        put(ws, f"I{first}", "Euro a year, full time. Eurostat counts 13th and 14th-month payments as bonuses; the ones "
                             "every salary includes go back into base pay (Market sheet).", color=MUTED, italic=True)
        put(ws, f"I{first + 1}", "The benefits are an illustrative plan: the payroll extract holds none.", color=MUTED,
            italic=True)
        put(ws, f"B{r}", "Health, Italian Quadri (QuAS)")
        put(ws, f"C{r}", C.QUADRI_HEALTH, color=BLUE, fmt=EUR)
        R["b_quadri"] = f"Settings!$C${r}"
        r += 2
        put(ws, f"B{r}", "Italian executives: employer payments into the agreement's funds", bold=True)
        r += 1
        first = r
        for name, v in C.EXECUTIVE_FUNDS.items():
            put(ws, f"B{r}", name)
            put(ws, f"C{r}", v, color=BLUE, fmt="#,##0.00")
            r += 1
        put(ws, f"B{r}", "Total", bold=True)
        put(ws, f"C{r}", f"=SUM(C{first}:C{r - 1})", fmt="#,##0.00", bold=True)
        R["b_funds"] = f"Settings!$C${r}"
        r += 2
        header(ws, r, ["Country", "Bonus", "Commission", "Car", "Agreement", "Executives"], start=2, height=20)
        r += 1
        first = r
        for c in self.countries:
            put(ws, f"B{r}", c, color=BLUE)
            for x, key in zip("CDEFG", ("bonus", "commission", "car", "agreement", "executive")):
                put(ws, f"{x}{r}", C.AD_PACKAGE[c][key] or None, color=BLUE)
            r += 1
        R["p_codes"] = f"Settings!$B${first}:$B${r - 1}"
        for x, key in zip("CDEFG", ("bonus", "commission", "car", "agreement", "executive")):
            R[f"p_{key}"] = f"Settings!${x}${first}:${x}${r - 1}"
        put(ws, f"I{first}", "What each advertisement adds after the range (Job ads): {p} a percentage, {n} an amount, "
                             "{l} the agreement's level.", color=MUTED, italic=True)

    def lookup(self, table, key_range, key):
        return f"INDEX({table},MATCH({key},{key_range},0))"

    # ---- Market ------------------------------------------------------------------------------------
    def market(self, ws):
        o, R = self.o, self.refs
        title(ws, "Market: Eurostat Structure of Earnings Survey 2022",
              "Mean annual gross earnings by occupation (ISCO-08 major group), enterprises with 10+ employees, "
              "NACE B-S excluding O, national currency. Blue figures are copied from the snapshots in data/raw/eurostat.")
        widths(ws, {"A": 16, "B": 10, "C": 10, **{col(k): 14 for k in range(4, 14)}})
        put(ws, "A4", "Labour cost index, wages and salaries (lc_lci_r2_a, 2020 = 100)", bold=True, size=11)
        header(ws, 5, ["Country", f"LCI {C.MARKET_YEAR}", f"LCI {C.INDEX_LATEST - 1}", f"LCI {C.INDEX_LATEST}",
                       "Growth, latest year", "Ageing factor"], height=30)
        lci = o["lci"]
        first = 6
        for i, c in enumerate(self.countries, start=first):
            put(ws, f"A{i}", c, color=BLUE)
            put(ws, f"B{i}", lci.loc[c, "lci_base"], color=BLUE, fmt="0.0")
            put(ws, f"C{i}", lci.loc[c, "lci_prev"], color=BLUE, fmt="0.0")
            put(ws, f"D{i}", lci.loc[c, "lci_latest"], color=BLUE, fmt="0.0")
            put(ws, f"E{i}", f"=D{i}/C{i}-1", fmt=PCT)
            put(ws, f"F{i}", f"=D{i}/B{i}*(D{i}/C{i})^{R['update']}", fmt=NUM)
            self.check("Market", f"{c} ageing factor", lci.loc[c, "aging"], f"Market!F{i}")
            self.check("Market", f"{c} labour cost growth", lci.loc[c, "growth"], f"Market!E{i}")
        last = first + len(self.countries) - 1
        R["lci_c"], R["lci_growth"], R["lci_aging"] = (f"Market!$A${first}:$A${last}", f"Market!$E${first}:$E${last}",
                                                       f"Market!$F${first}:$F${last}")

        r = last + 3
        put(ws, f"A{r}", "Large-employer premium: enterprises of 1,000+ (earn_ses22_32) against 10+ (earn_ses22_28)",
            bold=True, size=11)
        r += 1
        header(ws, r, ["Country", "Occupation", "Earnings, 10+", "Earnings, 1,000+", "Ratio"], height=30)
        r += 1
        first = r
        for t in o["premium_table"].itertuples(index=False):
            put(ws, f"A{r}", t.country, color=BLUE)
            put(ws, f"B{r}", t.isco08, color=BLUE)
            put(ws, f"C{r}", t.ern_10, color=BLUE, fmt=LOCAL)
            put(ws, f"D{r}", t.ern_1000, color=BLUE, fmt=LOCAL)
            put(ws, f"E{r}", f"=D{r}/C{r}", fmt=NUM)
            r += 1
        last = r - 1
        put(ws, f"A{r}", "Premium (median)", bold=True)
        put(ws, f"E{r}", f"=MEDIAN(E{first}:E{last})", fmt=NUM, bold=True)
        put(ws, f"F{r}", "Italy's 1,000+ figures are confidential, so one premium applies to all four.", color=MUTED,
            italic=True)
        R["premium"] = f"Market!$E${r}"
        self.check("Market", "Large-employer premium", o["premium"], f"Market!E{r}")

        r += 3
        put(ws, f"A{r}", "Market base pay by occupation, full time, per year", bold=True, size=11)
        r += 1
        header(ws, r, ["Key", "Country", "Occupation", "Earnings", "Annual bonuses", "Extra monthly payments",
                       "Base pay", "Ageing", "Premium", "Mid-2026, local", "Currency per euro", "Mid-2026, EUR",
                       "Total earnings, mid-2026, EUR"], height=44)
        r += 1
        first = r
        for t in o["market"].itertuples(index=False):
            put(ws, f"A{r}", f'=B{r}&"|"&C{r}')
            put(ws, f"B{r}", t.country, color=BLUE)
            put(ws, f"C{r}", t.isco08, color=BLUE)
            put(ws, f"D{r}", t.ern, color=BLUE, fmt=LOCAL)
            put(ws, f"E{r}", t.bns, color=BLUE, fmt=LOCAL)
            put(ws, f"F{r}", "=" + self.lookup(R["b_extra"], R["b_codes"], f"B{r}"), color=GREEN, fmt="0")
            put(ws, f"G{r}", f"=D{r}-MAX(E{r}-F{r}/12*(D{r}-E{r}),0)", fmt=LOCAL)
            put(ws, f"H{r}", "=" + self.lookup(R["lci_aging"], R["lci_c"], f"B{r}"), color=GREEN, fmt=NUM)
            put(ws, f"I{r}", f"={R['premium']}", color=GREEN, fmt=NUM)
            put(ws, f"J{r}", f"=G{r}*H{r}*I{r}", fmt=LOCAL)
            put(ws, f"K{r}", "=" + self.lookup(R["c_fx"], R["c_codes"], f"B{r}"), color=GREEN, fmt="0.0000")
            put(ws, f"L{r}", f"=J{r}/K{r}", fmt=EUR)
            put(ws, f"M{r}", f"=D{r}*H{r}*I{r}/K{r}", fmt=EUR)
            self.check("Market", f"{t.country} {t.isco08} market pay, EUR", t.eur, f"Market!L{r}")
            self.check("Market", f"{t.country} {t.isco08} total earnings, EUR", t.total_eur, f"Market!M{r}")
            r += 1
        last = r - 1
        R["mk_key"], R["mk_eur"] = f"Market!$A${first}:$A${last}", f"Market!$L${first}:$L${last}"
        R["mk_total"] = f"Market!$M${first}:$M${last}"
        ws.freeze_panes = "A6"

    # ---- Roles -------------------------------------------------------------------------------------
    def roles(self, ws):
        R, r_ = self.refs, self.o["roles"]
        title(ws, "Roles: job evaluation, grade and market occupation",
              "Scores 1-5 on the four Article 4(4) criteria (from pay-transparency-readiness-kit); points, grade and "
              "the market reference follow. The occupation mapping is a judgement: see data/isco_map.csv.")
        widths(ws, {"A": 22, "B": 22, "C": 18, "D": 8, **{col(k): 11 for k in range(5, 17)}})
        header(ws, 4, ["Key", "Role", "Department", "Level", "Skills", "Effort", "Responsibility", "Working conditions",
                       "Points", "Grade", "Occupation", *[f"Market {c}, EUR" for c in self.countries]], height=32)
        first = 5
        for i, t in enumerate(r_.itertuples(index=False), start=first):
            put(ws, f"A{i}", f'=C{i}&"|"&D{i}')
            put(ws, f"B{i}", t.role, color=BLUE)
            put(ws, f"C{i}", t.department, color=BLUE)
            put(ws, f"D{i}", t.job_level, color=BLUE)
            for j, f in enumerate(C.FACTORS):
                put(ws, f"{col(5 + j)}{i}", getattr(t, f), color=BLUE)
            put(ws, f"I{i}", f"=E{i}*{R['w_skills']}+F{i}*{R['w_effort']}+G{i}*{R['w_responsibility']}"
                             f"+H{i}*{R['w_working_conditions']}")
            put(ws, f"J{i}", f"=INDEX({R['grades']},MATCH(I{i},{R['floors']},1))")
            put(ws, f"K{i}", t.isco08, color=BLUE)
            mk = self.o["market"].set_index(["country", "isco08"])["eur"]
            for j, c in enumerate(self.countries):
                put(ws, f"{col(12 + j)}{i}", "=" + self.lookup(R["mk_eur"], R["mk_key"], f'"{c}|"&K{i}'),
                    color=GREEN, fmt=EUR)
                if i % 3 == 0:
                    self.check("Roles", f"{t.role} market {c}", mk[(c, t.isco08)], f"Roles!{col(12 + j)}{i}")
            self.check("Roles", f"{t.role} points", t.points, f"Roles!I{i}")
            self.check("Roles", f"{t.role} grade", t.grade, f"Roles!J{i}")
        last = first + len(r_) - 1
        R["role_key"], R["role_grade"], R["role_isco"] = (f"Roles!$A${first}:$A${last}", f"Roles!$J${first}:$J${last}",
                                                          f"Roles!$K${first}:$K${last}")
        ws.freeze_panes = "B5"

    # ---- Current bands -----------------------------------------------------------------------------
    def current_bands(self, ws):
        R, b = self.refs, self.o["bands"]
        title(ws, "Current bands: the company's midpoints by country, family and level (HRIS)",
              "One midpoint per role and country. The log feeds the grade index: family premiums average out.")
        widths(ws, {"A": 10, "B": 20, "C": 8, "D": 8, "E": 14, "F": 12})
        header(ws, 4, ["Country", "Department", "Level", "Grade", "Band midpoint", "Log"], height=20)
        first = 5
        for i, t in enumerate(b.itertuples(index=False), start=first):
            put(ws, f"A{i}", t.country, color=BLUE)
            put(ws, f"B{i}", t.department, color=BLUE)
            put(ws, f"C{i}", t.job_level, color=BLUE)
            put(ws, f"D{i}", "=" + self.lookup(R["role_grade"], R["role_key"], f'B{i}&"|"&C{i}'), color=GREEN)
            put(ws, f"E{i}", t.band_mid, color=BLUE, fmt=EUR)
            put(ws, f"F{i}", f"=LN(E{i})", fmt=NUM)
            if (i - first) % 6 == 0:
                self.check("Current bands", f"{t.country} {t.department} {t.job_level} grade", t.grade,
                           f"'Current bands'!D{i}")
        last = first + len(b) - 1
        R["cb_c"], R["cb_g"], R["cb_ln"] = (f"'Current bands'!$A${first}:$A${last}",
                                            f"'Current bands'!$D${first}:$D${last}",
                                            f"'Current bands'!$F${first}:$F${last}")
        ws.freeze_panes = "A5"

    # ---- Structure ---------------------------------------------------------------------------------
    def structure_index(self, ws):
        R, gi = self.refs, self.o["grade_index"]
        title(ws, "Structure: one range per grade and country",
              "Grade index from the current bands with family premiums averaged out; country level from the market; "
              "midpoint = level x index; minimum and maximum from the spread.")
        widths(ws, {"A": 12, "B": 10, **{col(k): 13 for k in range(3, 15)}})
        put(ws, "A4", "Grade index: current progression, family-neutral", bold=True, size=11)
        n = len(self.countries)
        header(ws, 5, ["Grade", *[f"Log mean {c}" for c in self.countries], *[f"vs {C.REFERENCE_GRADE}, {c}" for c in self.countries],
                       "Index, current", "Index"], height=30)
        first = 6
        last = first + len(self.grades) - 1
        ref_row = first + self.grades.index(C.REFERENCE_GRADE)
        for i, g in enumerate(self.grades, start=first):
            put(ws, f"A{i}", g, color=BLUE)
            for j, c in enumerate(self.countries):
                put(ws, f"{col(2 + j)}{i}", f'=AVERAGEIFS({R["cb_ln"]},{R["cb_c"]},"{c}",{R["cb_g"]},A{i})', fmt=NUM)
                put(ws, f"{col(2 + n + j)}{i}", f"={col(2 + j)}{i}-{col(2 + j)}${ref_row}", fmt=NUM)
            raw, sm = col(2 + 2 * n), col(3 + 2 * n)
            put(ws, f"{raw}{i}", f"=EXP(AVERAGE({col(2 + n)}{i}:{col(1 + 2 * n)}{i}))", fmt=RATIO)
            put(ws, f"{sm}{i}", f"={raw}{i}" if i == first else f"=MAX({raw}{i},{sm}{i - 1}*(1+{R['min_prog']}))",
                fmt=RATIO, bold=True)
            self.check("Structure", f"Grade {g} index, current", self.o["raw_index"][g], f"Structure!{raw}{i}")
            self.check("Structure", f"Grade {g} index", gi[g], f"Structure!{sm}{i}")
        sm = col(3 + 2 * n)
        R["gi_g"], R["gi"] = f"Structure!$A${first}:$A${last}", f"Structure!${sm}${first}:${sm}${last}"
        self.row = last + 3
        # rows of the ranges table written by structure_ranges(), known now so the Employees sheet can use them
        st_first = self.row + 10
        st_last = st_first + len(self.countries) * len(self.grades) - 1
        for key, letter in (("st_key", "A"), ("st_min", "G"), ("st_mid", "H"), ("st_max", "I"),
                            ("st_min_l", "K"), ("st_max_l", "M")):
            R[key] = f"Structure!${letter}${st_first}:${letter}${st_last}"
        self.st_first = st_first

    def employees(self, ws):
        R, p = self.refs, self.o["positions"]
        title(ws, "Employees on the payroll at 30 June 2026 against the new ranges",
              "Inputs in blue from the HRIS; everything else is a formula. Salaries are full-time annual base pay in euro.")
        widths(ws, {"A": 10, "B": 8, "C": 18, "D": 7, "E": 7, "F": 6, **{col(k): 11 for k in range(7, 24)}})
        header(ws, 4, ["Employee", "Country", "Department", "Level", "Gender", "FTE", "Salary", "Current band mid",
                       "Grade", "Occupation", "Market", "Sets level", "Grade index", "New min", "New mid", "New max",
                       "Compa, current", "Compa, new", "Range penetration", "Status", "Cost to minimum",
                       "Above maximum", "Years to absorb", "Salary at least the minimum",
                       "Men's average, same role and country", "Agreement minimum (IT, ES)",
                       "Added by the agreement", "Below the agreement today"], height=32)
        first = 5
        last = first + len(p) - 1
        self.emp_rows = (first, last)
        for i, t in enumerate(p.itertuples(index=False), start=first):
            put(ws, f"A{i}", t.employee_id, color=BLUE)
            put(ws, f"B{i}", t.country, color=BLUE)
            put(ws, f"C{i}", t.department, color=BLUE)
            put(ws, f"D{i}", t.job_level, color=BLUE)
            put(ws, f"E{i}", t.gender, color=BLUE)
            put(ws, f"F{i}", t.fte, color=BLUE)
            put(ws, f"G{i}", t.salary, color=BLUE, fmt=EUR)
            put(ws, f"H{i}", t.band_mid, color=BLUE, fmt=EUR)
            put(ws, f"I{i}", "=" + self.lookup(R["role_grade"], R["role_key"], f'C{i}&"|"&D{i}'), color=GREEN)
            put(ws, f"J{i}", "=" + self.lookup(R["role_isco"], R["role_key"], f'C{i}&"|"&D{i}'), color=GREEN)
            put(ws, f"K{i}", "=" + self.lookup(R["mk_eur"], R["mk_key"], f'B{i}&"|"&J{i}'), color=GREEN, fmt=EUR)
            put(ws, f"L{i}", "=" + self.lookup(R["level_flags"], R["grades"], f"I{i}"), color=GREEN)
            put(ws, f"M{i}", "=" + self.lookup(R["gi"], R["gi_g"], f"I{i}"), color=GREEN, fmt=RATIO)
            for letter, key in (("N", "st_min"), ("O", "st_mid"), ("P", "st_max")):
                put(ws, f"{letter}{i}", "=" + self.lookup(R[key], R["st_key"], f'B{i}&"|"&I{i}'), color=GREEN, fmt=EUR)
            put(ws, f"Q{i}", f"=G{i}/H{i}", fmt=RATIO)
            put(ws, f"R{i}", f"=G{i}/O{i}", fmt=RATIO)
            put(ws, f"S{i}", f"=(G{i}-N{i})/(P{i}-N{i})", fmt=PCT1)
            put(ws, f"T{i}", f'=IF(G{i}<N{i},"Below",IF(G{i}>P{i},"Above","Within"))')
            put(ws, f"U{i}", f"=MAX(0,N{i}-G{i})*F{i}", fmt=EUR)
            put(ws, f"V{i}", f"=MAX(0,G{i}-P{i})*F{i}", fmt=EUR)
            put(ws, f"W{i}", f'=IF(T{i}="Above",LN(G{i}/P{i})/LN(1+{self.lookup(R["lci_growth"], R["lci_c"], f"B{i}")}),0)',
                fmt="0.0")
            put(ws, f"X{i}", f"=MAX(G{i},N{i})", fmt=EUR)
            put(ws, f"Y{i}", (f'=IFERROR(AVERAGEIFS($X${first}:$X${last},$B${first}:$B${last},B{i},$C${first}:$C${last},'
                              f'C{i},$D${first}:$D${last},D{i},$E${first}:$E${last},"M"),X{i})'), fmt=EUR)
            role_key = f'C{i}&"|"&D{i}'
            put(ws, f"Z{i}", (f'=IF(B{i}="IT",{self.lookup(R["lf_annual"], R["lf_key"], role_key)},'
                              f'IF(B{i}="ES",{self.lookup(R["le_annual"], R["le_key"], role_key)},0))'), fmt=EUR)
            put(ws, f"AA{i}", f"=MAX(0,Z{i}-X{i})*F{i}", fmt=EUR)
            put(ws, f"AB{i}", f"=IF(G{i}<Z{i},1,0)", fmt=COUNT)
        step = max(1, len(p) // 40)
        for k in list(range(0, len(p), step))[:40]:
            i, t = first + k, p.iloc[k]
            for letter, name, v in (("R", "compa new", t.compa_new), ("T", "status", t.status),
                                    ("U", "cost to minimum", t.to_min), ("V", "above maximum", t.above_max),
                                    ("W", "years to absorb", t.years_to_absorb)):
                self.check("Employees", f"{t.employee_id} {name}", v, f"Employees!{letter}{i}")
        E = lambda letter: f"Employees!${letter}${first}:${letter}${last}"
        R.update({"e_c": E("B"), "e_dep": E("C"), "e_gen": E("E"), "e_sal": E("G"), "e_mkt": E("K"), "e_flag": E("L"),
                  "e_idx": E("M"), "e_cc": E("Q"), "e_cn": E("R"), "e_st": E("T"), "e_min": E("U"), "e_max": E("V"),
                  "e_grade": E("I"), "e_after": E("X"), "e_menrole": E("Y"), "e_lev": E("D"), "e_floor_extra": E("AA"),
                  "e_floor_below": E("AB")})
        ws.freeze_panes = "B5"
        ws.auto_filter.ref = f"A4:AB{last}"

    def structure_ranges(self, ws):
        R, o = self.refs, self.o
        r = self.row
        put(ws, f"A{r}", "Country level: the market for the non-managerial workforce", bold=True, size=11)
        r += 1
        header(ws, r, ["Country", "Market pay, grades A-E", "Grade index, grades A-E", "Positioning", "Level (grade D mid)"],
               height=30)
        r += 1
        first = r
        st = o["structure"].set_index(["country", "grade"])
        for c in self.countries:
            put(ws, f"A{r}", c, color=BLUE)
            put(ws, f"B{r}", f'=SUMIFS({R["e_mkt"]},{R["e_c"]},A{r},{R["e_flag"]},1)', fmt=EUR)
            put(ws, f"C{r}", f'=SUMIFS({R["e_idx"]},{R["e_c"]},A{r},{R["e_flag"]},1)', fmt="#,##0.00")
            put(ws, f"D{r}", "=" + self.lookup(R["c_pos"], R["c_codes"], f"A{r}"), color=GREEN, fmt=PCT1)
            put(ws, f"E{r}", f"=D{r}*B{r}/C{r}", fmt=EUR, bold=True)
            self.check("Structure", f"{c} level", st.loc[(c, C.REFERENCE_GRADE), "level"], f"Structure!E{r}")
            r += 1
        R["lv_c"], R["lv"] = f"Structure!$A${first}:$A${r - 1}", f"Structure!$E${first}:$E${r - 1}"

        r += 2
        put(ws, f"A{r}", "Ranges", bold=True, size=11)
        r += 1
        header(ws, r, ["Key", "Country", "Grade", "Index", "Level", "Spread", "Minimum", "Midpoint", "Maximum",
                       "Currency per euro", "Minimum, local", "Midpoint, local", "Maximum, local"], height=30)
        r += 1
        first = r
        assert first == self.st_first
        for c in self.countries:
            for g in self.grades:
                put(ws, f"A{r}", f'=B{r}&"|"&C{r}')
                put(ws, f"B{r}", c, color=BLUE)
                put(ws, f"C{r}", g, color=BLUE)
                put(ws, f"D{r}", "=" + self.lookup(R["gi"], R["gi_g"], f"C{r}"), color=GREEN, fmt=RATIO)
                put(ws, f"E{r}", "=" + self.lookup(R["lv"], R["lv_c"], f"B{r}"), color=GREEN, fmt=EUR)
                put(ws, f"F{r}", "=" + self.lookup(R["spreads"], R["grades"], f"C{r}"), color=GREEN, fmt=PCT1)
                put(ws, f"H{r}", f"=E{r}*D{r}", fmt=EUR, bold=True)
                put(ws, f"G{r}", f"=H{r}*2/(2+F{r})", fmt=EUR)
                put(ws, f"I{r}", f"=G{r}*(1+F{r})", fmt=EUR)
                put(ws, f"J{r}", "=" + self.lookup(R["c_fx"], R["c_codes"], f"B{r}"), color=GREEN, fmt="0.0000")
                put(ws, f"K{r}", f"=G{r}*J{r}", fmt=LOCAL)
                put(ws, f"L{r}", f"=H{r}*J{r}", fmt=LOCAL)
                put(ws, f"M{r}", f"=I{r}*J{r}", fmt=LOCAL)
                for letter, key in (("G", "min"), ("H", "mid"), ("I", "max")):
                    self.check("Structure", f"{c} grade {g} {key}", st.loc[(c, g), key], f"Structure!{letter}{r}")
                self.check("Structure", f"{c} grade {g} max, local", st.loc[(c, g), "max_local"], f"Structure!M{r}")
                r += 1
        # range chart per country
        for k, c in enumerate(self.countries):
            chart = BarChart()
            chart.type, chart.grouping, chart.overlap = "bar", "stacked", 100
            chart.title = f"{C.ENTITIES[c]}: ranges by grade, EUR"
            chart.height, chart.width = 7, 11
            top = first + k * len(self.grades)
            helper_first = top
            for j, g in enumerate(self.grades):
                rr = top + j
                put(ws, f"O{rr}", g, color=MUTED)
                put(ws, f"P{rr}", f"=G{rr}", color=MUTED, fmt=EUR)
                put(ws, f"Q{rr}", f"=I{rr}-G{rr}", color=MUTED, fmt=EUR)
            data = Reference(ws, min_col=16, max_col=17, min_row=helper_first, max_row=helper_first + len(self.grades) - 1)
            chart.add_data(data, titles_from_data=False)
            chart.set_categories(Reference(ws, min_col=15, min_row=helper_first, max_row=helper_first + len(self.grades) - 1))
            chart.series[0].graphicalProperties.noFill = True
            chart.series[1].graphicalProperties.solidFill = "2A78D6"
            chart.legend = None
            ws.add_chart(chart, f"S{4 + k * 15}")
        put(ws, f"O{first - 1}", "Chart data: minimum and width", color=MUTED, italic=True)
        ws.freeze_panes = "A6"

    # ---- Summary -----------------------------------------------------------------------------------
    def summary(self, ws):
        R, s = self.refs, self.o["summary"].set_index("country")
        title(ws, "Summary: the workforce against the new ranges",
              "Payroll against market on grades A-E; positions and costs for everyone on the payroll at 30 June 2026.")
        widths(ws, {"A": 34, **{col(k): 15 for k in range(2, 8)}})
        header(ws, 4, ["Measure", *[C.ENTITIES[c] for c in self.countries], "All"], height=30)
        rows = [
            ("Headcount", "headcount", lambda c: f'=COUNTIF({R["e_c"]},"{c}")', COUNT, True),
            ("Payroll, grades A-E", "payroll", lambda c: f'=SUMIFS({R["e_sal"]},{R["e_c"]},"{c}",{R["e_flag"]},1)', EUR, True),
            ("Market for the same occupations", "market", lambda c: f'=SUMIFS({R["e_mkt"]},{R["e_c"]},"{c}",{R["e_flag"]},1)', EUR, True),
            ("Payroll against market", "ratio", None, RATIO, False),
            ("Average compa-ratio, current bands", "compa_current", lambda c: f'=AVERAGEIFS({R["e_cc"]},{R["e_c"]},"{c}")', RATIO, False),
            ("Average compa-ratio, new ranges", "compa_new", lambda c: f'=AVERAGEIFS({R["e_cn"]},{R["e_c"]},"{c}")', RATIO, False),
            ("Below the new minimum", "below", lambda c: f'=COUNTIFS({R["e_c"]},"{c}",{R["e_st"]},"Below")', COUNT, True),
            ("Within the range", "within", lambda c: f'=COUNTIFS({R["e_c"]},"{c}",{R["e_st"]},"Within")', COUNT, True),
            ("Above the new maximum", "above", lambda c: f'=COUNTIFS({R["e_c"]},"{c}",{R["e_st"]},"Above")', COUNT, True),
            ("Women", "women", lambda c: f'=COUNTIFS({R["e_c"]},"{c}",{R["e_gen"]},"F")', COUNT, True),
            ("Women below the minimum", "below_women", lambda c: f'=COUNTIFS({R["e_c"]},"{c}",{R["e_gen"]},"F",{R["e_st"]},"Below")', COUNT, True),
            ("Men", "men", lambda c: f'=COUNTIFS({R["e_c"]},"{c}",{R["e_gen"]},"M")', COUNT, True),
            ("Men below the minimum", "below_men", lambda c: f'=COUNTIFS({R["e_c"]},"{c}",{R["e_gen"]},"M",{R["e_st"]},"Below")', COUNT, True),
            ("Cost to bring everyone to the minimum, per year", "to_min", lambda c: f'=SUMIFS({R["e_min"]},{R["e_c"]},"{c}")', EUR, True),
            ("of which to women", "to_min_women", lambda c: f'=SUMIFS({R["e_min"]},{R["e_c"]},"{c}",{R["e_gen"]},"F")', EUR, True),
            ("Pay above the new maximum, per year", "above_max", lambda c: f'=SUMIFS({R["e_max"]},{R["e_c"]},"{c}")', EUR, True),
        ]
        r = 5
        where = {}
        for label, key, f, fmt, total in rows:
            put(ws, f"A{r}", label, bold=key in ("ratio", "to_min", "above_max"))
            where[key] = r
            for j, c in enumerate(self.countries):
                letter = col(2 + j)
                if key == "ratio":
                    formula = f"={letter}{where['payroll']}/{letter}{where['market']}"
                else:
                    formula = f(c)
                put(ws, f"{letter}{r}", formula, fmt=fmt)
                self.check("Summary", f"{c} {label.lower()}", s.loc[c, key], f"Summary!{letter}{r}")
            if total:
                put(ws, f"F{r}", f"=SUM(B{r}:E{r})", fmt=fmt, bold=True)
            elif key == "ratio":
                put(ws, f"F{r}", f"=F{where['payroll']}/F{where['market']}", fmt=fmt, bold=True)
            r += 1
        r += 2
        put(ws, f"A{r}", "Average compa-ratio against the new ranges, by family", bold=True, size=11)
        r += 1
        header(ws, r, ["Department", *[C.ENTITIES[c] for c in self.countries]], height=20)
        r += 1
        fam = self.o["family"]
        for d in C.DEPARTMENTS:
            put(ws, f"A{r}", d)
            for j, c in enumerate(self.countries):
                letter = col(2 + j)
                put(ws, f"{letter}{r}", f'=AVERAGEIFS({R["e_cn"]},{R["e_c"]},"{c}",{R["e_dep"]},A{r})', fmt=RATIO)
                self.check("Summary", f"{c} {d} compa-ratio", fam.loc[d, c], f"Summary!{letter}{r}")
            r += 1
        put(ws, f"A{r + 1}", "Above 1: the family is paid above the equal-value midpoint, a premium the new structure no "
                             "longer carries.", color=MUTED, italic=True)
        ws.freeze_panes = "B5"

    # ---- Implementation: two pay reviews -----------------------------------------------------------
    def implementation(self, ws):
        R, x, sm = self.refs, self.o["plan"], self.o["plan_summary"].set_index(["country", "review"])
        title(ws, "Implementation: the new structure over two pay reviews",
              "At each review the ranges move with the market; merit follows the matrix within the budget; pay past the "
              "maximum takes it as a lump sum; anyone still below the minimum is lifted by the review's share of the gap.")
        n = len(self.countries)
        top = 5                                   # summary block
        e_first, e_last = self.emp_rows
        # scales: title, header, one row per country; costs: gap, title, header, one row per country and review;
        # then a gap and the employee rows' header
        d_first = top + 2 + n + 3 + n * len(C.REVIEWS) + 3
        d_last = d_first + (e_last - e_first)
        D = lambda letter: f"Implementation!${letter}${d_first}:${letter}${d_last}"
        # ---- per-employee block
        cols = ["Employee", "Country", "Gender", "Grade", "FTE", "Rating", "Salary", "Minimum", "Midpoint", "Maximum",
                "Range growth", "Merit budget"]
        for k in (1, 2):
            cols += [f"R{k} move", f"R{k} compa", f"R{k} zone", f"R{k} multiplier", f"R{k} scale", f"R{k} merit",
                     f"R{k} lump sum", f"R{k} catch-up", f"R{k} pay"]
        cols += ["Pay x FTE", "R1 weight", "R1 pay x FTE", "R2 weight"]
        header(ws, d_first - 1, cols, height=44)
        widths(ws, {"A": 26, **{col(k): 11 for k in range(2, len(cols) + 1)}})
        scale_ref = {}
        for k in (1, 2):
            scale_ref[k] = (f"Implementation!$A${top + 2}:$A${top + 1 + n}",
                            f"Implementation!${'K' if k == 1 else 'L'}${top + 2}:${'K' if k == 1 else 'L'}${top + 1 + n}")
        step = max(1, len(x) // 30)
        for j, t in enumerate(x.itertuples(index=False)):
            i, e = d_first + j, e_first + j
            put(ws, f"A{i}", f"=Employees!A{e}", color=GREEN)
            for letter, src in (("B", "B"), ("C", "E"), ("D", "I"), ("E", "F"), ("G", "G"), ("H", "N"), ("I", "O"),
                                ("J", "P")):
                put(ws, f"{letter}{i}", f"=Employees!{src}{e}", color=GREEN, fmt=EUR if letter in "GHIJ" else None)
            put(ws, f"F{i}", t.performance_rating, color=BLUE)
            put(ws, f"K{i}", "=" + self.lookup(R["lci_growth"], R["lci_c"], f"B{i}"), color=GREEN, fmt=PCT)
            put(ws, f"L{i}", "=" + self.lookup(R["i_budget"], R["i_codes"], f"B{i}"), color=GREEN, fmt=PCT1)
            prev = f"G{i}"
            for k, base in ((1, 13), (2, 22)):
                c_ = [col(base + q) for q in range(9)]   # move, compa, zone, mult, scale, merit, lump, catch, pay
                mv, cp, zn, mu, sc, me, lu, ca, pa = c_
                put(ws, f"{mv}{i}", f"=(1+K{i})^{k}", fmt=NUM)
                put(ws, f"{cp}{i}", f"={prev}/(I{i}*{mv}{i})", fmt=RATIO)
                put(ws, f"{zn}{i}", f"=IF({cp}{i}<{R['i_low']},1,IF({cp}{i}<={R['i_high']},2,3))")
                put(ws, f"{mu}{i}", f"=INDEX({R['i_matrix']},MATCH(F{i},{R['i_ratings']},0),{zn}{i})", fmt="0.0")
                put(ws, f"{sc}{i}", "=" + self.lookup(scale_ref[k][1], scale_ref[k][0], f"B{i}"), color=GREEN, fmt=NUM)
                put(ws, f"{me}{i}", f"={prev}*L{i}*{mu}{i}*{sc}{i}", fmt=EUR)
                put(ws, f"{lu}{i}", f"=IF({prev}+{me}{i}<=J{i}*{mv}{i},0,{me}{i}-MAX(J{i}*{mv}{i}-{prev},0))", fmt=EUR)
                put(ws, f"{ca}{i}", f"=MAX(H{i}*{mv}{i}-({prev}+{me}{i}-{lu}{i}),0)*{R['i_share'][k - 1]}", fmt=EUR)
                put(ws, f"{pa}{i}", f"={prev}+{me}{i}-{lu}{i}+{ca}{i}", fmt=EUR, bold=k == 2)
                if j % step == 0:
                    for letter, name in ((me, "merit"), (lu, "lump"), (ca, "catch_up"), (pa, "pay")):
                        self.check("Implementation", f"{t.employee_id} R{k} {name.replace('_', '-')}",
                                   getattr(t, f"{name}_{k}"), f"Implementation!{letter}{i}")
                prev = f"{pa}{i}"
            put(ws, f"AE{i}", f"=G{i}*E{i}", fmt=EUR)
            put(ws, f"AF{i}", f"=P{i}*G{i}*E{i}", fmt=EUR)
            put(ws, f"AG{i}", f"=U{i}*E{i}", fmt=EUR)
            put(ws, f"AH{i}", f"=Y{i}*U{i}*E{i}", fmt=EUR)
        self.plan_first = d_first
        self.refs.update({"i_pay2": D("AD"), "i_c": D("B"), "i_g": D("C"), "i_gr": D("D")})
        # ---- scales
        put(ws, f"A{top}", "Country scale: makes each review's merit spend equal the budget", bold=True, size=11)
        header(ws, top + 1, ["Country", "", "", "", "", "", "", "", "", "", "Scale, review 1", "Scale, review 2"],
               height=30)
        for q, c in enumerate(self.countries):
            r = top + 2 + q
            put(ws, f"A{r}", c, color=BLUE)
            put(ws, f"K{r}", f'=SUMIFS({D("AE")},{D("B")},A{r})/SUMIFS({D("AF")},{D("B")},A{r})', fmt=NUM)
            put(ws, f"L{r}", f'=SUMIFS({D("AG")},{D("B")},A{r})/SUMIFS({D("AH")},{D("B")},A{r})', fmt=NUM)
        # ---- summary by country and review
        r = top + 3 + n
        put(ws, f"A{r}", "What each review costs a year", bold=True, size=11)
        r += 1
        header(ws, r, ["Country and review", "Payroll before", "Merit in base pay", "Lump sums", "Catch-up to the minimum",
                       "Total", "Share of payroll", "With employer on-costs", "Below the minimum after",
                       "Above the maximum after"], height=44)
        r += 1
        for c in self.countries:
            for k, review in enumerate(C.REVIEWS, start=1):
                prev, me, lu, ca, pa = (("G", "R", "S", "T", "U") if k == 1 else ("U", "AA", "AB", "AC", "AD"))
                mv = "M" if k == 1 else "V"
                is_c = f'({D("B")}="{c}")'
                put(ws, f"A{r}", f"{c} · {review}", color=BLUE)
                put(ws, f"B{r}", f"=SUMPRODUCT({is_c}*{D(prev)}*{D('E')})", fmt=EUR)
                put(ws, f"C{r}", f"=SUMPRODUCT({is_c}*({D(me)}-{D(lu)})*{D('E')})", fmt=EUR)
                put(ws, f"D{r}", f"=SUMPRODUCT({is_c}*{D(lu)}*{D('E')})", fmt=EUR)
                put(ws, f"E{r}", f"=SUMPRODUCT({is_c}*{D(ca)}*{D('E')})", fmt=EUR)
                put(ws, f"F{r}", f"=C{r}+D{r}+E{r}", fmt=EUR, bold=True)
                put(ws, f"G{r}", f"=F{r}/B{r}", fmt=PCT1)
                put(ws, f"H{r}", f"=F{r}*(1+{self.lookup(R['i_oncost'], R['i_codes'], f'"{c}"')})", fmt=EUR)
                put(ws, f"I{r}", f"=SUMPRODUCT({is_c}*({D(pa)}<{D('H')}*{D(mv)}-1E-9))", fmt=COUNT)
                put(ws, f"J{r}", f"=SUMPRODUCT({is_c}*({D(pa)}>{D('J')}*{D(mv)}+1E-9))", fmt=COUNT)
                y = sm.loc[(c, review)]
                for letter, key in (("B", "payroll_before"), ("C", "merit"), ("D", "lump_sums"), ("E", "catch_up"),
                                    ("H", "total_loaded"), ("I", "below_after"), ("J", "above_after")):
                    self.check("Implementation", f"{c} {review} {key.replace('_', ' ')}", y[key], f"Implementation!{letter}{r}")
                r += 1
        ws.freeze_panes = f"B{d_first}"

    # ---- Legal floors ------------------------------------------------------------------------------
    def floors_tables(self, ws):
        R, o = self.refs, self.o
        title(ws, "Legal floors: no range may start below the law or the collective agreement",
              "Statutory minimum wages in Poland, Germany and Spain; the national agreement's minimum for the level each role "
              "would be classified at in Italy (data/ccnl_map.csv) and Spain (data/convenio_map.csv). Both maps are judgements.")
        widths(ws, {"A": 22, "B": 20, "C": 8, "D": 12, "E": 14, "F": 14, "G": 14, "H": 14, "I": 12, "J": 12, "K": 12,
                    "L": 14, "M": 60})
        put(ws, "A4", "Statutory minimum wages in force in 2026", bold=True, size=11)
        header(ws, 5, ["Country", "Minimum wage", "Per", "Periods a year", "Full-time year, local",
                       "Lowest range minimum, local", "Headroom", "Source"], height=30)
        r = 6
        for t in o["statutory"].itertuples(index=False):
            put(ws, f"A{r}", t.country, color=BLUE)
            put(ws, f"B{r}", t.amount, color=BLUE, fmt="#,##0.00")
            put(ws, f"C{r}", t.per, color=BLUE)
            put(ws, f"D{r}", t.periods, color=BLUE, fmt=COUNT)
            put(ws, f"E{r}", f"=B{r}*D{r}", fmt=LOCAL)
            put(ws, f"F{r}", "=" + self.lookup(R["st_min_l"], R["st_key"], f'A{r}&"|{self.grades[0]}"'), color=GREEN,
                fmt=LOCAL)
            put(ws, f"G{r}", f"=F{r}/E{r}-1", fmt=PCT1, bold=True)
            put(ws, f"H{r}", C.STATUTORY_MINIMUM[t.country]["source"], color=MUTED, italic=True)
            self.check("Legal floors", f"{t.country} statutory minimum, full-time year", t.annual_local, f"'Legal floors'!E{r}")
            self.check("Legal floors", f"{t.country} headroom over the statutory minimum", t.headroom, f"'Legal floors'!G{r}")
            r += 1
        put(ws, f"A{r}", "Germany: hourly minimum over a 40-hour week; Spain: monthly over 14 payments. Italy has no "
                         "statutory minimum.", color=MUTED, italic=True)

        r += 3
        put(ws, f"A{r}", "Italy: monthly minimum by level, CCNL Terziario, and CCNL Dirigenti Terziario for executives", bold=True, size=11)
        r += 1
        header(ws, r, ["Level", f"From {C.CCNL_TRANCHE[7:].replace('_', '-')}",
                       f"From {C.CCNL_TRANCHE_LATEST[7:].replace('_', '-')}"], height=30)
        r += 1
        table = model.ccnl_minimums()
        first = r
        for t in table.itertuples(index=False):
            put(ws, f"A{r}", t.level, color=BLUE)
            put(ws, f"B{r}", t.now, color=BLUE, fmt="#,##0.00")
            put(ws, f"C{r}", t.latest, color=BLUE, fmt="#,##0.00")
            r += 1
        last = r - 1
        put(ws, f"A{r}", "Payments a year")
        put(ws, f"B{r}", C.CCNL_PAYMENTS, color=BLUE, fmt=COUNT)
        put(ws, f"M{first}", f"From controlli-cedolini at commit {C.CCNL_COMMIT}, pinned by checksum: base pay, "
                             "contingenza, EDR and other elements, rebuilt from the signatories' circular of 29 March 2024.",
            color=MUTED, italic=True)
        put(ws, f"M{first + 1}", f"Executives: {C.EXECUTIVE_AGREEMENT}, renewal of 5 November 2025; its minimum from "
                                 "January 2026 and from January 2027.", color=MUTED, italic=True)
        R["cc_lvl"], R["cc_now"], R["cc_latest"] = (f"'Legal floors'!$A${first}:$A${last}",
                                                    f"'Legal floors'!$B${first}:$B${last}",
                                                    f"'Legal floors'!$C${first}:$C${last}")
        pay = f"'Legal floors'!$B${r}"

        r += 3
        put(ws, f"A{r}", "Italy: every role's range minimum against the CCNL minimum of its level", bold=True, size=11)
        r += 1
        header(ws, r, ["Key", "Role", "Grade", "CCNL level", "Range minimum", "CCNL minimum, a year",
                       "CCNL minimum, latest", "Headroom", "Headroom, latest", "Paid below the CCNL today",
                       "Added cost of the CCNL floor"], height=44)
        r += 1
        first = r
        cc = o["ccnl"]
        for t in cc.itertuples(index=False):
            put(ws, f"A{r}", f'="{t.department}|{t.job_level}"')
            put(ws, f"B{r}", t.role, color=BLUE)
            put(ws, f"C{r}", "=" + self.lookup(R["role_grade"], R["role_key"], f"A{r}"), color=GREEN)
            put(ws, f"D{r}", t.ccnl_level, color=BLUE)
            put(ws, f"E{r}", "=" + self.lookup(R["st_min"], R["st_key"], f'"IT|"&C{r}'), color=GREEN, fmt=EUR)
            put(ws, f"F{r}", "=" + self.lookup(R["cc_now"], R["cc_lvl"], f"D{r}") + f"*{pay}", fmt=EUR)
            put(ws, f"G{r}", "=" + self.lookup(R["cc_latest"], R["cc_lvl"], f"D{r}") + f"*{pay}", fmt=EUR)
            put(ws, f"H{r}", f"=E{r}/F{r}-1", fmt=PCT1, bold=True)
            put(ws, f"I{r}", f"=E{r}/G{r}-1", fmt=PCT1)
            for letter, key in (("F", "ccnl_annual"), ("H", "headroom"), ("I", "headroom_latest")):
                self.check("Legal floors", f"IT {t.role} {key.replace('_', ' ')}", getattr(t, key), f"'Legal floors'!{letter}{r}")
            r += 1
        last = r - 1
        for letter in ("H", "I"):
            ws.conditional_formatting.add(f"{letter}{first}:{letter}{last}", CellIsRule(
                operator="lessThan", formula=["0"], fill=PatternFill("solid", fgColor="F5C6C2")))
        R["lf_key"], R["lf_annual"] = f"'Legal floors'!$A${first}:$A${last}", f"'Legal floors'!$F${first}:$F${last}"
        self.lf_rows = (first, last)
        put(ws, f"A{r + 1}", "Below zero: the grade's range starts under the agreement for that role. The advertised "
                             "range then starts at the CCNL minimum (Job ads), and the role's pay cannot go below it.",
            color=MUTED, italic=True)

        r += 5
        put(ws, f"A{r}", f"Spain: {C.AGREEMENTS['ES']}, annual minimum by level, 2026", bold=True, size=11)
        r += 1
        header(ws, r, ["Level", "Annual minimum"], height=20)
        r += 1
        first = r
        for t in pd.read_csv(C.CONVENIO).itertuples(index=False):
            put(ws, f"A{r}", t.level, color=BLUE)
            put(ws, f"B{r}", t.annual_2026, color=BLUE, fmt="#,##0.00")
            r += 1
        put(ws, f"M{first}", "Salary table for 2026, BOE of 6 March 2026 (BOE-A-2026-5300). Annual amounts, extra payments "
                             "included. Senior management contracts (alta dirección) sit outside the agreement.",
            color=MUTED, italic=True)
        lvl, amount = f"'Legal floors'!$A${first}:$A${r - 1}", f"'Legal floors'!$B${first}:$B${r - 1}"
        r += 1
        put(ws, f"A{r}", "Spain: every role's range minimum against the agreement's minimum of its level", bold=True, size=11)
        r += 1
        header(ws, r, ["Key", "Role", "Grade", "Level", "Range minimum", "Agreement minimum, a year", "", "Headroom", "",
                       "Paid below the agreement today", "Added cost of the floor"], height=44)
        r += 1
        first = r
        for t in o["convenio"].itertuples(index=False):
            put(ws, f"A{r}", f'="{t.department}|{t.job_level}"')
            put(ws, f"B{r}", t.role, color=BLUE)
            put(ws, f"C{r}", "=" + self.lookup(R["role_grade"], R["role_key"], f"A{r}"), color=GREEN)
            put(ws, f"D{r}", t.convenio_level, color=BLUE)
            put(ws, f"E{r}", "=" + self.lookup(R["st_min"], R["st_key"], f'"ES|"&C{r}'), color=GREEN, fmt=EUR)
            put(ws, f"F{r}", "=" + self.lookup(amount, lvl, f"D{r}"), fmt=EUR)
            put(ws, f"H{r}", f"=E{r}/F{r}-1", fmt=PCT1, bold=True)
            self.check("Legal floors", f"ES {t.role} agreement minimum", t.convenio_annual, f"'Legal floors'!F{r}")
            self.check("Legal floors", f"ES {t.role} headroom", t.headroom, f"'Legal floors'!H{r}")
            r += 1
        R["le_key"], R["le_annual"] = f"'Legal floors'!$A${first}:$A${r - 1}", f"'Legal floors'!$F${first}:$F${r - 1}"
        R["lf_level"] = R["lf_key"].replace("$A", "$D")
        R["le_level"] = R["le_key"].replace("$A", "$D")
        self.le_rows = (first, r - 1)

    def floors_people(self, ws):
        R = self.refs
        for c, (first, last), key in (("IT", self.lf_rows, "ccnl_people"), ("ES", self.le_rows, "convenio_people")):
            people = self.o[key].set_index("role")
            for r in range(first, last + 1):
                role = ws[f"B{r}"].value
                family, level = role.rsplit(" ", 1)
                crit = f'{R["e_c"]},"{c}",{R["e_dep"]},"{family}",{R["e_lev"]},"{level}"'
                put(ws, f"J{r}", f"=SUMIFS({R['e_floor_below']},{crit})", fmt=COUNT)
                put(ws, f"K{r}", f"=SUMIFS({R['e_floor_extra']},{crit})", fmt=EUR)
                self.check("Legal floors", f"{c} {role} paid below the agreement", people.loc[role, "below_floor"],
                           f"'Legal floors'!J{r}")
                self.check("Legal floors", f"{c} {role} added cost of the agreement's floor",
                           people.loc[role, "extra_to_floor"], f"'Legal floors'!K{r}")
            total = last + (3 if c == "IT" else 1)
            put(ws, f"A{total}", "Total", bold=True)
            put(ws, f"J{total}", f"=SUM(J{first}:J{last})", fmt=COUNT, bold=True)
            put(ws, f"K{total}", f"=SUM(K{first}:K{last})", fmt=EUR, bold=True)
        ws.freeze_panes = "A4"

    # ---- Total pay ---------------------------------------------------------------------------------
    def total_pay(self, ws):
        """Countries, gaps by grade and the Sales test on top; one row per employee below, which they add up."""
        R, x = self.refs, self.o["pay"]
        title(ws, "Total pay: bonus, commission, allowances and benefits on top of the ranges",
              "Pay in Article 3(1)(a) is all of it. The variable pay is the payroll extract's; the benefits are the "
              "illustrative plan in Settings. Euro, full time.")
        n = len(self.countries)
        c_first = 6
        g_first = c_first + n + 4
        s_first = g_first + n * len(self.grades) + 4
        d_first = s_first + n + 4
        d_last = d_first + len(x) - 1
        D = lambda letter: f"'Total pay'!${letter}${d_first}:${letter}${d_last}"
        cols = ["Employee", "Country", "Department", "Gender", "Grade", "FTE", "Base pay", "Bonus", "Commission",
                "Shift allowance", "Car allowance", "Benefits", "Total cash", "Total pay", "Agreement level (IT)",
                "Market total earnings", "Sets level", "Base after two reviews", "Total after two reviews", "Minimum",
                "Maximum", "Base plus target commission", "Bonus, as paid", "Commission, as paid", "Shift, as paid",
                "Car, as paid"]
        widths(ws, {"A": 14, "B": 12, "C": 17, **{col(k): 13 for k in range(4, len(cols) + 1)}})
        put(ws, f"A{d_first - 2}", "Every employee", bold=True, size=11)
        header(ws, d_first - 1, cols, height=44)
        step = max(1, len(x) // 30)
        benefits = lambda i, base: (
            f'{self.lookup(R["b_meals"], R["b_codes"], f"B{i}")}+IF(O{i}="{C.EXECUTIVE}",{R["b_funds"]},'
            f'IF(O{i}="Quadri",{R["b_quadri"]},{self.lookup(R["b_health"], R["b_codes"], f"B{i}")})'
            f'+{self.lookup(R["b_pension"], R["b_codes"], f"B{i}")}*{base})')
        for j, t in enumerate(x.itertuples(index=False)):
            i, e = d_first + j, self.emp_rows[0] + j
            for letter, src in (("A", "A"), ("B", "B"), ("C", "C"), ("D", "E"), ("E", "I"), ("F", "F"), ("G", "G"),
                                ("Q", "L"), ("T", "N"), ("U", "P")):
                put(ws, f"{letter}{i}", f"=Employees!{src}{e}", color=GREEN, fmt=EUR if letter in "GTU" else None)
            for letter, raw, k in (("H", "W", "bonus"), ("I", "X", "commission"), ("J", "Y", "shift_allowance"),
                                   ("K", "Z", "car_allowance")):
                put(ws, f"{raw}{i}", round(getattr(t, k) * t.fte, 2), color=BLUE, fmt=EUR)
                put(ws, f"{letter}{i}", f"={raw}{i}/F{i}", fmt=EUR)
            put(ws, f"O{i}", (f'=IF(B{i}="IT",{self.lookup(R["lf_level"], R["lf_key"], f"""C{i}&"|"&Employees!D{e}""")},"")'),
                color=GREEN)
            put(ws, f"L{i}", "=" + benefits(i, f"G{i}"), fmt=EUR)
            put(ws, f"M{i}", f"=SUM(G{i}:K{i})", fmt=EUR)
            put(ws, f"N{i}", f"=M{i}+L{i}", fmt=EUR, bold=True)
            put(ws, f"P{i}", "=" + self.lookup(R["mk_total"], R["mk_key"], f'B{i}&"|"&Employees!J{e}'), color=GREEN, fmt=EUR)
            put(ws, f"R{i}", f"=Implementation!AD{self.plan_first + j}", color=GREEN, fmt=EUR)
            put(ws, f"S{i}", f"=R{i}+(H{i}+I{i})*R{i}/G{i}+J{i}+K{i}+{benefits(i, f'R{i}')}", fmt=EUR)
            put(ws, f"V{i}", f'=G{i}*(1+IF(C{i}="{C.COMMISSION_FAMILY}",{R["t_commission"]},0))', fmt=EUR)
            if j % step == 0:
                for letter, key in (("L", "benefits"), ("M", "cash"), ("N", "total"), ("S", "total_2")):
                    self.check("Total pay", f"{t.employee_id} {key.replace('_2', ' after two reviews')}", getattr(t, key),
                               f"'Total pay'!{letter}{i}")
        R.update({"x_c": D("B"), "x_level": D("O"), "x_base": D("G"), "x_fte": D("F")})
        parts = list(zip("GHIJKL", ("salary", "bonus", "commission", "shift_allowance", "car_allowance", "benefits")))

        put(ws, "A4", "A year of pay by country, and total cash against the market's total earnings (grades A-E)", bold=True,
            size=11)
        header(ws, 5, ["Country", "Base pay", "Bonus", "Commission", "Shift allowance", "Car allowance", "Benefits",
                       "Total pay", "On top of base", "Total cash, A-E", "Market total, A-E", "Cash against market"], height=30)
        s = self.o["pay_summary"].set_index("country")
        for r, c in enumerate(self.countries, start=c_first):
            put(ws, f"A{r}", c, color=BLUE)
            for letter, (src, key) in zip("BCDEFG", parts):
                put(ws, f"{letter}{r}", f'=SUMPRODUCT(({D("B")}=A{r})*{D(src)}*{D("F")})', fmt=EUR)
                self.check("Total pay", f"{c} {key.replace('_', ' ')}", s.loc[c, key], f"'Total pay'!{letter}{r}")
            put(ws, f"H{r}", f"=SUM(B{r}:G{r})", fmt=EUR, bold=True)
            put(ws, f"I{r}", f"=H{r}/B{r}-1", fmt=PCT1)
            put(ws, f"J{r}", f'=SUMIFS({D("M")},{D("B")},A{r},{D("Q")},1)', fmt=EUR)
            put(ws, f"K{r}", f'=SUMIFS({D("P")},{D("B")},A{r},{D("Q")},1)', fmt=EUR)
            put(ws, f"L{r}", f"=J{r}/K{r}", fmt=RATIO, bold=True)
            self.check("Total pay", f"{c} total cash against market", s.loc[c, "ratio"], f"'Total pay'!L{r}")
        r = c_first + n
        put(ws, f"A{r}", "All", bold=True)
        for letter in "BCDEFGH":
            put(ws, f"{letter}{r}", f"=SUM({letter}{c_first}:{letter}{r - 1})", fmt=EUR, bold=True)
        put(ws, f"I{r}", f"=H{r}/B{r}-1", fmt=PCT1, bold=True)

        put(ws, f"A{g_first - 2}", "The women's gap in each grade: base pay, total pay, and what each part adds to the "
                                   "total gap", bold=True, size=11)
        header(ws, g_first - 1, ["Country", "Grade", "Women", "Men", "Gap in base pay", "Gap in total pay", "from base pay",
                                 "from bonus", "from commission", "from shift allowance", "from car allowance",
                                 "from benefits", "Total pay gap after two reviews", "5% or more in total pay"], height=44)
        g_ = self.o["pay_gaps"].set_index(["country", "grade"])
        r = g_first
        for c in self.countries:
            for g in self.grades:
                put(ws, f"A{r}", c, color=BLUE)
                put(ws, f"B{r}", g, color=BLUE)
                for letter, sex in (("C", "F"), ("D", "M")):
                    put(ws, f"{letter}{r}", f'=COUNTIFS({D("B")},A{r},{D("E")},B{r},{D("D")},"{sex}")', fmt=COUNT)
                ok = f"AND(C{r}>={R['min_cell']},D{r}>={R['min_cell']})"
                avg = lambda src, sex: f'AVERAGEIFS({D(src)},{D("B")},$A{r},{D("E")},$B{r},{D("D")},"{sex}")'
                for letter, src in (("E", "G"), ("F", "N"), ("M", "S")):
                    put(ws, f"{letter}{r}", f'=IF({ok},1-{avg(src, "F")}/{avg(src, "M")},"")', fmt=PCT1, bold=letter != "E")
                for letter, (src, _) in zip("GHIJKL", parts):
                    put(ws, f"{letter}{r}", f'=IF({ok},({avg(src, "M")}-{avg(src, "F")})/{avg("N", "M")},"")', fmt=PCT1)
                put(ws, f"N{r}", f'=IF({ok},IF(ABS(F{r})>={R["jpa"]},"Yes","No"),"n < {C.MIN_CELL}")')
                y = g_.loc[(c, g)]
                for letter, key in (("E", "base"), ("F", "total"), ("H", "from_bonus"), ("I", "from_commission"),
                                    ("L", "from_benefits"), ("M", "after")):
                    self.check("Total pay", f"{c} grade {g} gap, {key.replace('_', ' ')}", None if y[key] != y[key] else y[key],
                               f"'Total pay'!{letter}{r}")
                r += 1
        ws.conditional_formatting.add(f"N{g_first}:N{r - 1}", CellIsRule(
            operator="equal", formula=['"Yes"'], fill=PatternFill("solid", fgColor="F5C6C2")))

        put(ws, f"A{s_first - 2}", f"{C.COMMISSION_FAMILY}: the range tested on base pay, or on base pay plus the commission "
                                   "at target", bold=True, size=11)
        header(ws, s_first - 1, ["Country", "People", "Below the minimum, base", "Below, with commission",
                                 "Cost to minimum, base", "Cost, with commission", "Above the maximum, base",
                                 "Above, with commission"], height=44)
        z = self.o["sales"].set_index("country")
        dep = f'({D("C")}="{C.COMMISSION_FAMILY}")'
        for r, c in enumerate(self.countries, start=s_first):
            here = f'({D("B")}=A{r})*{dep}'
            put(ws, f"A{r}", c, color=BLUE)
            put(ws, f"B{r}", f"=SUMPRODUCT({here})", fmt=COUNT)
            for a, b_, f, src in (("C", "E", "G", "G"), ("D", "F", "H", "V")):
                put(ws, f"{a}{r}", f'=SUMPRODUCT({here}*({D(src)}<{D("T")}))', fmt=COUNT)
                put(ws, f"{b_}{r}", f'=SUMPRODUCT({here}*({D(src)}<{D("T")})*({D("T")}-{D(src)})*{D("F")})', fmt=EUR)
                put(ws, f"{f}{r}", f'=SUMPRODUCT({here}*({D(src)}>{D("U")}))', fmt=COUNT)
            for letter, key in (("B", "people"), ("C", "below_base"), ("D", "below_with"), ("E", "to_min_base"),
                                ("F", "to_min_with"), ("G", "above_base"), ("H", "above_with")):
                self.check("Total pay", f"{c} Sales {key.replace('_', ' ')}", z.loc[c, key], f"'Total pay'!{letter}{r}")
        ws.freeze_panes = "A4"

    def package(self, ws):
        R, o = self.refs, self.o["package"]
        title(ws, "Package: the offer behind each grade",
              "The base range, the same range with the target bonus and the car allowance, and the benefits at the "
              "midpoint. Euro a year, full time. Sales roles add their commission.")
        widths(ws, {"A": 10, **{col(k): 13 for k in range(2, 16)}})
        header(ws, 4, ["Key", "Country", "Grade", "Base from", "Base midpoint", "Base to", "Target bonus", "Car allowance",
                       "Target cash from", "Target cash, midpoint", "Target cash to", "Benefits at midpoint",
                       "Package at midpoint", "On top of base"], height=44)
        for r, t in enumerate(o.itertuples(index=False), start=5):
            put(ws, f"A{r}", f'=B{r}&"|"&C{r}')
            put(ws, f"B{r}", t.country, color=BLUE)
            put(ws, f"C{r}", t.grade, color=BLUE)
            for letter, key in (("D", "st_min"), ("E", "st_mid"), ("F", "st_max")):
                put(ws, f"{letter}{r}", "=" + self.lookup(R[key], R["st_key"], f"A{r}"), color=GREEN, fmt=EUR)
            put(ws, f"G{r}", "=" + self.lookup(R["t_bonus"], R["t_grades"], f"C{r}"), color=GREEN, fmt=PCT1)
            put(ws, f"H{r}", (f'={self.lookup(R["t_car"], R["t_grades"], f"C{r}")}'
                              f'*{self.lookup(R["b_car"], R["b_codes"], f"B{r}")}'), color=GREEN, fmt=EUR)
            for letter, base in (("I", "D"), ("J", "E"), ("K", "F")):
                put(ws, f"{letter}{r}", f"={base}{r}*(1+G{r})+H{r}", fmt=EUR, bold=True)
            look = lambda key: self.lookup(R[key], R["b_codes"], f"B{r}")
            health = f'IF(AND(B{r}="IT",C{r}="F"),{R["b_quadri"]},{look("b_health")})+{look("b_pension")}*E{r}'
            put(ws, f"L{r}", f'={look("b_meals")}+IF(AND(B{r}="IT",C{r}="G"),{R["b_funds"]},{health})', fmt=EUR)
            put(ws, f"M{r}", f"=J{r}+L{r}", fmt=EUR, bold=True)
            put(ws, f"N{r}", f"=M{r}/E{r}-1", fmt=PCT1)
            for letter, key in (("I", "cash_min"), ("K", "cash_max"), ("L", "benefits"), ("M", "package_mid"),
                                ("N", "on_top")):
                self.check("Package", f"{t.country} grade {t.grade} {key.replace('_', ' ')}", getattr(t, key),
                           f"Package!{letter}{r}")
        put(ws, f"A{r + 2}", "Italy's benefits follow the agreement: QuAS for Quadri at grade F, the executives' funds at "
                             "grade G. The other countries' plans are illustrative.", color=MUTED, italic=True)
        ws.freeze_panes = "D5"

    def executives(self, ws):
        R, o = self.refs, self.o["executives"]
        table = pd.read_csv(C.CCNL_DIRIGENTI).set_index("from")
        title(ws, "Executives: Italy's grade G against its own collective agreement",
              f"{C.EXECUTIVE_AGREEMENT}, renewal of 5 November 2025. Its rises go on actual pay: an individual premium "
              "above the minimum cannot absorb them.")
        widths(ws, {"A": 14, **{col(k): 15 for k in range(2, 13)}})
        header(ws, 4, ["From", "Monthly minimum", "Minimum a year", "Rise on actual pay, monthly", "Rise a year, each",
                       "Executives", "Below the minimum today", "Below, once the rises are paid", "Cost of the rises",
                       "Merit budget of the same people", "Rises against the budget", "Range minimum, grade G"], height=44)
        who = f'({R["x_level"]}="{C.EXECUTIVE}")'
        pay = f"{C.CCNL_PAYMENTS}"
        for r, t in enumerate(o.itertuples(index=False), start=5):
            put(ws, f"A{r}", t.date, color=BLUE)
            put(ws, f"B{r}", t.monthly, color=BLUE, fmt=EUR)
            put(ws, f"C{r}", f"=B{r}*{pay}", fmt=EUR, bold=True)
            put(ws, f"D{r}", table.loc[t.date, "increase_on_actual_pay"], color=BLUE, fmt=EUR)
            put(ws, f"E{r}", 0 if r == 5 else f"=D{r}*{pay}", fmt=EUR)
            put(ws, f"F{r}", f"=SUMPRODUCT({who}*1)", fmt=COUNT)
            put(ws, f"G{r}", f'=SUMPRODUCT({who}*({R["x_base"]}<C{r}))', fmt=COUNT)
            put(ws, f"H{r}", f'=SUMPRODUCT({who}*({R["x_base"]}+SUM(E$5:E{r})<C{r}))', fmt=COUNT)
            put(ws, f"I{r}", f'=E{r}*SUMPRODUCT({who}*{R["x_fte"]})', fmt=EUR, bold=True)
            put(ws, f"J{r}", (f'=SUMPRODUCT({who}*{R["x_base"]}*{R["x_fte"]})*'
                              f'{self.lookup(R["i_budget"], R["i_codes"], chr(34) + "IT" + chr(34))}'), fmt=EUR)
            put(ws, f"K{r}", f"=I{r}/J{r}", fmt=PCT1)
            put(ws, f"L{r}", "=" + self.lookup(R["st_min"], R["st_key"], '"IT|G"'), color=GREEN, fmt=EUR)
            for letter, key in (("C", "annual"), ("F", "people"), ("G", "below_today"), ("H", "below_with_rises"),
                                ("I", "cost"), ("J", "merit")):
                self.check("Executives", f"{t.date} {key.replace('_', ' ')}", getattr(t, key), f"Executives!{letter}{r}")
        put(ws, f"A{r + 2}", f"The agreement's year has {C.CCNL_PAYMENTS} payments. The rise of January 2026 is already in "
                             "June's pay. The implementation plan does not net these rises against merit: a client decides "
                             "that with its adviser.", color=MUTED, italic=True)
        put(ws, f"A{r + 3}", "On top of pay, the employer finances the agreement's funds for every executive (Settings, "
                             "included in Package and Total pay):", color=MUTED, italic=True)
        put(ws, f"I{r + 3}", f"={R['b_funds']}", color=GREEN, fmt=EUR, bold=True)

    # ---- Equal value: gender pay gap by grade ------------------------------------------------------
    def equal_value(self, ws):
        R, t = self.refs, self.o["gaps"].set_index(["country", "grade"])
        gp = self.o["gaps_plan"].set_index(["country", "grade"])
        title(ws, "Equal value: the women's pay gap in each grade, before and after the new minimum",
              "Each grade is a category of workers of equal value (Article 9). Full-time base pay. What is left after "
              "the lift splits into role mix and pay within the same role; the two add up.")
        widths(ws, {"A": 10, "B": 8, **{col(k): 13 for k in range(3, 17)}})
        header(ws, 4, ["Country", "Grade", "Women", "Men", "Women's average, today", "Men's average, today",
                       "Gap today", "Women's average, after", "Men's average, after", "Gap after the lift",
                       "Women at men's role average", "of which role mix", "of which within role",
                       "5% or more after", "Gap after two reviews", "5% or more after two reviews"], height=44)
        r = 5
        ok = lambda: f"AND(C{r}>={R['min_cell']},D{r}>={R['min_cell']})"
        avg = lambda rng_, sex: (f'AVERAGEIFS({rng_},{R["e_c"]},$A{r},{R["e_grade"]},$B{r},{R["e_gen"]},"{sex}")')
        for c in self.countries:
            for g in self.grades:
                put(ws, f"A{r}", c, color=BLUE)
                put(ws, f"B{r}", g, color=BLUE)
                put(ws, f"C{r}", f'=COUNTIFS({R["e_c"]},A{r},{R["e_grade"]},B{r},{R["e_gen"]},"F")', fmt=COUNT)
                put(ws, f"D{r}", f'=COUNTIFS({R["e_c"]},A{r},{R["e_grade"]},B{r},{R["e_gen"]},"M")', fmt=COUNT)
                for letter, rng_, sex in (("E", R["e_sal"], "F"), ("F", R["e_sal"], "M"), ("H", R["e_after"], "F"),
                                          ("I", R["e_after"], "M"), ("K", R["e_menrole"], "F")):
                    put(ws, f"{letter}{r}", f'=IF({ok()},{avg(rng_, sex)},"")', fmt=EUR)
                put(ws, f"G{r}", f'=IF({ok()},1-E{r}/F{r},"")', fmt=PCT1, bold=True)
                put(ws, f"J{r}", f'=IF({ok()},1-H{r}/I{r},"")', fmt=PCT1, bold=True)
                put(ws, f"L{r}", f'=IF({ok()},1-K{r}/I{r},"")', fmt=PCT1)
                put(ws, f"M{r}", f'=IF({ok()},(K{r}-H{r})/I{r},"")', fmt=PCT1)
                put(ws, f"N{r}", f'=IF({ok()},IF(ABS(J{r})>={R["jpa"]},"Yes","No"),"n < {C.MIN_CELL}")')
                plan = lambda sex: f'AVERAGEIFS({R["i_pay2"]},{R["i_c"]},$A{r},{R["i_gr"]},$B{r},{R["i_g"]},"{sex}")'
                put(ws, f"O{r}", f'=IF({ok()},1-{plan("F")}/{plan("M")},"")', fmt=PCT1, bold=True)
                put(ws, f"P{r}", f'=IF({ok()},IF(ABS(O{r})>={R["jpa"]},"Yes","No"),"n < {C.MIN_CELL}")')
                v = gp.loc[(c, g), "gap_plan"]
                self.check("Equal value", f"{c} grade {g} gap after two reviews", None if v != v else v,
                           f"'Equal value'!O{r}")
                x = t.loc[(c, g)]
                self.check("Equal value", f"{c} grade {g} women", x["women"], f"'Equal value'!C{r}")
                for letter, key in (("G", "gap_before"), ("J", "gap_after"), ("L", "role_mix"), ("M", "within_role")):
                    v = x[key]
                    self.check("Equal value", f"{c} grade {g} {key.replace('_', ' ')}", None if v != v else v,
                               f"'Equal value'!{letter}{r}")
                r += 1
        for letter in ("N", "P"):
            ws.conditional_formatting.add(f"{letter}5:{letter}{r - 1}", CellIsRule(
                operator="equal", formula=['"Yes"'], fill=PatternFill("solid", fgColor="F5C6C2")))
        put(ws, f"A{r + 1}", "Gaps above zero favour men. The lift closes little of the gap: most of what is left is role "
                             "mix, women in the roles of a grade that today's bands pay least, paid inside the range "
                             "but low in it. Progression through the range (the Implementation sheet) is what closes it.",
            color=MUTED, italic=True)
        ws.freeze_panes = "C5"

    # ---- Job ads -----------------------------------------------------------------------------------
    def job_ads(self, ws):
        R, a = self.refs, self.o["ads"]
        title(ws, "Job advertisements: the pay range to publish (Article 5)",
              "The grade's range in local currency, rounded outwards; Poland advertises monthly gross pay, the others "
              "annual. Full-time equivalents.")
        widths(ws, {"A": 26, "B": 22, "C": 7, "D": 8, "E": 9, "F": 8, **{col(k): 12 for k in range(7, 13)}, "M": 46,
                    "N": 50, "O": 14, "P": 12, "Q": 90})
        header(ws, 4, ["Key", "Role", "Grade", "Country", "Currency", "Per", "Minimum, local", "Maximum, local",
                       "Annual from", "Annual to", "Monthly from", "Monthly to", "Text for the advertisement",
                       "As the local job market writes it", "Agreement floor, local", "Agreement level",
                       "After the range: variable pay and agreement"], height=30)
        r = 5
        for t in a.itertuples(index=False):
            put(ws, f"A{r}", f'=D{r}&"|"&C{r}')
            put(ws, f"B{r}", t.role, color=BLUE)
            dep, lev = t.department, t.job_level
            put(ws, f"C{r}", "=" + self.lookup(R["role_grade"], R["role_key"], f'"{dep}|{lev}"'), color=GREEN)
            put(ws, f"D{r}", t.country, color=BLUE)
            put(ws, f"E{r}", "=" + self.lookup(R["c_cur"], R["c_codes"], f"D{r}"), color=GREEN)
            put(ws, f"F{r}", "=" + self.lookup(R["c_period"], R["c_codes"], f"D{r}"), color=GREEN)
            put(ws, f"G{r}", "=" + self.lookup(R["st_min_l"], R["st_key"], f"A{r}"), color=GREEN, fmt=LOCAL)
            put(ws, f"H{r}", "=" + self.lookup(R["st_max_l"], R["st_key"], f"A{r}"), color=GREEN, fmt=LOCAL)
            ad_key = f'"{dep}|{lev}"'
            for letter, it, es, none in (("O", "lf_annual", "le_annual", "0"), ("P", "lf_level", "le_level", '""')):
                put(ws, f"{letter}{r}", (f'=IF(D{r}="IT",{self.lookup(R[it], R["lf_key"], ad_key)},'
                                         f'IF(D{r}="ES",{self.lookup(R[es], R["le_key"], ad_key)},{none}))'),
                    color=GREEN, fmt=LOCAL if letter == "O" else None)
            phrase = lambda key: self.lookup(R[f"p_{key}"], R["p_codes"], f"D{r}")
            pct = lambda ref: f'TEXT({ref}*100,"0")'
            bonus = self.lookup(R["t_bonus"], R["t_grades"], f"C{r}")
            car = self.lookup(R["b_car"], R["b_codes"], f"D{r}")
            car = f'IF(F{r}="month",ROUND({car}*{self.lookup(R["c_fx"], R["c_codes"], f"D{r}")}/12,-1),{car})'
            car = f'SUBSTITUTE(TEXT({car},"#,##0"),",",{self.lookup(R["l_sep"], R["l_codes"], f"D{r}")})'
            text = (f'IF({bonus}>0,"; "&SUBSTITUTE({phrase("bonus")},"{{p}}",{pct(bonus)}),"")'
                    f'&IF({self.lookup(R["t_car"], R["t_grades"], f"C{r}")}=1,"; "&SUBSTITUTE({phrase("car")},"{{n}}",{car}),"")'
                    f'&IF(P{r}="","",IF(P{r}="{C.EXECUTIVE}","; "&{phrase("executive")},'
                    f'"; "&SUBSTITUTE({phrase("agreement")},"{{l}}",P{r})))')
            if dep == C.COMMISSION_FAMILY:
                a_, b_ = text.split("&IF(", 1)
                text = f'{a_}&"; "&SUBSTITUTE({phrase("commission")},"{{p}}",{pct(R["t_commission"])})&IF({b_}'
            put(ws, f"Q{r}", f"=MID({text},3,300)")
            self.check("Job ads", f"{t.role} {t.country} package", t.package_local, f"'Job ads'!Q{r}")
            step = self.lookup(R["c_step"], R["c_codes"], f"D{r}")
            put(ws, f"I{r}", f"=ROUNDDOWN(MAX(G{r},O{r})/{step},0)*{step}", fmt=LOCAL)
            put(ws, f"J{r}", f"=ROUNDUP(H{r}/{step},0)*{step}", fmt=LOCAL)
            put(ws, f"K{r}", f"=ROUNDDOWN(MAX(G{r},O{r})/12/{R['month_step']},0)*{R['month_step']}", fmt=LOCAL)
            put(ws, f"L{r}", f"=ROUNDUP(H{r}/12/{R['month_step']},0)*{R['month_step']}", fmt=LOCAL)
            put(ws, f"M{r}", (f'=E{r}&" "&TEXT(IF(F{r}="month",K{r},I{r}),"#,##0")&" – "'
                              f'&TEXT(IF(F{r}="month",L{r},J{r}),"#,##0")&" gross per "&F{r}&", full time"'))
            lk = lambda key: self.lookup(R[key], R["l_codes"], f"D{r}")
            num = lambda ref: f'SUBSTITUTE(TEXT({ref},"#,##0"),",",{lk("l_sep")})'
            lo, hi = f'IF(F{r}="month",K{r},I{r})', f'IF(F{r}="month",L{r},J{r})'
            put(ws, f"N{r}", f'={lk("l_pre")}&{num(lo)}&" – "&{num(hi)}&{lk("l_suf")}')
            self.check("Job ads", f"{t.role} {t.country} text, local", t.text_local, f"'Job ads'!N{r}")
            for letter, key in (("I", "annual_min"), ("J", "annual_max"), ("K", "monthly_min"), ("L", "monthly_max")):
                self.check("Job ads", f"{t.role} {t.country} {key.replace('_', ' ')}", getattr(t, key), f"'Job ads'!{letter}{r}")
            self.check("Job ads", f"{t.role} {t.country} text", t.text, f"'Job ads'!M{r}")
            r += 1
        ws.freeze_panes = "C5"
        ws.auto_filter.ref = f"A4:Q{r - 1}"

    # ---- Reconciliation and cover ------------------------------------------------------------------
    def reconciliation(self, ws):
        title(ws, "Reconciliation: workbook formulas against the Python pipeline",
              "Column D was written by src/build_workbook.py from the pandas results; column E is the live formula.")
        widths(ws, {"A": 16, "B": 58, "C": 3, "D": 22, "E": 22, "F": 14, "G": 8})
        header(ws, 6, ["Area", "Item", "", "Python value", "Workbook value", "Difference", "Match"])
        first, last = 7, 6 + len(self.checks)
        put(ws, "B3", (f'=IF(COUNTIF(G{first}:G{last},"No")=0,"All "&COUNTA(B{first}:B{last})&" checks match",'
                       f'COUNTIF(G{first}:G{last},"No")&" of "&COUNTA(B{first}:B{last})&" checks do not match")'),
            bold=True, size=12)
        for r, (area, item, value, ref) in enumerate(self.checks, start=first):
            put(ws, f"A{r}", area)
            put(ws, f"B{r}", item)
            fmt = "0.000000" if isinstance(value, float) else None
            # 12 significant digits: the last binary digit of a float can differ between platforms
            # (here, an exp of a mean of logs), which would make the file differ; the check allows 1e-9
            stored = float(f"{value:.12g}") if isinstance(value, float) else value
            put(ws, f"D{r}", stored, color=BLUE, fmt=fmt)
            put(ws, f"E{r}", f"={ref}", color=GREEN, fmt=fmt)
            put(ws, f"F{r}", f'=IF(AND(ISNUMBER(D{r}),ISNUMBER(E{r})),E{r}-D{r},"")', fmt="0.0E+00")
            put(ws, f"G{r}", (f'=IF(AND(D{r}="",E{r}=""),"Yes",IF(AND(ISNUMBER(D{r}),ISNUMBER(E{r})),'
                              f'IF(ABS(E{r}-D{r})<=1E-9*MAX(1,ABS(D{r})),"Yes","No"),IF(D{r}=E{r},"Yes","No")))'))
        for text, colour in (("Yes", "D5ECDC"), ("No", "F5C6C2")):
            ws.conditional_formatting.add(f"G{first}:G{last}", CellIsRule(operator="equal", formula=[f'"{text}"'],
                                                                         fill=PatternFill("solid", fgColor=colour)))
        ws.freeze_panes = "A7"
        self.recon_result = "Reconciliation!B3"

    def cover(self, ws, names):
        widths(ws, {"A": 3, "B": 24, "C": 100})
        put(ws, "B2", "Equal-Value Pay Ranges", bold=True, size=18)
        put(ws, "B3", "From family-based bands to one range per grade and country, priced on Eurostat market data",
            color=MUTED, size=12)
        put(ws, "B5", "What it does", bold=True, size=11)
        lines = [
            "Grades 36 roles on the four Article 4(4) criteria, so roles of equal value share a grade across families.",
            "Prices the market for each role's occupation in Italy, Poland, Germany and Spain from Eurostat's 2022 "
            "earnings survey, aged to mid-2026, with a large-employer premium.",
            "Builds one range per grade and country: the current progression between grades, the market level, a "
            "policy spread.",
            "Places every employee against the new range, costs the move, and prints the range for each job "
            "advertisement (Article 5).",
            "Adds bonus, commission, allowances and benefits, and checks the ranges against the Italian and Spanish "
            "collective agreements, executives included.",
        ]
        for i, text in enumerate(lines, start=6):
            put(ws, f"C{i}", text)
        put(ws, "B12", "How to read it", bold=True, size=11)
        for i, (label, meaning, colour, fill) in enumerate([
            ("Blue text", "an input", BLUE, None), ("Black text", "a formula", INK, None),
            ("Green text", "a link to another sheet", GREEN, None),
            ("Yellow fill", "a key assumption: spreads, positioning, the update to mid-2026", INK, YELLOW)], start=13):
            put(ws, f"B{i}", label, color=colour, fill=fill)
            put(ws, f"C{i}", meaning)
        put(ws, "B18", "Sheets", bold=True, size=11)
        purpose = {
            "Summary": "Payroll against market, positions against the new ranges, costs, by country, gender and family.",
            "Equal value": "The women's pay gap in each grade, today, after the lift to the minimum and after two "
                           "reviews, split into role mix and pay within the same role.",
            "Implementation": "Two pay reviews: ranges that move with the market, merit by matrix within the budget, "
                              "catch-up to the minimum, lump sums above the maximum, and what each costs.",
            "Total pay": "Bonus, commission, allowances and benefits: by country, in the gap of each grade, and the Sales "
                         "commission against the minimum.",
            "Package": "The offer behind each grade: base range, target cash range and benefits.",
            "Executives": "Italy's executives against the CCNL Dirigenti Terziario: minimum, contractual rises and cost.",
            "Structure": "Grade index, country level and the 28 ranges, with a chart per country.",
            "Job ads": "The range to publish for every role in every country, and the sentence for the advertisement.",
            "Legal floors": "Statutory minimum wages, and every role's range against the national agreement in Italy and "
                            "Spain.",
            "Employees": "One row per employee: current band, new range, compa-ratio, status, cost.",
            "Roles": "Job evaluation scores, points, grade and market occupation for the 36 roles.",
            "Current bands": "The company's midpoints today, by country, family and level.",
            "Market": "Eurostat earnings, labour cost index and large-employer premium.",
            "Settings": "Factor weights, grades, spreads, positioning, bonus, benefits, currency and advert wording.",
            "Reconciliation": "Each figure checked against the Python pipeline.",
        }
        for i, n in enumerate(names[1:], start=19):
            cell = put(ws, f"B{i}", n, color="1F5FA8")
            cell.hyperlink = Hyperlink(ref=cell.coordinate, location=f"'{n}'!A1")
            put(ws, f"C{i}", purpose[n])
        r = 19 + len(names)
        put(ws, f"B{r}", "Check", bold=True, size=11)
        put(ws, f"C{r}", f"={self.recon_result}", color=GREEN, bold=True)
        put(ws, f"B{r + 2}", "Data", bold=True, size=11)
        put(ws, f"C{r + 2}", "Employees are synthetic: the organisation analysed in hr-people-analytics, with its current "
                             "bands. Market figures are real: Eurostat, retrieved on the dates in data/raw/eurostat.",
            wrap=True)
        ws.row_dimensions[r + 2].height = 28
        put(ws, f"B{r + 3}", "Limits", bold=True, size=11)
        put(ws, f"C{r + 3}", "Occupations are ISCO major groups and earnings are means, not medians: a real engagement "
                             "prices jobs on salary surveys matched by job and level. See docs/method.md.", wrap=True)
        ws.row_dimensions[r + 3].height = 28
        put(ws, f"B{r + 5}", "Domenico Perroni", color=MUTED)
        cell = put(ws, f"C{r + 5}", REPO, color="1F5FA8")
        cell.hyperlink = REPO


def build(out: dict | None = None, path: Path = OUTPUT) -> Model:
    out = model.run() if out is None else out
    m = Model(out)
    m.build(path)
    return m


def main() -> None:
    m = build()
    print(f"workbook: {len(m.checks)} reconciliation checks -> {OUTPUT.relative_to(OUTPUT.parents[1])}")


if __name__ == "__main__":
    main()
