"""Generate Page 2 (Margin & discounting) of the Northbridge Demo report in PBIR format.

Run with Power BI Desktop CLOSED (after build_page1.py), then open "Northbridge Demo.pbip".
Pass --open-here to make the report open on this page.
"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_page1 import (  # noqa: E402
    DEF, NAVY, NAVY_DARK, GREY_TEXT, PAGE_BG, MAGENTA, SCHEMA,
    b, color, container_objects, d, lit, measure, proj_column, proj_measure, s, visual, write,
)

PAGE1_ID = "29e16673880c8bb2b648"
PAGE2_ID = "c5d8e1f4a7b0c3d6e9f2"


def axis_off_titles():
    return {
        "valueAxis": [{"properties": {"show": b(False), "gridlineShow": b(False), "showAxisTitle": b(False)}}],
        "categoryAxis": [{"properties": {"gridlineShow": b(False), "showAxisTitle": b(False)}}],
    }


def build_page2():
    page_dir = DEF / "pages" / PAGE2_ID
    shutil.rmtree(page_dir, ignore_errors=True)
    write(page_dir / "page.json", {
        "$schema": f"{SCHEMA}/page/2.1.0/schema.json",
        "name": PAGE2_ID,
        "displayName": "Margin & discounting",
        "displayOption": "FitToPage",
        "height": 720,
        "width": 1280,
        "objects": {
            "background": [{"properties": {"color": color(PAGE_BG), "transparency": d(0)}}],
            "outspace": [{"properties": {"color": color(PAGE_BG), "transparency": d(0)}}],
        },
    })

    # page order: Page 2 goes straight after Page 1
    pages_file = DEF / "pages" / "pages.json"
    pages = json.loads(pages_file.read_text(encoding="utf-8-sig"))
    order = [p for p in pages["pageOrder"] if p != PAGE2_ID]
    order.insert(order.index(PAGE1_ID) + 1 if PAGE1_ID in order else 0, PAGE2_ID)
    pages["pageOrder"] = order
    if "--open-here" in sys.argv:
        pages["activePageName"] = PAGE2_ID
    write(pages_file, pages)

    tab = iter(range(1, 100))

    def v(*args, **kwargs):
        visual(*args, page=PAGE2_ID, tab=next(tab), **kwargs)

    # Title (insight, not topic)
    v("title", "textbox", (20, 8, 1030, 64), None, objects={
        "general": [{"properties": {"paragraphs": [
            {"textRuns": [{"value": "Hospitals get 10% average discount vs ~4% elsewhere, pulling their margin to 31%",
                           "textStyle": {"fontFamily": "Segoe UI Semibold", "fontSize": "20pt", "color": NAVY_DARK}}]},
            {"textRuns": [{"value": "Margin & discounting · Discount % is revenue-weighted · Sample data (fictional company)",
                           "textStyle": {"fontFamily": "Segoe UI", "fontSize": "10pt", "color": GREY_TEXT}}]},
        ]}}]}, cobjects=container_objects(background=False))

    # Slicers (no default selection: whole period)
    for name, table, col, header, x in [("slicerYear", "dim_date", "year", "Year", 1066),
                                        ("slicerBranch", "dim_branch", "branch", "Branch", 1166)]:
        v(name, "slicer", (x, 12, 94, 56), None,
          query={"queryState": {"Values": {"projections": [proj_column(table, col, active=True)]}}},
          objects={
              "data": [{"properties": {"mode": s("Dropdown")}}],
              "header": [{"properties": {"show": b(True), "text": s(header), "fontColor": color(GREY_TEXT)}}],
          }, cobjects=container_objects(background=False))

    # Callout built from a measure
    v("calloutLowMargin", "card", (20, 80, 1240, 48), None,
      query={"queryState": {"Values": {"projections": [proj_measure("Low Margin Callout")]}}},
      objects={
          "labels": [{"properties": {"color": color(MAGENTA), "fontSize": d(16)}}],
          "categoryLabels": [{"properties": {"show": b(False)}}],
      }, cobjects=container_objects())

    # Scatter: products by revenue vs gross margin %, coloured by category
    v("scatterProducts", "scatterChart", (20, 138, 640, 300), None,
      query={"queryState": {
          "Category": {"projections": [proj_column("dim_product", "product_name", active=True)]},
          "Series": {"projections": [{**proj_column("dim_product", "category"), "displayName": "Category"}]},
          "X": {"projections": [proj_measure("Revenue")]},
          "Y": {"projections": [proj_measure("Gross Margin %")]},
      }},
      objects={
          "valueAxis": [{"properties": {"gridlineShow": b(False), "showAxisTitle": b(True)}}],
          "categoryAxis": [{"properties": {"gridlineShow": b(False), "showAxisTitle": b(True),
                                           "logAxisScale": b(True)}}],
          "legend": [{"properties": {"show": b(True), "position": s("Right"), "showTitle": b(False)}}],
          "categoryLabels": [{"properties": {"show": b(False)}}],
      },
      cobjects=container_objects("Products: revenue (x, log scale) vs gross margin % (y)"))

    # Table: bottom 10 products by margin %
    v("tableBottom10", "tableEx", (670, 138, 590, 300), None,
      query={
          "queryState": {"Values": {"projections": [
              {**proj_column("dim_product", "product_name"), "displayName": "Product"},
              {**proj_column("dim_product", "category"), "displayName": "Category"},
              proj_measure("Bottom 10 Revenue", "Revenue"),
              proj_measure("Bottom 10 Avg Discount %", "Avg discount"),
              proj_measure("Bottom 10 Gross Margin %", "Margin %"),
          ]}},
          "sortDefinition": {"sort": [{"field": measure("Bottom 10 Gross Margin %"), "direction": "Ascending"}],
                             "isDefaultSort": True},
      },
      objects={
          "columnHeaders": [{"properties": {"fontColor": color(NAVY_DARK), "bold": b(True), "wordWrap": b(True)}}],
          "values": [
              {"properties": {"fontColor": color(NAVY_DARK), "fontSize": d(10)}},
              {"properties": {"fontColor": color(MAGENTA)},
               "selector": {"metadata": "_Measures.Bottom 10 Gross Margin %"}},
          ],
          "total": [{"properties": {"totals": b(False)}}],
      },
      cobjects=container_objects("Bottom 10 products by gross margin %"))

    # Bars along the bottom
    def bar(name, table, col, m, title, pos, alert_colour, fmt_units=0, prec=1):
        objects = {
            "labels": [{"properties": {"show": b(True), "labelPrecision": lit(f"{prec}L"),
                                       "labelDisplayUnits": d(fmt_units)}}],
            **axis_off_titles(),
        }
        if alert_colour:
            objects["dataPoint"] = [
                {"properties": {"fill": color(NAVY)}},
                {"properties": {"fill": {"solid": {"color": {"expr": measure("Discount Alert Colour")}}}},
                 "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}},
            ]
        else:
            objects["dataPoint"] = [{"properties": {"fill": color(NAVY)}}]
        v(name, "clusteredBarChart", pos, None,
          query={
              "queryState": {
                  "Category": {"projections": [proj_column(table, col, active=True)]},
                  "Y": {"projections": [proj_measure(m)]},
              },
              "sortDefinition": {"sort": [{"field": measure(m), "direction": "Descending"}], "isDefaultSort": True},
          },
          objects=objects, cobjects=container_objects(title))

    bar("barDiscountByType", "dim_customer", "customer_type", "Avg Discount %",
        "Avg discount % by customer type", (20, 448, 410, 260), True)
    bar("barDiscountByRep", "fact_sales", "sales_rep", "Avg Discount %",
        "Avg discount % by sales rep", (440, 448, 410, 260), True)
    bar("barMarginByType", "dim_customer", "customer_type", "Gross Margin %",
        "Gross margin % by customer type", (860, 448, 400, 260), False)


if __name__ == "__main__":
    build_page2()
    print("Page 2 written to", DEF / "pages" / PAGE2_ID)
