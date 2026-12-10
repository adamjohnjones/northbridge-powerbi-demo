"""Generate Page 3 (Stock health) of the Northbridge Demo report in PBIR format.

Run with Power BI Desktop CLOSED (after build_page1.py), then open "Northbridge Demo.pbip".
All stock measures used here are the "(Latest)" ones, which pick the latest month-end
snapshot in the current filter context, so no page filter is needed.
"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_page1 import (  # noqa: E402
    DEF, NAVY_DARK, GREY_TEXT, PAGE_BG, MAGENTA, SCHEMA,
    b, color, container_objects, d, lit, measure, proj_column, proj_measure, s, visual, write,
)

PAGE3_ID = "b7e2c4a9d1f3e5a7c9b2"


def build_page3():
    page_dir = DEF / "pages" / PAGE3_ID
    shutil.rmtree(page_dir, ignore_errors=True)
    write(page_dir / "page.json", {
        "$schema": f"{SCHEMA}/page/2.1.0/schema.json",
        "name": PAGE3_ID,
        "displayName": "Stock health",
        "displayOption": "FitToPage",
        "height": 720,
        "width": 1280,
        "objects": {
            "background": [{"properties": {"color": color(PAGE_BG), "transparency": d(0)}}],
            "outspace": [{"properties": {"color": color(PAGE_BG), "transparency": d(0)}}],
        },
    })

    # page order: keep Page 1 first, Page 3 after it (Page 2 will slot in between later)
    pages_file = DEF / "pages" / "pages.json"
    pages = json.loads(pages_file.read_text(encoding="utf-8-sig"))
    order = [p for p in pages["pageOrder"] if p != PAGE3_ID]
    order.append(PAGE3_ID)
    pages["pageOrder"] = order
    if "--open-here" in sys.argv:
        pages["activePageName"] = PAGE3_ID
    write(pages_file, pages)

    tab = iter(range(1, 100))

    def v(*args, **kwargs):
        visual(*args, page=PAGE3_ID, tab=next(tab), **kwargs)

    # Title (insight, not topic)
    v("title", "textbox", (20, 8, 1040, 64), None, objects={
        "general": [{"properties": {"paragraphs": [
            {"textRuns": [{"value": "36% of stock lines are below reorder level, yet 82% of stock value sits in slow movers",
                           "textStyle": {"fontFamily": "Segoe UI Semibold", "fontSize": "20pt", "color": NAVY_DARK}}]},
            {"textRuns": [{"value": "Stock health · latest month-end snapshot · Months of cover = units on hand ÷ units sold that month · Sample data (fictional company)",
                           "textStyle": {"fontFamily": "Segoe UI", "fontSize": "10pt", "color": GREY_TEXT}}]},
        ]}}]}, cobjects=container_objects(background=False))

    # "As of" date card, so the snapshot date is never stale
    v("asOf", "card", (1080, 12, 180, 56), None,
      query={"queryState": {"Values": {"projections": [proj_measure("Latest Snapshot Date", "Stock as of")]}}},
      objects={
          "labels": [{"properties": {"color": color(NAVY_DARK), "fontSize": d(14)}}],
          "categoryLabels": [{"properties": {"show": b(True), "color": color(GREY_TEXT), "fontSize": d(9)}}],
      }, cobjects=container_objects())

    # KPI cards
    cards = [
        ("Stock Value (Latest)", "Stock value", 1000000, 2, NAVY_DARK),
        ("% Below Reorder (Latest)", "Lines below reorder level", 1, 1, MAGENTA),
        ("Months of Cover (Latest)", "Avg months of cover", 1, 1, NAVY_DARK),
        ("Overstock Value (Latest)", "Tied up in slow movers (>6 months)", 1000000, 2, MAGENTA),
    ]
    for i, (m, label, units, prec, col) in enumerate(cards):
        key = "".join(ch for ch in m if ch.isalnum())
        v(f"kpi{key}", "card", (20 + i * 312, 80, 302, 90), None,
          query={"queryState": {"Values": {"projections": [proj_measure(m, label)]}}},
          objects={
              "labels": [{"properties": {"color": color(col), "fontSize": d(28),
                                         "labelDisplayUnits": d(units), "labelPrecision": lit(f"{prec}L")}}],
              "categoryLabels": [{"properties": {"show": b(True), "color": color(GREY_TEXT), "fontSize": d(11)}}],
          }, cobjects=container_objects())

    # Matrix: branch x category, months of cover with RAG-style background
    cover = "Months of Cover (Latest)"
    v("matrixCover", "pivotTable", (20, 180, 1240, 226), None,
      query={"queryState": {
          "Rows": {"projections": [{**proj_column("dim_branch", "branch", active=True), "displayName": "Branch"}]},
          "Columns": {"projections": [{**proj_column("dim_product", "category", active=True), "displayName": "Category"}]},
          "Values": {"projections": [proj_measure(cover, "Months of cover")]},
      }},
      objects={
          "values": [
              {"properties": {"fontSize": d(12), "fontColor": color(NAVY_DARK)}},
              {"properties": {"backColor": {"solid": {"color": {"expr": measure("Cover Colour")}}}},
               "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}],
                            "metadata": f"_Measures.{cover}"}},
          ],
          "columnHeaders": [{"properties": {"fontColor": color(NAVY_DARK), "bold": b(True), "fontSize": d(11),
                                            "wordWrap": b(True)}}],
          "rowHeaders": [{"properties": {"fontColor": color(NAVY_DARK), "fontSize": d(12)}}],
          "grid": [{"properties": {"gridVertical": b(True), "gridHorizontal": b(True),
                                   "gridVerticalColor": color("#FFFFFF"), "gridHorizontalColor": color("#FFFFFF"),
                                   "gridVerticalWeight": d(2), "gridHorizontalWeight": d(2)}}],
      },
      cobjects=container_objects("Months of cover by branch and category  (magenta < 1 month · teal 1–3 · amber > 3)"))

    # Table: products below reorder level, with supplier and lead time
    v("tableBelowReorder", "tableEx", (20, 416, 615, 292), None,
      query={
          "queryState": {"Values": {"projections": [
              {**proj_column("dim_branch", "branch"), "displayName": "Branch"},
              {**proj_column("dim_product", "product_name"), "displayName": "Product"},
              {**proj_column("dim_product", "supplier"), "displayName": "Supplier"},
              {**proj_column("dim_product", "lead_time_days"), "displayName": "Lead (days)"},
              proj_measure("On Hand (Below Reorder)", "On hand"),
              proj_measure("Units Short (Latest)", "Units short"),
          ]}},
          "sortDefinition": {"sort": [{"field": measure("Units Short (Latest)"), "direction": "Descending"}],
                             "isDefaultSort": True},
      },
      objects={
          "columnHeaders": [{"properties": {"fontColor": color(NAVY_DARK), "bold": b(True), "wordWrap": b(True)}}],
          "values": [
              {"properties": {"fontColor": color(NAVY_DARK)}},
              {"properties": {"fontColor": color(MAGENTA)},
               "selector": {"metadata": "_Measures.Units Short (Latest)"}},
          ],
          "total": [{"properties": {"totals": b(True)}}],
      },
      cobjects=container_objects("Below reorder level: restock list with supplier and lead time"))

    # Table: overstocked slow movers
    v("tableOverstock", "tableEx", (645, 416, 615, 292), None,
      query={
          "queryState": {"Values": {"projections": [
              {**proj_column("dim_branch", "branch"), "displayName": "Branch"},
              {**proj_column("dim_product", "product_name"), "displayName": "Product"},
              {**proj_column("dim_product", "category"), "displayName": "Category"},
              proj_measure("Cover (Overstock)", "Months of cover"),
              proj_measure("Overstock Value (Latest)", "Stock value"),
          ]}},
          "sortDefinition": {"sort": [{"field": measure("Overstock Value (Latest)"), "direction": "Descending"}],
                             "isDefaultSort": True},
      },
      objects={
          "columnHeaders": [{"properties": {"fontColor": color(NAVY_DARK), "bold": b(True), "wordWrap": b(True)}}],
          "values": [{"properties": {"fontColor": color(NAVY_DARK)}}],
          "total": [{"properties": {"totals": b(True)}}],
      },
      cobjects=container_objects("Overstocked slow movers: >6 months of cover or no sales this month"))


if __name__ == "__main__":
    build_page3()
    print("Page 3 written to", DEF / "pages" / PAGE3_ID)
