"""The range builder (web/): its inputs come from the model, its JavaScript is checked against own_ranges.py, and
the page keeps its promise that nothing leaves the computer."""
import itertools
import json
import re

import build_tool
import config as C
import model
import own_ranges

WEB = C.ROOT / "web"
STEP_BAR = [
    "https://d0m3n1c0x.github.io/where-pay-transparency-bites/dashboard/",
    "https://d0m3n1c0x.github.io/pay-transparency-readiness-kit/tool/",
    "https://d0m3n1c0x.github.io/equal-value-pay-ranges/tool/",
    "https://d0m3n1c0x.github.io/pay-transparency-readiness-kit/path/#report",
]


def test_inputs_come_from_the_model():
    committed = json.loads((WEB / "inputs.json").read_text(encoding="utf-8"))
    assert committed == json.loads(json.dumps(build_tool.cfg(model.run())))


def test_javascript_cases_are_current(tmp_path, monkeypatch):
    committed = build_tool.VECTORS.read_text(encoding="utf-8")
    monkeypatch.setattr(build_tool, "VECTORS", tmp_path / "v.json")
    build_tool.write_vectors(model.run())
    assert (tmp_path / "v.json").read_text(encoding="utf-8") == committed


def test_market_anchor_reproduces_the_worked_example():
    """On the sample with market midpoints, the builder's ranges are the structure of the report."""
    out = model.run()
    r = own_ranges.run(build_tool.sample(out), build_tool.grid(), "market", build_tool.market(out))
    st = out["structure"].set_index(["country", "grade"])
    for c, grades in r["structure"].items():
        for g, x in grades.items():
            assert abs(x["min"] - st.loc[(c, g), "min_local"]) < 1e-6 * x["min"]
            assert abs(x["max"] - st.loc[(c, g), "max_local"]) < 1e-6 * x["max"]
    assert r["unplaced"] == 0


def test_own_anchor_rises_by_grade():
    out = model.run()
    r = own_ranges.run(build_tool.sample(out), build_tool.grid(), "own", build_tool.market(out))
    for grades in r["structure"].values():
        mids = [x["mid"] for x in grades.values()]
        assert all(b >= a * (1 + C.MIN_PROGRESSION) - 1e-9 for a, b in itertools.pairwise(mids))


def _workers(n=5, **men):
    women = [{"worker_id": f"w{i}", "country": "IT", "role": "Agent", "category": "B", "gender": "F", "base_pay": 20_000.0,
              "fte": 0.5 if i == 0 else 1.0} for i in range(n)]
    women[0]["base_pay"] = 10_000.0
    return women + [{**w, "worker_id": f"m{i}", "gender": "M", "fte": 1.0, "base_pay": 20_000.0, **men}
                    for i, w in enumerate(women)]


def test_equal_base_pay_can_hide_a_gap_in_total_pay():
    r = own_ranges.run(_workers(bonus=2_000.0, commission=3_000.0), None, "own", {})
    g = r["pay"]["IT"]["grades"]["B"]
    assert g["base_gap"] == 0 and abs(g["total_gap"] - 0.2) < 1e-12
    assert abs(g["adds"]["bonus"] - 0.08) < 1e-12 and abs(g["adds"]["commission"] - 0.12) < 1e-12
    assert own_ranges.run(_workers(C.MIN_CELL - 1), None, "own", {})["pay"]["IT"]["grades"] == {}


def test_agreement_minimum_from_the_file_or_the_table():
    tables = build_tool.agreements()
    w = _workers(agreement_level="Livello 4")
    r = own_ranges.run(w, None, "own", {}, tables)
    floor = tables["IT"]["4"]
    assert r["agreement"]["IT"] == {"checked": 5, "below": 5, "to_floor": 5 * (floor - 20_000)}
    ad = r["adverts"][0]
    assert ad["annual"][0] == floor // 500 * 500 and ad["agreement"] == "CCNL Terziario Confcommercio, livello 4"
    assert own_ranges.run(w, None, "own", {})["agreement"]["IT"]["checked"] == 0      # no table, no guess
    own = own_ranges.floor_of({"country": "IT", "agreement_level": "4", "agreement_min": 21_000}, tables)
    assert own == 21_000
    assert [own_ranges.agreement_level(x) for x in ("Quadro", "dirigenti", "nivel 6", None)] == ["QUADRI", "DIRIGENTE", "6", ""]


def test_category_labels_as_the_kit_writes_them():
    assert [own_ranges.grade_of_category(x) for x in ("Cat C", "C", "grade d", "Categoria e", "Z", None)] == \
        ["C", "C", "D", "E", None, None]


def test_every_text_in_both_languages():
    page = (WEB / "index.html").read_text(encoding="utf-8")
    app = (WEB / "app.js").read_text(encoding="utf-8")
    keys = set(re.findall(r'data-i18n="(\w+)"', page)) | set(re.findall(r'data-i18n-attr="[\w-]+:(\w+)"', page))
    assert [k for k in sorted(keys) if len(re.findall(rf"\b{k}:", app)) < 2] == []


def test_the_page_loads_nothing_from_outside():
    page = (WEB / "index.html").read_text(encoding="utf-8")
    assert not re.search(r'<(script|link|img|iframe)[^>]+(src|href)="https?://', page)
    for js in WEB.rglob("*.js"):
        text = js.read_text(encoding="utf-8")
        assert "goatcounter" not in text.lower()
        assert not re.search(r"fetch\(\s*[\"'`]https?:", text), js.name


def test_the_step_bar_marks_step_three():
    page = (WEB / "index.html").read_text(encoding="utf-8")
    nav = re.search(r'<nav class="ptp".*?</nav>', page, re.DOTALL).group(0)
    assert re.findall(r'<li><a href="([^"]+)"', nav) == STEP_BAR
    assert re.findall(r'<a href="([^"]+)" aria-current="step"', nav) == [STEP_BAR[2]]
