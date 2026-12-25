from pathlib import Path
from liquid import render
from source import get_week

BASE_URL = "https://bakalari.spssol.cz/bakaweb/Timetable/Public"
ROOT = Path(__file__).parent.parent

data = get_week(BASE_URL, "39", ["1"])
template = (ROOT / "plugin/src/full.liquid").read_text(encoding="utf-8")
table = render(template, data)

# Same size as the RTMNL display
page = f"""<!DOCTYPE html>
<meta charset = "utf-8">
<body style = "margin: 0">
<div style = " width: 800px; height: 480px">{table}</div>
</body>"""

(ROOT / "preview.html").write_text(page, encoding="utf-8")
print("Open preview.html in the browser")