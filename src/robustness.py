"""
How far the answer moves when an assumption moves: each one set low and high in turn, the rest as in config.py, and
the whole model run again. Python only: the workbook is the live version of the same exercise (change a yellow cell).

Measured on what the report asks the head of reward to decide on: the cost of bringing everyone to the new
minimum, how many people that is, the pay above the new maximum, the catch-up over the two reviews, and how many
grades are left with a gender gap of 5% or more, either way, after them.

    python src/robustness.py      # writes reports/robustness.csv and the tornado chart
"""
from contextlib import contextmanager

import pandas as pd

import config as C
import model

OUTPUT = C.REPORTS / "robustness.csv"


@contextmanager
def patched(obj, **values):
    old = {k: getattr(obj, k) for k in values}
    try:
        for k, v in values.items():
            setattr(obj, k, v)
        yield
    finally:
        for k, v in old.items():
            setattr(obj, k, v)


def _premium(value):
    return patched(model, premium=lambda: value)


def scenarios() -> list[tuple[str, str, str, object]]:
    """(driver, low label, high label, a function of 'low'/'high' returning the context that applies it)."""
    ratios = model.premium_table()["ratio"]
    spread = lambda d: {g: s + d for g, s in C.SPREAD.items()}
    every = lambda v: {c: v for c in C.ENTITIES}
    return [
        ("Range spread", "10 points narrower", "10 points wider",
         lambda s: patched(C, SPREAD=spread(-0.10 if s == "low" else 0.10))),
        ("Positioning or market level", "95% of market", "105% of market",
         lambda s: patched(C, POSITIONING=every(0.95 if s == "low" else 1.05))),
        ("Large-employer premium", "none", f"highest published, {ratios.max() - 1:.0%}",
         lambda s: _premium(1.0 if s == "low" else float(ratios.max()))),
        ("Progression between grades", "5%", "11%",
         lambda s: patched(C, MIN_PROGRESSION=0.05 if s == "low" else 0.11)),
        ("Update to mid-2026", "none", "a full year",
         lambda s: patched(C, UPDATE_YEARS=0.0 if s == "low" else 1.0)),
        ("Euro against zloty", "5% weaker zloty", "5% stronger zloty",
         lambda s: patched(C, EUR_PLN=C.EUR_PLN * (1.05 if s == "low" else 0.95))),
        ("Merit budget", "half", "one and a half times",
         lambda s: patched(C, MERIT_BUDGET={c: b * (0.5 if s == "low" else 1.5) for c, b in C.MERIT_BUDGET.items()})),
        ("Catch-up at the first review", "a quarter of the gap", "all of it",
         lambda s: patched(C, CATCH_UP=[0.25 if s == "low" else 1.0, 1.0])),
    ]


def measures(o: dict) -> dict:
    s, plan = o["summary"], o["plan_summary"]
    return {"to_min": s["to_min"].sum(), "below": int(s["below"].sum()), "above_max": s["above_max"].sum(),
            "catch_up": plan["catch_up"].sum(), "grades_flagged": int(o["gaps_plan"]["flag_plan"].sum())}


def run() -> pd.DataFrame:
    base = measures(model.run())
    rows = [{"driver": "As in config.py", "setting": "base", "label": "", **base}]
    for driver, low, high, apply in scenarios():
        for side, label in (("low", low), ("high", high)):
            with apply(side):
                rows.append({"driver": driver, "setting": side, "label": label, **measures(model.run())})
    return pd.DataFrame(rows)


def write(t: pd.DataFrame | None = None) -> pd.DataFrame:
    t = run() if t is None else t
    t.round(2).to_csv(OUTPUT, index=False)
    return t


if __name__ == "__main__":
    print(write().to_string())
