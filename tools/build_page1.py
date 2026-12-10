"""Generate Page 1 (Executive overview) of the Northbridge Demo report in PBIR format.

Run with Power BI Desktop CLOSED, then open "Northbridge Demo.pbip".
Re-runnable: it rewrites the theme, the page and its visuals each time.
"""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "Northbridge Demo.Report"
DEF = REPORT / "definition"
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"

# Palette (matches the LinkedIn banner)
NAVY, NAVY_DARK, NAVY_MID = "#14388A", "#0A1F55", "#0D2A63"
TEAL, TEAL_LIGHT = "#2FB7AD", "#4FE3D6"
MAGENTA = "#E83E9C"  # alerts only
GREY_TEXT, PAGE_BG = "#5B6478", "#F4F6FA"

PAGE_ID = "29e16673880c8bb2b648"
THEME_NAME = "Northbridge"


def write(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2), encoding="utf-8")


# ---------- expression helpers ----------
def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def s(text):  # string literal
    return lit("'" + text.replace("'", "''") + "'")


def b(flag):
    return lit("true" if flag else "false")


def d(num):  # double literal
    return lit(f"{num}D")


def color(hexv):
    return {"solid": {"color": lit("'" + hexv + "'")}}


def measure(name):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}}, "Property": name}}


def column(table, col):
    return {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": col}}


def proj_measure(name, display=None):
    p = {"field": measure(name), "queryRef": f"_Measures.{name}", "nativeQueryRef": name}
    if display:
        p["displayName"] = display
    return p


def proj_column(table, col, active=False):
    p = {"field": column(table, col), "queryRef": f"{table}.{col}", "nativeQueryRef": col}
    if active:
        p["active"] = True
    return p


def container_objects(title=None, background=True):
    o = {
        "border": [{"properties": {"show": b(False)}}],
        "dropShadow": [{"properties": {"show": b(False)}}],
    }
    if background:
        o["background"] = [{"properties": {"show": b(True), "color": color("#FFFFFF"), "transparency": d(0)}}]
    if title:
        o["title"] = [{"properties": {
            "show": b(True), "text": s(title), "fontColor": color(NAVY_DARK),
            "fontSize": d(12), "bold": b(True)}}]
    else:
        o["title"] = [{"properties": {"show": b(False)}}]
    return o


def visual(name, vtype, pos, mobile_pos, query=None, objects=None, cobjects=None, tab=0, mobile_objects=None,
           page=PAGE_ID, filters=None):
    x, y, w, h = pos
    v = {"visualType": vtype}
    if query:
        v["query"] = query
    if objects:
        v["objects"] = objects
    if cobjects:
        v["visualContainerObjects"] = cobjects
    body = {
        "$schema": f"{SCHEMA}/visualContainer/2.4.0/schema.json",
        "name": name,
        "position": {"x": x, "y": y, "z": tab * 1000, "width": w, "height": h, "tabOrder": tab * 1000},
        "visual": v,
    }
    if filters:
        body["filterConfig"] = {"filters": filters}
    folder = DEF / "pages" / page / "visuals" / name
    write(folder / "visual.json", body)
    if mobile_pos is None:
        return
    mx, my, mw, mh = mobile_pos
    mobile = {
        "$schema": f"{SCHEMA}/visualContainerMobileState/1.3.0/schema.json",
        "position": {"x": mx, "y": my, "z": tab * 1000, "width": mw, "height": mh, "tabOrder": tab * 1000},
    }
    if mobile_objects:
        mobile["objects"] = mobile_objects
    write(folder / "mobile.json", mobile)


# ---------- theme ----------
def build_theme():
    theme = {
        "name": THEME_NAME,
        "dataColors": [NAVY, TEAL, NAVY_DARK, TEAL_LIGHT, "#9FB4E6", NAVY_MID, "#8ADAD3", "#5A6FA8"],
        "foreground": NAVY_DARK,
        "foregroundNeutralSecondary": GREY_TEXT,
        "background": "#FFFFFF",
        "backgroundLight": PAGE_BG,
        "tableAccent": TEAL,
        "good": TEAL,
        "neutral": "#9FB4E6",
        "bad": MAGENTA,
        "maximum": NAVY, "center": "#9FB4E6", "minimum": "#FFFFFF",
        "textClasses": {
            "callout": {"fontFace": "Segoe UI Semibold", "fontSize": 28, "color": NAVY_DARK},
            "title": {"fontFace": "Segoe UI Semibold", "fontSize": 12, "color": NAVY_DARK},
            "header": {"fontFace": "Segoe UI Semibold", "fontSize": 12, "color": NAVY_DARK},
            "label": {"fontFace": "Segoe UI", "fontSize": 10, "color": GREY_TEXT},
        },
        "visualStyles": {
            "page": {"*": {"background": [{"color": {"solid": {"color": PAGE_BG}}, "transparency": 0}]}},
            "*": {"*": {
                "border": [{"show": False}],
                "dropShadow": [{"show": False}],
                "valueAxis": [{"gridlineShow": False}],
                "categoryAxis": [{"gridlineShow": False}],
            }},
        },
    }
    res = REPORT / "StaticResources" / "RegisteredResources"
    write(res / f"{THEME_NAME}.json", theme)

    report = json.loads((DEF / "report.json").read_text(encoding="utf-8"))
    base_versions = report["themeCollection"]["baseTheme"]["reportVersionAtImport"]
    report["themeCollection"]["customTheme"] = {
        "name": THEME_NAME, "reportVersionAtImport": base_versions, "type": "RegisteredResources"}
    pkgs = [p for p in report["resourcePackages"] if p["name"] != "RegisteredResources"]
    pkgs.append({"name": "RegisteredResources", "type": "RegisteredResources", "items": [
        {"name": f"{THEME_NAME}.json", "path": f"{THEME_NAME}.json", "type": "CustomTheme"}]})
    report["resourcePackages"] = pkgs
    write(DEF / "report.json", report)


# ---------- page ----------
def build_page():
    page_dir = DEF / "pages" / PAGE_ID
    shutil.rmtree(page_dir / "visuals", ignore_errors=True)
    page = json.loads((page_dir / "page.json").read_text(encoding="utf-8"))
    page["displayName"] = "Executive overview"
    page["objects"] = {
        "background": [{"properties": {"color": color(PAGE_BG), "transparency": d(0)}}],
        "outspace": [{"properties": {"color": color(PAGE_BG), "transparency": d(0)}}],
    }
    write(page_dir / "page.json", page)

    tab = iter(range(1, 100))

    # Title + subtitle (insight in the title, per spec)
    visual("title", "textbox", (20, 8, 820, 64), (0, 0, 320, 132), objects={
        "general": [{"properties": {"paragraphs": [
            {"textRuns": [{"value": "Revenue up 12% YoY on order volume; margin steady at 33%",
                           "textStyle": {"fontFamily": "Segoe UI Semibold", "fontSize": "20pt", "color": NAVY_DARK}}]},
            {"textRuns": [{"value": "Executive overview · Jan–Nov 2026 vs same period 2025 · Sample data (fictional company)",
                           "textStyle": {"fontFamily": "Segoe UI", "fontSize": "10pt", "color": GREY_TEXT}}]},
        ]}}]}, cobjects=container_objects(background=False), tab=next(tab))

    # Slicers (top right)
    def slicer(name, table, col, header, pos, mpos, single=False, default=None):
        objects = {
            "data": [{"properties": {"mode": s("Dropdown")}}],
            "header": [{"properties": {"show": b(True), "text": s(header), "fontColor": color(GREY_TEXT)}}],
            "selection": [{"properties": {"strictSingleSelect": b(single), "selectAllCheckboxEnabled": b(not single)}}],
        }
        if default is not None:
            objects["general"] = [{"properties": {"filter": {"filter": {
                "Version": 2,
                "From": [{"Name": "t", "Entity": table, "Type": 0}],
                "Where": [{"Condition": {"In": {
                    "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": col}}],
                    "Values": [[{"Literal": {"Value": default}}]]}}}]}}}}]
        visual(name, "slicer", pos, mpos,
               query={"queryState": {"Values": {"projections": [proj_column(table, col, active=True)]}}},
               objects=objects, cobjects=container_objects(background=False), tab=next(tab))

    slicer("slicerYear", "dim_date", "year", "Year", (860, 12, 128, 56), (0, 134, 106, 56), single=True, default="2026L")
    slicer("slicerBranch", "dim_branch", "branch", "Branch", (996, 12, 128, 56), (107, 134, 106, 56))
    slicer("slicerCustType", "dim_customer", "customer_type", "Customer", (1132, 12, 128, 56), (214, 134, 106, 56))

    # KPI cards: value card + "vs last year" card underneath
    kpis = [
        ("Revenue", "Revenue YoY %", (1000000, 2)),
        ("Gross Margin %", "Gross Margin % YoY (pts)", (1, 1)),
        ("Orders", "Orders YoY %", (1, 0)),
        ("Avg Order Value", "Avg Order Value YoY %", (1, 0)),
    ]
    for i, (m, yoy, (units, prec)) in enumerate(kpis):
        x = 20 + i * 312
        mx, my = (i % 2) * 161, 192 + (i // 2) * 120
        key = "".join(ch for ch in m if ch.isalnum())
        visual(f"kpi{key}", "card", (x, 84, 302, 80), (mx, my, 159, 68),
               mobile_objects={"labels": [{"properties": {"fontSize": d(20)}}],
                               "categoryLabels": [{"properties": {"fontSize": d(9)}}]},
               query={"queryState": {"Values": {"projections": [proj_measure(m)]}}},
               objects={
                   "labels": [{"properties": {"color": color(NAVY_DARK), "fontSize": d(28),
                                              "labelDisplayUnits": d(units), "labelPrecision": lit(f"{prec}L")}}],
                   "categoryLabels": [{"properties": {"show": b(True), "color": color(GREY_TEXT), "fontSize": d(11)}}],
               },
               cobjects=container_objects(), tab=next(tab))
        label = "pts vs last year" if "pts" in yoy else "vs last year"
        visual(f"kpi{key}YoY", "card", (x, 164, 302, 50), (mx, my + 68, 159, 50),
               mobile_objects={"labels": [{"properties": {"fontSize": d(11)}}],
                               "categoryLabels": [{"properties": {"fontSize": d(8)}}]},
               query={"queryState": {"Values": {"projections": [proj_measure(yoy, label)]}}},
               objects={
                   "labels": [{"properties": {"color": color(TEAL), "fontSize": d(12)}}],
                   "categoryLabels": [{"properties": {"show": b(True), "color": color(GREY_TEXT), "fontSize": d(9)}}],
               },
               cobjects=container_objects(), tab=next(tab))

    # Line chart: revenue by month, this year vs last year
    visual("lineRevenueTYvsLY", "lineChart", (20, 222, 820, 486), (0, 434, 320, 260),
           query={
               "queryState": {
                   "Category": {"projections": [proj_column("dim_date", "month", active=True)]},
                   "Y": {"projections": [proj_measure("Revenue", "This year"), proj_measure("Revenue LY", "Last year")]},
               },
               "sortDefinition": {"sort": [{"field": column("dim_date", "month"), "direction": "Ascending"}],
                                  "isDefaultSort": True},
           },
           objects={
               "dataPoint": [
                   {"properties": {"fill": color(NAVY)}, "selector": {"metadata": "_Measures.Revenue"}},
                   {"properties": {"fill": color(TEAL)}, "selector": {"metadata": "_Measures.Revenue LY"}},
               ],
               "lineStyles": [
                   {"properties": {"strokeWidth": d(3)}, "selector": {"metadata": "_Measures.Revenue"}},
                   {"properties": {"strokeWidth": d(2), "lineStyle": s("dashed")},
                    "selector": {"metadata": "_Measures.Revenue LY"}},
               ],
               "labels": [
                   {"properties": {"show": b(True), "labelDisplayUnits": d(1000000),
                                   "labelPrecision": lit("2L"), "fontSize": d(9), "color": color(NAVY_DARK)}},
                   {"properties": {"showSeries": b(False)}, "selector": {"metadata": "_Measures.Revenue LY"}},
               ],
               "valueAxis": [{"properties": {"gridlineShow": b(False), "show": b(False), "showAxisTitle": b(False)}}],
               "categoryAxis": [{"properties": {"gridlineShow": b(False), "showAxisTitle": b(False)}}],
               "legend": [{"properties": {"show": b(True), "position": s("TopRight")}}],
           },
           cobjects=container_objects("Revenue by month: this year vs last year"), tab=next(tab))

    # Bar chart: revenue by branch
    visual("barRevenueByBranch", "clusteredBarChart", (852, 222, 408, 486), (0, 698, 320, 240),
           query={
               "queryState": {
                   "Category": {"projections": [proj_column("dim_branch", "branch", active=True)]},
                   "Y": {"projections": [proj_measure("Revenue")]},
               },
               "sortDefinition": {"sort": [{"field": measure("Revenue"), "direction": "Descending"}],
                                  "isDefaultSort": True},
           },
           objects={
               "dataPoint": [{"properties": {"fill": color(NAVY)}}],
               "labels": [{"properties": {"show": b(True), "labelDisplayUnits": d(1000000),
                                          "labelPrecision": lit("1L")}}],
               "valueAxis": [{"properties": {"show": b(False), "gridlineShow": b(False), "showAxisTitle": b(False)}}],
               "categoryAxis": [{"properties": {"gridlineShow": b(False), "showAxisTitle": b(False)}}],
           },
           cobjects=container_objects("Revenue by branch"), tab=next(tab))


if __name__ == "__main__":
    build_theme()
    build_page()
    print("Page 1 written to", DEF / "pages" / PAGE_ID)
