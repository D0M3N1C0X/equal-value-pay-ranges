"""
The range builder's method, on any employer's payroll: the reference the browser tool (web/engine.js) is checked
against, case by case (tests/js/check_engine.mjs).

Each worker gets a grade from the job evaluation (points on the four criteria of Article 4, or a category column
already in the payroll). In each country, each grade gets one range:

- anchored on the employer's own pay: the midpoint is the geometric mean of full-time pay in the grade, as the
  worked example averages its bands, then at least MIN_PROGRESSION above the grade below; a grade with nobody in it
  gets no range;
- or anchored on the market: the midpoints of the worked example's structure, priced on Eurostat for large employers,
  where the country is one of its four.

The spread by grade sets minimum and maximum around the midpoint, as in model.structure. Every worker is placed
against the range: below the minimum, within, above the maximum; what lifting everyone to the minimum costs, women
and men apart; and for every role, the range to publish in a job advert, rounded outwards.

Where the payroll also holds them, two more checks. Bonus, commission, allowances and benefits (PARTS, amounts of the
year) give the women's gap in each grade in base pay and in total pay, split into what each part adds. A collective
agreement's minimum, given as an amount or looked up from the level in the tables this repository holds (Italy, Spain),
gives who is paid below it, and the advertised range never starts under it.
"""
import math

import config as C

GRADE_LETTERS = [g for _, g in C.GRADES]
PARTS = [*C.COMPONENTS, "benefits"]
LEVEL_ALIASES = {"QUADRO": "QUADRI", "Q": "QUADRI", "DIRIGENTI": "DIRIGENTE"}


def grade_for(points: float) -> str | None:
    hits = [g for floor, g in C.GRADES if points >= floor]
    return hits[-1] if hits else None


def grade_of_category(label: object) -> str | None:
    """'Cat C', 'C' or 'grade c' -> 'C', as the kit's tool writes its categories."""
    s = str(label or "").strip().upper()
    for prefix in ("CATEGORY", "CATEGORIA", "CAT", "GRADE", "GRADO"):
        if s.startswith(prefix):
            s = s[len(prefix):].strip(" .:-")
    return s if s in GRADE_LETTERS else None


def grades_from_grid(grid: list[dict]) -> dict:
    return {g["role"]: grade_for(sum(float(g[f]) * w for f, w in C.FACTOR_WEIGHTS.items())) for g in grid}


def agreement_level(label: object) -> str:
    """'Livello 4', '4' or 'nivel 4' -> '4'; 'Quadro' -> 'QUADRI'; 'Dirigente' -> 'DIRIGENTE'."""
    s = str(label or "").strip().upper()
    for prefix in ("LIVELLO", "LEVEL", "NIVEL", "LIV", "GRUPO"):
        if s.startswith(prefix):
            s = s[len(prefix):].strip(" .:-")
            break
    return LEVEL_ALIASES.get(s, s)


def floor_of(w: dict, agreements: dict) -> float | None:
    """The agreement's minimum for a full-time year: the payroll's own figure first, then the country's table."""
    own = w.get("agreement_min") or 0
    return own if own > 0 else agreements.get(w["country"], {}).get(agreement_level(w.get("agreement_level")))


def structure(workers: list[dict], anchor: str, market: dict) -> dict:
    """{country: {grade: {min, mid, max, n, source}}}"""
    out = {}
    for c in sorted({w["country"] for w in workers}):
        rows, prev = {}, None
        use_market = anchor == "market" and c in market
        for g in GRADE_LETTERS:
            pay = [w["base_pay"] / w["fte"] for w in workers if w["country"] == c and w["grade"] == g]
            if use_market:
                mid = market[c][g]
            elif pay:
                mid = math.exp(sum(math.log(x) for x in pay) / len(pay))
                if prev is not None:
                    mid = max(mid, prev * (1 + C.MIN_PROGRESSION))
                prev = mid
            else:
                continue
            s = C.SPREAD[g]
            lo = mid * 2 / (2 + s)
            rows[g] = {"min": lo, "mid": mid, "max": lo * (1 + s), "n": len(pay),
                       "source": "market" if use_market else "own"}
        out[c] = rows
    return out


def place(workers: list[dict], st: dict, agreements: dict) -> list[dict]:
    out = []
    for w in workers:
        r = st[w["country"]].get(w["grade"])
        fte_pay = w["base_pay"] / w["fte"]
        status = "below" if fte_pay < r["min"] else "above" if fte_pay > r["max"] else "within"
        floor = floor_of(w, agreements)
        out.append({"worker_id": w["worker_id"], "status": status, "compa": fte_pay / r["mid"],
                    "to_min": max(r["min"] - fte_pay, 0) * w["fte"], "above_max": max(fte_pay - r["max"], 0) * w["fte"],
                    "floor": floor, "to_floor": max((floor or 0) - fte_pay, 0) * w["fte"]})
    return out


def _totals(pairs: list[tuple[dict, dict]]) -> dict:
    women = [(w, p) for w, p in pairs if w["gender"] == "F"]
    men = [(w, p) for w, p in pairs if w["gender"] == "M"]
    below = lambda xs: sum(1 for _, p in xs if p["status"] == "below")
    return {
        "workers": len(pairs), "women": len(women), "men": len(men),
        "below": below(pairs), "below_women": below(women), "below_men": below(men),
        "above": sum(1 for _, p in pairs if p["status"] == "above"),
        "to_min": sum(p["to_min"] for _, p in pairs), "to_min_women": sum(p["to_min"] for _, p in women),
        "above_max": sum(p["above_max"] for _, p in pairs),
        "compa": sum(p["compa"] for _, p in pairs) / len(pairs),
    }


def summary(workers: list[dict], placed: list[dict]) -> dict:
    return {c: _totals([(w, p) for w, p in zip(workers, placed) if w["country"] == c])
            for c in sorted({w["country"] for w in workers})}


def agreement_check(workers: list[dict], placed: list[dict]) -> dict:
    """Who has an agreement minimum, who is paid below it, and what lifting them to it costs, by country."""
    out = {}
    for c in sorted({w["country"] for w in workers}):
        with_floor = [p for w, p in zip(workers, placed) if w["country"] == c and p["floor"] is not None]
        out[c] = {"checked": len(with_floor), "below": sum(1 for p in with_floor if p["to_floor"] > 0),
                  "to_floor": sum(p["to_floor"] for p in with_floor)}
    return out


def total_pay(workers: list[dict]) -> dict:
    """{country: {base, parts, grades: {grade: gaps in base and total pay, and what each part adds}}}"""
    out = {}
    full = lambda w, k: (w["base_pay"] if k == "base" else w.get(k) or 0.0) / w["fte"]
    mean = lambda xs, k: sum(full(w, k) for w in xs) / len(xs)
    for c in sorted({w["country"] for w in workers}):
        here = [w for w in workers if w["country"] == c]
        grades = {}
        for g in GRADE_LETTERS:
            f = [w for w in here if w["grade"] == g and w["gender"] == "F"]
            m = [w for w in here if w["grade"] == g and w["gender"] == "M"]
            if len(f) < C.MIN_CELL or len(m) < C.MIN_CELL:
                continue
            top = sum(mean(m, k) for k in ("base", *PARTS))
            adds = {k: (mean(m, k) - mean(f, k)) / top for k in ("base", *PARTS)}
            grades[g] = {"women": len(f), "men": len(m), "base_gap": 1 - mean(f, "base") / mean(m, "base"),
                         "total_gap": sum(adds.values()), "adds": adds}
        out[c] = {"base": sum(w["base_pay"] for w in here),
                  "parts": {k: sum(w.get(k) or 0.0 for w in here) for k in PARTS}, "grades": grades}
    return out


def round_out(lo: float, hi: float, step: float) -> list[float]:
    return [math.floor(lo / step) * step, math.ceil(hi / step) * step]


def local_text(country: str, lo: float, hi: float) -> str | None:
    """The advertised range as the country's job market writes it (config.AD_LOCAL); None for other countries."""
    rule = C.AD_LOCAL.get(country)
    if rule is None:
        return None
    n = lambda x: f"{x:,.0f}".replace(",", rule["sep"])
    return f"{rule['prefix']}{n(lo)} – {n(hi)}{rule['suffix']}"


def adverts(workers: list[dict], st: dict, agreements: dict) -> list[dict]:
    """The range to publish for each role. Where people in it have an agreement minimum, the range starts no lower than
    the highest of them; `agreement` names the agreement and level when the table gave one level for the whole role."""
    rows = []
    for c, grades in st.items():
        cur = C.CURRENCY.get(c, "EUR")
        roles = sorted({(w["role"], w["grade"]) for w in workers if w["country"] == c})
        for role, g in roles:
            people = [w for w in workers if w["country"] == c and w["role"] == role and w["grade"] == g]
            floors = [x for w in people if (x := floor_of(w, agreements)) is not None]
            lo = max([grades[g]["min"], *floors])
            hi = max(grades[g]["max"], lo)
            table = agreements.get(c, {})
            levels = sorted({n for w in people if (n := agreement_level(w.get("agreement_level"))) in table})
            named = None
            if len(levels) == 1:
                t = C.AD_PACKAGE[c]
                named = t["executive"] if levels[0] == C.EXECUTIVE.upper() else t["agreement"].format(l=levels[0].capitalize())
            period = C.AD_PERIOD.get(c, "year")
            annual = round_out(lo, hi, C.AD_STEP.get(cur, C.AD_STEP["EUR"]))
            monthly = round_out(lo / 12, hi / 12, C.AD_MONTHLY_STEP)
            rows.append({"country": c, "role": role, "grade": g, "currency": cur, "period": period,
                         "annual": annual, "monthly": monthly, "floor": max(floors) if floors else None, "agreement": named,
                         "local": local_text(c, *(monthly if period == "month" else annual))})
    return rows


def run(workers: list[dict], grid: list[dict] | None, anchor: str, market: dict,
        agreements: dict | None = None) -> dict:
    """workers: worker_id, country, role, gender (F, M or other), base_pay, fte and optionally category, the PARTS of
    pay, agreement_level and agreement_min. agreements: {country: {level: annual minimum}}, to look the levels up in."""
    agreements = agreements or {}
    grades = grades_from_grid(grid) if grid else {}
    graded, unplaced = [], 0
    for w in workers:
        g = grades.get(w["role"]) if grid else grade_of_category(w.get("category"))
        if g is None or not w["base_pay"] > 0 or not w["fte"] > 0:
            unplaced += 1
            continue
        graded.append({**w, "grade": g})
    st = structure(graded, anchor, market)
    placed = place(graded, st, agreements)
    return {"structure": st, "placed": placed, "summary": summary(graded, placed),
            "adverts": adverts(graded, st, agreements), "agreement": agreement_check(graded, placed),
            "pay": total_pay(graded),
            "unplaced": unplaced}
