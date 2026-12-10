"""Rebuild every report page (theme + Pages 1-4) in one go.

Close Power BI Desktop first, then:  python tools/build_report.py [--open-here N]
where N (1-4) is the page the report should open on.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_page1, build_page2, build_page3, build_page4  # noqa: E402

open_on = sys.argv[sys.argv.index("--open-here") + 1] if "--open-here" in sys.argv else None
sys.argv = [sys.argv[0]]

build_page1.build_theme()
build_page1.build_page()
for n, mod, fn in [("3", build_page3, "build_page3"), ("2", build_page2, "build_page2"), ("4", build_page4, "build_page4")]:
    sys.argv = [sys.argv[0]] + (["--open-here"] if open_on == n else [])
    getattr(mod, fn)()
print("All pages written.")
