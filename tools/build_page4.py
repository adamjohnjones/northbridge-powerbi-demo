"""Generate Page 4 (Data trust) of the Northbridge Demo report in PBIR format.

Run with Power BI Desktop CLOSED (after build_page1.py), then open "Northbridge Demo.pbip".
Pass --open-here to make the report open on this page.
"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_page1 import (  # noqa: E402
    DEF, NAVY_DARK, GREY_TEXT, PAGE_BG, MAGENTA, TEAL, SCHEMA,
    b, color, container_objects, d, lit, measure, proj_column, proj_measure, visual, write,
)

PAGE4_ID = "d9f1a3c5e7b9d1f3a5c7"
AMBER = "#F2A93B"


def build_page4():
    page_dir = DEF / "pages" / PAGE4_ID
    shutil.rmtree(page_dir, ignore_errors=True)
    write(page_dir / "page.json", {
        "$schema": f"{SCHEMA}/page/2.1.0/schema.json",
        "name": PAGE4_ID,
        "displayName": "Data trust",
        "displayOption": "FitToPage",
        "height": 720,
        "width": 1280,
        "objects": {
            "background": [{"properties": {"color": color(PAGE_BG), "transparency": d(0)}}],
            "outspace": [{"properties": {"color": color(PAGE_BG), "transparency": d(0)}}],
        },
    })

    # page order: Data trust is always last
    pages_file = DEF / "pages" / "pages.json"
    pages = json.loads(pages_file.read_text(encoding="utf-8-sig"))
    order = [p for p in pages["pageOrder"] if p != PAGE4_ID] + [PAGE4_ID]
    pages["pageOrder"] = order
    if "--open-here" in sys.argv:
        pages["activePageName"] = PAGE4_ID
    write(pages_file, pages)

    tab = iter(range(1, 100))

    def v(*args, **kwargs):
        visual(*args, page=PAGE4_ID, tab=next(tab), **kwargs)

    v("title", "textbox", (20, 8, 1240, 64), None, objects={
        "general": [{"properties": {"paragraphs": [
            {"textRuns": [{"value": "5 of 8 data checks pass; accounting sync failures are the one red flag",
                           "textStyle": {"fontFamily": "Segoe UI Semibold", "fontSize": "20pt", "color": NAVY_DARK}}]},
            {"textRuns": [{"value": "Data trust · Can I believe these numbers? · Sample data (fictional company)",
                           "textStyle": {"fontFamily": "Segoe UI", "fontSize": "10pt", "color": GREY_TEXT}}]},
        ]}}]}, cobjects=container_objects(background=False))

    # KPI row: check counts by status + last refreshed
    cards = [
        ("Checks Green", "Checks green", TEAL, None),
        ("Checks Amber", "Checks amber (monitor)", AMBER, None),
        ("Checks Red", "Checks red (action needed)", MAGENTA, None),
        ("Last Refreshed", "Last refreshed", NAVY_DARK, 20),
    ]
    for i, (m, label, col, size) in enumerate(cards):
        key = "".join(ch for ch in m if ch.isalnum())
        v(f"kpi{key}", "card", (20 + i * 312, 80, 302, 90), None,
          query={"queryState": {"Values": {"projections": [proj_measure(m, label)]}}},
          objects={
              "labels": [{"properties": {"color": color(col), "fontSize": d(size or 28)}}],
              "categoryLabels": [{"properties": {"show": b(True), "color": color(GREY_TEXT), "fontSize": d(11)}}],
          }, cobjects=container_objects())

    # Checks table with RAG status
    v("tableChecks", "tableEx", (20, 180, 1240, 380), None,
      query={"queryState": {"Values": {"projections": [
          proj_measure("DQ Status Label", "Status"),
          {**proj_column("dq_checks", "check"), "displayName": "Check"},
          {**proj_column("dq_checks", "table"), "displayName": "Table"},
          proj_measure("DQ Issues", "Issues / value"),
          proj_measure("DQ Source", "Source"),
          proj_measure("DQ Checked At", "Checked at"),
      ]}}},
      objects={
          "columnHeaders": [{"properties": {"fontColor": color(NAVY_DARK), "bold": b(True), "fontSize": d(12)}}],
          "values": [
              {"properties": {"fontColor": color(NAVY_DARK), "fontSize": d(12)}},
              {"properties": {"fontColor": {"solid": {"color": {"expr": measure("DQ Status Colour")}}}},
               "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}],
                            "metadata": "_Measures.DQ Status Label"}},
          ],
          "total": [{"properties": {"totals": b(False)}}],
          "grid": [{"properties": {"rowPadding": d(6)}}],
      },
      cobjects=container_objects("Data-quality checks"))

    # Explainer text
    v("explainer", "textbox", (20, 570, 1240, 138), None, objects={
        "general": [{"properties": {"paragraphs": [
            {"textRuns": [{"value": "Checks run automatically after every refresh.",
                           "textStyle": {"fontFamily": "Segoe UI Semibold", "fontSize": "14pt", "color": NAVY_DARK}}]},
            {"textRuns": [{"value": "Sales, Stock and Product checks are recalculated by the model each time the data refreshes. "
                                    "Pipeline checks come from the integration log (sample values in this demo).",
                           "textStyle": {"fontFamily": "Segoe UI", "fontSize": "11pt", "color": GREY_TEXT}}]},
            {"textRuns": [{"value": "Green = no issues · Amber = minor, monitor (up to 1% of rows) · Red = action needed",
                           "textStyle": {"fontFamily": "Segoe UI", "fontSize": "11pt", "color": GREY_TEXT}}]},
        ]}}]}, cobjects=container_objects())


if __name__ == "__main__":
    build_page4()
    print("Page 4 written to", DEF / "pages" / PAGE4_ID)
