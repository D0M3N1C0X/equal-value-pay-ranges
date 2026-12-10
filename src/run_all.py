"""
The whole model in one command:

    python src/run_all.py

roles and market -> grade index and ranges -> every employee's position -> Excel model -> report
and figures -> pay range finder and Tableau extracts -> range builder (web/). Deterministic: the same inputs give the same
outputs.
"""
import time

import build_brief
import build_report
import build_site
import build_tool
import build_workbook
import model
import report_html
import robustness


def main() -> None:
    start = time.perf_counter()
    out = model.run()
    m = build_workbook.build(out)
    print(f"workbook -> deliverables/equal_value_pay_ranges.xlsx ({len(m.checks)} reconciliation checks)")
    rob = robustness.write()
    print(f"robustness -> reports/robustness.csv ({len(rob) - 1} scenarios)")
    facts = build_report.write(out, rob)
    report_html.build()
    build_brief.build(out, facts, rob)
    print("report -> reports/report.md, reports/index.html, reports/figures/; brief -> deliverables/brief.html")
    build_site.write_site(out)
    build_site.write_tableau(out)
    print("site -> site/ads.html; tableau -> tableau/*.csv")
    build_tool.write_inputs(out)
    print(f"range builder -> web/; {build_tool.write_vectors(out)} cases for the JavaScript check")
    print(f"done in {time.perf_counter() - start:.1f}s")


if __name__ == "__main__":
    main()
