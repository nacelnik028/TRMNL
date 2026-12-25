# Show the timetable in the browser without sending anything to TRMNL
from pathlib import Path
from liquid import render
from source import get_week

# Public timetable of the school, same as in main.py
BASE_URL = "https://bakalari.spssol.cz/bakaweb/Timetable/Public"

# This file is in sync/, so the project folder is one level above it
ROOT = Path(__file__).parent.parent

# Class 39 is 2.D, group 1. Fixed here, so the preview needs no .env file
data = get_week(BASE_URL, "39", ["1"])

# Fill the same template that TRMNL uses with real data
template = (ROOT / "plugin/src/full.liquid").read_text(encoding="utf-8")
table = render(template, data)

# Same size as the TRMNL display
# TRMNL adds its own page around the template, here we have to do it ourselves
page = f"""<!DOCTYPE html>
<meta charset = "utf-8">
<body style = "margin: 0">
<div style = " width: 800px; height: 480px">{table}</div>
</body>"""

# preview.html is in .gitignore, it is created again on every run
(ROOT / "preview.html").write_text(page, encoding="utf-8")
print("Open preview.html in the browser")